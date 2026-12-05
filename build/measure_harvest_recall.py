"""Measure the letter-recall gap in harvest.py's URL filter (#546).

harvest.py keeps a CDX row only if its urlkey contains "letter" (and not
"newsletter"). This script counts, per 119th-Congress member host, how many
PDFs (status 200) match that filter against how many don't -- the ones the
filter can never find, no matter how harvest.py's later logic (letter_depth,
SECTION_INDEX, download-wrapper detection, etc.) is tuned.

It does NOT run a second harvest pass and does NOT file anything. It writes
a JSON report for later sampling/judgment; the judging itself is a separate,
by-hand step (see #546's own to-do item 2) and is not reproduced here because
it requires reading PDF text, not just counting URLs.

Usage:
    python3 build/measure_harvest_recall.py --out /path/to/report.json
    python3 build/measure_harvest_recall.py --hosts blackburn.senate.gov,tillis.senate.gov

Politeness: one worker, a pause between host queries (default 4.5s), same
spirit as harvest.py's own CDX politeness rule.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import harvest  # noqa: E402  (reuses CDX, fetch(), retry/backoff logic)

ROSTER = Path(__file__).resolve().parent.parent / "data" / "rosters" / "congress119-roster.csv"

LETTER_RE = re.compile(r"letter", re.IGNORECASE)
NEWSLETTER_RE = re.compile(r"newsletter", re.IGNORECASE)

GUID_RE = re.compile(
    r"[0-9A-Fa-f]{8}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{12}")
DATE_RE = re.compile(
    r"(?:19|20)\d{2}[.\-_]\d{1,2}[.\-_]\d{1,2}|\d{1,2}[.\-_]\d{1,2}[.\-_](?:19|20)?\d{2}")
# "Recipient-named": a filename of Title-Cased word(s), no digits, short.
RECIPIENT_RE = re.compile(r"^[A-Z][a-zA-Z'\-]+(?:[ _\-][A-Z][a-zA-Z'\-]+){0,4}$")


def hosts_from_roster(path: Path = ROSTER) -> list[str]:
    seen: dict[str, None] = {}
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            url = (row.get("website_at_the_time") or "").strip()
            if not url:
                continue
            host = url.split("//", 1)[-1].split("/", 1)[0].lower()
            if host and host not in seen:
                seen[host] = None
    return list(seen)


def pattern_for(url: str) -> str:
    path = urllib.parse.urlsplit(url).path
    filename = path.rsplit("/", 1)[-1]
    filename = urllib.parse.unquote(filename)
    stem = re.sub(r"\.pdf$", "", filename, flags=re.IGNORECASE)
    if GUID_RE.search(path) or "/services/files/" in path.lower():
        return "guid"
    if DATE_RE.search(stem):
        return "date"
    if RECIPIENT_RE.match(stem.replace("%20", " ")):
        return "recipient"
    return "other"


def fetch_fast(url: str, *, retries: int = 1, timeout: int = 90) -> str:
    """A faster-failing fetch than harvest.fetch -- for this throwaway
    measurement script, a host that fails is cheaper to pick up on a
    --resume pass than to wait out harvest.py's 8/16/24s backoff for."""
    last: Exception | None = None
    for attempt in range(retries + 1):
        try:
            req = urllib.request.Request(url, headers=harvest.UA)
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return resp.read().decode("utf-8", "replace")
        except Exception as exc:  # noqa: BLE001
            last = exc
            if attempt < retries:
                time.sleep(3)
    raise RuntimeError(f"{type(last).__name__}: {str(last)[:120]}")


def all_pdfs(host: str) -> list[dict]:
    """All status-200 PDFs on a host, collapsed by urlkey -- no letter filter."""
    filters = ["statuscode:200", "mimetype:application/pdf"]
    params = [("url", host), ("matchType", "domain"),
              ("collapse", "urlkey"), ("limit", harvest.PER_HOST_CAP),
              ("showResumeKey", "true"),
              ("fl", "original,timestamp,mimetype,length,digest")]
    query = urllib.parse.urlencode(
        params + [("filter", f) for f in filters])
    body = fetch_fast(f"{harvest.CDX}?{query}")
    out = []
    truncated = False
    lines = body.splitlines()
    for i, line in enumerate(lines):
        parts = line.split(" ")
        if len(parts) != 5:
            if line.strip() and i >= len(lines) - 2:
                truncated = True
            continue
        original, timestamp, mimetype, length, digest = parts
        out.append({"url": original, "timestamp": timestamp,
                    "mimetype": mimetype, "length": length, "digest": digest})
    return out, truncated


def classify_host(host: str) -> dict:
    rows, truncated = all_pdfs(host)
    letter_urls = []
    non_letter = []
    for row in rows:
        url = row["url"]
        if LETTER_RE.search(url) and not NEWSLETTER_RE.search(url):
            letter_urls.append(row)
        else:
            non_letter.append(row)
    by_pattern: dict[str, list[dict]] = {}
    for row in non_letter:
        by_pattern.setdefault(pattern_for(row["url"]), []).append(row)
    return {
        "host": host,
        "total_pdfs": len(rows),
        "letter_url_count": len(letter_urls),
        "non_letter_count": len(non_letter),
        "non_letter_by_pattern": {k: len(v) for k, v in by_pattern.items()},
        "non_letter_samples_by_pattern": {
            k: [{"url": r["url"], "timestamp": r["timestamp"]} for r in v[:8]]
            for k, v in by_pattern.items()},
        "truncated": truncated,
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--hosts", help="comma-separated hosts, overrides the roster")
    ap.add_argument("--pause", type=float, default=4.5)
    ap.add_argument("--limit", type=int, default=None,
                     help="stop after this many hosts (testing)")
    ap.add_argument("--resume", action="store_true",
                     help="skip hosts already present in --out")
    args = ap.parse_args()

    hosts = (args.hosts.split(",") if args.hosts else hosts_from_roster())
    if args.limit:
        hosts = hosts[:args.limit]

    results: dict[str, dict] = {}
    if args.resume and args.out.exists():
        results = {r["host"]: r for r in json.loads(args.out.read_text())["hosts"]}

    errors = []
    for i, host in enumerate(hosts):
        if host in results:
            continue
        try:
            results[host] = classify_host(host)
            print(f"[{i+1}/{len(hosts)}] {host}: "
                  f"{results[host]['total_pdfs']} pdfs, "
                  f"{results[host]['letter_url_count']} letter-url, "
                  f"{results[host]['non_letter_count']} non-letter-url",
                  flush=True)
        except Exception as exc:  # noqa: BLE001
            print(f"[{i+1}/{len(hosts)}] {host}: ERROR {exc}", flush=True)
            errors.append({"host": host, "error": str(exc)})
        args.out.write_text(json.dumps(
            {"hosts": list(results.values()), "errors": errors}, indent=2))
        time.sleep(args.pause)

    print(f"Done. {len(results)} hosts, {len(errors)} errors -> {args.out}")


if __name__ == "__main__":
    main()
