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
`{"digest", "url", "text", "confidence", "pages_ocrd"}` or
`{"digest", "url", "ocr_error": "..."}`. Resumable: digests already present
in --out are skipped, so re-running after an interruption or a retry pass
only processes what's left.

Usage:
    python3 build/committee_letters_ocr.py --in zerotext.jsonl --out ocr.jsonl
    python3 build/committee_letters_ocr.py --in errors.jsonl --out ocr.jsonl --pause 6 --timeout 90

A record whose OCR attempt fails is not retried automatically -- extract
the `ocr_error` rows from --out, fix whatever's recoverable (usually just a
longer --pause against transient Wayback connection-refused errors), and
run again with those as --in and the same --out.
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
        for page in range(1, max_pages + 1):
            png_path = os.path.join(td, f"page{page}.png")
            res = subprocess.run([render_bin, pdf_path, png_path, scale, str(page)],
                                  capture_output=True, timeout=render_timeout)
            if res.returncode != 0 or not os.path.exists(png_path):
                break
            png_paths.append(png_path)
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
        return {"text": "\n".join(texts), "confidence": min_conf, "pages_ocrd": len(png_paths)}


def already_done(out_path: str) -> set:
    done = set()
    if os.path.exists(out_path):
        with open(out_path, encoding="utf-8") as f:
            for line in f:
                done.add(json.loads(line)["digest"])
    return done


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__,
                                  formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--in", dest="in_path", required=True)
    ap.add_argument("--out", dest="out_path", required=True)
    ap.add_argument("--render-bin", default="build/render_pdf")
    ap.add_argument("--ocr-bin", default="build/ocr")
    ap.add_argument("--max-pages", type=int, default=4)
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
            print(f"{i + 1}/{len(records)} {rec['digest']} {status}", flush=True)


if __name__ == "__main__":
    main()
