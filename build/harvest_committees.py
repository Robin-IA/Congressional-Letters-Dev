#!/usr/bin/env python3
"""Find letters on congressional committee websites, through Wayback's CDX index.

Issue #23, piece D. The committee-site equivalent of ``build/harvest.py``:
same CDX-enumeration method, same per-host cache, same hard-won filters,
pointed at committee hosts (from ``data/rosters/committee-directory-<N>.tsv``)
instead of member hosts (from congress-legislators). Everything about *how*
CDX is queried -- paging, retry/backoff, the truncation traps, the resumable
partial-page cache -- is unchanged and reused directly from ``harvest.py``;
see that module's docstring for why each piece of that exists. Nothing here
re-learns those lessons.

Why not the gov-pdf / gov collection-search index
--------------------------------------------------
Robin's original plan for this piece was to use
``web.archive.org/collection-search/gov-pdf`` (and its HTML sibling ``gov``)
as a cross-check, especially pre-2018 where committee letters are more often
HTML than PDF. That was reconsidered after issue #546 measured the actual
shape of that index: a bare-hostname query caps at roughly 4 relevance-ranked
hits no matter what ``size`` asks for, and a specific URL or GUID query
returns 0. It is a full-text *search* index, tuned for "find pages like this
one", not an enumeration tool -- it cannot answer "list everything on this
host", which is exactly what a host-by-host harvest needs. Direct CDX against
each committee's own host is the only thing in this project that actually
enumerates, so that is what this script does. ``gov-pdf``/``gov`` stay useful
for narrow, targeted spot-checks afterwards (a letter known to exist but not
on the committee's own site, e.g. reprinted by a press outlet) -- see the PR
description for how that was used here, if at all.

The one real difference from harvest.py
----------------------------------------
Member-site harvesting keeps an HTML capture only when its path says it is
really a PDF served with the wrong content-type (``HTML_BUT_A_FILE``) --
otherwise text/html under a letter-shaped path is overwhelmingly a press
release or a Senate CMS download wrapper (see harvest.py's module docstring).
Committee sites, especially pre-2018, often post the letter ITSELF as a plain
HTML page with no PDF behind it at all -- there is no wrapper to recover it
from, because there is no wrapper; the page just is the letter. So this
script calls ``harvest.keep(row, html_requires_pdf_path=False)``, which keeps
any HTML capture that clears every OTHER filter a press release would also
have to clear (NOT_A_DOCUMENT, TEMPLATE_URL, PAGINATION, PRESS_RELEASE,
SECTION_INDEX, the depth rule) -- the distinction between a letter and a page
about one is exactly the same; only the extra PDF-path requirement on top of
it is removed. See harvest.keep()'s own docstring.

Where candidates land, and why not letters-raw.jsonl
-----------------------------------------------------
``data/letters-raw.jsonl`` is keyed by ``bioguide`` -- every row belongs to
one sitting member, because that is what the existing pipeline (parsing,
QA-analysis authorship, the per-Congress explorer) is built around. A letter
found on a committee's own host does not have that: it may be unsigned by any
one member, or signed by several, or by committee leadership as an office
rather than a person -- exactly the gap the 4 December 2026 decision on issue
#23 talks through ("filed under every member who signed", worked out by
reading the letter, the same way build/committees.py (#153) now reads
committee identity FROM a letter already in the corpus rather than assuming
one). That attribution step is a reading pass, not a harvest, and is
explicitly out of scope here (see the PR description).

So this script writes one file per host, ``data/committee-letters-raw/<host>.jsonl``,
one row per surfaced candidate, carrying the committee identity (chamber,
thomas_id, name) and the Congress(es) the roster listed that host under,
rather than a bioguide. Nothing here is merged into letters-raw.jsonl or
members.json, and nothing here is read/filed/attributed to members -- that is
the next, separate pass, same as any other member-letter reading batch.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
import time
import urllib.parse
from contextlib import nullcontext
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import harvest as h  # noqa: E402  sibling script, not a package


def host_of(url: str) -> str:
    """The bare, www-stripped host a committee URL resolves to.

    www is not part of a site's identity here any more than it is for a
    document's (harvest.canonical()) -- matchType=domain already covers both
    the bare and www-prefixed forms of the same host, so querying both would
    just be the same CDX scan twice.
    """
    netloc = re.sub(r"^https?://", "", url).split("/")[0].lower()
    return re.sub(r"^www\.", "", netloc)


def load_committee_hosts(roster_dir: Path) -> dict[str, dict]:
    """Every distinct committee host across whichever roster TSVs exist.

    Returns ``{host: {"congresses": [...], "committees": [...]}}`` where
    ``committees`` holds one entry per (congress, chamber, committee) the
    host was listed under, so a host that serves more than one committee (cha
    .house.gov serves three: House Administration, the Joint Committee on the
    Library, and the Joint Committee on Printing) keeps all of them rather
    than picking one arbitrarily.

    Only 106-119 are ever looked for; a Congress with no TSV present yet
    (pieces A/B of issue #23 are still regenerating 116-118, and 106-115
    historical rosters have not been built at all as of this run -- see the
    PR description for exactly which existed when this ran) is silently
    skipped rather than treated as an error, so this script runs on whatever
    is actually in the worktree today and again, unchanged, once more rosters
    land.
    """
    hosts: dict[str, dict] = {}
    for congress in range(106, 120):
        path = roster_dir / f"committee-directory-{congress}.tsv"
        if not path.exists():
            continue
        with path.open(encoding="utf-8", newline="") as handle:
            for row in csv.DictReader(handle, delimiter="\t"):
                url = (row.get("url") or "").strip()
                if not url:
                    continue
                host = host_of(url)
                if not host:
                    continue
                entry = hosts.setdefault(host, {"congresses": set(),
                                                 "committees": []})
                entry["congresses"].add(congress)
                committee = {"congress": congress,
                            "chamber": row.get("listed_in", ""),
                            "thomas_id": row.get("thomas_id", ""),
                            "committee": row.get("committee", ""),
                            "name_listed": row.get("name_listed", ""),
                            "url": url}
                if committee not in entry["committees"]:
                    entry["committees"].append(committee)
    return hosts


def clean_committee(rows: list[dict]) -> list[dict]:
    """Like harvest.clean(), but keeping qualifying HTML, not just PDF.

    Deduplication (one record per canonical document, preferring the PDF over
    an HTML wrapper of the same URL, then the earliest capture) is unchanged
    from harvest.clean() -- only the keep() call underneath it differs.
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


