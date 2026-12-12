#!/usr/bin/env python3
"""Fetch full text for the cbc.house.gov caucus batch's candidates.

Adapted from build/fetch_sportsmen_text.py: PDF text layer via pypdf, all
pages (this batch is 98 known-PDF digests, not a mixed PDF/HTML set), cached
to data/cbc-texts/<digest>.txt so a re-run does not re-fetch. A page whose
text layer comes back empty is left blank for the reading pass to render and
OCR by hand (qa/QA-analysis-text.md step 1), not retried automatically here.

    python3 build/fetch_cbc_text.py /tmp/cbc_unfiled_dedup.json
"""
import json
import sys
import time
import urllib.request
from io import BytesIO
from pathlib import Path

import pypdf

UA = {"User-Agent": "congressional-member-letters-research/0.1 "
                     "(caucus-letters #1915; contact via github.com/Robin-IA)"}
CACHE = Path("data/cbc-texts")
CACHE.mkdir(parents=True, exist_ok=True)


def wayback_url(url: str, timestamp: str) -> str:
    return f"https://web.archive.org/web/{timestamp}id_/{url}"


def fetch_one(rec: dict, timeout: int = 60) -> tuple[str, str, int]:
    wb = wayback_url(rec["url"], rec["timestamp"])
    req = urllib.request.Request(wb, headers=UA)
    data = None
    last_exc = None
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                data = resp.read()
            break
        except Exception as exc:  # noqa: BLE001
            last_exc = exc
            time.sleep(5 * (attempt + 1))
    if data is None:
        raise last_exc
    reader = pypdf.PdfReader(BytesIO(data))
    npages = len(reader.pages)
    text = "\n".join((p.extract_text() or "") for p in reader.pages)
    if text.strip():
        return text, "pdf-text", npages
    return "", f"pdf-no-text-layer ({npages} pages)", npages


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
    recs = json.loads(src.read_text())
    print(f"{len(recs)} candidates", file=sys.stderr)
    for i, rec in enumerate(recs, 1):
        digest = rec["digest"]
        out = CACHE / f"{digest}.txt"
        meta_out = CACHE / f"{digest}.meta.json"
        if already_done(meta_out):
            continue
        try:
            text, method, npages = fetch_one(rec)
        except Exception as exc:  # noqa: BLE001
            text, method, npages = "", f"ERROR: {exc}", 0
        out.write_text(text, encoding="utf-8")
        meta_out.write_text(json.dumps({"method": method, "key": rec["key"],
                                        "url": rec["url"], "timestamp": rec["timestamp"],
                                        "mimetype": rec.get("mimetype"),
                                        "pages": npages,
                                        "chars": len(text)}), encoding="utf-8")
        print(f"[{i}/{len(recs)}] {digest} {method} ({len(text)} chars, {npages} pages)",
              file=sys.stderr, flush=True)
        time.sleep(4.5)


if __name__ == "__main__":
    main()
