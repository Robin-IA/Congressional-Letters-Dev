#!/usr/bin/env python3
"""Ad-hoc adapter: fetch text for committee-letter candidates (#23).

`data/committee-letters-raw.jsonl` has no bioguide and isn't a member-shaped
raw/parsed jsonl pair, so the normal parse_urls.py/thumbs.py pipeline doesn't
fit it unchanged. This is a small, clearly-scoped adapter for the first
read-and-file pass: given a set of hosts, fetch each unique digest's Wayback
capture directly (CDX fields are already in the raw record -- no re-query
needed), extract whatever text is available (PDF via pypdf, same as
thumbs.py's extract_text; HTML via a plain tag-stripper), and write one JSON
line per unique digest to stdout/a file for a human to read.

Not a general-purpose tool and not wired into the real build -- scoped to
this batch only, per the batch's own instructions.
"""
import gzip
import json
import re
import sys
import time
import urllib.request
from html.parser import HTMLParser

UA = {"User-Agent": "ia-congressional-member-letters/0.1 (committee-letters adapter, #23)"}


class _TextExtractor(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []
        self._skip = 0

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"):
            self._skip += 1

    def handle_endtag(self, tag):
        if tag in ("script", "style") and self._skip:
            self._skip -= 1

    def handle_data(self, data):
        if not self._skip:
            self.parts.append(data)


def html_text(blob: bytes) -> str:
    try:
        text = blob.decode("utf-8", errors="replace")
    except Exception:  # noqa: BLE001
        text = blob.decode("latin-1", errors="replace")
    p = _TextExtractor()
    try:
        p.feed(text)
    except Exception:  # noqa: BLE001
        pass
    return re.sub(r"\s+", " ", "".join(p.parts)).strip()


def pdf_text(blob: bytes, pages: int = 12) -> str:
    try:
        import io

        import pypdf

        reader = pypdf.PdfReader(io.BytesIO(blob))
        parts = []
        for page in reader.pages[:pages]:
            try:
                parts.append(page.extract_text() or "")
            except Exception:  # noqa: BLE001
                continue
        return re.sub(r"\s+", " ", "\n".join(parts)).strip()
    except Exception:  # noqa: BLE001
        return ""


def fetch(record: dict, pause: float = 1.5) -> dict:
    wb_url = f"https://web.archive.org/web/{record['timestamp']}id_/{record['url']}"
    try:
        req = urllib.request.Request(wb_url, headers=UA)
        with urllib.request.urlopen(req, timeout=60) as resp:
            blob = resp.read()
            # id_ mode replays the capture's original response bytes
            # untouched, headers included -- no Accept-Encoding was sent,
            # but a page captured gzip-compressed is still served
            # gzip-compressed. Undetected, this doesn't fail loudly: the
            # garbled bytes still decode (as replacement-char-laden
            # "text") and can even pass a length check, so a gzip-encoded
            # capture silently looks like real, if odd, content instead
            # of an obvious empty fetch (#23 batch 3).
            if (resp.headers.get("Content-Encoding", "") or "").lower() == "gzip":
                try:
                    blob = gzip.decompress(blob)
                except Exception:  # noqa: BLE001
                    pass
    except Exception as exc:  # noqa: BLE001
        return {**record, "fetch_error": str(exc), "text": "", "chars": 0}
    finally:
        time.sleep(pause)
    mt = record.get("mimetype", "")
    if "pdf" in mt or record["url"].lower().endswith(".pdf"):
        text = pdf_text(blob)
    else:
        text = html_text(blob)
    return {**record, "bytes": len(blob), "text": text, "chars": len(text)}


def main():
    hosts = set(sys.argv[2].split(",")) if len(sys.argv) > 2 else None
    seen = set()
    out = []
    with open(sys.argv[1]) as f:
        for line in f:
            r = json.loads(line)
            if hosts and r["host"] not in hosts:
                continue
            if r["digest"] in seen:
                continue
            seen.add(r["digest"])
            out.append(r)
    print(f"{len(out)} unique digests to fetch", file=sys.stderr)
    results = []
    for i, r in enumerate(out):
        res = fetch(r)
        results.append(res)
        print(f"{i+1}/{len(out)} {r['digest']} chars={res['chars']} {r['url'][:80]}", file=sys.stderr)
    for r in results:
        print(json.dumps(r))


if __name__ == "__main__":
    main()
