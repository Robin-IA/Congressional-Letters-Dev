#!/usr/bin/env python3
"""Weekly gap analysis: the live site is where this looks first, not CDX.

``build/monthly_reharvest.py`` (#1607) does a full per-host CDX domain scan
every run, because CDX can't cheaply answer "what changed since date X" (its
``showNumPages`` ignores ``from``/``to`` in domain-match mode). That's the
right tool for an occasional deep reconciliation, but it's the wrong default
for a routine check: the cost and the error rate (measured at 60-70% 503/504
on the biggest hosts) are the same every single run, whether or not anything
actually changed.

This does the opposite order. For each member:

1. Fetch the live site's home page (not Wayback), follow linked pages that
   look like a letters/press/news listing, and then -- this is the hop a
   first version of this script skipped, and it mattered -- open each of
   that listing's recent individual article pages too. Confirmed directly
   on a real site: Blumenthal's "Demands Trump U.S. Attorney Preserve
   Records" links two real letter PDFs, but neither the listing page nor
   that release's own URL slug says "letter" anywhere. A press release's
   title tells you what the senator is doing, not what's attached, so
   there is no cheaper way to find the PDF than opening the article. Capped
   at ``MAX_ARTICLES_PER_LISTING`` per listing page, since a weekly check
   only needs recent items, not a full backfill (that's #1607's job).
2. Filter to letter-shaped URLs with the SAME call ``harvest.py``'s own CDX
   pass makes (``harvest.keep()``/``letter_depth``), so a document isn't
   "a letter" by one standard here and another standard there.
3. Drop anything already known: ``(host, key)`` already in
   ``data/letters-raw.jsonl``, or its digest already in
   ``letters-discarded/letters.csv`` -- the same two places #1607 already
   checks, so this is not a second source of truth about what we hold.
4. For each surviving candidate, ONE single-URL CDX lookup (cheap: a single
   urlkey, not the expensive domain-wide scan -- measured at well under a
   second) decides what happens next:
     - CDX already has it -> adopt its earliest capture directly (the same
       preference ``harvest.clean()`` uses: PDF over wrapper, earliest over
       later). Nothing is written to Wayback.
     - CDX has nothing -> this URL genuinely needs a fresh capture. Queued
       for Save Page Now, reusing ``trigger_wayback_captures.py``'s own
       submission functions -- gated behind ``--submit-captures`` (default:
       list only), since that script's own caution about not throttling SPN
       applies here too.

A capture's date (CDX's ``timestamp``, same number as the WARC-derived
response's ``x-archive-orig-date``) says only when Wayback harvested a
document -- never when the letter itself was written or posted. That is
what ``Last-Modified`` is for, when the origin server sent one, and it is a
dating-pipeline question, not this script's.

Known limitation: this only sees what's live on the site RIGHT NOW. A
letter posted and removed between two checks, before Wayback ever captured
it, is invisible here -- only a full CDX scan (#1607) has any chance at
that. Accepted for a weekly cadence; #1607 stays available as an
occasional deeper pass.

    python3 build/live_site_check.py --members-in data/members-1573-worklist.json
"""

from __future__ import annotations

import argparse
import csv
import datetime
import html.parser
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import harvest  # noqa: E402
import trigger_wayback_captures as spn  # noqa: E402

UA = {"User-Agent": "congressional-member-letters-research (contact via GitHub Robin-IA)"}
CDX = "https://web.archive.org/cdx/search/cdx"

# Pages worth following one hop from the home page: a listing is usually
# linked by a word like this, not found by guessing a path that may not
# exist on every site's own CMS.
LISTING_HINT = re.compile(
    r"letters?|press[-_]?releases?|news(?:room)?|media|statements?",
    re.IGNORECASE)

MAX_FOLLOWED_LINKS = 8
MAX_ARTICLES_PER_LISTING = 10


