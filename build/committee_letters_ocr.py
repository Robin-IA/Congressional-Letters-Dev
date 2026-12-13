"""Render + OCR committee-letter PDFs that fetch adhoc left with zero text.

A committee letter that is a scanned image (no PDF text layer) comes back
from `committee_letters_fetch_adhoc.py` with `chars == 0`. This script takes
those records, renders each page to a PNG via `render_pdf` (compiled from
`render_pdf.swift`) and reads it with Apple Vision via `ocr` (compiled from
`ocr.swift`), both built once per worktree:

    swiftc -O build/render_pdf.swift -o build/render_pdf
    swiftc -O build/ocr.swift -o build/ocr

Input: a JSONL file of records with at least `digest`, `url`, `timestamp`
(the committee_letters_fetch_adhoc record shape; mimetype is assumed PDF --
filter to zero-text PDF records before passing them in).

Output: one JSON line per digest, appended to --out, either
`{"digest", "url", "text", "confidence", "pages_ocrd"}` (plus `"truncated":
true` if the document has more pages than `--max-pages` covered -- a
committee letter's signature block is usually on the last page, so a
truncated result should not be trusted for who signed it) or
`{"digest", "url", "ocr_error": "..."}`. Resumable: a digest with a
non-error row already in --out is skipped; a digest whose only row is an
`ocr_error` is NOT counted as done, so re-running the same --in/--out
retries it. A retried digest ends up with two rows in --out (the old
error, then the new result) -- take the LAST row for each digest when
reading the file.

Usage:
    python3 build/committee_letters_ocr.py --in zerotext.jsonl --out ocr.jsonl
    python3 build/committee_letters_ocr.py --in zerotext.jsonl --out ocr.jsonl --pause 6 --fetch-timeout 90

A failed digest is retried just by running the same command again with the
same --in and --out -- `already_done()` only skips digests that already
have a real result, not error rows, so this picks up every still-failing
digest automatically. Pass a narrower --in (just the error digests) if you
want to retry with different settings (e.g. a longer --pause) without
re-attempting everything already in --in.
"""

import argparse
import gzip
import json
import os
import subprocess
import tempfile
import time
import urllib.request

UA = {"User-Agent": "ia-congressional-member-letters/0.1 (committee-letters adapter, #23)"}


def fetch_blob(record: dict, pause: float, timeout: int) -> tuple[bytes | None, str | None]:
    wb_url = f"https://web.archive.org/web/{record['timestamp']}id_/{record['url']}"
    try:
        req = urllib.request.Request(wb_url, headers=UA)
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            blob = resp.read()
            # id_ mode replays the capture's original bytes untouched,
            # headers included -- a gzip-encoded capture is still served
            # gzip-compressed (#23 batch 3's trap, same as
            # committee_letters_fetch_adhoc.fetch).
            if (resp.headers.get("Content-Encoding", "") or "").lower() == "gzip":
                try:
                    blob = gzip.decompress(blob)
                except Exception:  # noqa: BLE001
                    pass
        return blob, None
    except Exception as exc:  # noqa: BLE001
        return None, str(exc)
    finally:
        time.sleep(pause)


