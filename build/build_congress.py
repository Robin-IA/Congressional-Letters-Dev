#!/usr/bin/env python3
"""Build one explorer per Congress (EXPLORERS.md step 7).

    python3 build/build_congress.py 110          # one Congress
    python3 build/build_congress.py 106-119      # a range
    python3 build/build_congress.py 106-119 --dry-run

For Congress N it writes a standalone explorer into
../explorers/Explorer-Congressional-Letters-N/ (index.html, app.js, index.json,
payload/), ready to become that repository's working copy.

Which letters (decided 2026-11-09): every letter whose date falls within N,
from 3 January of its first year to 3 January two years later, so each letter
appears in exactly one explorer. The date is the letter's own, then the PDF's,
then its first capture, the same order build_site.py uses.

Who gets each letter: address_holders.attribute(), at build time. Attributions
in address_holders.UNPUBLISHED (caucus) and "none" are left out, and so is a
letter credited to someone not on N's roster (EXPLORERS.md, open question:
former holders). Both are counted in index.json under "left_out". A
Republican Study Committee letter ("rsc_chair", #76) is published, credited
to the chair confirmed to hold the post on the letter's date, when that date
falls in one of data/rsc-chairs.csv's confirmed ranges; outside every
confirmed range it falls back to the ordinary, unpublished "caucus" case.

Every member of N's roster is listed, with zero letters where none were found,
so an explorer exists and is correct before its harvest is: rebuilding it after
the harvest is what seeds it.

The page itself is build_site.py's, unchanged except that it reads which
Congress it is from index.json["congress"] instead of saying "119th".

Thumbnails are not copied. The page shows "preview coming soon" for each
missing one; --copy-thumbs copies the ones already rendered into the
explorer's thumbs/.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import shutil
import subprocess
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "build"))
import address_holders as ah  # noqa: E402
import committees  # noqa: E402
import last_updated  # noqa: E402
import letter_text  # noqa: E402
import build_site  # noqa: E402
import layout  # noqa: E402

ROSTERS = ROOT / "data" / "rosters"
PARSED = [ROOT / "data" / "letters-parsed.jsonl",
          ROOT / "data" / "letters-119-departed-parsed.jsonl",
          # Letters that are not PDFs, read by hand and filed (#1330: the 105th
          # Congress's HTML letters; #242: a Word letter). Tracked, unlike the
          # harvests: each row was written from a page read in full. The page
          # shows them as text cards (build_site.py "excerpt").
          ROOT / "data" / "letters-nonpdf.jsonl"]
PARSED_GLOB = "harvest/letters/letters-parsed-*.jsonl"
PDF_DATES = ROOT / "data" / "pdf-dates.jsonl"
THUMBS = ROOT / "thumbs"
# Congresses that hold only the hand-read letters of data/letters-nonpdf.jsonl,
# counting as unbuilt for every other letter. Empty since 19 November 2026:
# the 105th held only its hand-read letters (#1330, option B) until Robin chose
# option A (#1334), giving it every letter of 1997-98 and the address holdings.
HAND_ONLY: set[int] = set()
# Single definition (build/layout.py): where it goes, by --layout.
# Reassigned in main() once args.layout is known; classic by default,
# matching today's behaviour exactly when the flag is not given.
LAYOUT = layout.for_scheme("classic")
OUT_ROOT = LAYOUT.root
# The page and script every explorer is stamped from: 119th/index.html and app.js
# in this checkout. They were read from a local-only branch, iac-119th, which no PR
# could reach; on 12 November they moved onto the main line so fixes go through review.


def ordinal(n: int) -> str:
    suffix = "th" if 10 <= n % 100 <= 20 else {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th")
    return f"{n}{suffix}"


def congress_of(day: str) -> int | None:
    """The Congress in session on an ISO date. Each begins 3 January."""
    if not day or len(day) < 4 or not day[:4].isdigit():
        return None
    year = int(day[:4])
    if day[5:10] and day[5:10] < "01-03":
        year -= 1
    return (year - 1787) // 2 if year >= 1789 else None


def bounds(n: int) -> tuple[str, str]:
    first = 2 * n + 1787
    return f"{first}-01-03", f"{first + 2}-01-03"


def human(day: str) -> str:
    y, m, d = day.split("-")
    months = ["January", "February", "March", "April", "May", "June", "July",
              "August", "September", "October", "November", "December"]
    return f"{months[int(m) - 1]} {int(d)}, {y}"


WAYBACK_LOOKUPS = ROOT / "harvest" / "wayback"
WAYBACK_PREFIX = "https://web.archive.org/web/"


def wayback_record(n: int) -> dict[str, dict]:
    """What the Wayback Machine holds of each member's website during N.

    From harvest/wayback/congress<N>-wayback.csv, the home-page lookup made
    for every member before any letter was searched for. The page shows it
    for a member with no letters, so it says the site was looked at and how
    often it was archived, rather than leaving a blank.

    ``days`` is how many days the site was captured inside N's dates; 0 means
    the lookup found nothing in the window. A member with no row, or no
    website in the roster, gets no record, and the page says only that no
    letters were found.
    """
    path = WAYBACK_LOOKUPS / f"congress{n}-wayback.csv"
    if not path.exists():
        return {}
    out = {}
    with path.open(encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            if row.get("lookup") not in ("found", "none in window"):
                continue
            days = int(row.get("days_captured") or 0) if row["lookup"] == "found" else 0
            # The address measured, so the page names the site its count is
            # of (#112): with two addresses the kept row is often the second.
            rec = {"days": days}
            if (row.get("url") or "").strip():
                rec["site"] = row["url"].strip()
            # Into an href on the page: only a Wayback capture URL.
            for key, col in (("first", "wayback_first"), ("last", "wayback_last")):
                url = (row.get(col) or "").strip()
                if days and url.startswith(WAYBACK_PREFIX):
                    rec[key] = url
            # A member with two addresses in a Congress has a row for each.
            # Keep the one archived most, not whichever comes last: Akin
            # (108th) and Musgrave (110th) read as "never archived" because
            # their second address found nothing in the window.
            have = out.get(row["bioguide_id"])
            if have is None or days > have["days"]:
                out[row["bioguide_id"]] = rec
    return out


def site_addresses(url: str) -> list[str]:
    """The addresses a roster's website field names, as the harvests key them.

    A host (``pelosi.house.gov``), or for the shared hosts of the early
    Congresses the first path segment (``house.gov/hastert``,
    ``senate.gov/~stevens``). The field can hold several, separated by "|".
    """
    out = []
    for part in (url or "").split("|"):
        a = re.sub(r"^https?://", "", part.strip().lower())
        a = re.sub(r"^www\.", "", a).rstrip("/")
        if not a:
            continue
        host, _, path = a.partition("/")
        out.append(f"{host}/{path.split('/')[0]}"
                   if host in ("house.gov", "senate.gov") and path else host)
    return out


_SEARCHED: set[str] | None = None


def searched_addresses() -> set[str]:
    """Every address a letter harvest has actually queried.

    A site that was archived but never searched must not be described as
    searched: in the 106th that is 196 members, whose sites were paths on
    house.gov or senate.gov that no harvest covered (#79). Read from the
    harvest caches (not committed; present in the pipeline folder) and the
    original 119th harvest's roster. A cache that recorded an error does not
    count. With no caches at all, nothing counts as searched, and the page
    falls back to saying only that the site was archived.
    """
    global _SEARCHED
    if _SEARCHED is not None:
        return _SEARCHED
    found: set[str] = set()
    for folder in (ROOT / "harvest" / "letters" / "cache",
                   ROOT / "data" / "cdx-cache",
                   ROOT / "data" / "cdx-cache" / "paths"):
        for path in folder.glob("*.json"):
            try:
                cached = json.loads(path.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                continue
            if isinstance(cached, dict) and "error" not in cached:
                found.update(site_addresses(path.stem.replace("__", "/")))
    for roster in (ROOT / "data" / "members.json",
                   ROOT / "data" / "congress119-departed-queried.json"):
        if roster.exists():
            for m in json.loads(roster.read_text(encoding="utf-8")):
                found.update(site_addresses(m.get("host") or ""))
    _SEARCHED = found
    return found


_MEMBER_NOTES: dict[str, str] | None = None


def member_notes() -> dict[str, str]:
    """bioguide -> a short caveat shown under the member's name (#13: Jesse
    Jackson Jr.'s two websites and the campaign material deliberately left
    out). A small, consistent mechanism rather than a one-off -- read from
    data/member-notes.csv, which holds no other per-member data."""
    global _MEMBER_NOTES
    if _MEMBER_NOTES is None:
        _MEMBER_NOTES = {}
        path = ROOT / "data" / "member-notes.csv"
        if path.exists():
            with path.open(encoding="utf-8") as handle:
                for row in csv.DictReader(handle):
                    if row.get("bioguide_id") and row.get("note"):
                        _MEMBER_NOTES[row["bioguide_id"]] = row["note"]
    return _MEMBER_NOTES


_MEMBER_WIKIDATA: dict[str, str] | None = None


def member_wikidata() -> dict[str, str]:
    """bioguide -> Wikidata Q-id, from vocabulary/terms.csv's own
    wikidata_qid column (#1615). Sourced by georgiawebgurl, 4 December 2026:
    a single SPARQL query against Wikidata joining each member's Bioguide ID
    to property P1157 (US Congress Bio ID); 1,623 of 1,623 Bioguide IDs in
    terms.csv matched, each to exactly one item. Every match was checked
    against the item's Wikidata label and all agree, except Alfonse D'Amato
    -> Wikidata's "Al D'Amato" (confirmed correct, not an error); ten items
    carry only Wikidata's language-neutral `mul` label rather than an `en`
    one. Neither caveat affects this lookup, which only carries the Q-id."""
    global _MEMBER_WIKIDATA
    if _MEMBER_WIKIDATA is None:
        _MEMBER_WIKIDATA = {}
        path = ROOT / "vocabulary" / "terms.csv"
        if path.exists():
            with path.open(encoding="utf-8") as handle:
                for row in csv.DictReader(handle):
                    if row.get("kind") != "member":
                        continue
                    qid = (row.get("wikidata_qid") or "").strip()
                    term_id = row.get("term_id") or ""
                    bioguide = term_id.split("-", 1)[1] if "-" in term_id else ""
                    if bioguide and qid:
                        _MEMBER_WIKIDATA[bioguide] = qid
    return _MEMBER_WIKIDATA


_MEMBER_POST_STATUS: dict[str, dict] | None = None


def _post_status_title(row: dict) -> str:
    """The chip's tooltip: the dated range plus citation, so the claim is
    checkable without leaving the page (same spirit as the "Left office"
    chip's own `Term ended ...` tooltip)."""
    start, end = row.get("start_date") or "", row.get("end_date") or ""
    span = f"{start[:4]}–{end[:4] if end else 'present'}" if start else ""
    source = row.get("source") or ""
    return " · ".join(p for p in (span, source) if p)


def member_post_status() -> dict[str, dict]:
    """bioguide -> {"status", "detail", "source"} naming what happened to a
    member after they left Congress (#1785), fed by #1786's Wikidata sweep
    (data/member-post-congress-status.csv, merged 2026-12-07: columns
    bioguide,name,wikidata_qid,status,role,start_date,end_date,source,note;
    2,101 rows across 1,623 members; a member can have more than one row).

    Only the exceptional cases get a chip at all, per #1785's own scope
    decision -- an ordinary retirement with no further public role gets
    none, same spirit as the existing chips not over-labeling:

    - "died_in_office" -> chip status "died". Shown whenever present;
      takes priority over any other row for the same member (the most
      notable terminal fact).
    - "later_office" / "resigned_for_office" -> chip status "later", with
      `detail` the office name (role). These two source buckets differ
      only in *why* the member left (term simply ended vs. resigned to
      take the post) -- #1785 treats them the same for display, since
      both mean "went on to hold this office". When a member has more
      than one such row (305 members do, e.g. ambassador then judge),
      this picks the one with the latest start_date -- a recommendation
      (most-recent-known role), not a settled rule; Robin may prefer
      first-held, or "most senior" if that's ever rankable.
    - "retired" and "ambiguous" get no chip. #1786's own author flagged
      both as open questions for Robin, not settled here: whether
      "retired" should ever get its own displayed row, and how
      "ambiguous" rows (Wikidata data present but not trustworthy enough
      to assert) should surface, if at all. This function's default is to
      show nothing for either rather than guess.

    Returns {} if the CSV doesn't exist yet, same as member_notes()/
    member_wikidata() behave when their own source file is absent."""
    global _MEMBER_POST_STATUS
    if _MEMBER_POST_STATUS is None:
        _MEMBER_POST_STATUS = {}
        path = ROOT / "data" / "member-post-congress-status.csv"
        if path.exists():
            by_bioguide: dict[str, list[dict]] = {}
            with path.open(encoding="utf-8") as handle:
                for row in csv.DictReader(handle):
                    bioguide = (row.get("bioguide") or "").strip()
                    if bioguide and row.get("status") in (
                            "died_in_office", "later_office", "resigned_for_office"):
                        by_bioguide.setdefault(bioguide, []).append(row)
            for bioguide, rows in by_bioguide.items():
                died = [r for r in rows if r["status"] == "died_in_office"]
                if died:
                    chosen = died[0]
                    _MEMBER_POST_STATUS[bioguide] = {
                        "status": "died",
                        "detail": "",
                        "source": _post_status_title(chosen),
                    }
                    continue
                later = sorted(
                    (r for r in rows if r["status"] in ("later_office", "resigned_for_office")),
                    key=lambda r: r.get("start_date") or "")
                if later:
                    chosen = later[-1]
                    _MEMBER_POST_STATUS[bioguide] = {
                        "status": "later",
                        "detail": (chosen.get("role") or "").strip(),
                        "source": _post_status_title(chosen),
                    }
    return _MEMBER_POST_STATUS


def roster_members(n: int) -> list[dict]:
    """N's roster in the shape build_site.py reads members.json in."""
    path = ROSTERS / f"congress{n}-roster.csv"
    wayback = wayback_record(n)
    notes = member_notes()
    wikidata = member_wikidata()
    post_status = member_post_status()
    start, end = bounds(n)
    out = []
    with path.open(encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            url = (row.get("website_at_the_time") or "").strip()
            host = re.sub(r"^https?://", "", url).split("/")[0] if url else ""
            served = row.get("served_this_congress") or ""
            m = re.findall(r"\d{4}-\d{2}-\d{2}", served)
            left = m[-1] if m and m[-1] < end else None
            in_office = (row.get("years_in_office") or "").strip()
            years = re.findall(r"\b(1[89]\d\d|20\d\d)\b", in_office)
            # WHEN THEIR SERVICE ENDED, NOT "present". A member who served to
            # the end of N and did not return has no "left" (that is for
            # leaving during N), so the page called Sherrod Brown "1993-present"
            # in the 118th. "years_in_office" ends in the last year or in
            # "present", and only a sitting member gets the second.
            until = (int(years[-1]) if years and not in_office.endswith("present")
                     else None)
            name = row["name"].strip()
            out.append({
                "bioguide": row["bioguide_id"],
                "name": name,
                "last": name.split()[-1] if name else "",
                "chamber": "sen" if row["chamber"].lower().startswith("sen") else "rep",
                "state": row["state"],
                "district": int(row["district"]) if (row.get("district") or "").isdigit() else None,
                "party": row.get("party") or "",
                "since": int(years[0]) if years else None,
                **({"left": left} if left else {}),
                **({"until": until} if until else {}),
                "host": host,
                "url": url,
                **({"wayback": {
                    **wayback[row["bioguide_id"]],
                    "searched": any(a in searched_addresses()
                                    for a in site_addresses(url))}}
                   if row["bioguide_id"] in wayback else {}),
                **({"note": notes[row["bioguide_id"]]}
                   if row["bioguide_id"] in notes else {}),
                **({"wikidata": wikidata[row["bioguide_id"]]}
                   if row["bioguide_id"] in wikidata else {}),
                **({"postStatus": post_status[row["bioguide_id"]]["status"],
                    **({"postDetail": post_status[row["bioguide_id"]]["detail"]}
                       if post_status[row["bioguide_id"]]["detail"] else {}),
                    **({"postSource": post_status[row["bioguide_id"]]["source"]}
                       if post_status[row["bioguide_id"]]["source"] else {})}
                   if row["bioguide_id"] in post_status else {}),
            })
    # A member who served twice in one Congress appears twice; keep the first.
    seen, unique = set(), []
    for m in out:
        if m["bioguide"] not in seen:
            seen.add(m["bioguide"])
            unique.append(m)
    return unique


def pdf_dates() -> dict[str, str]:
    dates = {}
    if PDF_DATES.exists():
        for line in PDF_DATES.open(encoding="utf-8"):
            try:
                row = json.loads(line)
            except Exception:  # noqa: BLE001
                continue
            if row.get("digest") and row.get("date"):
                dates[row["digest"]] = row["date"]
    return dates


def all_postings():
    """Every parsed letter once, by key, from every harvest so far.

    This is deduplicated only by exact `key` (URL path) -- it still yields a
    separate record for every distinct posting of a file, including the same
    member's site re-serving the same bytes at a new address after a move
    (DEDUPLICATION.md #126/#139). Date logic that aggregates across *all*
    postings of a digest (build_site.earliest_captures,
    dates_from_siblings) reads from here, not from all_letters(), so
    collapsing a same-member duplicate there never hides a capture date this
    function would otherwise have seen.
    """
    seen = set()
    for path in [*PARSED, *sorted(ROOT.glob(PARSED_GLOB))]:
        if not path.exists():
            continue
        with path.open(encoding="utf-8") as handle:
            for line in handle:
                rec = json.loads(line)
                if rec["key"] in seen:
                    continue
                seen.add(rec["key"])
                yield rec


def all_letters():
    """Every LETTER once: all_postings(), collapsed to one record per
    (digest, bioguide) pair.

    DEDUPLICATION.md's rule (#126/#139): the same member's site re-serving
    the same file at a new address (a WordPress migration, a re-upload) is
    one letter, not two, even though each address is its own `key`. A digest
    posted by a *different* member is a shared, multi-author letter and must
    still appear once per member -- that case is unaffected, since the
    (digest, bioguide) pair differs.

    Among postings that collapse together, the first encountered survives
    (same tie-break all_postings() already used for exact-key duplicates):
    PARSED (the accumulated main corpus) is read before the harvest shards
    (PARSED_GLOB, sorted by name), so an already-filed posting is kept over
    a newly-harvested one at a different address for the same file.
    """
    seen_pairs = set()
    for rec in all_postings():
        pair = (rec.get("digest"), rec.get("bioguide"))
        if pair[0] and pair[1]:
            if pair in seen_pairs:
                continue
            seen_pairs.add(pair)
        yield rec


def letterhead_within_bound(head: str | None, bound: str | None) -> bool:
    """True when a letterhead date (source 1 of the dating order) is usable here.

    A letterhead reading later than the file's earliest capture anywhere has
    been misread or belongs to a different letter entirely -- the file
    existed by its capture, so it cannot be dated after it (the same #171/#652
    guard build_site._after applies to a single posting's own capture, bound
    here across every posting of the same file). Extracted from sort_letters()
    so the rule that makes the letterhead win -- "automate step 1" (#172) --
    has a test of its own, separate from the holder check that follows it.
    """
    return bool(head) and not (bound and head > bound)


def date_after_earliest_capture(own: str | None, own_capture: str | None, bound: str | None) -> bool:
    """True when a stored date (file name, PDF metadata, or this posting's own
    capture) falls after the file's earliest capture anywhere (#652, #171).

    This is the check that excludes the "52 late file-name dates" (#172): a
    file-name date recording when a letter was posted or re-uploaded, not
    when it was written, logically cannot postdate the file's own first
    appearance in the Wayback Machine. When it does, sort_letters() falls
    back to the capture bound instead of trusting the file name.
    """
    if not bound:
        return False
    if own:
        return own[:10] > bound
    return bool(own_capture) and own_capture > bound


def sort_letters(congresses: set[int]):
    """Each letter's Congress and holder, for the Congresses asked for."""
    idx = ah.index(ah.load())
    dates = pdf_dates()
    # Dates read from the letter by a person (vocabulary/letter-dates.csv,
    # #134). They decide the Congress and the holder, not only the date the
    # page shows: a scan posted at several addresses has a record for each,
    # and each was placed by its own capture until 14 November 2026, so one
    # letter dated 20 August 2020 sat in the 116th, 117th and 118th.
    hand = letter_text.dates_by_hand()
    # The date the letter prints on itself (#186): source 1 of the dating
    # order, read by rule for every letter with text. build_site.py shows it;
    # here it also decides the Congress and holder, as for hand dates (#161).
    letterheads = letter_text.letterhead_by_digest()
    # A byte-identical sibling's better date (build_site.dates_from_siblings,
    # #170), across every letter rather than one Congress at a time: the
    # sibling that carries the date is usually in another Congress, filed by
    # it, while this posting was filed by its capture. Applied here so the
    # posting is placed by the date it will show. The order is the one Robin
    # set on 14 November 2026: the letter's own date, then the file name (here
    # a sibling's), then the PDF's metadata, then the capture.
    # Both read every posting (all_postings()), not the one-per-member
    # all_letters(): a digest's earliest capture or its siblings' date can
    # live on the very posting that all_letters() now collapses away as a
    # same-member duplicate (#126/#139), and this aggregation must still see
    # it -- it is keyed by digest, not by which posting survives dedup.
    siblings = build_site.dates_from_siblings(
        json.dumps(r) for r in all_postings())
    # The earliest capture of each FILE, across all its postings (#652).
    earliest = build_site.earliest_captures(json.dumps(r) for r in all_postings())
    rank = build_site.PRECISION_RANK
    wanted_all = set(congresses)
    by_congress: dict[int, list] = {n: [] for n in congresses}
    flags: dict[int, Counter] = {n: Counter() for n in congresses}
    total = 0
    flags_bound = [0, 0]   # postings re-dated to the earliest capture; left alone (#652)
    reposts: list = []     # (congress, index, later holder) to check by text (#1249)
    rosters: dict[int, set] = {}

    def on_roster(n: int, bioguide: str, hand_read: bool = False) -> bool:
        # A hand-only Congress's roster exists, but for any other letter the
        # check answers as it did before that roster was written (#1330).
        if n in HAND_ONLY and not hand_read:
            return False
        if n not in rosters:
            try:
                rosters[n] = {m["bioguide"] for m in roster_members(n)}
            except Exception:  # noqa: BLE001 - a Congress with no roster file
                rosters[n] = set()
        return bioguide in rosters[n]

    for rec in all_letters():
        congresses = wanted_all
        total += 1
        read = hand.get(rec.get("digest") or "")
        if read:
            rec = {**rec, "date": read[0], "date_precision": read[1],
                   "date_best": read[0], "dated_by": "hand"}
        if rec.get("format"):
            # A letter read by hand from a page that is not a PDF (#1330): its
            # author was read from the letter, so it is credited to them, not
            # looked up by address. In the Congress of its date when they served
            # in it and that Congress is built; otherwise placed by its capture,
            # flagged posted later (Meehan's 1994 letter on his 1997 site).
            bid, cap = rec["bioguide"], (rec.get("first_seen") or "")[:10]
            n = congress_of(rec.get("date") or "")
            if n in congresses and on_roster(n, bid, True):
                att = "holder"
            else:
                n, att = congress_of(cap), "posted_later"
                rec = {**rec, "posted_later": cap}
            if n in congresses and on_roster(n, bid, True):
                flags[n][att] += 1
                by_congress[n].append((bid, att, rec))
            continue
        # Every other letter: the hand-only Congresses count as unbuilt, so
        # its placement is what it was before they had an explorer.
        congresses = wanted_all - HAND_ONLY
        bound = earliest.get(rec.get("digest") or "") or (rec.get("first_seen") or "")[:10]
        rec = {**rec, "earliest_capture": bound}
        head = None if read else letterheads.get(rec.get("digest") or "")
        if letterhead_within_bound(head, bound):
            # Only if someone held this address on that date. A letterhead
            # naming a date no holder could have written on -- a misread
            # year, a reposted old letter -- is not used, here or by
            # build_site.py ('letterhead_rejected'), so the letter keeps the
            # date it would otherwise have.
            a = ah.attribute(idx, rec["url"], head, rec.get("first_seen") or "")
            if a.attribution != "none" and on_roster(congress_of(head), a.bioguide_id):
                rec = {**rec, "date": head, "date_precision": "letterhead",
                       "date_best": head, "date_source": "letterhead"}
                read = (head, "letterhead")   # settled: skip the checks below
            else:
                rec = {**rec, "letterhead_rejected": True}
        if read:
            pass
        else:
            sib = siblings.get(rec.get("digest") or "")
            cap = bound
            # Never a date after this posting was already captured: the file
            # existed by then, so a later date is not its date. 1,163 such
            # promotions on 14 November 2026, up to nine years late -- mostly
            # siblings re-uploaded in one batch with the upload date in the name.
            if (sib and rank.get(sib[1], 4) < rank.get(rec.get("date_precision"), 4)
                    and (not cap or sib[0] <= cap)):
                rec = {**rec, "date": sib[0], "date_precision": sib[1],
                       "date_best": sib[0], "date_source": "sibling"}
        own = rec.get("date") or dates.get(rec.get("digest") or "")
        own_capture = (rec.get("first_seen") or "")[:10]
        if not read and date_after_earliest_capture(own, own_capture, bound):
            # Later than the file's earliest capture anywhere (#652): a date
            # from this posting's own capture, a re-upload folder, a file name
            # or the PDF. The earliest capture bounds it instead -- unless no
            # one held this address then (a member re-posting another's
            # letter), when the posting keeps its own capture as before.
            b = ah.attribute(idx, rec["url"], "", bound)
            if b.attribution != "none" and on_roster(congress_of(bound), b.bioguide_id):
                own = ""
                rec = {**rec, "date": None, "date_best": bound, "first_seen": bound,
                       "date_precision": "captured-by", "date_rejected": True,
                       "date_after_capture": True}
                flags_bound[0] += 1
            else:
                flags_bound[1] += 1
        a = ah.attribute(idx, rec["url"], own or "", rec.get("first_seen") or "")
        if own and not read and (a.attribution == "none"
                    or not on_roster(congress_of(own), a.bioguide_id)):
            # A date nobody holding the address could have written the
            # letter on. From the PDF's metadata it is a template's creation
            # date: Cotton's blinken_letter1.pdf says 2008, five years before
            # he entered Congress, first captured 2023. From the filename it
            # is a misread: "1.08.07.20 letter to doj" read as 2007-01-08,
            # "letter-zone-7-23.03.24" as 2003-07-23. Either way the capture
            # bounds it, so the letter is placed and shown by its capture,
            # as one with no date would be, and says so ("captured by").
            b = ah.attribute(idx, rec["url"], "", rec.get("first_seen") or "")
            if b.attribution != "none":
                own, a = "", b
                rec = {**rec, "date": None, "date_best": rec.get("first_seen"),
                       "date_precision": "captured-by", "date_rejected": True}
        placed_by = ""
        if own and read and (a.attribution == "none"
                             or not on_roster(congress_of(own), a.bioguide_id)
                             or congress_of(own) not in congresses):
            # A date read from the letter that is older than anyone's holding
            # of this address: another member's letter, or an older one,
            # posted later (#239, #1284). It keeps its own date, and the
            # posting is placed by its first capture, flagged posted_later
            # (Robin, 17 November 2026).
            # The same when the date's Congress has no explorer (a 1998
            # Government Reform letter Bonior posted in 2001): placed by its
            # capture rather than dropped.
            cap = ah._iso(rec.get("first_seen") or "")
            p = ah.place(idx, rec["url"], own, cap)
            if p.attribution != "posted_later" and congress_of(own) not in congresses:
                b = ah.attribute(idx, rec["url"], "", cap)
                if b.attribution not in ("none", "caucus"):
                    p = ah.Attribution(b.bioguide_id, "posted_later", b.by_capture)
            if p.attribution == "posted_later" and on_roster(congress_of(cap), p.bioguide_id):
                a, placed_by = p, cap
                rec = {**rec, "posted_later": cap}
        best = own or rec.get("date_best")
        n = congress_of(placed_by or best or "")
        if n not in congresses:
            continue
        flags[n][a.attribution] += 1
        if a.attribution in ("caucus", "rsc_chair") and ah.caucus_name(rec["url"]):
            # Published under the chair whose site hosts it, tagged with the
            # caucus (decided 2026-11-12). ``rsc_chair`` (#76) is the RSC's
            # own version of this: published under the chair confirmed to
            # hold the post on the letter's date, not whoever the subdomain
            # belongs to.
            rec = {**rec, "caucus": ah.caucus_name(rec["url"])}
        if a.attribution == "none" or a.attribution in ah.UNPUBLISHED:
            continue
        later = ah.later_holder(idx, rec["url"], best or "", rec.get("first_seen") or "", a)
        if later:
            reposts.append((n, len(by_congress[n]), later))
        by_congress[n].append((a.bioguide_id, a.attribution, rec))
    # A later holder's own letters, re-posted on the address they took over
    # (#1249): credited to them when the letter names them and not the member
    # its date gives. Only these few letters' texts are read.
    if reposts:
        want = {by_congress[n][i][2].get("digest") for n, i, _ in reposts}
        texts = {}
        for path in committees.TEXTS:
            if path.exists():
                with path.open(encoding="utf-8-sig") as fh:
                    for line in fh:
                        if '"digest"' not in line:
                            continue
                        try:
                            r = json.loads(line)
                        except ValueError:
                            continue
                        if r.get("digest") in want and len(r.get("text") or "") > len(texts.get(r["digest"], "")):
                            texts[r["digest"]] = r["text"]
        moved = 0
        for n, i, later in reposts:
            bid, _att, rec = by_congress[n][i]
            left = ah.left_before(idx, rec["url"], bid, rec.get("first_seen") or "")
            if ah.reposted_by(idx, texts.get(rec.get("digest"), ""), later, bid, left):
                by_congress[n][i] = (later, "earlier_office", rec)
                flags[n]["earlier_office"] += 1
                flags[n][_att] -= 1
                moved += 1
        print(f"  {moved:,} of {len(reposts):,} postings re-credited to the later holder who "
              f"re-posted them (#1249)", file=sys.stderr)
    print(f"  {flags_bound[0]:,} postings dated after their file's earliest capture "
          f"re-dated to it; {flags_bound[1]:,} left (no holder then) (#652)", file=sys.stderr)
    return by_congress, flags, total


def page_files(n: int, dest: Path, last_harvest: str | None = None) -> None:
    """index.html and app.js from the template, made to say which Congress."""
    def show(path):
        return (ROOT / path).read_text(encoding="utf-8")

    def swap(text, old, new, label):
        if text.count(old) != 1:
            raise SystemExit(f"template changed: {label} found {text.count(old)} times")
        return text.replace(old, new)

    ordn = ordinal(n)
    start, end = bounds(n)
    short = f"{ordn} Congress ({start[:4]}-{str(int(start[:4]) + 1)[2:]})"

    html = show("119th/index.html")
    html = swap(html, 'title="All Congresses">119th Congress (2025-26)</a>',
                f'title="All Congresses">{short}</a>', "crumb")
    html = html.replace('src="../app.js?v=', 'src="app.js?v=')
    # "All Congresses" goes back to the home page (build_hub.py). In the
    # classic layout that is a sibling repository, ../Explorer-Letters/; in
    # the platform layout the home page *is* the root, so it's just ../ --
    # the template's own default, needing no swap (layout.py).
    home = LAYOUT.home_link_from_congress()
    html = swap(html, 'class="home" href="../?view=topics"',
                f'class="home" href="{home}?view=topics"', "home link")
    html = swap(html, 'class="footer-home" href="../"',
                f'class="footer-home" href="{home}"', "footer home link")
    html = swap(html, 'class="resources" href="../resources.html"',
                f'class="resources" href="{home}resources.html"', "resources link")
    html = swap(html, 'class="crumb" href="../"',
                f'class="crumb" href="{home}"', "crumb link")
    html = swap(html, 'class="brand title" href="../"',
                f'class="brand title" href="{home}"', "title link")
    # The 119th's name for itself. Each Congress's own label already says
    # which years it covers, so the per-Congress page drops "(2007-present)".
    html = swap(html, "<title>Letters from Congress (2007-present) ·",
                "<title>Letters from Congress ·", "head title")
    html = swap(html, "<span>Letters from Congress (2007-present)</span>",
                "<span>Letters from Congress</span>", "masthead")
    html = last_updated.stamp(html, label="119th/index.html", last_harvest=last_harvest)
    (dest / "index.html").write_text(html, encoding="utf-8")

    js = show("app.js")
    js = swap(js, "el('h1', { class: 'hero' }, '119th Congress (2025-26)'),",
              "el('h1', { class: 'hero' }, (INDEX.congress || {}).label || '119th Congress (2025-26)'),",
              "hero")
    js = swap(js, "el('p', { class: 'dates' }, 'January 3, 2025 – January 3, 2027'),",
              "el('p', { class: 'dates' }, (INDEX.congress || {}).dates || 'January 3, 2025 – January 3, 2027'),",
              "dates")
    js = swap(js, "      : '119th Congress (2025-26) · Letters",
              "      : `${(INDEX.congress || {}).label || '119th Congress (2025-26)'} · Letters",
              "title")
    js = swap(js, " · Letters from Congress (2007-present)';",
              " · Letters from Congress (2007-present)`;", "title close")
    js = swap(js, "const service = m => `${m.since}–${m.left ? m.left.slice(0, 4) : 'present'}`;",
              "const service = m => `${m.since}–${m.left ? m.left.slice(0, 4) : (m.until || 'present')}`;",
              "service years")
    if js.count("Letters from Congress (2007-present)") != 3:
        raise SystemExit("template changed: page-title suffix")
    js = js.replace("Letters from Congress (2007-present)", "Letters from Congress")
    (dest / "app.js").write_text(js, encoding="utf-8")


def build(n: int, letters: list, flags: Counter, args) -> dict:
    dest = LAYOUT.congress_dir(n)
    work = OUT_ROOT / ".work"
    work.mkdir(parents=True, exist_ok=True)
    members = roster_members(n)
    on_roster = {m["bioguide"] for m in members}

    kept, former = [], Counter()
    for bioguide, attribution, rec in letters:
        if bioguide not in on_roster:
            former[bioguide] += 1
            continue
        rec = dict(rec, bioguide=bioguide, attribution=attribution)
        kept.append(rec)

    start, end = bounds(n)
    summary = {"congress": n, "members": len(members), "letters": len(kept),
               "members_with_letters": len({r["bioguide"] for r in kept}),
               "former_holder_letters": sum(former.values()),
               "attributions": dict(flags)}
    if args.dry_run:
        return summary

    dest.mkdir(parents=True, exist_ok=True)
    (dest / "thumbs").mkdir(exist_ok=True)
    members_path = work / f"members-{n}.json"
    parsed_path = work / f"parsed-{n}.jsonl"
    members_path.write_text(json.dumps(members, ensure_ascii=False), encoding="utf-8")
    with parsed_path.open("w", encoding="utf-8") as sink:
        for rec in kept:
            sink.write(json.dumps(rec, ensure_ascii=False) + "\n")

    result = subprocess.run(
        [sys.executable, str(ROOT / "build" / "build_site.py"),
         "--parsed", str(parsed_path), "--members", str(members_path),
         "--out", str(dest), "--payload", str(dest / "payload"),
         "--thumbs", str(dest / "thumbs"), "--thumb-base", "thumbs/", "--force"],
        cwd=ROOT, capture_output=True, text=True)
    if result.returncode != 0:
        raise SystemExit(f"build_site.py failed for {n}:\n{result.stderr[-2000:]}")

    index_path = dest / "index.json"
    index = json.loads(index_path.read_text(encoding="utf-8"))
    ordn = ordinal(n)
    index["congress"] = {
        "number": n, "ordinal": ordn,
        "label": f"{ordn} Congress ({start[:4]}-{str(int(start[:4]) + 1)[2:]})",
        "start": start, "end": end,
        "dates": f"{human(start)} – {human(end)}",
    }
    index["attributions"] = dict(Counter(r["attribution"] for r in kept))
    index["left_out"] = {"former_holders": sum(former.values()),
                         **{k: v for k, v in flags.items()
                            if k == "none" or k in ah.UNPUBLISHED}}
    # The newest harvest date among this Congress's letters (#1519): when
    # build_site.py's "first_seen" -- the crawler's own capture, not the
    # letter's date -- was most recent. Kept in index.json so build_hub.py
    # can take the newest across every Congress for the home page's footer.
    harvested = [r["first_seen"] for r in kept if r.get("first_seen")]
    last_harvest = max(harvested) if harvested else None
    index["last_harvest"] = last_harvest
    index_path.write_text(json.dumps(index, ensure_ascii=False, separators=(",", ":")),
                          encoding="utf-8")
    page_files(n, dest, last_harvest)

    if args.copy_thumbs:
        (dest / "thumbs").mkdir(exist_ok=True)
        for rec in kept:
            src = THUMBS / f"{rec.get('digest')}.webp"
            if rec.get("digest") and src.exists():
                shutil.copy2(src, dest / "thumbs" / src.name)
    return summary


def main() -> None:
    global LAYOUT, OUT_ROOT
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("congresses", help="N or N-M, e.g. 110 or 106-119")
    parser.add_argument("--dry-run", action="store_true", help="count only, write nothing")
    parser.add_argument("--copy-thumbs", action="store_true",
                        help="copy already-rendered thumbnails into each explorer")
    parser.add_argument("--no-preflight", action="store_true",
                        help="skip the input-completeness check (for --dry-run counting only)")
    layout.add_argument(parser)
    args = parser.parse_args()
    LAYOUT = layout.for_scheme(args.layout)
    OUT_ROOT = LAYOUT.root
    if not args.dry_run and not args.no_preflight:
        LAYOUT.preflight(ROOT)
    a, _, b = args.congresses.partition("-")
    wanted = set(range(int(a), int(b or a) + 1))
    missing = [n for n in wanted if not (ROSTERS / f"congress{n}-roster.csv").exists()]
    if missing:
        raise SystemExit(f"no roster for {missing}; run build/congress_roster.py first")

    by_congress, flags, total = sort_letters(wanted)
    print(f"{total:,} letters read from every harvest so far", file=sys.stderr)
    print(f"{'Congress':<10}{'members':>8}{'with':>7}{'letters':>9}{'former':>8}",
          file=sys.stderr)
    for n in sorted(wanted):
        s = build(n, by_congress[n], flags[n], args)
        print(f"{ordinal(n):<10}{s['members']:>8}{s['members_with_letters']:>7}"
              f"{s['letters']:>9,}{s['former_holder_letters']:>8,}", file=sys.stderr)


if __name__ == "__main__":
    main()
