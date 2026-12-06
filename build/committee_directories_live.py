#!/usr/bin/env python3
"""The 119th Congress's committee websites, fetched live -- no Wayback (#23, piece C).

    python3 build/committee_directories_live.py   # -> data/rosters/committee-directory-119.tsv

``committee_directories.py`` reads the 106th-118th Congresses' committee
directories out of the Wayback Machine, one capture a quarter. For the 119th
-- the Congress that is still sitting right now -- Wayback adds nothing but
latency and rate-limit risk: the live pages ARE the current directory.  This
script fetches them directly instead:

* House: ``https://www.house.gov/committees`` (verified live 2026-12-05; this
  is the Drupal-era address, the same one ``committee_directories.py`` uses
  for 2011 onward, just without a trailing slash).
* Senate: ``https://www.senate.gov/committees/committees_home.htm``, which is
  still -- as it was historically -- a bare meta-refresh stub with no anchors
  of its own, retargeting to ``https://www.senate.gov/committees/index.htm``.
  The fix in ``committee_directories.py`` (PR #1698) for following that
  refresh applies live exactly as it does in Wayback replay, so this script
  reuses the same ``REFRESH_RE``/``A_RE`` check rather than re-solving it.

Caucuses have no equivalent live directory. The one current list this script's
author could find -- the Committee on House Administration's Congressional
Member Organization roster, a PDF at
``cha.house.gov/member-services/congressional-member-and-staff-organizations``
(currently a 128-page PDF dated 2026-10-26) -- names each caucus and its
sponsoring member, not a caucus website, and is not in a form ``parse()`` can
pull URLs out of. No other current, reliable, single source of caucus sites
turned up. So this script emits whatever caucus-looking links the committee
pages themselves happen to carry (``parse()``'s ``WORD_RE`` catches "caucus"
same as "committee"), and nothing more -- caucus coverage here is partial by
construction, not a bug to fix.

This reuses ``committee_directories.py``'s ``known_names()``, ``norm()``,
``site()``, ``parse()``, ``A_RE``, ``REFRESH_RE`` and ``WORD_RE`` as-is
(imported, not copied) -- they operate on arbitrary HTML/host strings and
don't care whether the HTML came from Wayback or a live fetch. Only the
fetching layer is new here.

**Inherited the chamber-collision bug, now fixed upstream (#23 piece A).**
``known_names()`` used to key by normalized committee name with no chamber
tag, so a House and Senate committee that share a short name (Appropriations,
Armed Services, Budget, Judiciary, Veterans' Affairs, the Select Committee
on/Permanent Select Committee on Intelligence) could get the wrong
``thomas_id``/canonical ``committee`` name -- confirmed live on an earlier
run of this script (Senate's "Appropriations" row got House's HSAP, etc.).
``known_names()`` is now keyed by ``(chamber, normalized name)`` and
``parse()`` takes the directory's own chamber to look itself up correctly
(falling back to "Joint" for joint committees), so this script's import of
both picks the fix up automatically.

There is exactly one "capture" for a live fetch -- today -- so every row's
``first_seen``/``last_seen``/``captures`` are today's date and ``1``, not an
observed range. The output schema otherwise matches
``committee-directory-<N>.tsv`` exactly, so ``committee_sites.py`` does not
need to know the difference.

Fetches one page at a time with a short pause between hosts; no shared rate
limit with Wayback to worry about (this never touches web.archive.org), but
still a slow, polite, single-threaded client. Stdlib only.
"""
from __future__ import annotations

import argparse
import csv
import html
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import committee_directories as cd  # noqa: E402  known_names(), norm(), site(), parse(), A_RE, REFRESH_RE

ROOT = cd.ROOT
OUT = cd.OUT
CONGRESS = 119

UA = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
                     "(KHTML, like Gecko) Chrome/120.0 Safari/537.36 "
                     "(+research: github.com/Robin-IA/congressional-member-letters)"}

SOURCES = [
    ("House", "https://www.house.gov/committees"),
    ("Senate", "https://www.senate.gov/committees/committees_home.htm"),
]


def get(url: str, pause: float, retries: int = 2) -> str:
    """One polite GET. Retries twice on a transient error, otherwise gives up
    on that page (the chamber not having a live directory this run is better
    reported as zero rows with a printed warning than a crash)."""
    for attempt in range(retries + 1):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
                return r.read().decode(r.headers.get_content_charset() or "utf-8", errors="replace")
        except (urllib.error.URLError, TimeoutError) as e:
            if attempt == retries:
                print(f"  ! giving up on {url}: {e}", file=sys.stderr)
                return ""
            time.sleep(pause)
    return ""


def fetch(url: str, pause: float) -> tuple[str, str]:
    """A live page, following one meta-refresh when the page is a bare
    redirect stub (no anchors of its own) -- ``committees_home.htm`` is still
    one of these live, same as it was in Wayback (#23, PR #1698)."""
    page = get(url, pause)
    time.sleep(pause)
    if cd.A_RE.search(page):
        return url, page
    m = cd.REFRESH_RE.search(page)
    if not m:
        return url, page
    target = urllib.parse.urljoin(url, html.unescape(m.group(1)))
    return target, get(target, pause)


def src_of(url: str) -> str:
    """The host+path string parse()/site() expect, matching the style
    committee_directories.py's own SOURCES use."""
    p = urllib.parse.urlparse(url)
    return f"{p.netloc}{p.path}"


def run(pause: float) -> None:
    names = cd.known_names(CONGRESS)
    today = date.today().strftime("%Y%m%d")
    seen: dict[tuple, str] = {}
    for chamber, url in SOURCES:
        real_url, page = fetch(url, pause)
        time.sleep(pause)
        rows = cd.parse(src_of(real_url), page, names, chamber)
        print(f"{CONGRESS}th {chamber} {url}"
              f"{' -> ' + real_url if real_url != url else ''}: {len(rows)} committee links", flush=True)
        for text, link, tid, cname in rows:
            seen[(chamber, tid, cname, text, link)] = today

    OUT.mkdir(parents=True, exist_ok=True)
    out = OUT / f"committee-directory-{CONGRESS}.tsv"
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(["listed_in", "thomas_id", "committee", "name_listed", "url", "first_seen", "last_seen", "captures"])
        for (ch, tid, cname, text, link), ts in sorted(seen.items()):
            w.writerow([ch, tid, cname, text, link, ts, ts, 1])
    print(f"{CONGRESS}th: {len(seen)} listed committee links -> {out}", flush=True)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--pause", type=float, default=2.0, help="seconds between live requests (default 2)")
    a = ap.parse_args()
    run(a.pause)


if __name__ == "__main__":
    main()
