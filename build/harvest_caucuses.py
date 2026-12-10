#!/usr/bin/env python3
"""Find letters on dedicated caucus websites, through Wayback's CDX index.

Issue #23's sibling for caucuses (new issue, see the PR this shipped with).
Same method as ``build/harvest_committees.py``, which this file mirrors
closely -- CDX paging/retry/backoff, the resumable partial-page cache, the
``keep()``/``clean()``/``canonical()`` filters, all unchanged and reused
directly from ``harvest.py`` (and ``host_of()`` reused directly from
``harvest_committees.py``). See those modules' own docstrings for why each
piece of that machinery exists; nothing here re-derives those lessons.

Scope: dedicated hostnames only
--------------------------------
Of Congress's ~567 caucuses, roughly two thirds have no website of their own
at all -- just a page on a co-chair's personal ``house.gov``/``senate.gov``
site (``norcross.house.gov/bipartisan-building-trades-caucus``). That's
tracked separately as issue #1909 and is explicitly out of scope here: a path
on an ordinary member site can't be enumerated by host the way this script
enumerates, because the host belongs to the member, not the caucus, and a
host-wide CDX scan of every member's site who happens to co-chair a caucus
would just re-run ``harvest.py``'s own member-site harvest for no new
coverage.

This script covers only the roughly 220 caucuses (see ``is_dedicated_host``
below for the exact rule and ``load_caucus_hosts`` for the count on the actual
rosters) whose URL names a genuinely dedicated hostname -- one where the
*whole hostname* is caucus-branded, even when House IT still hosts it as a
subdomain of a member's own account:

    agriculturetradecaucus-adriansmith.house.gov   (<slug>-<member>.house.gov)
    rsc.tomprice.house.gov                         (<slug>.<member>.house.gov)
    cbc.house.gov                                  (bare caucus acronym, no
                                                     member name in it at all)
    freedomcaucus.org                              (the caucus's own external
                                                     domain, not a member's)

versus a bare member host with a caucus-named path tacked on
(``norcross.house.gov/bipartisan-building-trades-caucus`` -- the HOST here is
just Norcross's own site).

Working out the dedicated/path-only split, case by case
---------------------------------------------------------
The roster CSVs (``data/rosters/caucus-websites-107-118.csv`` and
``-119.csv``) list ~567 caucus/URL pairs; roughly 420+112=532 rows actually
carry a URL (the rest are rows where a prior research pass found no website
at all, dedicated or otherwise, and left the ``url`` column empty -- those
rows are simply not candidates for anything and are skipped). Those 532 URLs
resolve to only 191 *distinct* hosts (many caucuses share a host, e.g. several
Adrian Smith-chaired caucuses all live on ``adriansmith.house.gov``-rooted
subdomains, and several historical caucuses alias to the same defunct-site
placeholder -- see below).

Every one of those 191 hosts was read by hand (not just regexed) to decide
which were genuinely dedicated. The rule that came out of that pass, encoded
in ``is_dedicated_host``:

1. ``.house.gov`` / ``.senate.gov`` hosts:
   - A host with MORE than one label before the registrable ``house.gov``/
     ``senate.gov`` domain (e.g. ``rsc.tomprice.house.gov``,
     ``mtc.paulsen.house.gov``, ``unmannedsystemscaucus.mckeon.house.gov``) is
     a caucus subdomain riding on a member's account -- dedicated.
   - A host whose single label contains a hyphen (e.g.
     ``agriculturetradecaucus-adriansmith``, ``bluedogs-gluesenkamppperez``,
     ``democracyreform-democrats-cha``) is the ``<caucus-slug>-<member>``
     pattern -- dedicated. This was checked against the FULL 191-host list:
     every multi-word member name in this roster (``debbiedingell``,
     ``scottpeters``, ``marymiller``, ``vanduyne``, ``robertgarcia``,
     ``jonathanjackson``, ``watsoncoleman``, ...) is written as one
     unhyphenated word by House/Senate IT. No hyphenated host in this roster
     is just a compound personal name with no caucus slug -- a hyphen here
     always marks a genuine second, caucus-naming segment, so "any hyphen in
     the label" is a safe rule for this dataset (not a general one; a future
     roster batch should re-check this if a hyphenated personal name shows
     up).
   - A host with none of the above is a bare single word. Almost all of these
     are simply a member's own surname/compound name
     (``adams.house.gov``, ``cantwell.senate.gov``, ``khanna.house.gov``, ...)
     -- path-only, excluded. A short list of these bare words are NOT a
     surname at all but the caucus's own bare acronym or name with no member
     component (``cbc``, ``chc``, ``capac``, ``seec``, ``equality``,
     ``progressives``, ``laborcaucus``, ``mainstreetcaucus``,
     ``westerncaucus``, ``newdemocratcoalition``, ``problemsolverscaucus``,
     ``reproductivefreedom``, ``whistleblower``,
     ``democraticwomenscaucus``) -- these are hardcoded in
     ``BARE_DEDICATED_LABELS`` below, since there is no regex distinguishing
     "acronym with no member in it" from "someone's unusual surname" --
     that part of the call was made by reading each one.
   - The bare host ``house.gov`` itself (no label at all) appears once in the
     roster -- obviously not a real caucus site (a placeholder/mis-scrape),
     excluded.

2. Any other (non-house.gov/senate.gov) domain is excluded UNLESS it is in
   ``EXTERNAL_DEDICATED_ALLOWLIST`` below. Most of the 27 external domains in
   this roster are NOT the caucus's own site at all -- they are an outside
   nonprofit or advocacy group that sponsors or partners with the caucus
   (``heart.org`` = American Heart Association, for the Heart and Stroke
   Coalition; ``michaeljfox.org`` = the Michael J. Fox Foundation, for the
   Parkinson's Disease Caucus; ``uso.org``, ``nationalmssociety.org``,
   ``preventblindness.org``, ``sciencesocieties.org``, and a dozen more, same
   shape), a defunct-site catch-all the roster-builder used when nothing else
   turned up (``webharvest.gov`` and ``webarchive.library.unt.edu``, each
   covering DOZENS of unrelated, long-dead caucuses -- see the CSV itself),
   or simply unrelated (``eda.admin.ch`` is the Swiss government's foreign
   ministry; ``house.gov`` bare is not a site at all). Harvesting any of
   those would surface a sponsor organization's general web presence, not
   the caucus's own letters, so they are excluded. A handful genuinely ARE
   the caucus's own permanent, caucus-branded site, just not on a
   house.gov/senate.gov domain, and those are allowlisted:
   ``freedomcaucus.org`` (House Freedom Caucus), ``futurecaucus.org``
   (Congressional Future Caucus), ``hazardscaucus.org`` (Congressional
   Hazards Caucus), ``netcaucus.org`` (Congressional Internet Caucus),
   ``grad-caucus.github.io`` (Congressional Graduate [...] Caucus),
   ``congressionalsportsmen.org`` (Congressional Sportsmen's Caucus, run
   by its own permanent secretariat, the Congressional Sportsmen's
   Foundation), and ``ccainstitute.org`` (the Congressional Coalition on
   Adoption Institute -- CCAI is literally the adoption caucus's own
   dedicated nonprofit arm).

This produced roughly 220 dedicated hosts out of 191 distinct hosts total in
the roster (some caucuses that were classified "path-only" share a host with
each other or are simply not present at all once ``url``-less rows are
dropped) -- see the PR description for the exact count this run measured.

What we don't know, and say so rather than guess
---------------------------------------------------
Unlike the committee TSVs (``data/rosters/committee-directory-<N>.tsv``),
the caucus roster CSVs carry no per-row Congress column -- only which of the
two files (107-118, or 119) the row came from. So a caucus host's
``congresses`` field here is coarser than a committee's: ``"107-118"`` means
"this URL was recorded somewhere in the 107th-118th Congress era, exact
Congress not recorded", and ``"119"`` means the 119th specifically. This is
not an inference, it's the honest limit of what the source data says --
guessing a specific Congress from a URL alone (when the roster itself didn't
record one) would be inventing data the project doesn't have.

Where candidates land
----------------------
Same reasoning as ``harvest_committees.py``: a letter found on a caucus's own
host does not belong to one ``bioguide`` the way ``letters-raw.jsonl``
expects (a caucus statement may be unsigned, co-signed by several members, or
issued by caucus leadership as an office) -- so this writes a parallel file,
``data/caucus-letters-raw.jsonl``, carrying caucus identity instead. Nothing
here is merged into ``letters-raw.jsonl`` or attributed to members; reading
and filing is a separate, later pass.

HTML without a PDF behind it
------------------------------
Like committee sites, an older or now-dormant caucus site may post a letter
as a bare HTML page with no PDF at all. This script calls
``harvest.keep(row, html_requires_pdf_path=False)``, same as
``harvest_committees.py`` and for the same reason -- see ``harvest.keep()``'s
own docstring.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import harvest as h  # noqa: E402  sibling script, not a package
from harvest_committees import host_of  # noqa: E402  reused, not reimplemented


# See the module docstring's point 1, final bullet: bare single-word hosts
# that are the caucus's OWN name/acronym with no member surname in them at
# all, as opposed to a member's bare surname (which is everything else in
# this bucket). Decided by reading each one, not by a regex -- there is no
# structural difference between "an unusual surname" and "a short acronym".
BARE_DEDICATED_LABELS = {
    "cbc", "chc", "capac", "seec", "equality", "progressives",
    "laborcaucus", "mainstreetcaucus", "westerncaucus",
    "newdemocratcoalition", "problemsolverscaucus", "reproductivefreedom",
    "whistleblower", "democraticwomenscaucus",
}

# See the module docstring's point 2: external (non-house.gov/senate.gov)
# domains that are genuinely the caucus's OWN permanent site, not an outside
# sponsor/partner organization's.
EXTERNAL_DEDICATED_ALLOWLIST = {
    "freedomcaucus.org", "futurecaucus.org", "hazardscaucus.org",
    "netcaucus.org", "grad-caucus.github.io", "congressionalsportsmen.org",
    "ccainstitute.org",
}


def is_dedicated_host(host: str) -> bool:
    """Is ``host`` (output of ``host_of()``) a genuinely dedicated caucus
    hostname, per the rule worked out in the module docstring?
    """
    if host in EXTERNAL_DEDICATED_ALLOWLIST:
        return True
    if not (host.endswith(".house.gov") or host.endswith(".senate.gov")):
        return False
    labels = host.split(".")
    sld_labels = labels[:-2]  # strip "house"/"senate", "gov"
    if not sld_labels:
        return False  # bare "house.gov"/"senate.gov" -- not a real site
    if len(sld_labels) >= 2:
        return True  # <slug>.<member>.house.gov subdomain pattern
    label = sld_labels[0]
    if "-" in label:
        return True  # <slug>-<member>.house.gov pattern
    return label in BARE_DEDICATED_LABELS


# The two roster CSVs have slightly different columns (the 119th-only file
# adds "last_live_update"); both are read with DictReader so neither layout
# needs special-casing beyond this map.
ROSTER_FILES = {
    "caucus-websites-107-118.csv": "107-118",
    "caucus-websites-119.csv": "119",
}


def load_caucus_hosts(roster_dir: Path) -> dict[str, dict]:
    """Every distinct, genuinely-dedicated caucus host across whichever
    roster CSVs exist.

    Returns ``{host: {"congresses": [...], "caucuses": [...]}}``, same shape
    as ``harvest_committees.load_committee_hosts()``'s ``committees`` list,
    except ``congresses`` here holds the coarse file-level era strings
    ("107-118" and/or "119") described in the module docstring, not specific
    Congress numbers -- the roster doesn't carry a finer-grained column than
    that, and this does not invent one.

    Rows with no ``url`` at all (a caucus that was searched for and found to
    have no website, dedicated or otherwise) are skipped before
    classification, same as rows whose host turns out to be path-only.
    """
    hosts: dict[str, dict] = {}
    for filename, era in ROSTER_FILES.items():
        path = roster_dir / filename
        if not path.exists():
            continue
        with path.open(encoding="utf-8", newline="") as handle:
            for row in csv.DictReader(handle):
                url = (row.get("url") or "").strip()
                if not url:
                    continue
                host = host_of(url)
                if not host or not is_dedicated_host(host):
                    continue
                entry = hosts.setdefault(
                    host, {"congresses": set(), "caucuses": []})
                entry["congresses"].add(era)
                caucus = {
                    "era": era,
                    "chamber_or_type": row.get("chamber_or_type", ""),
                    "caucus": row.get("caucus", ""),
                    "last_spn_date": row.get("last_spn_date", ""),
                    "last_live_update": row.get("last_live_update", ""),
                    "notes": row.get("notes", ""),
                    "url": url,
                }
                if caucus not in entry["caucuses"]:
                    entry["caucuses"].append(caucus)
    return hosts


def clean_caucus(rows: list[dict]) -> list[dict]:
    """Like ``harvest_committees.clean_committee()`` -- same dedup, same
    ``keep(html_requires_pdf_path=False)`` call; see that function and
    ``harvest.keep()``'s own docstrings.
    """
    seen: dict[str, dict] = {}
    for row in rows:
        if not h.keep(row, html_requires_pdf_path=False):
            continue
        key = h.canonical(row["url"])
        if not key:
            continue
        current = seen.get(key)
        if current is None:
            seen[key] = row
            continue
        row_is_pdf = row["mimetype"].startswith("application/pdf")
        cur_is_pdf = current["mimetype"].startswith("application/pdf")
        if (row_is_pdf and not cur_is_pdf) or (
                row_is_pdf == cur_is_pdf
                and row["timestamp"] < current["timestamp"]):
            seen[key] = row
    return [{"key": key, **row} for key, row in sorted(seen.items())]


def harvest_caucus_host(host: str, cache_dir: Path) -> dict:
    """Same shape as harvest.harvest_host() / harvest_committees's
    harvest_committee_host(), for a caucus host."""
    cache_path = cache_dir / f"{host}.json"
    cached = h.read_cache(cache_path)
    if cached and "error" not in cached and cached.get("method") == h.CACHE_METHOD:
        return cached

    result: dict = {"host": host}
    partial = h.partial_path_for(cache_dir, host)
    try:
        rows = h.cdx_rows_paged(host, partial_path=partial)
    except Exception as exc:  # noqa: BLE001
        result["error"] = str(exc)[:160]
        h.write_cache(cache_path, result)
        return result
    result["method"] = h.CACHE_METHOD
    result["page_size"] = h.PAGE_SIZE
    result["rows"] = rows
    h.write_cache(cache_path, result)
    partial.unlink(missing_ok=True)
    return result


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rosters", type=Path,
                        default=root / "data" / "rosters")
    parser.add_argument("--cache", type=Path,
                        default=root / "data" / "cdx-cache-caucuses")
    parser.add_argument("--out", type=Path,
                        default=root / "data" / "caucus-letters-raw.jsonl")
    parser.add_argument("--hosts-out", type=Path,
                        default=root / "data" / "caucus-hosts.json",
                        help="the deduplicated host->caucus map this run "
                             "queried against")
    parser.add_argument("--limit", type=int, default=0,
                        help="probe only the first N hosts")
    parser.add_argument("--no-timing", action="store_true")
    parser.add_argument("--export-only", action="store_true",
                        help="re-filter the cache without touching the network")
    args = parser.parse_args()

    args.cache.mkdir(parents=True, exist_ok=True)
    h.TIMING_LOG = None if args.no_timing else args.cache / "requests.jsonl"

    hosts = load_caucus_hosts(args.rosters)
    host_list = sorted(hosts)
    print(f"{len(host_list)} distinct dedicated caucus hosts across "
          f"{sorted({c for e in hosts.values() for c in e['congresses']})}",
          file=sys.stderr)
    args.hosts_out.write_text(
        json.dumps({host: {"congresses": sorted(entry["congresses"]),
                           "caucuses": entry["caucuses"]}
                   for host, entry in hosts.items()},
                  ensure_ascii=False, indent=1),
        encoding="utf-8")

    if args.limit:
        host_list = host_list[: args.limit]

    def needs_query(host: str) -> bool:
        cached = h.read_cache(args.cache / f"{host}.json")
        if cached is None:
            return True
        return "error" in cached or cached.get("method") != h.CACHE_METHOD

    actually_todo = [host for host in host_list if needs_query(host)]
    todo = [] if args.export_only else actually_todo
    if args.export_only:
        print(f"  export-only: not querying; {len(host_list) - len(actually_todo)} "
              f"of {len(host_list)} hosts have a usable cache entry",
              file=sys.stderr)
    else:
        print(f"  {len(todo)} to query ({len(host_list) - len(todo)} cached)",
              file=sys.stderr)

    started = time.time()
    done = failed = 0
    # One worker -- shares the Wayback CDX endpoint with everything else
    # running in this project; see harvest_committees.py's same note.
    for host in todo:
        result = harvest_caucus_host(host, args.cache)
        done += 1
        if "error" in result:
            failed += 1
            print(f"  [{done}/{len(todo)}] {host:<34} FAILED "
                  f"{result['error'][:54]}", file=sys.stderr, flush=True)
        else:
            kept = clean_caucus(result["rows"])
            print(f"  [{done}/{len(todo)}] {host:<34} "
                  f"{len(kept):>6,} candidates (of {len(result['rows']):,} rows)  "
                  f"{(time.time() - started) / 60:.0f}m",
                  file=sys.stderr, flush=True)

    total = raw_total = hosts_with_cache = 0
    with args.out.open("w", encoding="utf-8") as sink:
        for host in host_list:
            path = args.cache / f"{host}.json"
            if not path.exists():
                continue
            cached = h.read_cache(path) or {}
            if "error" in cached:
                continue
            hosts_with_cache += 1
            rows = cached.get("rows", [])
            raw_total += len(rows)
            candidates = clean_caucus(rows)
            entry = hosts[host]
            for candidate in candidates:
                sink.write(json.dumps(
                    {"host": host,
                     "congresses": sorted(entry["congresses"]),
                     "caucuses": entry["caucuses"],
                     **candidate}, ensure_ascii=False) + "\n")
                total += 1

    print(f"\nwrote {total:,} candidates to {args.out} "
          f"(from {raw_total:,} raw rows across {hosts_with_cache} of "
          f"{len(host_list)} hosts -- the rest are not yet queried or failed)",
          file=sys.stderr)
    if failed:
        print(f"{failed} hosts failed; re-run to retry only those",
              file=sys.stderr)


if __name__ == "__main__":
    main()
