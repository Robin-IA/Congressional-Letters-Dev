#!/usr/bin/env python3
"""Find letters on sitting members' websites, through Wayback's CDX index.

Why CDX and not archive.org search
----------------------------------
These letters are not items in a collection. They are files on 539 government
websites, and the only index of them is the Wayback Machine's. Archive-It's
"Congress" collection (6848) is not an alternative: measured 2026-09-30 it
returned 0 rows for warren.senate.gov and grassley.senate.gov, because it is a
political-campaign archive, not a capture of official member sites.

What makes this worth doing is that the material exists nowhere else. A
member's site is replaced wholesale when the seat changes hands — the address
survives, the content does not. portman.senate.gov and braun.senate.gov both
fail to resolve on the live web today; their letters are still in Wayback.

Three traps in this endpoint
----------------------------
**showNumPages ignores filters.** It returned 1,261 for grassley.senate.gov
both with and without a urlkey filter, so it counts nothing you asked for.
Rows are counted instead.

**A truncated response looks like a small archive.** warren.senate.gov came
back with 7 rows at a 180-second timeout and 5,897 at 240 — but that was the
measuring harness, not the server: ``curl --max-time`` abandoned the transfer
and the partial body was counted as the answer. Here a short read raises
``IncompleteRead`` or ``ConnectionResetError``, which is retried and then
recorded as a failure, never as a number. Hitting ``limit`` is a different kind
of truncation and is caught by asking for the resume key.

This matters because it is the fault that made an earlier congressional survey
report 128 of 536 sites as having no captures when they had returned HTTP 429.
A failed request and an empty archive look identical in a spreadsheet.

**5xx is biased toward the biggest sites**, because those are the expensive
index scans. A partial run therefore always understates, so results are cached
per host and a re-run retries only what failed.

Newsletters
-----------
"newsletter" contains "letter". For murkowski.senate.gov, 784 of 1,204
letter-matching URLs are newsletters — 65%. They are excluded in the query
rather than afterwards, because the query is the only place it is free.

The cache holds raw rows, not cleaned ones
------------------------------------------
Everything CDX returns for a host is cached verbatim, and the cleaning runs on
the way out. The first version cached the cleaned result, which meant that
finding one more kind of junk — and there have been several, each a site
serving its 404 page with the requested document's path still in the URL —
would have cost another full pass over 539 hosts. Querying is hours; filtering
is seconds. Only the expensive half is worth caching.
"""

from __future__ import annotations

import argparse
import concurrent.futures as cf
import csv
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import defaultdict
from datetime import date
from pathlib import Path

# https, not http. Under load the http endpoint answers 503 "Temporarily
# Offline" in about five seconds -- 21% of requests on 11 November 2026 --
# while https kept answering; thumbs.py found the same.
CDX = "https://web.archive.org/cdx/search/cdx"
ROSTER = ("https://unitedstates.github.io/congress-legislators/"
          "legislators-current.json")

UA = {"User-Agent": "ia-congressional-member-letters/0.1 "
                    "(Internet Archive; collections research)"}

TIMEOUT = 300
RETRIES = 3
PER_HOST_CAP = 60_000

# Years per request. Four, because that is the width actually measured against
# the worst-known host: wicker.senate.gov returns 181 letters in 4-year windows
# and 118-149 in one request, varying by attempt. Wider windows are untested
# there, and the failure mode does not raise - a truncated response arrives as
# HTTP 200 - so split-on-failure cannot rescue a span that is too wide. The
# only safe span is one that has been shown to return everything.
#
# Eight windows per host over 1996-2026, but the pre-2004 ones are nearly
# always empty and cost almost nothing: member websites barely existed.
PARTITION_SPAN = 4

# Index pages per request. 100 turns the worst host from 1,131 pages into
# 12, each returning in about seven seconds.
PAGE_SIZE = 100

# Stamped into each cache entry. A cached host whose entry does not carry this
# was enumerated by the old single-request path and cannot be trusted, so it
# is re-queried rather than reused — which is what makes a re-harvest
# resumable instead of all-or-nothing.
CACHE_METHOD = "paged-v2"

# Captures that are not documents. A site serves its error page with the
# requested document's path still in the URL, so in the index these look
# exactly like the letters themselves — and the path inside is often a real
# letter, which makes them doubly convincing:
#
#   cantwell.senate.gov/404error.html?request=/news/..._letter_to_frist.pdf
#   whitehouse.senate.gov/404/?go=404/404/download/...-letter-to-president.pdf
#   grassley.senate.gov/$(SERVE_403)/...Letter-to-Deficit-Reduction-Committee.pdf
NOT_A_DOCUMENT = re.compile(
    r"\$\(SERVE_40\d\)"                 # Akamai block page
    r"|(^|[/.])404($|[/.?])"            # a path or host segment that IS 404
    r"|404error"
    r"|[?&](notfound|go)="
    r"|referenceerror=",
    re.IGNORECASE)

# A 32-character hex digest prefixed to the real filename. Klobuchar's site
# stores uploads as <uuid-path>/<digest>.<real name>.pdf, and the real name is
# the part worth reading:
#   .../57bed48b...116c.4-5-20---minnesota-delegation-letter-to-president-trump.pdf
DIGEST_PREFIX = re.compile(r"/[0-9a-f]{32}\.(?=.)", re.IGNORECASE)

# Variant renderings of the same page.
SUFFIX_NOISE = re.compile(r"/(embed|amp|print)/?$", re.IGNORECASE)

# A press release ABOUT a letter is not the letter. These are news articles
# announcing that a letter was sent — emmer.house.gov/media-center/
# press-releases/emmer-foster-lead-bipartisan-letter-urging-expanded-substance-
# abuse-treatment-coverage — and following one expecting a letter is a
# mismatch.
#
# Only when the capture is HTML. 166 of the URLs under these paths are PDFs,
# and a PDF filed under /press-releases/ is the letter attached to the
# release rather than the release itself.
PRESS_RELEASE = re.compile(
    r"/(press-releases?|newsroom|media-center|news|posts|press_release)/", re.I)