# Hosts measured to keep hitting sustained 503/504 under the normal
# retry schedule (5s/10s/20s, capped at 45s between a page's own retry
# attempts -- see cdx_rows_paged). Robin asked (5 December 2026) to space
# retries for appropriations.house.gov out to roughly three minutes so
# Wayback's CDX index gets real room to recover, rather than being hit
# again seconds later while still under load -- this is the one host that
# was stuck on sustained throttling at the time. Added epw.senate.gov and
# resourcescommittee.house.gov the same way (Robin, 15 December 2026): both
# were still failing pages after 3 attempts at the default schedule, hours
# into a run. (hsgac.senate.gov failed differently that same run --
# Connection refused on the showNumPages count query itself, before any
# page was even asked for -- which cdx_rows_paged now retries regardless
# of this dict, so it wasn't added then.) Added hsgac.senate.gov itself
# on 16 December 2026 (#2586): once the count query above got through,
# page 0 kept failing all 3 default-schedule attempts, alternating
# URLError (connection refused) and http504, with other background
# harvests sharing the same CDX endpoint at the time -- the same
# sustained-throttling shape as the other three hosts, not a one-off.
# Every other host keeps the default schedule unchanged.
SLOW_HOST_PAGE_RETRY_PAUSE: dict[str, float] = {
    "appropriations.house.gov": 180.0,
    "epw.senate.gov": 180.0,
    "resourcescommittee.house.gov": 180.0,
    "hsgac.senate.gov": 180.0,
}


