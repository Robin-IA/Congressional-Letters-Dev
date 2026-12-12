#!/usr/bin/env python3
"""Fetch full text for the equality.house.gov caucus batch's candidates.

Adapted from build/fetch_sportsmen_text.py (PDF text layer via pypdf, all
pages, with an HTML tag-stripping fallback for the batch's text/html
captures) and build/fetch_cbc_text.py (full-page PDF extraction, cached to
avoid re-fetching). Caches to data/equality-texts/<digest>.txt so a re-run
does not re-fetch. Single worker, 4.5s pause between requests, well inside
the project's at-most-2-workers Wayback rate limit (PC-READING.md section 8).

    python3 build/fetch_equality_text.py /tmp/equality_candidates.jsonl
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
CACHE = Path("data/equality-texts")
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


def fetch_one(rec: dict, timeout: int = 60) -> tuple[str, str, int]:
    """Returns (text, method, pages)."""
    wb = wayback_url(rec["url"], rec["timestamp"])
    req = urllib.request.Request(wb, headers=UA)
    data = None
    last_exc = None
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                data = resp.read()
                ctype = resp.headers.get("Content-Type", "")
            break
        except Exception as exc:  # noqa: BLE001
            last_exc = exc
            time.sleep(5 * (attempt + 1))
    if data is None:
        raise last_exc
    is_pdf = "pdf" in ctype.lower() or rec.get("mimetype", "").endswith("pdf")
    if is_pdf:
        try:
            reader = pypdf.PdfReader(BytesIO(data))
            npages = len(reader.pages)
            text = "\n".join((p.extract_text() or "") for p in reader.pages)
            if text.strip():
                return text, "pdf-text", npages
            return "", f"pdf-no-text-layer ({npages} pages)", npages
        except Exception as exc:  # noqa: BLE001
            return "", f"pdf-error: {exc}", 0
    text = strip_html(data)
    return text, "html", 0


FAILED_METHOD_PREFIXES = ("ERROR:",)


def already_done(meta_out: Path) -> bool:
    if not meta_out.exists():
        return False
    try:
        meta = json.loads(meta_out.read_text())
    except (json.JSONDecodeError, OSError):
        return False
    return not meta.get("method", "").startswith(FAILED_METHOD_PREFIXES)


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
            text, method, pages = fetch_one(rec)
        except Exception as exc:  # noqa: BLE001
            text, method, pages = "", f"ERROR: {exc}", 0
        out.write_text(text, encoding="utf-8")
        meta_out.write_text(json.dumps({"method": method, "key": rec["key"],
                                        "url": rec["url"], "timestamp": rec["timestamp"],
                                        "mimetype": rec.get("mimetype"),
                                        "pages": pages,
                                        "chars": len(text)}), encoding="utf-8")
        print(f"[{i}/{len(recs)}] {digest} {method} ({len(text)} chars)",
              file=sys.stderr, flush=True)
        time.sleep(4.5)


if __name__ == "__main__":
    main()
