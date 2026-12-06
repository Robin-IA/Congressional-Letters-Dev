#!/usr/bin/env python3
"""Caucus website roster: name, url, last_spn_date, last_live_update (#1739).

    python3 build/caucus_website_roster.py 119              # -> data/rosters/caucus-websites-119.csv
    python3 build/caucus_website_roster.py 107 108 ... 118   # -> data/rosters/caucus-websites-107-118.csv

``data/caucus-officers.csv`` (#1513, the CMO registry) gives every caucus's
name and officers, 107th-119th, but -- confirmed again on this issue, same as
#1513's own docstring says -- never a website: a CMO is a registration, not a
listing of sites, and congress.gov (which might otherwise answer "does this
caucus have a page") blocks automated fetches. There is no directory to read
URLs out of the way ``committee_directories.py`` reads committee URLs from
Wayback. The only way to find a caucus's own website, where it has one, is to
search the live web for it by name -- an agent step, not something this
script does; see ``data/rosters/caucus-website-search-<N>.json`` below.

**Two-step process, deliberately split.**

1. An agent (not this script) web-searches each caucus name from
   ``data/caucus-officers.csv`` and records what it finds in
   ``data/rosters/caucus-website-search-<N>.json``: ``{name: {url, status,
   note}}``, ``status`` one of ``found`` (confident this is the caucus's own
   site), ``none`` (searched, genuinely no dedicated site -- most caucuses;
   not every one has a website and that's an expected, normal outcome, not a
   gap), ``ambiguous`` (some signal, not confident enough to call it
   confirmed). This manifest is checked into the repo and meant to be
   extended across passes, not regenerated from scratch -- a name already in
   it is not re-searched by a later pass unless someone deliberately refreshes
   it (there is no automatic staleness check here; caucus web presence is
   this file's business, not CDX's).
2. This script reads that manifest plus the full name list for the
   Congress(es) given, and:
   - a name missing from the manifest entirely -> emitted with an empty url
     and a note saying so (NOT treated the same as "searched, found nothing" --
     that distinction matters for an honest coverage count, #1739's own ask).
   - ``status: "none"`` -> empty url, note says a dedicated site was looked
     for and not found.
   - ``status: "ambiguous"`` -> empty url (an unconfirmed guess is not
     published as a committee's own URL), but the candidate is kept in the
     notes for a human to check.
   - ``status: "found"`` -> the url is used, and (same as
     ``committee_website_roster.py``) a Wayback CDX lookup fills
     ``last_spn_date`` (a capture-date proxy -- see that script's docstring
     for why this project cannot tell an SPN-triggered capture from an
     ordinary crawl) and, for the 119th only, a live fetch fills
     ``last_live_update``.

Known, checked gaps (#1739's own ask): the CMO registry itself -- read via
``build/cmo/cmo_parse.py``'s own docstring and ``cha.house.gov`` directly --
starts at the 107th; the 105th and 106th have no CMO list PDF published at
all, so there is no caucus *name* list for them to even start a URL search
from, let alone a sponsor's officer roster. That gap is in the data from the
start, not something this script works around.
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import committee_website_roster as cwr  # noqa: E402  last_capture(), fetch_live()

ROOT = Path(__file__).resolve().parent.parent
ROSTERS = ROOT / "data" / "rosters"
OFFICERS = ROOT / "data" / "caucus-officers.csv"

# Rows in data/caucus-officers.csv that are CMO-PDF text-extraction artifacts,
# not real caucus names (found and confirmed by hand while building this
# script, 119th Congress): a bare phone-number fragment, a "Chairs:" heading
# that leaked in as if it were a caucus name, and one row whose real name has
# a phone-number prefix glued onto it by the same extraction bug. Dropping/
# fixing these here (for the *search* list only) rather than editing
# caucus-officers.csv itself, which is out of this issue's scope.
DROP_NAMES = {"225-4876", "Vice Chairs:"}
FIX_NAMES = {"225-5076 Sustainable Investment Caucus": "Sustainable Investment Caucus"}


def caucus_names(n: int) -> dict[str, set[str]]:
    """caucus name -> set of chambers its officers served in, for Congress n."""
    out: dict[str, set[str]] = {}
    if not OFFICERS.exists():
        return out
    for r in csv.DictReader(open(OFFICERS, encoding="utf-8")):
        if int(r["congress"]) != n:
            continue
        name = FIX_NAMES.get(r["caucus"].strip(), r["caucus"].strip())
        if name in DROP_NAMES:
            continue
        out.setdefault(name, set()).add(r["chamber"])
    return out


def load_manifest(n: int) -> dict[str, dict]:
    p = ROSTERS / f"caucus-website-search-{n}.json"
    if not p.exists():
        return {}
    return json.loads(p.read_text(encoding="utf-8"))


def build_rows(n: int, manifest: dict[str, dict]) -> list[dict]:
    rows = []
    for name, chambers in sorted(caucus_names(n).items()):
        chamber_or_type = "/".join(sorted(chambers)) or "unknown"
        hit = manifest.get(name)
        if hit is None:
            rows.append({"caucus": name, "url": "", "chamber_or_type": chamber_or_type,
                         "notes": "not yet searched for a website in this pass (#1739); "
                                  "needs a follow-up web-search pass"})
            continue
        status, url, note = hit.get("status"), hit.get("url") or "", hit.get("note", "")
        if status == "found" and url:
            rows.append({"caucus": name, "url": url, "chamber_or_type": chamber_or_type,
                         "notes": f"searched: {note}" if note else "searched: dedicated site found"})
        elif status == "ambiguous":
            notes = f"searched: candidate found but not confirmed as the caucus's own official site"
            if note:
                notes += f" ({note})"
            if url:
                notes += f"; candidate (not published as url): {url}"
            rows.append({"caucus": name, "url": "", "chamber_or_type": chamber_or_type, "notes": notes})
        else:  # "none", or any other/missing status -- treated as searched, nothing found
            rows.append({"caucus": name, "url": "", "chamber_or_type": chamber_or_type,
                         "notes": f"searched: no dedicated website found"
                                  f"{' (' + note + ')' if note else ''}"})
    return rows


def run(congresses: list[int], pause: float, refresh: bool, live: bool) -> Path:
    rows: list[dict] = []
    for n in congresses:
        rows.extend(build_rows(n, load_manifest(n)))
    if not rows:
        print(f"no caucus-officers.csv rows for {congresses}", file=sys.stderr)
        sys.exit(1)

    found = [r for r in rows if r["url"]]
    for i, rec in enumerate(found, 1):
        spn_date, status = cwr.last_capture(rec["url"], pause, refresh)
        rec["last_spn_date"] = spn_date
        rec["notes"] += (f"; last_spn_date is the most recent Wayback capture of any kind "
                          f"(not verifiably SPN-specific; {status})")
        if live:
            last_live, live_note = cwr.fetch_live(rec["url"], pause)
            rec["last_live_update"] = last_live
            rec["notes"] += f"; last_live_update: {live_note}"
        print(f"[{i}/{len(found)}] {rec['caucus']}: {rec['url']}  spn={spn_date or '?'}", flush=True)

    single = len(congresses) == 1
    out = ROSTERS / (f"caucus-websites-{congresses[0]}.csv" if single
                      else f"caucus-websites-{min(congresses)}-{max(congresses)}.csv")
    fields = ["caucus", "url", "chamber_or_type", "last_spn_date"]
    if live:
        fields.append("last_live_update")
    fields.append("notes")
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fields, lineterminator="\n")
        w.writeheader()
        for rec in rows:
            w.writerow({k: rec.get(k, "") for k in fields})
    searched = sum(1 for r in rows if "not yet searched" not in r["notes"])
    print(f"{len(rows)} caucuses ({searched} searched, {len(found)} with a confirmed url) -> {out}", flush=True)
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("congress", nargs="+", type=int)
    ap.add_argument("--pause", type=float, default=3.0, help="seconds between network requests")
    ap.add_argument("--refresh", action="store_true", help="ignore the CDX cache (see wayback_lookup.py)")
    ap.add_argument("--no-live", action="store_true", help="skip the live-fetch last_live_update pass")
    a = ap.parse_args()
    for n in a.congress:
        if not 107 <= n <= 119:
            ap.error(f"{n}: data/caucus-officers.csv covers 107-119 only "
                     "(105th-106th: the CMO registry itself has no list that far back)")
    live = (not a.no_live) and a.congress == [119]
    run(sorted(a.congress), a.pause, a.refresh, live)


if __name__ == "__main__":
    main()
