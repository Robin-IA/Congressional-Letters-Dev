#!/usr/bin/env python3
"""Batch 3 (#23) fix-up: committee_letters_fetch_part1.py's fetch() never
decompresses a gzip-encoded Wayback response before treating the bytes as
HTML text. Found by hand (2026-12-08): chinaselectcommittee.house.gov's
pages set ``content-encoding: gzip`` and the id_-mode Wayback replay passes
that straight through; without decompressing, html_text() ran its
regex/HTMLParser machinery over raw gzip bytes and produced word-salad
garbage that still *looked* like usable text (chars>=50, even >=12000),
not an empty/zero-char failure -- so it would have silently filed garbage
titles/topics if not caught before reading. PDF fetches were unaffected
(checked by hand: PDF responses came back identity-encoded). This script
re-fetches every record from scratch with gzip handled, rather than patching
the shared, already-merged ``committee_letters_fetch_part1.py`` out from
under other batches -- flag this upstream as a real bug in that adapter
(the batch's own vocabulary/issue note says so).

Usage: python build/committee_fetch_gzip_batch3.py <raw.jsonl> <hosts> <out.jsonl>
"""
import gzip
import io
import json
import re
import sys
import time
import urllib.request
from html.parser import HTMLParser

UA = {"User-Agent": "ia-congressional-member-letters/0.1 (committee-letters adapter, #23 batch 3)"}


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
    except Exception:
        text = blob.decode("latin-1", errors="replace")
    p = _TextExtractor()
    try:
        p.feed(text)
    except Exception:
        pass
    return re.sub(r"\s+", " ", "".join(p.parts)).strip()


def pdf_text(blob: bytes, pages: int = 12) -> str:
    try:
        import pypdf

        reader = pypdf.PdfReader(io.BytesIO(blob))
        parts = []
        for page in reader.pages[:pages]:
            try:
                parts.append(page.extract_text() or "")
            except Exception:
                continue
        return re.sub(r"\s+", " ", "\n".join(parts)).strip()
    except Exception:
        return ""


def fetch(record: dict, pause: float = 0.8, timeout: int = 20) -> dict:
    wb_url = f"https://web.archive.org/web/{record['timestamp']}id_/{record['url']}"
    try:
        req = urllib.request.Request(wb_url, headers=UA)
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            blob = resp.read()
            enc = (resp.getheader("content-encoding") or "").lower()
    except Exception as exc:
        return {**record, "fetch_error": str(exc), "text": "", "chars": 0}
    finally:
        time.sleep(pause)
    if "gzip" in enc or blob[:2] == b"\x1f\x8b":
        try:
            blob = gzip.decompress(blob)
        except Exception:
            pass
    mt = record.get("mimetype", "")
    if "pdf" in mt or record["url"].lower().endswith(".pdf") or blob[:5] == b"%PDF-":
        text = pdf_text(blob)
    else:
        text = html_text(blob)
    return {**record, "bytes": len(blob), "text": text, "chars": len(text)}


def main():
    hosts = set(sys.argv[2].split(","))
    out_path = sys.argv[3]
    seen = set()
    out = []
    with open(sys.argv[1]) as f:
        for line in f:
            r = json.loads(line)
            if r["host"] not in hosts:
                continue
            if r["digest"] in seen:
                continue
            seen.add(r["digest"])
            out.append(r)
    print(f"{len(out)} unique digests to fetch", file=sys.stderr)
    with open(out_path, "w") as outf:
        for i, r in enumerate(out):
            res = fetch(r)
            outf.write(json.dumps(res) + "\n")
            outf.flush()
            print(f"{i+1}/{len(out)} {r['digest']} chars={res['chars']} {r['url'][:80]}", file=sys.stderr)


if __name__ == "__main__":
    main()
