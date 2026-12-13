#!/usr/bin/env python3
"""Supplemental CDX harvest for "ltr"-abbreviated letters (#1601).

Why this exists
----------------
``build/harvest.py`` requires the literal substring ``letter`` in both its CDX
query filter (``urlkey:.*letter.*``) and ``letter_depth()``'s path-segment
check. A member site that names its files ``ltr`` instead of ``letter`` is
never even retrieved -- not discarded, not held, invisible to every later QA
step, because the gap is upstream of all of them.

Confirmed on one host so far: 31 of 34 ``ltr``-named PDFs on Rep. Costa's
house.gov site (live-probed, not from cache) had never been seen by this
project. Issue #1601 also names Maloney's
``20050531_rescission_ltr_POTUS.pdf`` (found by #1543, not by any systematic
check). At least 11 hosts are known so far to mix ``ltr`` and ``letter``
naming -- found by cross-referencing known letters' filenames, which is
structurally blind to a host that uses *only* ``ltr`` and never ``letter``.
True scope is almost certainly larger than those 11.

``data/cdx-cache`` cannot answer this. It holds only rows that already passed
harvest.py's ``urlkey:.*letter.*`` filter, so it is the wrong place to look
for what that filter drops.

What this script does
----------------------
For each member host in ``data/members.json`` (the same roster
``build/harvest.py`` harvests), it runs a second, independent CDX query for
URLs that contain ``ltr``/``ltrs`` as a delimited path token -- bounded by
``/``, ``_``, ``.`` or ``-`` on both sides, so it does NOT match "ltr" as a
bare substring inside ordinary words. A bare-substring filter would catch
"ultra", "poultry" and "paltry" (all contain the letters "ltr" in sequence)
-- see ``LTR_FILTER`` below. It also excludes anything that already matches
``letter``, since that is already covered by the normal harvest.

This is a CANDIDATES file, not a corpus update. Nothing here is cleaned,
deduplicated against the corpus, or added to any explorer. Robin asked for
these to be reviewed by hand before anything is trusted -- see
``build/review_ltr_candidates.py`` and the PR description for that review.

Resumable
---------
One cache entry per host under ``harvest/letters/ltr-cache/<host>.json``,
written only once a host's CDX pages are all collected -- the same
write-once-when-whole discipline as ``build/harvest.py``'s own cache, and
deliberately a SEPARATE directory from ``data/cdx-cache`` so this never reads
or writes the same files as a concurrently running ``build/harvest.py``
process (see #1573, which may be running at the same time and sharing the
same Wayback CDX rate budget).

``harvest/letters/ltr-supplement-state.json`` records, per host, whether it
is done, failed, or not yet attempted, so an interrupted run picks up with
the next not-done host rather than starting over. Within a host, page-level
progress is further checkpointed the same way ``build/harvest.py`` does
(``harvest/letters/ltr-cache/<host>.partial.json``), so even a host with many
CDX pages is not lost if the process is killed mid-host.

Pacing
------
Conservative by default: 3 seconds between CDX requests (matching
``build/wayback_lookup.py``'s own default ``--pause 3.0``), capped retries
with exponential-ish backoff on error, and the same "two failed pages in a
row gives up on the host for this pass" rule ``build/harvest.py`` uses, so a
throttled host does not turn into a hammering loop.

Usage
-----
    python3 build/harvest_ltr_supplement.py --limit 80
    python3 build/harvest_ltr_supplement.py                # all hosts, resumable
    python3 build/harvest_ltr_supplement.py --only costa.house.gov,maloney.house.gov
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import time
import urllib.parse
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "build"))
import harvest as h  # noqa: E402  (reuses fetch(), CDX, caching helpers, filters)

# A dedicated cache method tag, distinct from harvest.py's own "paged-v2", so
# load_partial/save_partial (borrowed below, passed this explicitly) never
# mistake a partial walk done under one pattern for a partial walk done under
# the other, even though in practice they never share a path. Issue #2039:
# this used to be done by overwriting harvest.CACHE_METHOD itself, which is a
# process-wide module global -- safe only as long as this script always runs
# in its own separate interpreter. It doesn't when a test process imports
# both harvest and harvest_ltr_supplement, so the override leaked into every
# other caller sharing that process. Passing the tag as an explicit argument
# instead means nothing here ever touches another module's state.
LTR_CACHE_METHOD = "ltr-supplement-v1"

CACHE_DIR = ROOT / "harvest" / "letters" / "ltr-cache"
STATE_FILE = ROOT / "harvest" / "letters" / "ltr-supplement-state.json"
OUT_FILE = ROOT / "harvest" / "letters" / "ltr-supplement-candidates.jsonl"
MEMBERS_FILE = ROOT / "data" / "members.json"

# "ltr"/"ltrs" as a path TOKEN, not a bare substring. Bounded by a path/file
# delimiter on both sides so it does not match "ultra", "poultry", "paltry"
# or similar ordinary words that merely contain the three letters l-t-r in
# sequence. Examples this IS meant to match:
#   .../20050531_rescission_ltr_POTUS.pdf   (underscore both sides)
#   .../letters/2019-04-02-ltr.pdf          (slash, then dot)
#   .../correspondence/ltrs-2020/foo.pdf    (slash both sides)
#   .../ltr-to-secretary-mayorkas.pdf       (slash, then hyphen)
# CDX filter regexes are matched the way harvest.py's own ``urlkey:.*letter.*``
# is -- wrapped in ``.*`` on both sides, i.e. effectively a search, not an
# anchored match -- so the same wrapping is used here.
LTR_FILTER = r"urlkey:.*[/_.\-]ltrs?(?:[/_.\-]|$).*"
NOT_LETTER_FILTER = r"!urlkey:.*letter.*"  # already covered by the normal harvest


def load_state() -> dict:
    if STATE_FILE.exists():
        return json.loads(STATE_FILE.read_text(encoding="utf-8"))
    return {"hosts": {}}


def save_state(state: dict) -> None:
    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    tmp = STATE_FILE.with_suffix(".tmp")
    tmp.write_text(json.dumps(state, indent=2, sort_keys=True) + "\n",
                   encoding="utf-8")
    tmp.replace(STATE_FILE)


def cdx_rows_ltr(host: str, page: int | None = None,
                 page_size: int | None = None) -> list[dict]:
    """One CDX page (or the whole host) for the ltr-token pattern.

    Deliberately NOT ``harvest.cdx_rows`` -- that function hardcodes the
    ``letter``/``newsletter`` filters and has no way to swap them out, so the
    query construction and row parsing are duplicated here rather than
    reusing it. Everything else (the endpoint, timeout/retry handling, the
    "HTML answer means CDX is down" check) comes from ``harvest.fetch``.
    """
    filters = ["statuscode:200", LTR_FILTER, NOT_LETTER_FILTER]
    params = [("url", host), ("matchType", "domain"),
              ("collapse", "urlkey"), ("limit", h.PER_HOST_CAP),
              ("showResumeKey", "true"),
              ("fl", "original,timestamp,mimetype,length,digest")]
    if page is not None:
        params.append(("page", page))
    if page_size is not None:
        params.append(("pageSize", page_size))
    query = urllib.parse.urlencode(params + [("filter", f) for f in filters])

    body = h.fetch(f"{h.CDX}?{query}")
    out = []
    truncated = False
    lines = body.splitlines()
    for index, line in enumerate(lines):
        parts = line.split(" ")
        if len(parts) != 5:
            if line.strip() and index >= len(lines) - 2:
                truncated = True
            continue
        original, timestamp, mimetype, length, digest = parts
        out.append({"url": original, "timestamp": timestamp,
                    "mimetype": mimetype, "length": length, "digest": digest})
    if truncated:
        raise RuntimeError(
            f"hit the {h.PER_HOST_CAP:,}-row cap; this host needs partitioning")
    return out


def cdx_rows_paged_ltr(host: str, page_size: int = h.PAGE_SIZE,
                       pause: float = 3.0,
                       partial_path: Path | None = None) -> list[dict]:
    """The ltr-token walk over a host's CDX pages.

    Mirrors ``harvest.cdx_rows_paged`` -- pages kept as they arrive, a page
    retried a few times before the host gives up for this pass, two failed
    pages in a row stopping early rather than hammering a throttled server --
    but against ``cdx_rows_ltr`` instead of ``harvest.cdx_rows``, so the
    pattern can be the ltr token rather than "letter".
    """
    count_query = urllib.parse.urlencode(
        [("url", host), ("matchType", "domain"), ("collapse", "urlkey"),
         ("showNumPages", "true"), ("pageSize", page_size)]
        + [("filter", f) for f in
           ("statuscode:200", LTR_FILTER, NOT_LETTER_FILTER)])
    text = h.fetch(f"{h.CDX}?{count_query}", timeout=120).strip()
    try:
        pages = int(text)
    except ValueError:
        raise RuntimeError(f"showNumPages answered {text[:40]!r}") from None

    done, started = h.load_partial(partial_path, host, pages, page_size,
                                   LTR_CACHE_METHOD)
    failed: list[int] = []
    first_failure: Exception | None = None
    in_a_row = 0
    for page in range(pages):
        if page in done:
            continue
        last: Exception | None = None
        for attempt in range(3):
            try:
                rows = cdx_rows_ltr(host, page=page, page_size=page_size)
                break
            except Exception as exc:  # noqa: BLE001
                last = exc
                time.sleep(min(60, 8 * (2 ** attempt)))
        else:
            failed.append(page)
            if first_failure is None:
                first_failure = last
            in_a_row += 1
            if in_a_row >= 2:
                break
            continue
        in_a_row = 0
        done[page] = rows
        h.save_partial(partial_path, host, pages, page_size, started, done,
                      LTR_CACHE_METHOD)
        if pause:
            time.sleep(pause)
    if failed:
        raise RuntimeError(
            f"page {failed[0]} of {pages} failed after 3 attempts "
            f"({len(done)} of {pages} pages kept): "
            f"{type(first_failure).__name__}")

    seen: dict[str, dict] = {}
    for page in range(pages):
        for row in done[page]:
            seen.setdefault(row["url"], row)
    return list(seen.values())


def harvest_host_ltr(member: dict, pause: float) -> dict:
    host = member["host"]
    cache_path = CACHE_DIR / f"{host}.json"
    cached = h.read_cache(cache_path)
    if cached and "error" not in cached and cached.get("method") == LTR_CACHE_METHOD:
        return cached

    result: dict = {"host": host, "bioguide": member["bioguide"]}
    partial = CACHE_DIR / f"{host}.partial.json"
    try:
        rows = cdx_rows_paged_ltr(host, pause=pause, partial_path=partial)
    except Exception as exc:  # noqa: BLE001
        result["error"] = str(exc)[:160]
        h.write_cache(cache_path, result)
        return result
    result["method"] = LTR_CACHE_METHOD
    result["rows"] = rows
    h.write_cache(cache_path, result)
    partial.unlink(missing_ok=True)
    return result


def candidate_record(host: str, member: dict, row: dict,
                      holders: dict[str, list[tuple[str, str, str]]]) -> dict:
    """Build one candidate's output record, resolving its bioguide against
    who held ``host`` on the row's own capture date (#1797) rather than
    stamping it with whichever roster entry this run was given for the host
    -- same fix as ``harvest.py``'s export loop, reusing
    ``harvest.resolve_bioguide()``/``harvest.load_holder_spans()`` rather
    than re-implementing the date-span logic here."""
    bioguide = h.resolve_bioguide(host, row.get("timestamp") or "",
                                  member["bioguide"], holders)
    return {"host": host, "bioguide": bioguide,
            "url": row["url"], "timestamp": row["timestamp"],
            "mimetype": row["mimetype"], "length": row["length"],
            "digest": row["digest"]}


def obviously_junk(url: str) -> bool:
    """Cheap pre-filter so the candidates file isn't full of 404 pages and
    CMS template noise -- the same categories harvest.py's own ``keep()``
    throws out before anyone looks, reused here because they are not
    pattern-specific (an Akamai block page is junk whether the path says
    "letter" or "ltr")."""
    return bool(h.NOT_A_DOCUMENT.search(url) or h.TEMPLATE_URL.search(url)
                or h.PAGINATION.search(url))


def main() -> None:
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--limit", type=int, default=0,
                    help="stop after this many NOT-YET-DONE hosts (0 = no limit)")
    ap.add_argument("--only", type=str, default=None,
                    help="comma-separated hosts to restrict to")
    ap.add_argument("--exclude", type=str, default=None,
                    help="comma-separated hosts to skip -- for running a "
                         "broad batch alongside a separate --only run without "
                         "two processes racing on the same host's cache file")
    ap.add_argument("--pause", type=float, default=3.0,
                    help="seconds between CDX page requests (default 3.0, "
                         "matching wayback_lookup.py's own default)")
    args = ap.parse_args()

    members = json.loads(MEMBERS_FILE.read_text(encoding="utf-8"))
    if args.only:
        wanted = set(args.only.split(","))
        members = [m for m in members if m["host"] in wanted]
    if args.exclude:
        skip = set(args.exclude.split(","))
        members = [m for m in members if m["host"] not in skip]

    state = load_state()
    hosts_state = state.setdefault("hosts", {})

    todo = [m for m in members
            if hosts_state.get(m["host"], {}).get("status") not in
            ("done", "no-candidates")]
    print(f"{len(members)} member hosts total; {len(todo)} not yet done",
          file=sys.stderr)

    # #1797: resolve each candidate's bioguide against who actually held the
    # host on the date it was captured, not whichever roster entry this run
    # happens to have been given for the host -- same fix, same helpers, as
    # harvest.py's own export loop (see harvest.resolve_bioguide()'s
    # docstring).
    holders = h.load_holder_spans()

    processed = 0
    total_candidates = 0
    out_mode = "a" if OUT_FILE.exists() else "w"
    # Re-open per host so a kill mid-run does not lose candidates already
    # written for earlier hosts in this process.
    with OUT_FILE.open(out_mode, encoding="utf-8") as sink:
        for member in todo:
            if args.limit and processed >= args.limit:
                break
            host = member["host"]
            t0 = time.time()
            result = harvest_host_ltr(member, args.pause)
            processed += 1
            if "error" in result:
                hosts_state[host] = {"status": "failed", "error": result["error"],
                                     "when": datetime.now(timezone.utc).isoformat()}
                print(f"  [{processed}/{len(todo)}] {host:<36} FAILED "
                      f"{result['error'][:60]}", file=sys.stderr, flush=True)
                save_state(state)
                continue

            kept = 0
            for row in result["rows"]:
                url = row["url"]
                if obviously_junk(url):
                    continue
                record = candidate_record(host, member, row, holders)
                sink.write(json.dumps(record, ensure_ascii=False) + "\n")
                kept += 1
            sink.flush()
            total_candidates += kept
            hosts_state[host] = {
                "status": "done" if kept else "no-candidates",
                "raw_rows": len(result["rows"]), "candidates": kept,
                "when": datetime.now(timezone.utc).isoformat()}
            print(f"  [{processed}/{len(todo)}] {host:<36} "
                  f"{kept:>4} candidates (of {len(result['rows'])} raw rows)  "
                  f"{time.time() - t0:.0f}s", file=sys.stderr, flush=True)
            save_state(state)

    done_count = sum(1 for v in hosts_state.values()
                     if v.get("status") in ("done", "no-candidates"))
    failed_count = sum(1 for v in hosts_state.values()
                       if v.get("status") == "failed")
    print(f"\n{done_count} of {len(members)} hosts done, {failed_count} failed "
          f"so far; {total_candidates} new candidates this run -> {OUT_FILE}",
          file=sys.stderr)


if __name__ == "__main__":
    main()
