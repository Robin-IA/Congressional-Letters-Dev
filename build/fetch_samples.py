"""Fetch text for a sample list (from sample_for_judging.py) for by-hand judging.

Scratch-only. Paces one request at a time, ~4.5s apart (Wayback politeness).
"""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fetch_pdf_text import fetch_text  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("samples", type=Path)
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--pause", type=float, default=4.5)
    args = ap.parse_args()

    items = json.loads(args.samples.read_text())
    results = []
    if args.out.exists():
        results = [json.loads(l) for l in args.out.read_text().splitlines() if l.strip()]
    done_urls = {r["url"] for r in results}

    with open(args.out, "a") as f:
        for i, item in enumerate(items):
            if item["url"] in done_urls:
                continue
            try:
                text = fetch_text(item["url"], item["timestamp"])
                rec = {**item, "text": text[:4000], "error": None}
            except Exception as exc:  # noqa: BLE001
                rec = {**item, "text": None, "error": str(exc)}
            f.write(json.dumps(rec) + "\n")
            f.flush()
            print(f"[{i+1}/{len(items)}] {item['pattern']} {item['host']} "
                  f"{'OK' if rec['error'] is None else 'ERR:' + rec['error'][:60]}",
                  flush=True)
            time.sleep(args.pause)


if __name__ == "__main__":
    main()