# A paginated list view, not a document.
#
# ``PageNum_rs`` joined 16 December 2026 (#2586): naturalresources.house.gov's
# CMS (a RadGrid-style listing, same family as the ``page=`` case above) pages
# its letters listing with ``?PageNum_rs=<n>&`` -- and, on the listing's first
# page, with the parameter present but empty (``?PageNum_rs=``) -- neither of
# which the digit-only ``page=\d+`` form matched, so every page of the listing
# itself was slipping through as if it were a letter. ``\d*`` (not ``\d+``)
# so the empty-value form is caught too.
PAGINATION = re.compile(r"[?&](page|PageNum_rs)=\d*", re.IGNORECASE)

# THE LETTER, NOT A PAGE ABOUT THE LETTER.
#
# Every HTML capture here was being counted as a letter, and 20,338 of 89,891
# were. Two kinds, both wrong, and the second is the one that shows:
#
#   /oversight/letters/warren-questions-federal-student-aid-chief-on-...
#   /statements/rep-davis-joins-rep-pressley-in-letter-to-bureau-of-prisons
#   /media/in-the-news/rep-wilson-letter-to-potus-supporting-ketanji-brown-...
#
# are announcement pages — a press release wearing the word "letter", which is
# the same thing PRESS_RELEASE above already rejects at other paths. 7,220.
#
#   /download/20181109-letter-to-commerce-daeo-re-ross-conflict-of-interest
#
# is the Senate CMS download wrapper, and it is not a page about the letter so
# much as a page instead of it. The capture carries
#
#   x-archive-orig-refresh: 2; url=//...-of-interest&download=1
#
# so the crawler archived a ColdFusion interstitial that meta-refreshes to the
# real file two seconds later. Replay it and you get the member's page
# furniture and no letter — which is exactly why some of Elizabeth Warren's
# letters opened to nothing. 13,118 of these, 7,006 of which we already hold
# as a PDF at the real URL.
#
# Both go. The wrappers are recovered by build/resolve_wrappers.py, which
# follows the interstitial to the PDF behind it and writes a real row; the
# announcements are not letters and do not come back.
#
# A capture served as text/html whose path still ends .pdf is a letter with the
# wrong content-type, not a page. 85 of those, and they stay.
HTML_BUT_A_FILE = re.compile(r"\.pdf$", re.IGNORECASE)

# The section's own index page: /media-center/letters, /posts/letters,
# /media/letters-0. The depth rule cannot catch these, because the word IS the
# last segment — it is just the name of a listing rather than of a letter.
#
# ``/table`` joined 16 December 2026 (#2586): naturalresources.house.gov's
# CMS serves the same listing a second way at /media/letters/table (a grid
# view, sibling to /media/letters itself) -- "table" one segment further
# along is still the listing's own name, not a document under it, so it gets
# the same pass as the bare index page.
SECTION_INDEX = re.compile(r"/letters?(?:-\d+)?(?:/table)?/?$", re.IGNORECASE)

# How far from the end of the path the word "letter" may sit.
#
# This is the single most important filter here. Many member sites have a
# SECTION called letters — /media/letters/, /media-center/op-eds-and-letters/ —
# and Wayback has crawled an endless JavaScript-library path space beneath it:
#
#   morelle.house.gov/media/letters-0/esri/renderers/dijit/tooltipdialog?page=5
#   tiffany.house.gov/media/letters/esri/profiles/dojo/dom-class
#
# Every one of those matches a urlkey filter for "letter" while being nothing
# of the kind. Unfiltered they made John Larson the most prolific
# correspondent in Congress with 43,357 letters, against Elizabeth Warren's
# 6,053 — and Warren is genuinely the Senate's most prolific letter-writer.
#
# A letter is identified by its own name, or by the folder it sits directly in:
# Durbin files his as /appropriations/letters/FY11_DefenseApprops.pdf, where
# the word is one level up. Two levels up it is a section, not a document.
# Measured on Morelle: 44 letters at depth 0 and 137 at depth 1, against
# 19,499 deeper.
MAX_LETTER_DEPTH = 1

# Legacy content-management URLs: the same page addressed through template
# machinery, with GUIDs that differ per request. schiff.house.gov's old site
# emits thousands of these and no two are the same page twice.
TEMPLATE_URL = re.compile(
    r"NRMODE=|NRNODEGUID=|NRORIGINALURL=|/Templates/", re.IGNORECASE)

# Query strings that ask for the same file a different way:
#   ?download=1  ?inline=google  ?inline=scribd
# Wyden's site produces four URLs per letter this way.
VIEWER_QUERY = re.compile(r"[?&](download|inline|ref|utm_\w+)=", re.IGNORECASE)


# WHERE THE TIME GOES. Every request is appended here as one JSON line: when,
# how long, which host and page, which try, and how it ended. A clean site
# costs about 15 seconds; on 11 November the harvest averaged well over a
# minute a site, and the difference is retries and waits that the run log
# cannot show. ``build/timing_report.py`` reads it. None turns it off.
TIMING_LOG: Path | None = None


def outcome(exc: Exception | None) -> str:
    """A short name for how a request ended, for the timing log."""
    if exc is None:
        return "ok"
    if isinstance(exc, urllib.error.HTTPError):
        return f"http{exc.code}"
    reason = getattr(exc, "reason", None)
    if isinstance(exc, TimeoutError) or isinstance(reason, TimeoutError) \
            or "timed out" in str(exc):
        return "timeout"
    if isinstance(exc, RuntimeError) and "answered HTML" in str(exc):
        return "html"
    return type(exc).__name__


