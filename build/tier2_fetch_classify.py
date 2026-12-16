#!/usr/bin/env python3
"""Fetch and classify #242's tier-2 path-site candidates (the 1,512 found
18 Nov 2026; `~/explorer-checks/format-survey/tier2-ltr-let-paths.json`).

    python3 build/tier2_fetch_classify.py --dry-run
    python3 build/tier2_fetch_classify.py --max 20
    python3 build/tier2_fetch_classify.py --resume

Fetches each candidate's raw bytes at its own Wayback capture
(`id_`), checks the digest, extracts text (pypdf for a PDF's own text layer,
falling back to Apple Vision OCR via a compiled build/ocr -- see
build/ocr.swift -- for a scan with no usable layer; a tag-stripped read for
HTML), and applies the letter-determination tests from
qa/QA-analysis-letter-determination.md by a conservative regex heuristic:
an addressee ("Dear ...", an inside address, "Dear Colleague") AND a
closing/signature ("Sincerely", "Respectfully", a printed name after one).
Anything that doesn't show both plainly is NOT auto-classified as a letter
-- it is held for a human read rather than guessed at (see the `maybe`
bucket), matching the project's own "not sure -> hold" rule.

One worker, ~4.5s pause between fetches (the pilot's own rate, shared
Wayback budget). Resumable: writes one row per candidate to
harvest/letters/tier2-pathsites-classified.jsonl as it goes; --resume skips
digests already in that file.

STATUS (16 December 2026, Robin). Verified correct on live samples (both a
text-layer PDF and an image-only scan classified right, OCR fallback
working), but NOT run to completion here: actual fetches average ~25-30s
each -- not this script's own pacing, but Wayback's own replay latency on
1999-2008 captures -- so the full 1,512 would take upwards of 11 hours.
Robin's call: don't run that inside a Claude session (this project's own
rule -- a session-started job dies with the session); schedule it as a real
terminal job instead, the way thumbs_loop.sh and auto_publish.sh run. Only
41 of 1,512 were fetched before the in-session run was killed; that partial
output was discarded, not committed. Run with --resume once started for
real; build/tier2_report.py turns the result into #242's requested list
once it's done.
"""
from __future__ import annotations

import argparse
import io
import json
import re
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CANDIDATES = Path("/Users/robinfay/explorer-checks/format-survey/tier2-ltr-let-paths.json")
OUT = ROOT / "harvest" / "letters" / "tier2-pathsites-classified.jsonl"
UA = {"User-Agent": "ia-congressional-member-letters/0.1 (tier2 path-site read, #242)"}
PAUSE = 4.5
TIMEOUT = 60

SALUTATION_RE = re.compile(r"Dear\s+[A-Z][\w.,'\- ]{2,60}[:,]", re.I)
DEAR_COLLEAGUE_RE = re.compile(r"Dear\s+Colleague", re.I)
CLOSING_RE = re.compile(
    r"\b(Sincerely|Respectfully|Best regards|Cordially|Regards|"
    r"Very truly yours|Thank you for your (attention|time)\s*,?)\b", re.I)
PRESS_RELEASE_RE = re.compile(
    r"FOR IMMEDIATE RELEASE|press release|\bContact:\s", re.I)


def replay(ts: str, url: str) -> str:
    return (f"https://web.archive.org/web/{ts}id_/"
            + urllib.parse.quote(url, safe=":/?&=%#~+,;@!$'()*[]"))


def fetch_bytes(url: str) -> bytes:
    last = None
    for attempt in range(4):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
                return resp.read()
        except urllib.error.HTTPError as exc:
            last = exc
            if exc.code not in (429, 500, 502, 503, 504):
                break
            time.sleep(8 * (attempt + 1))
        except Exception as exc:  # noqa: BLE001
            last = exc
            time.sleep(6 * (attempt + 1))
    raise RuntimeError(f"{type(last).__name__}: {str(last)[:150]}")


def sha1_b32(data: bytes) -> str:
    import base64
    import hashlib
    return base64.b32encode(hashlib.sha1(data).digest()).decode("ascii")


OCR_BIN = ROOT / "build" / "ocr"


def pdf_text(data: bytes) -> str:
    import io
    try:
        import pypdf
        reader = pypdf.PdfReader(io.BytesIO(data))
        parts = []
        for page in reader.pages[:12]:
            try:
                parts.append(page.extract_text() or "")
            except Exception:
                continue
        text = "\n".join(parts)
    except Exception:
        text = ""
    if len(text.strip()) >= 40:
        return text
    # No usable text layer -- a scan. Fall back to Apple Vision OCR on the
    # first few rendered pages, the same pipeline ocr_letters.py uses.
    return pdf_ocr(data) or text


