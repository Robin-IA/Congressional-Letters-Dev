#!/usr/bin/env python3
"""Manual-review helper for harvest/letters/ltr-supplement-candidates.jsonl (#1601).

This is deliberately NOT part of the intake pipeline. It fetches a sample of
candidates from the Wayback Machine (``id_`` raw replay, same as the rest of
this project uses for payload) and prints each one's first ~800 characters of
extracted text, so a human (or an agent acting as one, but reporting its
findings rather than trusting the pattern) can judge whether it reads like
real correspondence -- a salutation, a signature block, "Dear"/"Sincerely" --
or something else (a form, a committee print, an unrelated PDF that merely
has "ltr" in its filename).

Nothing here writes to the corpus. It is read-only against Wayback and prints
to stdout.

    python3 build/review_ltr_supplement.py --sample 15
    python3 build/review_ltr_supplement.py --host costa.house.gov --sample 5
"""
from __future__ import annotations

import argparse
import io
import json
import random
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CANDIDATES = ROOT / "harvest" / "letters" / "ltr-supplement-candidates.jsonl"
UA = {"User-Agent": "ia-congressional-member-letters/0.1 "
                    "(Internet Archive; collections research)"}


def wayback_raw_url(timestamp: str, url: str) -> str:
    return f"https://web.archive.org/web/{timestamp}id_/{url}"


def extract_text(data: bytes, mimetype: str) -> str:
    if mimetype.startswith("application/pdf") or data[:4] == b"%PDF":
        try:
            import pypdf
            reader = pypdf.PdfReader(io.BytesIO(data))
            text = "\n".join((page.extract_text() or "") for page in reader.pages[:3])
            return text.strip()
        except Exception as exc:  # noqa: BLE001
            return f"[pdf parse failed: {exc}]"
    # HTML_BUT_A_FILE candidates: just show a slice of the raw bytes.
    return data[:2000].decode("utf-8", "replace")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--sample", type=int, default=12)
    ap.add_argument("--host", type=str, default=None)
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args()

    rows = []
    with CANDIDATES.open(encoding="utf-8") as fh:
        for line in fh:
            row = json.loads(line)
            if args.host and row["host"] != args.host:
                continue
            rows.append(row)

    random.Random(args.seed).shuffle(rows)
    sample = rows[: args.sample]
    print(f"{len(rows)} candidates available; reviewing {len(sample)}\n",
          file=sys.stderr)

    for i, row in enumerate(sample, 1):
        wb_url = wayback_raw_url(row["timestamp"], row["url"])
        print("=" * 100)
        print(f"[{i}/{len(sample)}] host={row['host']} mimetype={row['mimetype']} "
              f"length={row.get('length')}")
        print(f"original: {row['url']}")
        print(f"wayback:  {wb_url}")
        try:
            req = urllib.request.Request(wb_url, headers=UA)
            with urllib.request.urlopen(req, timeout=60) as resp:
                data = resp.read()
        except Exception as exc:  # noqa: BLE001
            print(f"  FETCH FAILED: {exc}")
            continue
        text = extract_text(data, row["mimetype"])
        snippet = " ".join(text.split())[:800]
        print(f"  --- first ~800 chars of extracted text ---")
        print(f"  {snippet or '[no extractable text]'}")
        print()


if __name__ == "__main__":
    main()
