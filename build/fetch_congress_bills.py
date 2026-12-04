#!/usr/bin/env python3
"""Fetch each member's 119th-Congress sponsored/cosponsored bills from
api.congress.gov, for the "bills vs. letters" visualization (#43-adjacent).

    python3 build/fetch_congress_bills.py --members data/bills-119-members.json

Needs an API key: set CONGRESS_API_KEY, or put it (nothing else) in
~/.config/congress-api/key. Never pass it on the command line or write it
into any committed file -- it's a personal credential, not a public value.

The member-legislation list endpoints already carry each bill's policyArea,
so no per-bill detail call is needed -- but there is no server-side way to
ask for just one Congress's bills; `congress=119` on the request is silently
ignored and the full career list comes back, in no congress-sorted order
(confirmed empirically, not assumed), so every page has to be fetched and
filtered client-side.

Resumable: writes one JSON line per member to --out as soon as that member
is done, and skips any bioguide ID already in that file on a re-run. Rate
limit is 20,000 requests/hour per key (observed via the X-RateLimit-Remaining
response header); this pauses briefly between members rather than racing it.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

API = "https://api.congress.gov/v3"


def api_key() -> str:
    key = os.environ.get("CONGRESS_API_KEY")
    if key:
        return key.strip()
    path = Path.home() / ".config" / "congress-api" / "key"
    if path.exists():
        return path.read_text(encoding="utf-8").strip()
    sys.exit("No API key: set CONGRESS_API_KEY or put one at ~/.config/congress-api/key")


def get(url: str, key: str, tries: int = 3) -> dict:
    for attempt in range(tries):
        req = urllib.request.Request(
            url + ("&" if "?" in url else "?") + f"api_key={key}",
            # Cloudflare 403s (error 1010) the default Python-urllib UA string.
            headers={"User-Agent": "Mozilla/5.0 (compatible; congressional-member-letters/1.0)"},
        )
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            if e.code == 429 and attempt < tries - 1:
                time.sleep(5)
                continue
            raise
        except (urllib.error.URLError, TimeoutError):
            if attempt < tries - 1:
                time.sleep(3)
                continue
            raise
    raise RuntimeError(f"unreachable: {url}")


def fetch_all(bioguide: str, kind: str, key: str) -> list[dict]:
    """Every page of a member's sponsored or cosponsored legislation, all
    Congresses -- the API gives no way to ask for just one."""
    out = []
    url = f"{API}/member/{bioguide}/{kind}-legislation?limit=250"
    while url:
        data = get(url, key)
        out.extend(data.get(f"{kind}Legislation", []))
        url = data.get("pagination", {}).get("next")
    return out


def slim(bill: dict, role: str) -> dict:
    return {
        "congress": bill.get("congress"),
        "type": bill.get("type"),
        "number": bill.get("number"),
        "title": bill.get("title"),
        "introducedDate": bill.get("introducedDate"),
        "policyArea": (bill.get("policyArea") or {}).get("name"),
        "role": role,
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--members", required=True, help="JSON file: a list of bioguide IDs")
    ap.add_argument("--out", default="data/congress-bills-119.jsonl")
    ap.add_argument("--congress", type=int, default=119)
    ap.add_argument("--pause", type=float, default=0.3, help="seconds between members")
    args = ap.parse_args()

    key = api_key()
    members = json.loads(Path(args.members).read_text(encoding="utf-8"))
    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    done = set()
    if out_path.exists():
        for line in out_path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                done.add(json.loads(line)["bioguide"])

    todo = [m for m in members if m not in done]
    print(f"{len(done)} already fetched, {len(todo)} to go", file=sys.stderr)

    with out_path.open("a", encoding="utf-8") as fh:
        for i, bioguide in enumerate(todo, 1):
            try:
                sponsored = fetch_all(bioguide, "sponsored", key)
                cosponsored = fetch_all(bioguide, "cosponsored", key)
            except Exception as e:
                print(f"  [{i}/{len(todo)}] {bioguide}: FAILED {e}", file=sys.stderr)
                continue
            bills = (
                [slim(b, "sponsored") for b in sponsored if b.get("congress") == args.congress]
                + [slim(b, "cosponsored") for b in cosponsored if b.get("congress") == args.congress]
            )
            fh.write(json.dumps({"bioguide": bioguide, "bills": bills}) + "\n")
            fh.flush()
            if i % 10 == 0 or i == len(todo):
                print(f"  [{i}/{len(todo)}] {bioguide}: {len(bills)} 119th-Congress bills "
                      f"({len(sponsored)} sponsored + {len(cosponsored)} cosponsored, all-time)",
                      file=sys.stderr)
            time.sleep(args.pause)

    print(f"done -> {out_path}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