def log_request(url: str, attempt: int, started: float,
                exc: Exception | None, size: int) -> None:
    if TIMING_LOG is None:
        return
    query = dict(urllib.parse.parse_qsl(urllib.parse.urlsplit(url).query))
    kind = ("count" if query.get("showNumPages") else
            f"page {query['page']}" if "page" in query else "other")
    line = json.dumps({"t": round(started, 1),
                       "s": round(time.time() - started, 2),
                       "pid": os.getpid(), "host": query.get("url", url[:80]),
                       "kind": kind, "try": attempt + 1,
                       "result": outcome(exc), "bytes": size})
    try:
        # One short line per append, so two harvests sharing the file do not
        # interleave inside a line.
        with TIMING_LOG.open("a", encoding="utf-8") as handle:
            handle.write(line + "\n")
    except OSError:
        pass  # timing is diagnostic; it must never fail a harvest


def fetch(url: str, *, timeout: int = TIMEOUT) -> str:
    last: Exception | None = None
    for attempt in range(RETRIES):
        started = time.time()
        try:
            request = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(request, timeout=timeout) as response:
                body = response.read().decode("utf-8", "replace")
            # CDX serves an "Internet Archive: Temporarily Offline" HTML page
            # under a 200 when its index is down. The row parser skips any line
            # without five fields, so that page reads as a host with no letters
            # and caches as a success -- the silent short read this whole
            # enumeration exists to avoid. Treat it as the outage it is.
            if body.lstrip()[:1] == "<":
                raise RuntimeError("CDX answered HTML, not an index "
                                   "(temporarily offline?)")
            log_request(url, attempt, started, None, len(body))
            return body
        except urllib.error.HTTPError as exc:
            log_request(url, attempt, started, exc, 0)
            last = exc
            # 429 and 5xx are worth waiting out; 400s are not.
            if exc.code not in (429, 500, 502, 503, 504):
                break
            time.sleep(8 * (attempt + 1))
        except Exception as exc:  # noqa: BLE001
            log_request(url, attempt, started, exc, 0)
            last = exc
            time.sleep(6 * (attempt + 1))
    raise RuntimeError(f"{type(last).__name__}: {str(last)[:100]}")


def cdx_rows(host: str, *, extra_filters: list[str] | None = None,
             date_from: str | None = None, date_to: str | None = None,
             page: int | None = None, page_size: int | None = None,
             match_type: str | None = "domain") -> list[dict]:
    """Enumerate one host's letter-shaped captures.

    ``match_type`` is ``None`` for the path-keyed sites of the 2000s, where the
    member lived at ``house.gov/<name>/`` and the target is a path prefix
    rather than a host -- pass ``"house.gov/<name>/*"`` as ``host``. Do not
    pass a wildcard AND ``matchType=prefix``: together they return nothing,
    while either alone works, and the empty answer looks exactly like a host
    with no letters.
    """
    filters = ["statuscode:200", r"urlkey:.*letter.*",
               r"!urlkey:.*newsletter.*"] + (extra_filters or [])
    params = [("url", host),
              ("collapse", "urlkey"), ("limit", PER_HOST_CAP),
              ("showResumeKey", "true"),
              ("fl", "original,timestamp,mimetype,length,digest")]
    if match_type:
        params.insert(1, ("matchType", match_type))
    if date_from:
        params.append(("from", date_from))
    if date_to:
        params.append(("to", date_to))
    if page is not None:
        params.append(("page", page))
    if page_size is not None:
        params.append(("pageSize", page_size))
    query = urllib.parse.urlencode(
        params + [("filter", f) for f in filters])

    body = fetch(f"{CDX}?{query}")
    out = []
    truncated = False
    lines = body.splitlines()
    for index, line in enumerate(lines):
        parts = line.split(" ")
        if len(parts) != 5:
            # The resume key arrives as a lone token after a blank line, and
            # its presence means the cap cut the result short.
            if line.strip() and index >= len(lines) - 2:
                truncated = True
            continue
        original, timestamp, mimetype, length, digest = parts
        out.append({"url": original, "timestamp": timestamp,
                    "mimetype": mimetype, "length": length, "digest": digest})
    if truncated:
        raise RuntimeError(
            f"hit the {PER_HOST_CAP:,}-row cap; this host needs partitioning")
    return out