def pdf_ocr(data: bytes, pages: int = 4, dpi: int = 300) -> str:
    if not OCR_BIN.exists():
        return ""
    try:
        import pypdfium2 as pdfium
    except ImportError:
        return ""
    try:
        with tempfile.TemporaryDirectory() as tmp:
            doc = pdfium.PdfDocument(data)
            n = min(pages, len(doc))
            images = []
            for i in range(n):
                img = doc[i].render(scale=dpi / 72).to_pil()
                p = Path(tmp) / f"p{i:02d}.png"
                img.save(p)
                images.append(str(p))
            doc.close()
            if not images:
                return ""
            res = subprocess.run([str(OCR_BIN), *images], capture_output=True,
                                  text=True, timeout=180)
        texts = []
        for line in res.stdout.splitlines():
            try:
                row = json.loads(line)
            except Exception:
                continue
            if "error" not in row:
                texts.append(row.get("text", ""))
        return "\n\f\n".join(texts)
    except Exception:
        return ""


def html_text(data: bytes) -> str:
    text = data.decode("utf-8", "replace")
    text = re.sub(r"<script.*?</script>", " ", text, flags=re.S | re.I)
    text = re.sub(r"<style.*?</style>", " ", text, flags=re.S | re.I)
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"&nbsp;", " ", text)
    text = re.sub(r"&amp;", "&", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def classify(text: str) -> tuple[str, str]:
    """-> (verdict, reason). verdict in {letter, not_letter, maybe}."""
    if not text or len(text) < 40:
        return "maybe", "little or no extractable text"
    has_sal = bool(SALUTATION_RE.search(text) or DEAR_COLLEAGUE_RE.search(text))
    has_close = bool(CLOSING_RE.search(text))
    if PRESS_RELEASE_RE.search(text[:400]) and not has_sal:
        return "not_letter", "press-release framing, no salutation"
    if has_sal and has_close:
        return "letter", "has a salutation and a closing/signature block"
    if has_sal and not has_close:
        return "maybe", "has a salutation but no clear closing -- read by hand"
    if not has_sal:
        return "not_letter", "no salutation/addressee found"
    return "maybe", "inconclusive heuristic"


def already_done() -> set[str]:
    done = set()
    if OUT.exists():
        for line in OUT.open(encoding="utf-8"):
            try:
                row = json.loads(line)
            except Exception:
                continue
            done.add(row.get("digest"))
    return done


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--max", type=int, default=None)
    ap.add_argument("--resume", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--buckets", default="pdf,html,newsletter,other")
    args = ap.parse_args()

    candidates = json.loads(CANDIDATES.read_text())
    buckets = set(args.buckets.split(","))
    candidates = [c for c in candidates if c.get("bucket") in buckets]

    if args.dry_run:
        print(f"{len(candidates)} candidates in buckets {sorted(buckets)}")
        return 0

    skip = already_done() if args.resume else set()
    todo = [c for c in candidates if c["digest"] not in skip]
    if args.max:
        todo = todo[: args.max]

    print(f"{len(todo)} to fetch (of {len(candidates)}; {len(skip)} already done)",
          file=sys.stderr)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("a", encoding="utf-8") as out:
        for i, cand in enumerate(todo):
            url = cand["original"]
            ts = cand["timestamp"]
            row = dict(cand)
            try:
                data = fetch_bytes(replay(ts, url))
                digest = sha1_b32(data)
                row["digest_matches"] = (digest == cand["digest"])
                if cand["bucket"] in ("pdf",):
                    text = pdf_text(data)
                elif cand["bucket"] in ("html", "newsletter", "other"):
                    if data[:4] == b"%PDF":
                        text = pdf_text(data)
                    else:
                        text = html_text(data)
                else:
                    text = ""
                row["chars"] = len(text)
                row["text_sample"] = text[:1200]
                verdict, reason = classify(text)
                row["verdict"] = verdict
                row["reason"] = reason
                row["fetch_error"] = None
            except Exception as exc:  # noqa: BLE001
                row["fetch_error"] = f"{type(exc).__name__}: {str(exc)[:150]}"
                row["verdict"] = "fetch_failed"
                row["reason"] = row["fetch_error"]
                row["chars"] = 0
                row["text_sample"] = ""
                row["digest_matches"] = None
            out.write(json.dumps(row) + "\n")
            out.flush()
            if (i + 1) % 25 == 0:
                print(f"  {i + 1}/{len(todo)}", file=sys.stderr)
            time.sleep(PAUSE)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