def harvest_committee_host(host: str, cache_dir: Path) -> dict:
    """Same shape as harvest.harvest_host(), for a committee host."""
    cache_path = cache_dir / f"{host}.json"
    cached = h.read_cache(cache_path)
    if cached and "error" not in cached and cached.get("method") == h.CACHE_METHOD:
        return cached

    result: dict = {"host": host}
    partial = h.partial_path_for(cache_dir, host)
    try:
        rows = h.cdx_rows_paged(
            host, partial_path=partial,
            page_retry_pause=SLOW_HOST_PAGE_RETRY_PAUSE.get(host))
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


def partial_rows_for(
        cache_dir: Path, host: str
) -> tuple[list[dict], int, int, list[int]] | None:
    """Candidate rows recoverable from a host ``cdx_rows_paged`` hasn't finished.

    ``cdx_rows_paged`` saves each page it completes to ``h.partial_path_for``
    as it goes (see that module), independent of whether the host's own
    ``{host}.json`` ends up holding a failure -- a host that fails page 3 of 11
    still has pages 0-2 and 4-10 sitting there. Issue #2037: a plain export
    only ever reads ``{host}.json``, so those pages were invisible to it --
    the exact "silently short is wrong for ever" risk ``cdx_rows_paged``'s own
    docstring was written to avoid, just moved one step downstream, into the
    export instead of the fetch. This is what lets the export recover them,
    marked, instead of waiting for every last page to land (Robin, 13 December
    2026: "I don't want to hold letters for completion, and I do want to
    document what is missing so that we can retry it").

    Returns ``(rows, pages_done, pages_total, missing_pages)``, or ``None`` if
    there is nothing usable: no partial file, or one stale/mismatched by the
    same rule ``h.load_partial`` applies (wrong host, wrong method, or older
    than ``h.PARTIAL_MAX_AGE``). ``missing_pages`` is which page numbers
    still haven't landed, not just how many -- what a retry needs, and later,
    what tells a page worth a WB-stability issue (recovers on its own) from
    one that is this project's own reach, not Wayback's (never does, however
    long it's retried).
    """
    saved = h.read_cache(h.partial_path_for(cache_dir, host))
    if (not saved or saved.get("host") != host
            or saved.get("method") != h.CACHE_METHOD):
        return None
    if time.time() - saved.get("started", 0) > h.PARTIAL_MAX_AGE:
        return None
    done = {int(k): v for k, v in saved.get("done", {}).items()
            if k.isdigit() and isinstance(v, list)}
    if not done:
        return None
    pages_total = saved.get("pages", 0)
    missing = sorted(set(range(pages_total)) - set(done))
    seen: dict[str, dict] = {}
    for page in sorted(done):
        for row in done[page]:
            seen.setdefault(row["url"], row)
    return list(seen.values()), len(done), pages_total, missing


