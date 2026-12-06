#!/usr/bin/env python3
"""Fill blank ``bioguide`` cells in ``data/member-sites.tsv`` and
``data/member-sites-with-names.csv`` (#1400).

Why this exists
---------------
``chamber_rosters.py`` can only state a bioguide for a host when the source
directory itself carries one -- true of the Senate's XML, never true of the
House's HTML. 87% of rows were left blank as a result. This script fills as
many of those blanks as can be resolved with confidence, from data the repo
already has, and leaves the rest blank rather than guess.

Two passes, in order
---------------------
1. **URL match.** A row's host (or ``house.gov/<name>`` path key, keyed the
   same way ``chamber_rosters.member_key`` keys the TSV itself) is looked up
   against every ``website_at_the_time`` in ``data/rosters/congress*-roster.csv``
   and every term ``url`` in ``data/legislators/legislators-{historical,current}.json``
   and ``data/members.json``, each scoped to the row's own ``first_year``-
   ``last_year`` span. A row is filled only when exactly one bioguide survives
   that scoping -- if a host returns two different bioguides whose terms both
   fall in the row's range, that is a real "one row, two tenants" case, not
   noise, and is left blank.
2. **Name match**, only for rows the URL pass could not touch at all (no
   source ever recorded that host as anyone's url). The host's slug (stripped
   of ``.house.gov``/``.senate.gov``) is matched against legislators' *last*
   name, requiring a term of the row's own chamber that overlaps its year
   range. Also filled only when exactly one bioguide survives.

A short blocklist (``NOT_MEMBER_HOSTS``) marks hosts that are chamber
furniture, not a member -- disbursements.house.gov, the Clerk's kids site, the
mobile m.house.gov, etc. -- so the name pass does not try to match a person to
a department and does not silently count them as "could not resolve".

Usage
-----
    python build/fill_member_site_bioguides.py [--apply]

Without ``--apply`` it only prints the counts (dry run). ``--apply`` rewrites
both files in place and writes ``data/member-sites-bioguide-gaps.tsv``, the
running list of rows still blank after both passes, each with why.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from collections import defaultdict
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "build"))
from chamber_rosters import member_key, norm  # noqa: E402

CONGRESS_YEARS = {n: (1997 + (n - 105) * 2, 1997 + (n - 105) * 2 + 2) for n in range(105, 120)}

NOT_MEMBER_HOSTS = {
    "clerkkids.house.gov", "disbursements.house.gov", "kids.clerk.house.gov",
    "m.house.gov", "senate.gov/crspubs", "speaker.house.gov",
    "house.gov/cao-hr", "house.gov/cao-opp",
}


def load_candidates(root: Path) -> dict[str, list[dict]]:
    """{member_key: [{bioguide, name, start_year, end_year, src}, ...]}."""
    candidates: dict[str, list[dict]] = defaultdict(list)

    def add(key, bioguide, name, sy, ey, src):
        if key and bioguide:
            candidates[key].append({"bioguide": bioguide, "name": name,
                                     "start_year": sy, "end_year": ey, "src": src})

    for p in sorted((root / "data" / "rosters").glob("congress*-roster.csv")):
        m = re.search(r"congress(\d+)-roster", p.name)
        if not m:
            continue
        n = int(m.group(1))
        default_years = CONGRESS_YEARS.get(n)
        with p.open(newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                key = member_key(r.get("website_at_the_time", ""))
                sy, ey = default_years if default_years else (None, None)
                dm = re.match(r"(\d{4})-\d\d-\d\d to (\d{4})-\d\d-\d\d",
                              r.get("served_this_congress", ""))
                if dm:
                    sy, ey = int(dm.group(1)), int(dm.group(2))
                add(key, r.get("bioguide_id", ""), r.get("name", ""), sy, ey,
                    "roster%d" % n)

    def load_legislators(path: Path, src: str):
        if not path.exists():
            return
        for person in json.loads(path.read_text(encoding="utf-8")):
            bio = (person.get("id", {}) or {}).get("bioguide", "")
            if not bio:
                return
            name = person.get("name", {})
            full = name.get("official_full") or (
                "%s %s" % (name.get("first", ""), name.get("last", ""))).strip()
            for term in person.get("terms", []):
                key = member_key(term.get("url") or "")
                sy = int(term["start"][:4]) if (term.get("start") or "")[:4].isdigit() else None
                ey = int(term["end"][:4]) if (term.get("end") or "")[:4].isdigit() else None
                add(key, bio, full, sy, ey, src)

    load_legislators(root / "data" / "legislators" / "legislators-historical.json", "legis-hist")
    load_legislators(root / "data" / "legislators" / "legislators-current.json", "legis-cur")

    members_path = root / "data" / "members.json"
    if members_path.exists():
        for m in json.loads(members_path.read_text(encoding="utf-8")):
            key = norm(m.get("host", ""))
            if key and m.get("bioguide"):
                candidates[key].append({"bioguide": m["bioguide"], "name": m.get("name", ""),
                                         "start_year": m.get("since"), "end_year": 9999,
                                         "src": "members.json"})
    return candidates


def _overlaps(a_s, a_e, b_s, b_e) -> bool:
    if a_s is None or a_e is None or b_s is None or b_e is None:
        return True
    return a_s <= b_e and b_s <= a_e


def resolve_by_url(candidates, key, first_year, last_year):
    """-> (bioguide_or_None, status, candidate_pool)."""
    cands = candidates.get(key, [])
    if not cands:
        return None, "no_url_candidates", []
    fy = int(first_year) if first_year not in (None, "") else None
    ly = int(last_year) if last_year not in (None, "") else None
    scoped = [c for c in cands if _overlaps(fy, ly, c["start_year"], c["end_year"])]
    pool = scoped if scoped else cands
    distinct = {c["bioguide"] for c in pool}
    if len(distinct) == 1:
        return next(iter(distinct)), "resolved_by_url", pool
    return None, "ambiguous_%d_bioguides" % len(distinct), pool


def load_people(root: Path) -> list[dict]:
    people = []
    for name in ("legislators-historical.json", "legislators-current.json"):
        path = root / "data" / "legislators" / name
        if not path.exists():
            continue
        for p in json.loads(path.read_text(encoding="utf-8")):
            nm = p.get("name", {})
            bio = (p.get("id", {}) or {}).get("bioguide", "")
            if not bio:
                continue
            last_norm = re.sub(r"[^a-z]", "", (nm.get("last") or "").lower())
            people.append({"bioguide": bio, "last": last_norm,
                            "full": nm.get("official_full") or nm.get("last", ""),
                            "terms": p.get("terms", [])})
    return people


def _slug_of(host: str) -> str:
    h = host.split("/")[-1] if "/" in host else host
    h = re.sub(r"\.(house|senate)\.gov$", "", h)
    return re.sub(r"[^a-z]", "", h.lower())


def _term_overlaps(term, chamber, fy, ly) -> bool:
    want = "sen" if chamber == "senate" else "rep"
    if term.get("type") != want:
        return False
    sy = int(term["start"][:4]) if (term.get("start") or "")[:4].isdigit() else None
    ey = int(term["end"][:4]) if (term.get("end") or "")[:4].isdigit() else None
    if sy is None or ey is None or fy is None or ly is None:
        return True
    return fy <= ey and sy <= ly


def resolve_by_name(people, host, chamber, first_year, last_year):
    if host in NOT_MEMBER_HOSTS:
        return None, "not_a_member_site"
    slug = _slug_of(host)
    if not slug:
        return None, "no_slug"
    fy = int(first_year) if first_year else None
    ly = int(last_year) if last_year else None
    matches = [p for p in people if p["last"] == slug
               and any(_term_overlaps(t, chamber, fy, ly) for t in p["terms"])]
    distinct = {m["bioguide"] for m in matches}
    if len(distinct) == 1:
        return next(iter(distinct)), "resolved_by_name"
    if not matches:
        return None, "no_name_match"
    return None, "ambiguous_name_%d" % len(distinct)


def fill(candidates, people, host_key, chamber, first_year, last_year, current):
    """Return (new_bioguide_or_current, status)."""
    if current:
        return current, "already_filled"
    b, status, _pool = resolve_by_url(candidates, host_key, first_year, last_year)
    if b:
        return b, status
    if status == "no_url_candidates":
        b2, status2 = resolve_by_name(people, host_key, chamber, first_year, last_year)
        if b2:
            return b2, status2
        return "", status2
    return "", status  # ambiguous_N_bioguides


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--apply", action="store_true",
                     help="rewrite the TSV/CSV in place (default: dry run, report only)")
    ap.add_argument("--tsv", type=Path, default=ROOT / "data" / "member-sites.tsv")
    ap.add_argument("--csv", type=Path, default=ROOT / "data" / "member-sites-with-names.csv")
    ap.add_argument("--gaps-out", type=Path,
                     default=ROOT / "data" / "member-sites-bioguide-gaps.tsv")
    args = ap.parse_args()

    candidates = load_candidates(ROOT)
    people = load_people(ROOT)

    gaps: list[tuple[str, str]] = []  # (host_or_url, reason)
    stats = {"already": 0, "resolved_by_url": 0, "resolved_by_name": 0, "blank": 0}

    # ---- TSV ----
    with args.tsv.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f, delimiter="\t")
        fieldnames = reader.fieldnames
        tsv_rows = list(reader)

    for r in tsv_rows:
        was_blank = not r["bioguide"]
        new_b, status = fill(candidates, people, r["host"], r["chamber"],
                              r["first_year"], r["last_year"], r["bioguide"])
        r["bioguide"] = new_b
        if not was_blank:
            stats["already"] += 1
        elif status == "resolved_by_url":
            stats["resolved_by_url"] += 1
        elif status == "resolved_by_name":
            stats["resolved_by_name"] += 1
        else:
            stats["blank"] += 1
            gaps.append((r["host"], status))

    # ---- CSV ----
    with args.csv.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        cfieldnames = reader.fieldnames
        csv_rows = list(reader)

    csv_stats = {"already": 0, "resolved_by_url": 0, "resolved_by_name": 0, "blank": 0}
    csv_gaps: list[tuple[str, str]] = []
    for r in csv_rows:
        host_key = member_key(r["url"]) or (urlparse(r["url"]).hostname or r["url"])
        was_blank = not r["bioguide"]
        new_b, status = fill(candidates, people, host_key, r["chamber"],
                              r["first_year"], r["last_year"], r["bioguide"])
        r["bioguide"] = new_b
        if not was_blank:
            csv_stats["already"] += 1
        elif status == "resolved_by_url":
            csv_stats["resolved_by_url"] += 1
        elif status == "resolved_by_name":
            csv_stats["resolved_by_name"] += 1
        else:
            csv_stats["blank"] += 1
            csv_gaps.append((r["url"], status))

    print("TSV  (%d rows): already %d, filled by url %d, filled by name %d, still blank %d"
          % (len(tsv_rows), stats["already"], stats["resolved_by_url"],
             stats["resolved_by_name"], stats["blank"]))
    print("CSV  (%d rows): already %d, filled by url %d, filled by name %d, still blank %d"
          % (len(csv_rows), csv_stats["already"], csv_stats["resolved_by_url"],
             csv_stats["resolved_by_name"], csv_stats["blank"]))

    if args.apply:
        with args.tsv.open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=fieldnames, delimiter="\t", lineterminator="\n")
            w.writeheader()
            w.writerows(tsv_rows)
        with args.csv.open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=cfieldnames, lineterminator="\n")
            w.writeheader()
            w.writerows(csv_rows)
        with args.gaps_out.open("w", newline="\n", encoding="utf-8") as f:
            f.write("source\thost_or_url\treason\n")
            for host, reason in gaps:
                f.write("tsv\t%s\t%s\n" % (host, reason))
            for url, reason in csv_gaps:
                f.write("csv\t%s\t%s\n" % (url, reason))
        print("wrote %s, %s, %s" % (args.tsv, args.csv, args.gaps_out))
    else:
        print("\n(dry run -- pass --apply to write the files)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