def cdx_rows_paged(host: str, page_size: int = PAGE_SIZE,
                   pause: float = 0.4,
                   partial_path: Path | None = None,
                   page_retry_pause: float | None = None,
                   method: str = CACHE_METHOD,
                   end_of_host_retry_pause: float = 120.0) -> list[dict]:
    """Enumerate a host by walking CDX's own index pages.

    This is the right axis, and date ranges were the wrong one. CDX is sorted
    by URL key, and ``from``/``to`` filter *after* the scan, so narrowing the
    dates does not narrow the work. Measured on cole.house.gov, a host with 54
    letters::

        1996-1999    38.2s   0 rows
        2000-2003    31.0s   0 rows
        2004-2007   228.6s   FAILED
        2008-2011   197.4s   3 rows

    Even an empty window costs 38 seconds, so eight of them cost eight times
    one request and save nothing. Pages partition the index itself:
    ``pageSize=100`` turns wicker.senate.gov into 12 pages of about 7 seconds
    each — roughly 90 seconds for the host against 13 to 27 minutes by date.

    ``showNumPages`` must be asked WITHOUT ``fl``; with a field list it answers
    ``- - - - -``. It also ignores the filters and counts pages of the whole
    host, which is fine: the filters still apply to each page, and a page with
    no letters in it comes back empty and cheap.

    Collapsing happens within a page, so the same URL can appear on two pages.
    Results are keyed on the URL, which is also why this returns a DISTINCT
    count rather than a sum — see the note in the module docstring.

    ``page_retry_pause``, when given, replaces the default
    ``min(45, 5 * 2**attempt)`` backoff between a page's own retry attempts
    with a single fixed pause. Every normal caller leaves this ``None`` and
    gets the original schedule unchanged — this exists for the rare host
    that keeps hitting sustained 503/504 under the normal pacing (see
    ``build/harvest_committees.py``'s ``SLOW_HOST_PAGE_RETRY_PAUSE``): giving
    Wayback's CDX index several minutes between tries, rather than seconds,
    gives it more room to recover instead of adding to the load that is
    already throttling it.

    ``method`` tags the saved partial/cache entries, defaulting to this
    module's own ``CACHE_METHOD``. A caller enumerating a different pattern
    against a different cache directory (``build/harvest_ltr_supplement.py``)
    passes its own tag here instead of overwriting the module-level
    ``CACHE_METHOD`` global, which would leak into every other caller in the
    same process (#2039).

    ``end_of_host_retry_pause``: after every page has had its normal 3
    attempts, any page still failed gets one more try, following a pause
    this long (seconds). A page failing 3 (or 9, or 15) times in a row is
    not proof it can never be served -- evidence from two real hosts (PC,
    13 December 2026, #2022): ``rules.senate.gov``'s only page failed 9
    times running, a 60-second HTTP 504 each time, then answered clean 39
    seconds into a 10th try two minutes later; ``finance.senate.gov``'s
    page 2 took 15 attempts over 37 minutes the same way. A 60-second 504
    reads as "CDX didn't finish filtering in time on THIS request", not
    "this page can never come back" -- a few minutes' real rest, not
    another few seconds of exponential backoff, is what let both of those
    through. Set to 0 to disable (every normal caller leaves this at its
    default).

    The ``showNumPages`` count query itself gets the same 3-attempt retry
    as a page, with ``page_retry_pause`` applying to it too -- found
    15 December 2026 against ``hsgac.senate.gov``: a single ``Connection
    refused`` on this one request, asked before any page loop starts,
    previously failed the whole host with nothing retried at all. A
    malformed response (not a number -- Wayback's own "Temporarily
    Offline" page, seen elsewhere in this project, is text, not JSON)
    counts as a failure here too, since it is the same kind of transient
    answer a page would otherwise get retried for.
    """
    count_query = urllib.parse.urlencode(
        [("url", host), ("matchType", "domain"), ("collapse", "urlkey"),
         ("showNumPages", "true"), ("pageSize", page_size)]
        + [("filter", f) for f in ("statuscode:200", r"urlkey:.*letter.*",
                                   r"!urlkey:.*newsletter.*")])
    pages = None
    count_failure: Exception | None = None
    count_text: str | None = None
    for attempt in range(3):
        try:
            count_text = fetch(f"{CDX}?{count_query}", timeout=120).strip()
            pages = int(count_text)
            break
        except Exception as exc:  # noqa: BLE001
            count_failure = exc
            time.sleep(page_retry_pause if page_retry_pause is not None
                      else min(45, 5 * (2 ** attempt)))
    if pages is None:
        if isinstance(count_failure, ValueError):
            raise RuntimeError(f"showNumPages answered {(count_text or '')[:40]!r}") from None
        raise RuntimeError(f"showNumPages failed after 3 attempts: {count_failure}") from count_failure

    # PAGES ARE KEPT AS THEY ARRIVE. Under throttling a five-page host would
    # get four pages, lose the fifth, and on the next pass start again from
    # page 0 -- so a site was only ever finished by a pass lucky enough to
    # get every page in one go, and the biggest sites, which have the most
    # pages, were the least likely to be. Each page that answers is saved to
    # ``partial_path`` and is not asked for again.
    done, started = load_partial(partial_path, host, pages, page_size, method)
    failed: list[int] = []
    first_failure: Exception | None = None
    in_a_row = 0
    for page in range(pages):
        if page in done:
            continue
        # A PAGE THAT FAILS FAILS THE HOST. An earlier version tolerated up to
        # a quarter of the pages failing and still wrote the host to cache as
        # a success, which under throttling turned a rate limit into silent
        # data loss: www.warren.senate.gov cached 1,333 rows against the 6,427
        # it actually has, and www.blumenthal.senate.gov cached zero, both
        # recorded as complete with no error.
        #
        # That is the exact fault this whole enumeration exists to avoid, so
        # the host is retried a few times and then given up on loudly. A host
        # marked failed is re-queried on the next run; a host silently short
        # is wrong for ever. What the page cache changes is only what the
        # re-query has to ask for. The host still fails whole.
        last: Exception | None = None
        for attempt in range(3):
            try:
                rows = cdx_rows(host, page=page, page_size=page_size)
                break
            except Exception as exc:  # noqa: BLE001
                last = exc
                time.sleep(page_retry_pause if page_retry_pause is not None
                          else min(45, 5 * (2 ** attempt)))
        else:
            failed.append(page)
            if first_failure is None:
                first_failure = last
            in_a_row += 1
            # One bad page carries on to the rest, since they are worth
            # keeping. Two in a row is the server pushing back, and asking for
            # more only feeds the throttle.
            if in_a_row >= 2:
                break
            continue
        in_a_row = 0
        done[page] = rows
        save_partial(partial_path, host, pages, page_size, started, done,
                    method)
        if pause:
            time.sleep(pause)

    # Two in a row above breaks out of the loop over ``range(pages)``
    # entirely, so any page after the break point was never asked for at
    # all -- not a success (not in ``done``), not a tracked failure (not in
    # ``failed``). Folding those in here means the end-of-host retry below
    # gives them the same fair second try as the pages that actually failed,
    # and the final union loop never reads ``done[page]`` for a page nobody
    # ever attempted (#2156).
    failed.extend(page for page in range(pages)
                  if page not in done and page not in failed)

    # One more try at the pages still failed, after a real rest, before
    # giving up on the host -- see end_of_host_retry_pause's docstring.
    # Cheap when it changes nothing: everything else is already saved, and
    # this only touches the pages that didn't come in on their own 3
    # attempts.
    if failed and end_of_host_retry_pause:
        time.sleep(end_of_host_retry_pause)
        still_failed: list[int] = []
        first_retry_failure: Exception | None = None
        for page in failed:
            last = None
            for attempt in range(3):
                try:
                    rows = cdx_rows(host, page=page, page_size=page_size)
                    break
                except Exception as exc:  # noqa: BLE001
                    last = exc
                    time.sleep(page_retry_pause if page_retry_pause is not None
                              else min(45, 5 * (2 ** attempt)))
            else:
                still_failed.append(page)
                if first_retry_failure is None:
                    first_retry_failure = last
                continue
            done[page] = rows
            save_partial(partial_path, host, pages, page_size, started, done,
                        method)
        if still_failed:
            first_failure = first_retry_failure
        failed = still_failed

    if failed:
        raise RuntimeError(
            f"page {failed[0]} of {pages} failed after 3 attempts "
            f"({len(done)} of {pages} pages kept): "
            f"{type(first_failure).__name__}")

    # Unioned in page order, so the result is the one a single uninterrupted
    # walk would have produced.
    seen: dict[str, dict] = {}
    for page in range(pages):
        for row in done[page]:
            seen.setdefault(row["url"], row)
    return list(seen.values())


