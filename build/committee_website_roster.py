#!/usr/bin/env python3
"""Committee website roster: name, url, last_spn_date, last_live_update (#1739).

    python3 build/committee_website_roster.py 119              # -> data/rosters/committee-websites-119.csv
    python3 build/committee_website_roster.py 106 107 ... 118   # -> data/rosters/committee-websites-106-118.csv

``data/rosters/committee-directory-<N>.tsv`` (106th-119th, built by
``committee_directories.py``/``committee_directories_live.py``) already gives
every committee's name and URL. What it does NOT give is a Save-Page-Now date
or a live "last updated" signal -- #1739 asks for both. This script adds them
without rebuilding the name+URL half.

**What "last SPN date" actually means here.** CDX (the Wayback index) does not
record *why* a capture happened -- there is no field distinguishing a capture
a crawler made on its own schedule from one a human (or a script) triggered
through Save Page Now. ``trigger_wayback_captures.py``'s own docstring already
establishes this project has no authenticated SPN2 credentials and so no job
IDs to check either. So there is no way to answer "when was this last pushed
through SPN specifically" -- the honest, checked answer (confirmed again here
by reading that script and ``wayback_lookup.py`` before writing this one) is
"the most recent Wayback capture of any kind, by any trigger." That is what
``last_spn_date`` holds, and the column name is kept only because that's what
#1739 asked for; every row's ``notes`` says explicitly that it's a capture-date
proxy, not a verified SPN date, so a reader of the CSV alone isn't misled.

**last_live_update (119th only).** A live GET of the committee's own page,
looking for (in order): an explicit "Last updated"/"Last modified" label in
the visible text, an ``article:modified_time``/``og:updated_time`` meta tag,
or -- falling back -- the HTTP ``Last-Modified`` response header. No signal
found at all is recorded as such in ``notes``, not left silently blank.

Dedup: a committee can be listed more than once in the same Congress's
directory TSV (seen from both chambers' pages, or under more than one
``name_listed`` variant) -- ``dedupe()`` collapses by URL, keeping every
distinct committee name that pointed at it and the fullest date range.

One CDX lookup per unique URL (``wayback_lookup.cached``, same cache/pacing
convention as the rest of the project -- shared cache directory
``harvest/wayback/cache/``, so a URL already looked up for another purpose
costs nothing here). Pass ``--refresh`` to force live re-queries (the cache
never expires on its own, #1570).

Known, accepted gap: the 105th Congress. Checked directly against CDX before
writing this script -- the earliest capture of
``www.house.gov/house/CommitteeWWW.html`` is 1999-02-18 and the other two
105th-era directory sources (``.shtml``, ``senate.gov/committees_home.htm``)
have no captures at all before 2000 -- all three postdate the 105th's own
Jan 1997-Jan 1999 term. There is nothing in Wayback to build a 105th
committee directory from, so this script, like ``committee_directories.py``,
never accepts 105 as an argument.
"""
from __future__ import annotations

import argparse
import csv
import html
import re
import sys
import time
import urllib.error
import urllib.request
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import wayback_lookup as wl  # noqa: E402  cached(), target(), good(), CACHE/pacing conventions

ROOT = Path(__file__).resolve().parent.parent
ROSTERS = ROOT / "data" / "rosters"

UA = {"User-Agent": "ia-congressional-member-letters/0.1 "
                    "(Internet Archive; collections research; contact via Robin-IA GitHub)"}

LAST_UPDATED_RE = re.compile(
    r"last\s+(?:updated|modified|revised)\s*[:\-]?\s*"
    r"([A-Za-z]+\.?\s+\d{1,2},?\s+\d{4}|\d{1,2}/\d{1,2}/\d{2,4}|\d{4}-\d{2}-\d{2})",
    re.IGNORECASE)
META_MODIFIED_RE = re.compile(
    r'<meta[^>]+(?:property|name)\s*=\s*["\']'
    r'(?:article:modified_time|og:updated_time)["\'][^>]+content\s*=\s*["\']([^"\']+)',
    re.IGNORECASE)


def dedupe(rows: list[dict]) -> list[dict]:
    """Collapse committee-directory rows to one per URL.

    Keeps every distinct ``committee`` name seen for that URL (joined with
    ``; `` in ``names``) and the widest ``first_seen``/``last_seen`` range
    across all the rows that pointed at it.
    """
    by_url: dict[str, dict] = {}
    for r in rows:
        url = r["url"]
        names = {n for n in r["committee"].split("; ") if n} if r.get("committee") else set()
        if r.get("name_listed"):
            names.add(r["name_listed"])
        if url not in by_url:
            by_url[url] = {
                "url": url,
                "chamber_or_type": r["listed_in"],
                "names": names,
                "first_seen": r.get("first_seen", ""),
                "last_seen": r.get("last_seen", ""),
            }
        else:
            cur = by_url[url]
            cur["names"] |= names
            if r.get("first_seen") and (not cur["first_seen"] or r["first_seen"] < cur["first_seen"]):
                cur["first_seen"] = r["first_seen"]
            if r.get("last_seen") and r["last_seen"] > cur["last_seen"]:
                cur["last_seen"] = r["last_seen"]
            if r["listed_in"] not in cur["chamber_or_type"].split("/"):
                cur["chamber_or_type"] = "/".join(sorted(set(cur["chamber_or_type"].split("/")) | {r["listed_in"]}))
    out = []
    for rec in by_url.values():
        rec["committee"] = "; ".join(sorted(rec.pop("names"))) or "(unnamed)"
        out.append(rec)
    return sorted(out, key=lambda r: (r["chamber_or_type"], r["committee"]))


