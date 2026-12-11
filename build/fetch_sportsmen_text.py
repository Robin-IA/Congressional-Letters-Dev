#!/usr/bin/env python3
"""Fetch text for the congressionalsportsmen.org batch's candidates.

Tries a PDF text layer first (pypdf); if that is empty or the capture is
HTML, falls back to stripping tags from the HTML. Does not OCR -- that is
a separate, slower pass for whatever this leaves too short to read. Caches
each result to data/sportsmen-texts/<digest>.txt so a re-run does not
re-fetch.

    python3 build/fetch_sportsmen_text.py data/sportsmen-candidates.jsonl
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
CACHE = Path("data/sportsmen-texts")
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
            text = "\n".join((p.extract_text() or "") for p in reader.pages[:4])
            if text.strip():
                return text, "pdf-text"
            return "", f"pdf-no-text-layer ({len(reader.pages)} pages)"
        except Exception as exc:  # noqa: BLE001
            return "", f"pdf-error: {exc}"
    else:
        text = strip_html(data)
        return text, "html"


FAILED_METHOD_PREFIXES = ("ERROR:",)


def already_done(meta_out: Path) -> bool:
    """True only if a prior run both fetched and classified this digest --
    not if it merely hit a transient error (connection refused, timeout),
    which must be retried."""
    if not meta_out.exists():
        return False
    try:
        meta = json.loads(meta_out.read_text())
    except (json.JSONDecodeError, OSError):
        return False
    method = meta.get("method", "")
    return not method.startswith(FAILED_METHOD_PREFIXES)


def main():
    src = Path(sys.argv[1])
    recs = [json.loads(l) for l in src.read_text().splitlines() if l.strip()]
    print(f"{len(recs)} candidates", file=sys.stderr)
    for i, rec in enumerate(recs, 1):
        digest = rec["digest"]
        out = CACHE / f"{digest}.txt"
        meta_out = CACHE / f"{digest}.meta.json"
        if already_done(meta_out):
            continue
        try:
            text, method = fetch_one(rec)
        except Exception as exc:  # noqa: BLE001
            text, method = "", f"ERROR: {exc}"
        out.write_text(text, encoding="utf-8")
        meta_out.write_text(json.dumps({"method": method, "key": rec["key"],
                                        "url": rec["url"], "timestamp": rec["timestamp"],
                                        "mimetype": rec.get("mimetype"),
                                        "chars": len(text)}), encoding="utf-8")
        print(f"[{i}/{len(recs)}] {digest} {method} ({len(text)} chars)", file=sys.stderr)
        time.sleep(0.3)


if __name__ == "__main__":
    main()