# How long saved pages stay usable. CDX page boundaries are blocks of its
# index, so they hold while the index does; a host whose page count changes is
# started over at once, and anything older than this is started over anyway
# rather than trusted across an index rebuild nobody announced.
PARTIAL_MAX_AGE = 7 * 24 * 3600


def partial_path_for(cache_dir: Path, host: str) -> Path:
    return cache_dir / f"{host}.partial.json"


def load_partial(path: Path | None, host: str, pages: int, page_size: int,
                 method: str = CACHE_METHOD
                 ) -> tuple[dict[int, list[dict]], float]:
    """Pages saved by an earlier, unfinished walk of the same host.

    Empty unless the saved walk was of the same host, the same page count and
    page size, and the same cache method, and is recent. Anything else is
    discarded rather than mixed in. Returns the pages and when that walk
    began, which is now when there is nothing to carry on from.

    ``method`` defaults to this module's own ``CACHE_METHOD``; a caller
    enumerating under a different pattern (``build/harvest_ltr_supplement.py``)
    passes its own tag explicitly instead of overwriting the module global,
    which would otherwise leak into every other caller sharing the same
    process (#2039).
    """
    now = time.time()
    if path is None:
        return {}, now
    saved = read_cache(path)
    if (not saved or saved.get("host") != host
            or saved.get("pages") != pages
            or saved.get("page_size") != page_size
            or saved.get("method") != method
            or now - saved.get("started", 0) > PARTIAL_MAX_AGE):
        return {}, now
    done = {int(k): v for k, v in saved.get("done", {}).items()
            if k.isdigit() and int(k) < pages and isinstance(v, list)}
    return done, saved["started"]


def save_partial(path: Path | None, host: str, pages: int, page_size: int,
                 started: float, done: dict[int, list[dict]],
                 method: str = CACHE_METHOD) -> None:
    if path is None:
        return
    write_cache(path, {"host": host, "pages": pages, "page_size": page_size,
                       "method": method, "started": started,
                       "done": {str(k): v for k, v in sorted(done.items())}})


def cdx_rows_partitioned(host: str, start: int = 1996,
                         end: int | None = None, span: int = 4) -> list[dict]:
    """The same query, split by date, unioned and de-duplicated.

    Some hosts cannot be enumerated in one request. ``wicker.senate.gov``
    truncates at the same 33,126 bytes every attempt — a response-size fault,
    not a transient one, so retrying the identical request can never help.
    ``carter.house.gov`` answers 504 just as reliably.

    What makes this worth doing carefully rather than just catching the error:
    **the truncated response does not always look like one.** Measured on
    wicker.senate.gov, the single request returns HTTP 200 with 136 rows while
    the same query split into five date ranges returns 181. A quarter of that
    host's letters were missing from a response a less careful client would
    have accepted as complete.

    Partitions are tried widest-first and split in half on failure, down to a
    single year, so an expensive host costs a few extra requests rather than a
    fixed large number.
    """
    end = end or date.today().year
    pending: list[tuple[int, int]] = []
    year = start
    while year <= end:
        pending.append((year, min(year + span - 1, end)))
        year += span

    seen: dict[str, dict] = {}
    failures: list[str] = []
    while pending:
        lo, hi = pending.pop(0)
        try:
            rows = cdx_rows(host, date_from=f"{lo}0101", date_to=f"{hi}1231")
        except Exception as exc:  # noqa: BLE001
            if lo == hi:
                failures.append(f"{lo}: {type(exc).__name__}")
                continue
            mid = lo + (hi - lo) // 2
            pending[:0] = [(lo, mid), (mid + 1, hi)]
            continue
        for row in rows:
            seen.setdefault(row["url"] + row["timestamp"], row)

    if failures and not seen:
        raise RuntimeError("every partition failed: " + "; ".join(failures[:4]))
    return list(seen.values())