def load_directory(n: int) -> list[dict]:
    p = ROSTERS / f"committee-directory-{n}.tsv"
    if not p.exists():
        return []
    return list(csv.DictReader(open(p, encoding="utf-8"), delimiter="\t"))


def last_capture(url: str, pause: float, refresh: bool) -> tuple[str, str]:
    """(YYYY-MM-DD or '', query status) -- the most recent Wayback capture of
    any kind for this URL, unbounded (1996 to today). Not SPN-specific; see
    the module docstring."""
    tgt, _ = wl.target(url)
    rows = wl.cached({"url": tgt, "fl": "timestamp,statuscode,mimetype",
                       "from": "19960101", "to": date.today().strftime("%Y%m%d"),
                       "collapse": "timestamp:8"}, pause, refresh)
    if rows is None:
        return "", "error"
    ok, redirect = wl.good(rows)
    every = sorted(set(ok) | set(redirect))
    if not every:
        return "", "none in CDX"
    ts = every[-1][:8]
    return f"{ts[:4]}-{ts[4:6]}-{ts[6:8]}", "found"


def fetch_live(url: str, pause: float) -> tuple[str, str]:
    """(last_live_update, note) for one committee site, best-effort."""
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=30) as r:
            body = r.read(400_000).decode(r.headers.get_content_charset() or "utf-8", errors="replace")
            last_modified_header = r.headers.get("Last-Modified", "")
    except (urllib.error.URLError, TimeoutError, ValueError) as e:
        time.sleep(pause)
        return "", f"live fetch failed: {e}"
    time.sleep(pause)
    text = html.unescape(re.sub(r"<[^>]+>", " ", body))
    m = LAST_UPDATED_RE.search(text)
    if m:
        return m.group(1).strip(), "\"last updated\" text on page"
    m = META_MODIFIED_RE.search(body)
    if m:
        return m.group(1)[:10], "article:modified_time/og:updated_time meta tag"
    if last_modified_header:
        return last_modified_header, "HTTP Last-Modified response header (page gave no own date)"
    return "", "no last-updated signal found on page or in headers"


def run(congresses: list[int], pause: float, refresh: bool, live: bool) -> Path:
    rows = []
    for n in congresses:
        rows.extend(load_directory(n))
    if not rows:
        print(f"no committee-directory TSV found for {congresses}", file=sys.stderr)
        sys.exit(1)
    merged = dedupe(rows)
    for i, rec in enumerate(merged, 1):
        spn_date, status = last_capture(rec["url"], pause, refresh)
        rec["last_spn_date"] = spn_date
        notes = [f"last_spn_date is the most recent Wayback capture of any kind "
                 f"(CDX gives no SPN-vs-crawl distinction; {status})"]
        if live:
            last_live, live_note = fetch_live(rec["url"], pause)
            rec["last_live_update"] = last_live
            notes.append(f"last_live_update: {live_note}")
        print(f"[{i}/{len(merged)}] {rec['url']}  spn={spn_date or '?'}"
              f"{'  live=' + rec.get('last_live_update', '') if live else ''}", flush=True)
        rec["notes"] = "; ".join(notes)

    single = len(congresses) == 1
    out = ROSTERS / (f"committee-websites-{congresses[0]}.csv" if single
                      else f"committee-websites-{min(congresses)}-{max(congresses)}.csv")
    fields = ["committee", "url", "chamber_or_type", "last_spn_date"]
    if live:
        fields.append("last_live_update")
    fields.append("notes")
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fields, lineterminator="\n")
        w.writeheader()
        for rec in merged:
            w.writerow({k: rec.get(k, "") for k in fields})
    print(f"{len(merged)} committee websites -> {out}", flush=True)
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("congress", nargs="+", type=int)
    ap.add_argument("--pause", type=float, default=3.0, help="seconds between network requests")
    ap.add_argument("--refresh", action="store_true", help="ignore the CDX cache (see wayback_lookup.py)")
    ap.add_argument("--no-live", action="store_true",
                     help="skip the live-fetch last_live_update pass (CDX-only; faster, no site traffic)")
    a = ap.parse_args()
    for n in a.congress:
        if not 106 <= n <= 119:
            ap.error(f"{n}: no committee-directory source exists (105th: confirmed no Wayback "
                     "captures from within its own term; see module docstring). Covers 106-119.")
    live = (not a.no_live) and a.congress == [119]
    run(sorted(a.congress), a.pause, a.refresh, live)


if __name__ == "__main__":
    main()