class LinkCollector(html.parser.HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.hrefs: list[str] = []

    def handle_starttag(self, tag, attrs):
        if tag != "a":
            return
        for name, value in attrs:
            if name == "href" and value:
                self.hrefs.append(value)


def fetch_page(url: str, timeout: int = 30) -> str | None:
    try:
        request = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return response.read().decode("utf-8", "replace")
    except Exception:  # noqa: BLE001 -- a page that won't load yields no links
        return None


def links_on(url: str) -> list[str]:
    body = fetch_page(url)
    if body is None:
        return []
    collector = LinkCollector()
    try:
        collector.feed(body)
    except Exception:  # noqa: BLE001 -- malformed HTML is not fatal
        pass
    return [urllib.parse.urljoin(url, href) for href in collector.hrefs]


def same_host(url: str, host: str) -> bool:
    return urllib.parse.urlparse(url).netloc.lower().lstrip("www.") == host.lower().lstrip("www.")


def is_pdf(url: str) -> bool:
    return url.lower().split("?", 1)[0].endswith(".pdf")


def discover_live_pdfs(base_url: str, host: str) -> set[str]:
    """Same-host PDF links from the home page, its listing pages, and each
    listing's own recent articles -- a letter's PDF usually lives on the
    article page, not the listing or the home page."""
    home_links = links_on(base_url)
    pdfs = {link for link in home_links if same_host(link, host) and is_pdf(link)}
    seen_pages = {base_url}

    listing_pages = [link for link in home_links
                     if same_host(link, host) and not is_pdf(link)
                     and LISTING_HINT.search(link)]
    for listing in listing_pages[:MAX_FOLLOWED_LINKS]:
        if listing in seen_pages:
            continue
        seen_pages.add(listing)
        listing_links = links_on(listing)
        pdfs.update(link for link in listing_links
                   if same_host(link, host) and is_pdf(link))

        articles = [link for link in listing_links
                   if same_host(link, host) and not is_pdf(link)
                   and link not in seen_pages and link not in home_links]
        for article in articles[:MAX_ARTICLES_PER_LISTING]:
            seen_pages.add(article)
            pdfs.update(link for link in links_on(article)
                       if same_host(link, host) and is_pdf(link))
    return pdfs


def looks_like_letter(url: str) -> bool:
    if "newsletter" in url.lower():
        return False
    return harvest.keep({"url": url, "mimetype": "application/pdf"})


def cdx_captures_of(url: str, timeout: int = 30) -> list[dict]:
    """Every capture of one exact URL. A single urlkey: cheap, no paging."""
    query = urllib.parse.urlencode(
        [("url", url), ("output", "json"),
         ("fl", "timestamp,original,mimetype,statuscode,digest,length")])
    request = urllib.request.Request(f"{CDX}?{query}", headers=UA)
    with urllib.request.urlopen(request, timeout=timeout) as response:
        body = response.read().decode("utf-8", "replace")
    rows = json.loads(body) if body.strip() else []
    if not rows:
        return []
    header, *data = rows
    return [dict(zip(header, row)) for row in data if row[header.index("statuscode")] == "200"]


def load_known(raw_path: Path, discarded_path: Path) -> tuple[set, set]:
    known_keys: set[tuple[str, str]] = set()
    if raw_path.exists():
        with raw_path.open(encoding="utf-8") as handle:
            for line in handle:
                row = json.loads(line)
                known_keys.add((row["host"], row["key"]))
    discarded: set[str] = set()
    if discarded_path.exists():
        with discarded_path.open(encoding="utf-8", newline="") as handle:
            discarded = {row["digest"] for row in csv.DictReader(handle)}
    return known_keys, discarded


def load_checkpoints(path: Path) -> dict:
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def save_checkpoints(path: Path, data: dict) -> None:
    staged = path.with_suffix(f".tmp{__import__('os').getpid()}")
    staged.write_text(json.dumps(data, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    staged.replace(path)


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    today = datetime.date.today().isoformat()
    week = today

    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--members-in", type=Path, required=True)
    parser.add_argument("--checkpoints", type=Path,
                        default=root / "data" / "harvest-checkpoints.json")
    parser.add_argument("--known", type=Path, default=root / "data" / "letters-raw.jsonl")
    parser.add_argument("--discarded", type=Path,
                        default=root / "letters-discarded" / "letters.csv")
    parser.add_argument("--candidates-out", type=Path,
                        default=root / "harvest" / "letters" / f"live-check-{week}-candidates.jsonl")
    parser.add_argument("--needs-capture-out", type=Path,
                        default=root / "harvest" / "letters" / f"live-check-{week}-needs-capture.jsonl")
    parser.add_argument("--submit-captures", action="store_true",
                        help="actually submit needs-capture URLs to Save Page Now "
                             "(default: list only, submit nothing)")
    parser.add_argument("--pause", type=float, default=18.0,
                        help="seconds between SPN submissions, see trigger_wayback_captures.py")
    parser.add_argument("--limit", type=int, default=0)
    parser.add_argument("--max-articles", type=int, default=MAX_ARTICLES_PER_LISTING,
                        help="recent articles opened per listing page (default "
                             f"{MAX_ARTICLES_PER_LISTING}, enough for a steady "
                             "weekly cadence; raise it for a one-off run covering "
                             "several weeks of backlog on an active site)")
    args = parser.parse_args()
    globals()["MAX_ARTICLES_PER_LISTING"] = args.max_articles

    args.candidates_out.parent.mkdir(parents=True, exist_ok=True)

    members = json.loads(args.members_in.read_text(encoding="utf-8"))
    if args.limit:
        members = members[: args.limit]
    print(f"{len(members)} members", file=sys.stderr)

    checkpoints = load_checkpoints(args.checkpoints)
    known_keys, discarded_digests = load_known(args.known, args.discarded)
    credentials = spn.load_credentials() if args.submit_captures else None

    adopted = needs_capture = 0
    with args.candidates_out.open("w", encoding="utf-8") as sink, \
         args.needs_capture_out.open("w", encoding="utf-8") as needs_sink:
        for done, member in enumerate(members, start=1):
            host = member["host"]
            base_url = member.get("url") or f"https://{host}"
            try:
                live_pdfs = discover_live_pdfs(base_url, host)
            except Exception as exc:  # noqa: BLE001
                print(f"  [{done}/{len(members)}] {host:<34} FAILED {exc!r}",
                      file=sys.stderr, flush=True)
                continue

            candidates = [url for url in live_pdfs if looks_like_letter(url)]
            new = [url for url in candidates
                  if (host, harvest.canonical(url)) not in known_keys]

            found_here = 0
            for url in new:
                try:
                    captures = cdx_captures_of(url)
                except Exception as exc:  # noqa: BLE001
                    print(f"    CDX lookup failed for {url}: {exc!r}", file=sys.stderr)
                    continue
                key = harvest.canonical(url)
                if captures:
                    earliest = min(captures, key=lambda c: c["timestamp"])
                    if earliest["digest"] in discarded_digests:
                        continue
                    found_here += 1
                    adopted += 1
                    sink.write(json.dumps(
                        {"bioguide": member["bioguide"], "host": host, "key": key,
                         "url": earliest["original"], "timestamp": earliest["timestamp"],
                         "mimetype": earliest["mimetype"], "length": earliest["length"],
                         "digest": earliest["digest"], "found_via": "live-site",
                         "found_run": week}, ensure_ascii=False) + "\n")
                else:
                    found_here += 1
                    needs_capture += 1
                    needs_sink.write(json.dumps(
                        {"bioguide": member["bioguide"], "host": host, "key": key,
                         "url": url, "found_run": week}, ensure_ascii=False) + "\n")
                    if args.submit_captures:
                        if credentials:
                            ok, detail = spn.submit_authenticated(url, *credentials)
                        else:
                            ok, detail = spn.submit_unauthenticated(url)
                        print(f"    submitted {url}: {'ok' if ok else 'FAILED'} {detail}",
                              file=sys.stderr)
                        time.sleep(args.pause)

            entry = checkpoints.setdefault(host, {})
            entry["live_last_run"] = today
            if found_here:
                entry["live_last_found"] = today
            print(f"  [{done}/{len(members)}] {host:<34} "
                  f"{len(live_pdfs)} live PDFs, {len(candidates)} letter-shaped, "
                  f"{found_here} new", file=sys.stderr, flush=True)

    save_checkpoints(args.checkpoints, checkpoints)
    print(f"\n{adopted} already-archived candidates written to {args.candidates_out}, "
          f"{needs_capture} need a fresh capture, written to {args.needs_capture_out}"
          f"{' and submitted to SPN' if args.submit_captures else ' (not submitted: pass --submit-captures)'}",
          file=sys.stderr)


if __name__ == "__main__":
    main()