def ocr_pdf(blob: bytes, render_bin: str, ocr_bin: str, max_pages: int, scale: str,
            render_timeout: int, ocr_timeout: int) -> dict:
    with tempfile.TemporaryDirectory() as td:
        pdf_path = os.path.join(td, "in.pdf")
        with open(pdf_path, "wb") as f:
            f.write(blob)
        png_paths = []
        hit_page_cap = False
        for page in range(1, max_pages + 1):
            png_path = os.path.join(td, f"page{page}.png")
            res = subprocess.run([render_bin, pdf_path, png_path, scale, str(page)],
                                  capture_output=True, timeout=render_timeout)
            if res.returncode != 0 or not os.path.exists(png_path):
                break
            png_paths.append(png_path)
        else:
            # The loop ran to max_pages without a render failure -- there may
            # be more pages past the cap. A render failure on page N+1 means
            # the document genuinely has N pages (not truncated); render
            # succeeding means it doesn't.
            probe_path = os.path.join(td, "probe.png")
            probe = subprocess.run(
                [render_bin, pdf_path, probe_path, scale, str(max_pages + 1)],
                capture_output=True, timeout=render_timeout)
            hit_page_cap = probe.returncode == 0 and os.path.exists(probe_path)
        if not png_paths:
            return {"ocr_error": "render_failed"}
        res = subprocess.run([ocr_bin, *png_paths], capture_output=True,
                              timeout=ocr_timeout, text=True)
        texts = []
        min_conf = 1.0
        for line in res.stdout.strip().split("\n"):
            if not line.strip():
                continue
            d = json.loads(line)
            texts.append(d.get("text", ""))
            min_conf = min(min_conf, d.get("confidence", 0.0))
        result = {"text": "\n".join(texts), "confidence": min_conf, "pages_ocrd": len(png_paths)}
        if hit_page_cap:
            # Signature blocks are usually on the last page -- a longer
            # letter that gets cut off here silently loses its signers.
            # Flag it so a reader knows to go back to the PDF rather than
            # trust this result as the whole document.
            result["truncated"] = True
        return result


def already_done(out_path: str) -> set:
    """Digests with a usable result already in --out.

    A row with `ocr_error` does NOT count as done -- the documented retry
    workflow (see this script's own docstring) re-runs just the error rows
    against the same --out, and counting them as done here would make that
    retry a silent no-op (it did, once, before this was fixed: a retry
    printed "N already done, 0 to process" and made no fetches at all).
    `--out` ends up holding both the old error row and the new result for a
    retried digest, so a reader of the file should take the LAST row for
    each digest, not the first.
    """
    done = set()
    if os.path.exists(out_path):
        with open(out_path, encoding="utf-8") as f:
            for line in f:
                row = json.loads(line)
                if "ocr_error" not in row:
                    done.add(row["digest"])
    return done


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__,
                                  formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--in", dest="in_path", required=True)
    ap.add_argument("--out", dest="out_path", required=True)
    ap.add_argument("--render-bin", default="build/render_pdf")
    ap.add_argument("--ocr-bin", default="build/ocr")
    ap.add_argument("--max-pages", type=int, default=20,
                     help="a committee letter with a signature block past this many pages "
                          "loses its signers silently -- raise it for a host known to carry "
                          "long documents rather than lowering it for speed")
    ap.add_argument("--scale", default="3")
    ap.add_argument("--pause", type=float, default=1.5, help="seconds between fetches")
    ap.add_argument("--fetch-timeout", type=int, default=60)
    ap.add_argument("--render-timeout", type=int, default=60)
    ap.add_argument("--ocr-timeout", type=int, default=120)
    args = ap.parse_args()

    done = already_done(args.out_path)
    print(f"{len(done)} already done", flush=True)

    records = []
    with open(args.in_path, encoding="utf-8") as f:
        for line in f:
            r = json.loads(line)
            if r["digest"] not in done:
                records.append(r)
    print(f"{len(records)} to process", flush=True)

    with open(args.out_path, "a", encoding="utf-8") as out:
        for i, rec in enumerate(records):
            blob, err = fetch_blob(rec, args.pause, args.fetch_timeout)
            if err:
                result = {"digest": rec["digest"], "url": rec["url"], "ocr_error": err}
            elif not blob:
                result = {"digest": rec["digest"], "url": rec["url"], "ocr_error": "no_bytes"}
            else:
                try:
                    r = ocr_pdf(blob, args.render_bin, args.ocr_bin, args.max_pages,
                                args.scale, args.render_timeout, args.ocr_timeout)
                except Exception as exc:  # noqa: BLE001
                    r = {"ocr_error": str(exc)}
                result = {"digest": rec["digest"], "url": rec["url"], **r}
            out.write(json.dumps(result) + "\n")
            out.flush()
            if result.get("ocr_error"):
                status = result["ocr_error"]
            else:
                status = f"conf={result['confidence']:.2f} pages={result['pages_ocrd']}"
                if result.get("truncated"):
                    status += " TRUNCATED -- more pages past --max-pages"
            print(f"{i + 1}/{len(records)} {rec['digest']} {status}", flush=True)


if __name__ == "__main__":
    main()