def canonical(url: str) -> str:
    """One key per document, so variant renderings collapse to one letter.

    ``nocache`` joined the stripped list 16 December 2026 (#2586):
    hsgac.senate.gov's own CMS appends ``?nocache=<timestamp>`` to every
    document link, a cache-buster that changes on nearly every crawl with no
    effect on the document itself. Left in, it inflated 9,814 actual
    documents into 45,731 "distinct" rows -- 35,911 of them the same letter
    recaptured under a new nocache value -- and the resulting export tripped
    GitHub's 100 MB file-size limit. Stripping it collapses those back to one
    row per letter, same as ``download``/``inline``/``ref``/``utm_*`` already
    do for other sites' own cache-busting and tracking params.

    foreign.senate.gov (#2586) carries social/marketing tracking params on
    many of its PDF links -- Facebook's ``fbclid``, Google Analytics' ``_ga``
    and ``_gl``, Google Ads' ``gclid``, Instagram's ``igshid``, Mailchimp's
    ``mc_cid``/``mc_eid``, Oracle Eloqua's ``elq``/``elqTrackId``/
    ``elqCampaignId``/``elqaid``/``elqat``, and a bare ``source=`` -- each
    value unique per click or per campaign, so a letter shared on social
    media several times canonicalized to a several different keys and
    counted as that many separate candidates (18 distinct documents, 32
    extra rows, in that one host's 1,305-candidate export). Same class of
    bug as ``nocache`` on hsgac.senate.gov: strip it in the query, not after
    counting.
    """
    cleaned = re.sub(
        r"[?&](download|inline|ref|nocache|utm_\w+|fbclid|_g[al]|gclid|igshid"
        r"|mc_[ce]id|elq\w*|source)=[^&]*",
        "", url)
    cleaned = cleaned.rstrip("?&")
    # Scheme, port and www are not part of the document's identity.
    cleaned = re.sub(r"^https?://", "", cleaned)
    cleaned = re.sub(r"^www\.", "", cleaned)
    cleaned = re.sub(r":80(/|$)", r"\1", cleaned)
    cleaned = urllib.parse.unquote(cleaned)
    cleaned = DIGEST_PREFIX.sub("/", cleaned)
    cleaned = SUFFIX_NOISE.sub("", cleaned)
    return cleaned.rstrip("/").lower()


def letter_depth(url: str) -> int | None:
    """How many path segments sit after the one naming the letter.

    ``None`` when no segment contains the word at all, which can happen when
    it is only in the query string.
    """
    path = url.split("?", 1)[0]
    path = re.sub(r"^https?://[^/]*", "", path)
    segments = [s for s in path.split("/") if s]
    matches = [i for i, s in enumerate(segments) if "letter" in s.lower()]
    if not matches:
        return None
    return len(segments) - 1 - matches[-1]


def keep(row: dict, *, html_requires_pdf_path: bool = True) -> bool:
    """Is this capture the letter itself, not a page about it?

    ``html_requires_pdf_path=True`` (the default, and member-site harvest.py's
    only behaviour) keeps an HTML capture only when ``HTML_BUT_A_FILE``
    matches -- i.e. only the narrow case of a PDF served with the wrong
    content-type. That is right for member sites, where an HTML capture under
    a letter-shaped path is overwhelmingly a press release or a download
    wrapper (see HTML_BUT_A_FILE's docstring above: 20,338 of 89,891).

    Committee sites, especially pre-2018, often post the letter itself as a
    plain HTML page with no PDF at all -- there is no wrapper to recover it
    from. ``html_requires_pdf_path=False`` (build/harvest_committees.py) keeps
    any HTML capture that clears the SAME other filters an announcement would
    fail: NOT_A_DOCUMENT, TEMPLATE_URL, PAGINATION, PRESS_RELEASE (by path),
    SECTION_INDEX and the depth rule. It does not relax any of those -- a
    press release or a letters-section index page is rejected exactly as it
    is for member sites. What it adds back is the HTML page that simply IS
    the letter, text and all.
    """
    url = row["url"]
    if NOT_A_DOCUMENT.search(url) or TEMPLATE_URL.search(url):
        return False
    if PAGINATION.search(url):
        return False
    mime = (row.get("mimetype") or "").lower()
    if mime.startswith("text/html") and PRESS_RELEASE.search(url.split("?", 1)[0]):
        return False
    if SECTION_INDEX.search(url.split("?", 1)[0]):
        return False
    depth = letter_depth(url)
    if depth is None or depth > MAX_LETTER_DEPTH:
        return False
    mimetype = (row.get("mimetype") or "").lower()
    if mimetype.startswith("application/pdf"):
        return True
    if not mimetype.startswith("text/html"):
        return False
    if not html_requires_pdf_path:
        return True
    # See HTML_BUT_A_FILE. An HTML capture is kept only when its path says it
    # is really a file; otherwise it is an announcement or a download wrapper,
    # and neither of those is the letter.
    return bool(HTML_BUT_A_FILE.search(url.split("?", 1)[0]))


def write_cache(path: Path, payload: dict) -> None:
    """Write a cache entry atomically.

    These runs are killed on a timer, and a kill during write leaves a
    half-written file: foushee.house.gov was cached as 175 bytes of truncated
    JSON, which then raised JSONDecodeError on every later pass. Writing to a
    sibling and renaming makes the entry appear whole or not at all.
    """
    staged = path.with_suffix(f".tmp{os.getpid()}")
    staged.write_text(json.dumps(payload), encoding="utf-8")
    staged.replace(path)


def read_cache(path: Path) -> dict | None:
    """A cache entry, or None if it is missing or unreadable."""
    if not path.exists():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:  # noqa: BLE001 — a corrupt entry is simply not an entry
        return None


def harvest_host(member: dict, cache_dir: Path) -> dict:
    host = member["host"]
    cache_path = cache_dir / f"{host}.json"
    cached = read_cache(cache_path)
    if cached and "error" not in cached and cached.get("method") == CACHE_METHOD:
        return cached

    result: dict = {"host": host, "bioguide": member["bioguide"]}
    # ALWAYS PARTITIONED. This was a fallback for hosts that errored, until
    # wicker.senate.gov showed that the failure usually does not announce
    # itself. Five attempts at the same unpartitioned query returned, in
    # order: IncompleteRead at 33,126 bytes, then 136 rows, then 118, then
    # 149 — against 181 when the query was split by date. Four different
    # answers, all short, and only the first looked like a failure. One of
    # the short ones was cached as a success.
    #
    # 33 KB is a small response, so what times out is the INDEX SCAN, and
    # that cost tracks a host's total captures rather than its letter count.
    # Any heavily crawled site is exposed, which is every site here. So the
    # cheap path is not available: the only trustworthy enumeration is one
    # where each request scans a narrow enough window to finish.
    partial = partial_path_for(cache_dir, host)
    try:
        rows = cdx_rows_paged(host, partial_path=partial)
    except Exception as exc:  # noqa: BLE001
        result["error"] = str(exc)[:160]
        write_cache(cache_path, result)
        return result
    result["method"] = CACHE_METHOD
    result["page_size"] = PAGE_SIZE

    result["rows"] = rows
    write_cache(cache_path, result)
    # The finished entry is written first, so a kill between the two leaves
    # a stale partial beside a good entry, which is never read, rather than
    # a host with neither.
    partial.unlink(missing_ok=True)
    return result


