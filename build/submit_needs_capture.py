#!/usr/bin/env python3
"""Submit the live-check needs-capture URLs to Wayback's Save Page Now.

    python3 build/submit_needs_capture.py \
        --in harvest/letters/live-check-1573-needs-capture.jsonl \
        --pause 120

One URL at a time, paced by ``--pause`` (default 120s, Robin's explicit
instruction for this run). Resumable: results go to ``--state`` (default
alongside the input, ``<name>.submitted.jsonl``), keyed by URL, and a URL
already recorded there is skipped on a re-run.

Falls back to the unauthenticated SPN endpoint, same as
trigger_wayback_captures.py and live_site_check.py, since no
IA_ACCESS_KEY/IA_SECRET_KEY are configured for this project.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import trigger_wayback_captures as spn  # noqa: E402


def load_state(path: Path) -> dict:
    state = {}
    if path.exists():
        with path.open(encoding="utf-8") as handle:
            for line in handle:
                row = json.loads(line)
                state[row["url"]] = row
    return state


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--in", dest="in_path", type=Path, required=True)
    parser.add_argument("--state", type=Path, default=None)
    parser.add_argument("--pause", type=float, default=120.0)
    parser.add_argument("--limit", type=int, default=0)
    args = parser.parse_args()

    state_path = args.state or args.in_path.with_suffix(".submitted.jsonl")
    done = load_state(state_path)

    rows = [json.loads(line) for line in
            args.in_path.read_text(encoding="utf-8").splitlines() if line]
    todo = [row for row in rows if row["url"] not in done]
    if args.limit:
        todo = todo[: args.limit]
    print(f"{len(rows)} total, {len(done)} already submitted, "
          f"{len(todo)} to go", file=sys.stderr, flush=True)

    credentials = spn.load_credentials()

    with state_path.open("a", encoding="utf-8") as sink:
        for i, row in enumerate(todo, start=1):
            url = row["url"]
            if credentials:
                ok, detail = spn.submit_authenticated(url, *credentials)
            else:
                ok, detail = spn.submit_unauthenticated(url)
            result = {"url": url, "host": row["host"], "ok": ok, "detail": detail,
                      "when": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
            sink.write(json.dumps(result, ensure_ascii=False) + "\n")
            sink.flush()
            print(f"  [{i}/{len(todo)}] {url}: {'ok' if ok else 'FAILED'} {detail}",
                  file=sys.stderr, flush=True)
            if i < len(todo):
                time.sleep(args.pause)

    print(f"done: {state_path}", file=sys.stderr)


if __name__ == "__main__":
    main()