def is_finished_export(path: Path) -> bool:
    """True when ``path`` holds a host's rows and none is marked partial."""
    if not path.exists():
        return False
    with path.open(encoding="utf-8") as fh:
        rows = [json.loads(line) for line in fh if line.strip()]
    return bool(rows) and not any(row.get("partial") for row in rows)


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rosters", type=Path,
                        default=root / "data" / "rosters")
    parser.add_argument("--cache", type=Path,
                        default=root / "data" / "cdx-cache-committees")
    parser.add_argument("--out", type=Path,
                        default=root / "data" / "committee-letters-raw",
                        help="a directory, written as one <host>.jsonl per "
                             "host; or a .jsonl file, to write every host "
                             "into one file")
    parser.add_argument("--hosts-out", type=Path,
                        default=root / "data" / "committee-hosts.json",
                        help="the deduplicated host->committee map this run "
                             "queried against")
    parser.add_argument("--limit", type=int, default=0,
                        help="probe only the first N hosts")
    parser.add_argument("--no-timing", action="store_true")
    parser.add_argument("--export-only", action="store_true",
                        help="re-filter the cache without touching the network")
    args = parser.parse_args()

    args.cache.mkdir(parents=True, exist_ok=True)
    h.TIMING_LOG = None if args.no_timing else args.cache / "requests.jsonl"

    hosts = load_committee_hosts(args.rosters)
    host_list = sorted(hosts)
    print(f"{len(host_list)} distinct committee hosts across "
          f"{sorted({c for e in hosts.values() for c in e['congresses']})}",
          file=sys.stderr)
    args.hosts_out.write_text(
        json.dumps({host: {"congresses": sorted(entry["congresses"]),
                           "committees": entry["committees"]}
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
    # One worker. This shares the Wayback CDX endpoint with the harvest-23
    # worktree's own member-site catch-up harvests and whatever else is
    # running in this project -- per the project's politeness rule, run
    # committee hosts one at a time rather than opening a second concurrent
    # stream against the same rate limit.
    for host in todo:
        result = harvest_committee_host(host, args.cache)
        done += 1
        if "error" in result:
            failed += 1
            print(f"  [{done}/{len(todo)}] {host:<34} FAILED "
                  f"{result['error'][:54]}", file=sys.stderr, flush=True)
        else:
            kept = clean_committee(result["rows"])
            print(f"  [{done}/{len(todo)}] {host:<34} "
                  f"{len(kept):>6,} candidates (of {len(result['rows']):,} rows)  "
                  f"{(time.time() - started) / 60:.0f}m",
                  file=sys.stderr, flush=True)

    total = raw_total = hosts_with_cache = hosts_partial = 0
    partial_summary: list[str] = []
    # One file per host keeps each well under GitHub's 100 MB limit, lets two
    # harvests be merged without touching the same file, and leaves a host this
    # run has no cache for exactly as it was.
    per_host = args.out.suffix != ".jsonl"
    if per_host:
        args.out.mkdir(parents=True, exist_ok=True)
    with (nullcontext() if per_host
          else args.out.open("w", encoding="utf-8")) as one_file:
        for host in host_list:
            path = args.cache / f"{host}.json"
            cached = h.read_cache(path) if path.exists() else None
            partial_info = None
            if cached and "error" not in cached:
                hosts_with_cache += 1
                rows = cached.get("rows", [])
            else:
                # No finished cache (never queried, or the host's own
                # {host}.json ends in "error") -- but cdx_rows_paged may
                # still have saved some of the host's pages before the page
                # that failed it (h.partial_path_for). Issue #2037: export
                # those now, marked, rather than silently waiting for every
                # last page -- the gap this was closing is that a plain
                # export had no way to tell a partial host from an
                # untouched one, so a host like judiciary.house.gov
                # (10 of 11 pages) contributed nothing until its one
                # stubborn page finally came in.
                partial_info = partial_rows_for(args.cache, host)
                if partial_info is None:
                    continue
                rows, pages_done, pages_total, missing_pages = partial_info
                hosts_partial += 1
                partial_summary.append(
                    f"{host} ({pages_done}/{pages_total}, "
                    f"missing page(s) {missing_pages})")
            raw_total += len(rows)
            candidates = clean_committee(rows)
            entry = hosts[host]
            if per_host:
                host_path = args.out / f"{host}.jsonl"
                if partial_info is not None and is_finished_export(host_path):
                    print(f"  {host}: keeping the finished export already "
                          f"there, not this partial one", file=sys.stderr)
                    continue
            lines = []
            for candidate in candidates:
                record = {"host": host,
                          "congresses": sorted(entry["congresses"]),
                          "committees": entry["committees"],
                          **candidate}
                if partial_info is not None:
                    record["partial"] = True
                    record["pages"] = f"{pages_done}/{pages_total}"
                    record["missing_pages"] = missing_pages
                lines.append(json.dumps(record, ensure_ascii=False) + "\n")
            total += len(lines)
            if not per_host:
                one_file.writelines(lines)
            elif lines:
                with host_path.open("w", encoding="utf-8", newline="\n") as sink:
                    sink.writelines(lines)

    print(f"\nwrote {total:,} candidates to {args.out} "
          f"(from {raw_total:,} raw rows across {hosts_with_cache} finished "
          f"and {hosts_partial} partial of {len(host_list)} hosts -- the "
          f"rest are not yet queried or failed outright)",
          file=sys.stderr)
    for line in partial_summary:
        print(f"  partial: {line}", file=sys.stderr)
    if failed:
        print(f"{failed} hosts failed; re-run to retry only those",
              file=sys.stderr)


if __name__ == "__main__":
    main()
