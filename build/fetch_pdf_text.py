"""Fetch a captured PDF from Wayback and extract its first two pages of text.

Used only for the #546 recall-measurement sampling step (judging whether
sampled non-"letter"-URL PDFs are actually letters). Not part of the
harvest pipeline; not committed for reuse beyond this measurement unless
asked.
"""
from __future__ import annotations

import sys
import time
import urllib.request
from io import BytesIO

import pypdf

UA = {"User-Agent": "congressional-member-letters-research/0.1 "
                     "(measurement for #546; contact via github.com/Robin-IA)"}


def wayback_url(url: str, timestamp: str) -> str:
    return f"https://web.archive.org/web/{timestamp}id_/{url}"


def fetch_text(url: str, timestamp: str, *, max_pages: int = 2, timeout: int = 30) -> str:
    wb = wayback_url(url, timestamp)
    req = urllib.request.Request(wb, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        data = resp.read()
    reader = pypdf.PdfReader(BytesIO(data))
    pages = reader.pages[:max_pages]
    text = "\n".join(p.extract_text() or "" for p in pages)
    return text


if __name__ == "__main__":
    url, ts = sys.argv[1], sys.argv[2]
    try:
        print(fetch_text(url, ts))
    except Exception as exc:  # noqa: BLE001
        print(f"ERROR: {exc}", file=sys.stderr)
        raise
