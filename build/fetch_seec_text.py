#!/usr/bin/env python3
"""Fetch text for the seec.house.gov batch's candidates.

Tries a PDF text layer first (pypdf); if that is empty or the capture is
HTML, falls back to stripping tags from the HTML. Does not OCR -- that is
a separate, slower pass for whatever this leaves too short to read. Caches
each result to data/seec-texts/<digest>.txt so a re-run does not re-fetch.

    python3 build/fetch_seec_text.py data/seec-candidates.jsonl
"""
import json
import re
import sys
import time
import urllib.request
from io import BytesIO
from pathlib import Path

import pypdf

UA = {"User-Agent": "congressional-member-letters-research/0.1 "
                     "(caucus-letters #1915; contact via github.com/Robin-IA)"}
CACHE = Path("data/seec-texts")
CACHE.mkdir(parents=True, exist_ok=True)


def wayback_url(url: str, timestamp: str) -> str:
    return f"https://web.archive.org/web/{timestamp}id_/{url}"


def strip_html(data: bytes) -> str:
    text = data.decode("utf-8", errors="replace")
    text = re.sub(r"<script.*?</script>", " ", text, flags=re.S | re.I)
    text = re.sub(r"<style.*?</style>", " ", text, flags=re.S | re.I)
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"&nbsp;", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def fetch_one(rec: dict, timeout: int = 30) -> tuple[str, str]:
    """Returns (text, method)."""
    wb = wayback_url(rec["url"], rec["timestamp"])
    req = urllib.request.Request(wb, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        data = resp.read()
        ctype = resp.headers.get("Content-Type", "")
    if "pdf" in ctype.lower() or rec.get("mimetype", "").endswith("pdf"):
        try:
            reader = pypdf.PdfReader(BytesIO(data))
            text = "\n".join((p.extract_text() or "") for p in reader.pages[:6])
            if text.strip():
                return text, f"pdf-text ({len(reader.pages)} pages)"
            return "", f"pdf-no-text-layer ({len(reader.pages)} pages)"
        except Exception as exc:  # noqa: BLE001
            return "", f"pdf-error: {exc}"
    else:
        text = strip_html(data)
        return text, "html"


FAILED_METHOD_PREFIXES = ("ERROR:",)


def already_done(meta_out: Path) -> bool:
    if not meta_out.exists():
        return False
    try:
        meta = json.loads(meta_out.read_text())
    except (json.JSONDecodeError, OSError):
        return False
    method = meta.get("method", "")
    return not method.startswith(FAILED_METHOD_PREFIXES)


def main():
    batch_path = Path(sys.argv[1])
    recs = [json.loads(line) for line in batch_path.read_text().splitlines() if line.strip()]
    for i, rec in enumerate(recs):
        digest = rec["digest"]
        meta_out = CACHE / f"{digest}.json"
        text_out = CACHE / f"{digest}.txt"
        if already_done(meta_out):
            continue
        try:
            text, method = fetch_one(rec)
        except Exception as exc:  # noqa: BLE001
            method = f"ERROR: {exc}"
            text = ""
        text_out.write_text(text, encoding="utf-8")
        meta_out.write_text(json.dumps({"digest": digest, "url": rec["url"],
                                         "method": method, "chars": len(text)},
                                        indent=2))
        print(f"[{i+1}/{len(recs)}] {digest} {method} ({len(text)} chars)")
        time.sleep(1.5)


if __name__ == "__main__":
    main()