ADDRESS_HOLDERS = Path(__file__).resolve().parents[1] / "data" / "address-holders.csv"


def load_holder_spans(path: Path = ADDRESS_HOLDERS) -> dict[str, list[tuple[str, str, str]]]:
    """host -> [(bioguide, held_from, held_to), ...], from
    data/address-holders.csv (build/address_holders.py), for
    ``resolve_bioguide()``. {} when the file does not exist yet (a fresh
    checkout before address_holders.py has run) -- every lookup then falls
    back to the roster bioguide, same as before this existed.
    """
    out: dict[str, list[tuple[str, str, str]]] = defaultdict(list)
    if not path.exists():
        return out
    with path.open(newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if r.get("address") and r.get("bioguide_id"):
                out[r["address"]].append(
                    (r["bioguide_id"], r.get("held_from") or "", r.get("held_to") or ""))
    return out


def resolve_bioguide(host: str, timestamp: str, fallback: str,
                      holders: dict[str, list[tuple[str, str, str]]]) -> str:
    """Who held ``host`` on the date a capture (CDX ``timestamp``,
    ``YYYYMMDDhhmmss``) was taken -- not whichever member's roster entry the
    harvest run happens to have been given for the host.

    #1797: a hostname reused by a later member (``gallagher.house.gov``,
    ``owens.house.gov`` and 81 others in ``data/address-holders.csv``) was
    stamping every record harvested from it with the CURRENT roster's
    bioguide, with no per-record date check -- so re-harvesting a host after
    its newer holder took office silently overwrote the bioguide on every
    record already cached for it, including captures from years before that
    member ever held the seat. This resolves it per capture instead, against
    the holder spans ``build/address_holders.py`` already derives from the
    rosters and Wayback lookups (the same table ``build_congress.py`` uses to
    place a letter by its own date, via ``address_holders.attribute()``).

    Falls back to ``fallback`` (the roster bioguide the caller was given) when
    the host has no holder history at all (not in the table -- e.g. a
    committee or caucus host, or a Congress outside 105-119) or the capture
    date fits no recorded window (a capture just outside the measured
    first/last capture bound, or a gap the rosters do not cover): in either
    case there is nothing more specific to go on, so this keeps the old
    behaviour rather than guessing. When a capture date falls inside more
    than one holder's window (the two spans that share the handover day a
    Congress convenes), the incoming holder wins, same tie-break as
    ``address_holders.attribute()``.
    """
    spans = holders.get(host)
    if not spans or not timestamp or len(timestamp) < 8:
        return fallback
    d = f"{timestamp[:4]}-{timestamp[4:6]}-{timestamp[6:8]}"
    matches = [(bid, start) for bid, start, end in spans if start <= d <= end]
    if not matches:
        return fallback
    return max(matches, key=lambda m: m[1])[0]


def clean(rows: list[dict]) -> list[dict]:
    """Reduce a host's raw CDX rows to one record per document.

    Runs on the way out of the cache, never on the way in, so that the next
    kind of junk discovered costs a re-filter rather than a re-harvest.
    """
    seen: dict[str, dict] = {}
    for row in rows:
        if not keep(row):
            continue
        key = canonical(row["url"])
        if not key:
            continue
        current = seen.get(key)
        if current is None:
            seen[key] = row
            continue
        # Prefer the PDF over its HTML download wrapper — it is the document
        # rather than a page about it — and then the earliest capture, which is
        # the one most likely to still render.
        row_is_pdf = row["mimetype"].startswith("application/pdf")
        cur_is_pdf = current["mimetype"].startswith("application/pdf")
        if (row_is_pdf and not cur_is_pdf) or (
                row_is_pdf == cur_is_pdf
                and row["timestamp"] < current["timestamp"]):
            seen[key] = row
    return [{"key": key, **row} for key, row in sorted(seen.items())]


def load_members(cache_dir: Path, refresh: bool = False) -> list[dict]:
    path = cache_dir / "legislators-current.json"
    if refresh or not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(fetch(ROSTER, timeout=120), encoding="utf-8")
    people = json.loads(path.read_text(encoding="utf-8"))

    members = []
    for person in people:
        term = person["terms"][-1]
        url = term.get("url") or ""
        host = re.sub(r"^https?://", "", url).split("/")[0].lower()
        if not host:
            continue
        name = person.get("name", {})
        years = [int(t["start"][:4]) for t in person.get("terms", [])
                 if (t.get("start") or "")[:4].isdigit()]
        members.append({
            # Everyone here is sitting, so the useful figure is when they
            # arrived. The last term's recorded end is its SCHEDULED end and
            # can be years in the future - Cantwell's reads 2031.
            "since": min(years) if years else None,
            "bioguide": (person.get("id", {}) or {}).get("bioguide", ""),
            "name": name.get("official_full")
                    or f"{name.get('first', '')} {name.get('last', '')}".strip(),
            "last": name.get("last", ""),
            "host": host,
            "url": url,
            "chamber": term.get("type", ""),
            "state": term.get("state", ""),
            "district": term.get("district"),
            "party": term.get("party", ""),
        })
    return members


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, default=root / "data" / "cdx-cache")
    parser.add_argument("--out", type=Path,
                        default=root / "data" / "letters-raw.jsonl")
    parser.add_argument("--members-out", type=Path,
                        default=root / "data" / "members.json")
    parser.add_argument("--members-in", type=Path,
                        help="harvest this roster instead of building one from "
                             "legislators-current.json; see build/backfill_roster.py. "
                             "Requires --members-out and --out to be given, so a "
                             "backfill cannot overwrite the explorer's own data.")
    parser.add_argument("--workers", type=int, default=3)
    parser.add_argument("--limit", type=int, default=0,
                        help="probe only the first N members")
    parser.add_argument("--no-timing", action="store_true",
                        help="do not append each request to "
                             "<cache>/requests.jsonl")
    parser.add_argument("--export-only", action="store_true",
                        help="re-filter the cache without touching the network")
    parser.add_argument("--resolved", type=Path,
                        default=root / "data" / "wrapper-resolved.jsonl",
                        help="letters recovered from download wrappers by "
                             "build/resolve_wrappers.py; merged in if present")
    args = parser.parse_args()

    args.cache.mkdir(parents=True, exist_ok=True)
    global TIMING_LOG
    TIMING_LOG = None if args.no_timing else args.cache / "requests.jsonl"
    if args.members_in:
        # The default --out and --members-out are what the explorer reads, and
        # this roster is not the explorer's. Refusing is cheaper than the
        # alternative: see the --limit note below for how that goes.
        defaults = {"members_out": root / "data" / "members.json",
                    "out": root / "data" / "letters-raw.jsonl"}
        clashing = [f"--{k.replace('_', '-')}" for k, v in defaults.items()
                    if getattr(args, k) == v]
        if clashing:
            parser.error("--members-in needs %s set to something other than the "
                         "explorer's own file" % " and ".join(clashing))
        members = json.loads(args.members_in.read_text(encoding="utf-8"))
    else:
        members = load_members(args.cache)
    # --limit bounds what is QUERIED, never what is exported. It used to slice
    # the member list itself, so a three-host trial run quietly rewrote the
    # dataset as three members and the explorer rebuilt around it.
    all_members = members
    if args.limit:
        members = members[: args.limit]
    args.members_out.write_text(json.dumps(members, ensure_ascii=False),
                                encoding="utf-8")
    print(f"{len(members)} members", file=sys.stderr)

    def needs_query(member: dict) -> bool:
        cached = read_cache(args.cache / f"{member['host']}.json")
        if cached is None:
            return True
        return "error" in cached or cached.get("method") != CACHE_METHOD

    todo = [] if args.export_only else [m for m in members if needs_query(m)]
    print(f"  {len(todo)} to query ({len(members) - len(todo)} cached)",
          file=sys.stderr)

    started = time.time()
    done = failed = 0
    with cf.ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures = {pool.submit(harvest_host, m, args.cache): m for m in todo}
        for future in cf.as_completed(futures):
            member = futures[future]
            try:
                result = future.result()
            except Exception as exc:  # noqa: BLE001
                result = {"host": member["host"], "error": str(exc)[:120]}
            done += 1
            if "error" in result:
                failed += 1
                print(f"  [{done}/{len(todo)}] {member['host']:<34} FAILED "
                      f"{result['error'][:54]}", file=sys.stderr, flush=True)
            else:
                kept = clean(result["rows"])
                print(f"  [{done}/{len(todo)}] {member['host']:<34} "
                      f"{len(kept):>6,} letters "
                      f"(of {len(result['rows']):,} rows)  "
                      f"{(time.time() - started) / 60:.0f}m",
                      file=sys.stderr, flush=True)

    # Letters recovered from the download wrappers keep() now rejects. Merged
    # here rather than appended afterwards so they go through the same
    # de-duplication as everything else: a wrapper whose target we already hold
    # under its own URL must not arrive twice.
    resolved: dict[str, list[dict]] = {}
    if args.resolved.exists():
        with args.resolved.open(encoding="utf-8") as handle:
            for line in handle:
                try:
                    row = json.loads(line)
                except Exception:  # noqa: BLE001
                    continue
                resolved.setdefault(row["host"], []).append(row)
        print(f"  {sum(len(v) for v in resolved.values()):,} recovered from "
              f"wrappers ({args.resolved.name})", file=sys.stderr)

    # #1797: each letter's bioguide is resolved against who actually held the
    # host on the date it was captured, not stamped from whichever roster
    # entry this export happened to be given for the whole host -- see
    # resolve_bioguide()'s docstring.
    holders = load_holder_spans()
    total = raw_total = recovered = 0
    with args.out.open("w", encoding="utf-8") as sink:
        for member in all_members:
            path = args.cache / f"{member['host']}.json"
            if not path.exists():
                continue
            cached = read_cache(path) or {}
            rows = cached.get("rows", [])
            raw_total += len(rows)
            letters = clean(rows)
            have = {letter["key"] for letter in letters}
            for row in resolved.get(member["host"], []):
                key = canonical(row["url"])
                if not key or key in have:
                    continue
                have.add(key)
                letters.append({"key": key, **row})
                recovered += 1
            letters.sort(key=lambda letter: letter["key"])
            for letter in letters:
                bioguide = resolve_bioguide(member["host"], letter.get("timestamp") or "",
                                            member["bioguide"], holders)
                sink.write(json.dumps(
                    {"bioguide": bioguide, "host": member["host"],
                     **letter}, ensure_ascii=False) + "\n")
                total += 1

    print(f"\nwrote {total:,} letters to {args.out} "
          f"(from {raw_total:,} raw rows, {recovered:,} of them recovered "
          f"from download wrappers)", file=sys.stderr)
    if failed:
        print(f"{failed} hosts failed; re-run to retry only those",
              file=sys.stderr)


if __name__ == "__main__":
    main()
