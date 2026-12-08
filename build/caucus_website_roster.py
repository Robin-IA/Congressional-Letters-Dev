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
DROP_NAMES = {
    "225-4876", "Vice Chairs:", "225-3452", "225-4865", "225-5076",
    # 115th-Congress-specific CMO-PDF (115.pdf) extraction artifacts found
    # while computing #1739's 115th-Congress remaining count: a caucus row's
    # real name was lost and an officer's own name leaked into the `caucus`
    # column instead (confirmed by inspecting the surrounding rows -- each
    # sits between two unrelated, alphabetically-ordered real caucus names,
    # e.g. "Congressional Coastal Communities Caucus" / "Congressional Coast
    # Guard Caucus" around "Frank LoBiondo"). Unlike the single-letter-prefix
    # and phone-number-glued-onto-name bugs below, there is no recoverable
    # clean caucus name to fix these onto from the CSV alone, so (per this
    # script's own policy of not editing caucus-officers.csv itself) they are
    # dropped from the search list rather than guessed at or searched as if
    # they were real caucus names.
    "Rep.Marc Veasey", "Diane Black", "Frank LoBiondo", "Jackie Speier",
    # 114th-Congress-specific CMO-PDF (114.pdf) extraction artifacts found
    # while computing #1739's 114th-Congress remaining count: a Wingdings
    # bullet glyph (U+F0B7) followed by a staff contact's own name, with no
    # recoverable caucus name anywhere in the row or its CSV neighbors (the
    # surrounding rows are unrelated, already-complete caucuses) -- same
    # policy as the unrecoverable 115th drops above: dropped rather than
    # guessed at.
    " Lydia Griggsby", " Reed Linsk",
    # 113th-Congress-specific CMO-PDF (113.pdf) extraction artifacts found while
    # computing #1739's 113th-Congress remaining count: a different flavor of
    # row-split bug than the ones above. Here a row's final officer's first
    # name is cut off (e.g. "Tim" where "Tim Walz" belongs), its surname spills
    # into the *next* row's caucus-name column by itself (e.g. "Walz"), and
    # that next row's real caucus name -- the one its own first officer
    # actually belongs to -- is lost entirely, with no recoverable name
    # anywhere in the row or its CSV neighbors (confirmed by inspecting the
    # surrounding alphabetically-ordered rows for each one). Same "unrecoverable,
    # drop rather than guess" policy as the 114th/115th artifacts above. Two of
    # these ("Larsen", "Steve Cohen") each absorbed two officer rows rather
    # than one.
    "Walz", "Kinzinger", "Larsen", "Sessions", "Ros-Lehtinen", "Honda",
    "John Cornyn", "Steve Cohen", "Schultz",
    # 112th-Congress-specific CMO-PDF (112.pdf) extraction artifacts found
    # while computing #1739's 112th-Congress remaining count: same "row-split,
    # real caucus name lost entirely, only an officer's own name survived"
    # bug as the 113th drops above, but here the surviving fragment is a full
    # name rather than a bare surname. Confirmed unrecoverable by inspecting
    # the surrounding alphabetically-ordered rows for each (no caucus name
    # recoverable from the row or its CSV neighbors).
    "Corrine Brown", "Mike Honda",
}
FIX_NAMES = {
    "225-5076 Sustainable Investment Caucus": "Sustainable Investment Caucus",
    # 107th-118th extraction artifacts found while building the historical
    # search list for #1739 (same CMO-PDF phone-number-glued-onto-name bug
    # as the 119th ones above). The first two collapse onto names that
    # already appear cleanly elsewhere in caucus-officers.csv.
    "441-1286 Construction Procurement Caucus": "Construction Procurement Caucus",
    "225-2631) Congressional Everglades Caucus": "Congressional Everglades Caucus",
    "225-3411 Sr. Bob Casey Congressional Museum Ships Caucus": "Sr. Bob Casey Congressional Museum Ships Caucus",
    "Congressional Academic Medicine B92:B113 Caucus": "Congressional Academic Medicine Caucus",
    # 115th-Congress-specific CMO-PDF (115.pdf) extraction artifacts found
    # while computing #1739's 115th-Congress remaining count: a "Co-Chair(s):"
    # (or misspelled "Co-Cahir(s):"/"Co-Chiar(s):") column header glued onto
    # the end of the caucus name instead of starting a new column/row.
    "Congressional Burn Pits Caucus /Co-Cahir(s):": "Congressional Burn Pits Caucus",
    "Congressional Liberia Caucus /Co-Cahir(s):": "Congressional Liberia Caucus",
    "Congressional Solar Caucus /Co-Chiar(s):": "Congressional Solar Caucus",
    "Congressional Songwriters' Caucus /Co-Chiar(s):": "Congressional Songwriters' Caucus",
    "GOP Doctors Caucus / Co-Chair(s):": "GOP Doctors Caucus",
    # 115th-Congress-specific: a "Democrat Leader Nancy Pelosi" officer/title
    # label glued onto the end of the caucus name by the same extraction bug;
    # collapses onto the 113th/114th's clean name for the same caucus.
    "Hidden Heroes Caucus for Military and Veteran Caregivers Democrat Leader Nancy Pelosi":
        "Congressional Hidden Heroes Caucus for Military and Veteran Caregivers",
    # 115th-Congress-specific CMO-PDF (115.pdf) extraction artifacts found
    # while searching the true-remaining 115th names (#1739 Part C): a
    # "Rep." officer-title prefix OCR-misread as "Reo." glued onto the front
    # of the real caucus name, in the same way a trailing label gets glued
    # onto the end elsewhere in this dict. Sits alphabetically between
    # "Congressional Jazz Caucus" and "Congressional Kidney Caucus" in the
    # raw CSV (i.e. where a "Congressional Jo..." name belongs), and
    # "Congressional Joint Strike Fighter Caucus" is the clean name already
    # searched (status: none) via its 112th/113th/114th/118th rows.
    "Reo. Doug Collins Congressional Joint Strike Fighter Caucus": "Congressional Joint Strike Fighter Caucus",
    # A "Eligible Congressional Member Organizations (ECMO)" section-header
    # label (the CMO-PDF's own heading for a block of recognized ECMOs)
    # glued onto the front of "Congressional Black Caucus" instead of
    # starting a new heading row; "Congressional Black Caucus" is the clean
    # name already searched (status: found, cbc.house.gov) via its
    # 107th-114th/117th-119th rows.
    "Eligible Congressional Member Organizations (ECMO) Congressional Black Caucus": "Congressional Black Caucus",
    # 115.pdf's own text reads "Problems Solvers Caucus" (extra "s"), a
    # CMO-PDF-source typo rather than a glued-label artifact, but the same
    # caucus as "Problem Solvers Caucus" (116th-118th) / "Congressional
    # Problem Solvers Caucus" (113th-114th, 119th) -- same officers (Tom
    # Reed, Josh Gottheimer) across 113th-116th. Collapsed onto the shorter
    # form already searched (status: found, problemsolverscaucus.house.gov)
    # rather than searched again as if it were a distinct caucus.
    "Problems Solvers Caucus": "Problem Solvers Caucus",
    # 114th-Congress-specific CMO-PDF (114.pdf) extraction artifacts found
    # while computing #1739's 114th-Congress remaining count: a Wingdings
    # bullet glyph (U+F0B7, rendered from a PDF bullet-list font) followed by
    # a staff contact's own name, glued onto the front of the real caucus
    # name -- the same "label glued onto the name" bug as the 115th's
    # "Reo. Doug Collins ..." entry above, just with a bullet-point contact
    # name instead of an OCR-misread officer title. Each collapses onto a
    # name already present (and already searched) elsewhere in the 107-118
    # manifest.
    " Brendon Plack Congressional Interstate 11 Caucus": "Congressional Interstate 11 Caucus",
    " Tom Tucker Congressional Ukraine Caucus": "Congressional Ukraine Caucus",
    " Melanie Rhinehart Van Tassell Congressional Women's High Tech Caucus": "Congressional Women's High Tech Caucus",
    # Same 114th-Congress bullet-glyph-plus-name artifact, but here the real
    # caucus name was lost entirely -- only the bullet and a staff contact's
    # own name survived extraction, with no caucus name recoverable from the
    # row itself or its CSV neighbors (same situation as the 115th's
    # "Rep.Marc Veasey" / "Diane Black" / etc. drops above). Dropped rather
    # than guessed at.
    # (see DROP_NAMES below for " Lydia Griggsby" and " Reed Linsk")
    #
    # A "Board Member(s):" column-header label glued onto the end of the
    # caucus name (same family as the "Co-Chair(s):" bug above, different
    # label text and position).
    "Congressional My Brother's Keeper Caucus Board Member(s):": "Congressional My Brother's Keeper Caucus",
    # Two adjacent caucus rows merged into one during PDF extraction: the
    # true "Congressional Prayer Caucus" row (chaired by J. Randy Forbes,
    # confirmed in the 107-118 manifest as its own entry) lost its row break
    # before the next caucus, "Congressional Pre-K Caucus" -- whose name
    # header absorbed "J. Randy Forbes" as if it were part of the name, and
    # whose own officers (Castro, Clark, Cole, Hanna -- the Pre-K Caucus's
    # actual, already-confirmed officer slate) are the ones actually listed
    # under this merged row. Collapsed onto "Congressional Pre-K Caucus"
    # (already searched, status: found, prekcaucus-castro.house.gov) rather
    # than treated as a new, unsearchable combined name; the Prayer Caucus
    # itself is unaffected since it is already a separate, already-searched
    # entry elsewhere in caucus-officers.csv.
    "Congressional Prayer Caucus J. Randy Forbes Congressional Pre-K Caucus": "Congressional Pre-K Caucus",
    # 112th-Congress-specific CMO-PDF (112.pdf) extraction artifacts found
    # while computing #1739's 112th-Congress remaining count: the same
    # "two adjacent caucus rows merged, with the first caucus's own officer
    # name(s) glued in between" bug as the 113th's "Congressional Prayer
    # Caucus J. Randy Forbes Congressional Pre-K Caucus" fix above, just with
    # a different pair of caucuses each time. In each case the row's own
    # listed officers (confirmed against the second caucus's known chairs,
    # where the manifest or other-Congress rows already attest them) belong
    # to the *second*, collapsed-onto caucus, not the first (which is
    # unaffected, already present as its own clean entry elsewhere in
    # caucus-officers.csv).
    "Congressional Boating Caucus Candice Miller; Joe Donnelly Congressional Bourbon Caucus":
        "Congressional Bourbon Caucus",  # row's officers Guthrie/Yarmuth match the
        # manifest's own "Founded 2009 by Yarmuth/Guthrie" note for Bourbon Caucus
    "Congressional Global Health Caucus Betty McCollum; Dave Reichert Congressional Global Road Safety Caucus":
        "Congressional Global Road Safety Caucus",
    "Congressional Philanthropy Caucus Patrick J. Tiberi; John Lewis Congressional Ports-to-Plains Caucus":
        "Congressional Ports-to-Plains Caucus",  # row's officers (Neugebauer, Smith,
        # Cornyn, Nelson) fit the Texas/Plains-corridor Ports-to-Plains Caucus
    "John Senger (Sullivan) Jeremy Woodrum (Crowley) Congressional Friends of Panama Caucus":
        "Congressional Friends of Panama Caucus",  # "(Sullivan)"/"(Crowley)" are the
        # preceding "Congressional Friends of Liechtenstein Caucus" row's own
        # confirmed officers (John Sullivan, Joseph Crowley); the glued names
        # are their staff contacts, not a new caucus
    "Tim Aiken (Moran) Gary Kline (Bilbray) Congressional Taiwan Caucus":
        "Congressional Taiwan Caucus",  # same pattern: "(Moran)"/"(Bilbray)" are the
        # preceding "Congressional Synthetic Biology Caucus" row's own confirmed
        # officers (James Moran, Brian Bilbray); Taiwan Caucus already searched
        # (status: found, sherman.house.gov/taiwancaucus)
    # Same family, but a single real caucus name with an officer's title or
    # name glued onto one end only (no second caucus absorbed) -- same
    # pattern as the 119th's "Reo. Doug Collins ..." / "... Board Member(s):"
    # fixes above.
    "Congressional China Caucus Rep. J Randy Forbes": "Congressional China Caucus",
    "Congressional Efficiency Caucus Date Approve: 1/4/2012": "Congressional Efficiency Caucus",
    "Congressional Hispanic Caucus Co-Chairs": "Congressional Hispanic Caucus",
    "Justin Law (Miller) California Democratic Congressional Delegation":
        "California Democratic Congressional Delegation",  # "Justin Law (Miller)" is
        # the preceding "Building a Better America Caucus" row's own chair's
        # (Gary Miller) staff contact, glued onto the front
    "Taylor Share Coalition for Autism Research and Education (C.A.R.E.)":
        "Coalition for Autism Research and Education (C.A.R.E.)",  # a staff-contact
        # name glued onto the front, same family as the bullet-glyph-plus-name
        # 114th artifacts above, but recoverable here since the real name survives
    # A truncated version of the "two caucuses merged" bug above: the second
    # caucus's name itself was cut off mid-extraction ("Congressional Public
    # Service" with no trailing "Caucus"), but it matches the already-searched
    # "Congressional Public Service Caucus" entry (status: none) closely enough
    # (same officer-glue pattern, "Henry Cuellar" being the preceding Pro-Trade
    # Caucus's own chair) to collapse onto it rather than invent a new name.
    "Congressional Pro-Trade Caucus Henry Cuellar Congressional Public Service":
        "Congressional Public Service Caucus",
    # A row-split bug, same family as the 113th's "Walz"/"Larsen"/etc. above:
    # the preceding "Congressional Down Syndrome Caucus" row's final officer,
    # "Eleanor Holmes" (Norton), lost her surname to a split, and "Norton"
    # spilled over to glue onto the front of the *next* row's real caucus
    # name instead of landing back on her own row. Unlike the unrecoverable
    # 113th cases, the real caucus name here survives intact after the
    # spilled surname, so it is fixed rather than dropped.
    "Norton Congressional Dyslexia Caucus": "Congressional Dyslexia Caucus",
    # Same row-split family: "John Shimkus" (a known Congressional Coal Caucus
    # co-chair) glued onto the front of the next real caucus name, which also
    # carries a CMO-PDF-source typo ("Adaption" for "Adaptation") -- collapsed
    # onto the correctly-spelled name already used in other Congresses'
    # caucus-officers.csv rows, same policy as the 115th's "Problems Solvers
    # Caucus" -> "Problem Solvers Caucus" typo fix.
    "John Shimkus Congressional Coalition on Adaption": "Congressional Coalition on Adaptation",
    # A third officer-name-glued-onto-a-real-caucus-name case, but with BOTH a
    # chair's name in front AND a co-chair's name appended after a single real
    # caucus name (no second caucus absorbed): "Mike Simpson" and "Maurice D.
    # Hinchey" are the Congressional Defense Energy Security Caucus's actual,
    # historically-documented co-chairs.
    "Mike Simpson Congressional Defense Energy Security Caucus Maurice D. Hinchey":
        "Congressional Defense Energy Security Caucus",
    # Collapses onto the exact-string name already searched (status: none) in
    # the 113th/114th manifest entries rather than the differently-prefixed
    # "Congressional Savings and Ownership Caucus" seen in the 109th-111th --
    # the row's own officers (Cooper, Petri, Pitts, Tsongas) match that
    # existing entry's own note verbatim ("later Cooper/Petri/Pitts/Tsongas").
    # "Melanie Rhinehart Van Tassell (Thompson)"/"Kimberly Betz (McMorris
    # Rodgers)" are the preceding "Rural Health Care Coalition (RHCC)" row's
    # own confirmed co-chairs' (Mike Thompson, Cathy McMorris Rodgers) staff
    # contacts, glued onto the front.
    "Melanie Rhinehart Van Tassell (Thompson) Kimberly Betz (McMorris Rodgers) Saving and Ownership Caucus":
        "Savings and Ownership Caucus",
    # 111th-Congress-specific CMO-PDF (111.pdf) extraction artifacts found
    # while computing #1739's 111th-Congress remaining count: the same
    # "chair/officer's own name glued onto the front of the real caucus name"
    # bug as the 112th/114th fixes above. Each collapses onto a clean name
    # already present (and already searched) in the 107-118 manifest, and
    # each row's own listed officers match that existing entry's confirmed
    # officers or notes, confirming the collapse:
    "Charles Boustany Congressional Friends of Liechtenstein Caucus":
        "Congressional Friends of Liechtenstein Caucus",  # row's officers (John
        # Sullivan, Joseph Crowley) match exactly the officers already
        # recorded for this caucus via the "Congressional Friends of Panama
        # Caucus" fix's own note above ("(Sullivan)"/"(Crowley)" are Friends
        # of Liechtenstein's confirmed officers)
    "Delegate Eleanor Holmes Norton Congressional Entertainment Industries Caucus":
        "Congressional Entertainment Industries Caucus",  # matches the
        # manifest's own ambiguous-status note naming founding chair Diane
        # Watson; "Delegate Eleanor Holmes Norton" here is a different
        # officer's name/title glued onto the front, not Watson's, but the
        # caucus name itself is unambiguous
    "Frank Lobiondo Coalition on Autism Research and Education (CARE)":
        "Coalition for Autism Research and Education (C.A.R.E.)",  # row's
        # officers (Michael Doyle, Christopher Smith) match this caucus's
        # already-confirmed founders (Chris Smith and Mike Doyle, 107th
        # Congress) per the manifest's own note; "Frank Lobiondo" (a
        # misspelling of Frank LoBiondo) is a chair name glued onto the
        # front, with "on"/"(CARE)" extraction variants of "for"/"(C.A.R.E.)"
    "Gus M. Bilirakis Congressional Caucus on Homelessness":
        "Congressional Caucus on Homelessness",  # same chair-name-glued-onto-
        # front pattern; the clean name is already searched (status: none)
        # and reused from the 119th caucus-website search
    "Joe Wilson Congressional Rural Caucus": "Congressional Rural Caucus",
        # row's officer Adrian Smith matches the manifest's own note
        # (ruralcaucus-adriansmith.house.gov)
    "Rep.Collin Peterson Congressional Pollinator Protection Caucus":
        "Congressional Pollinator Protection Caucus",  # row's officers
        # (Alcee Hastings, Timothy Johnson) match the manifest's own note
        # ("Launched c.2010 by Reps. Hastings and Johnson")
    "Rob Bishop Democratic Israel Working Group": "Democratic Israel Working Group",
        # same chair-name-glued-onto-front pattern; clean name already
        # searched (status: none, no congressional body by this name found)
    "Todd Russell Platts Congressional Buy American Caucus":
        "Congressional Buy American Caucus",  # matches the manifest's own
        # note ("Inaugural meeting dated to 2010")
    # A typo variant, not a glued-name artifact: 111.pdf spells this caucus
    # "Unexploded Ordinance (UXO) Caucus" ("Ordinance" for "Ordnance"), same
    # caucus as "Unexploded Ordnance (UXO) Caucus" already searched (status:
    # ambiguous, halousa.org) for later Congresses -- same
    # typo-collapse policy as "Problems Solvers Caucus" above. Note: the
    # manifest's own note for this caucus already flags it as "Formed
    # November 2018 ... AFTER the 112th Congress" (a pre-existing
    # caucus-officers.csv data-quality issue noted in a prior pass); its
    # appearance here in the 111th Congress (2009-11), earlier still, is the
    # same mismatch pushed back one Congress further and is flagged again in
    # this pass's report rather than acted on.
    "Unexploded Ordinance (UXO) Caucus": "Unexploded Ordnance (UXO) Caucus",
    # 110th-Congress-specific CMO-PDF (110.pdf) extraction artifacts found
    # while computing #1739's 110th-Congress remaining count.
    #
    # Two adjacent caucus rows merged, with the first caucus's own officers
    # glued in between (same family as the 113th/112th merges above). The
    # row's own listed officers (Robert Wexler, Dan Burton) match exactly
    # the 109th/111th Congress's "Friends of Paraguay Caucus" officer rows
    # (also Wexler/Burton) -- confirming the collapse target is the second,
    # trailing caucus name, not the first. "David Price Tammy Baldwin
    # Louise Slaughter" are themselves the preceding "Future of American
    # Media Caucus" row's own 109th-Congress officers, glued on rather than
    # starting a new row (that caucus is unaffected, already present as its
    # own clean, already-searched entry -- "Future of American Media (FAM)
    # Caucus" -- elsewhere in caucus-officers.csv).
    "Future of American Media Caucus David Price Tammy Baldwin Louise Slaughter Friends of Paraguay Caucus":
        "Friends of Paraguay Caucus",
    # Same two-adjacent-rows-merged pattern: the row's own listed officers
    # (Vernon Ehlers, John Dingell, Mark Kirk, Louise Slaughter) match
    # exactly the 109th Congress's "Great Lakes Task Force" officer rows,
    # confirming the collapse target is the second, trailing name. "Global
    # Family Day Caucus" is the preceding row's own real name with no
    # officers glued on (unaffected; not separately searched here since no
    # officer evidence ties it to this merged row).
    "Global Family Day Caucus Great Lakes Task Force": "Great Lakes Task Force",
    # A typo/truncation variant distinct from the "Unexploded Ordinance
    # (UXO) Caucus" fix above: 110.pdf's own text drops "(UXO)" entirely.
    # The row's own officer, Earl Blumenauer, is an exact match for the
    # manifest's already-searched, status "found" entry below, whose own
    # note names him as founder.
    "Unexploded Ordinance Caucus": "Congressional Unexploded Ordnance(UXO)/Demining Caucus",
    # 109th-Congress-specific CMO-PDF (109.pdf) extraction artifacts found
    # while computing #1739's 109th-Congress remaining count.
    #
    # A co-chair's name header glued onto the end of the real caucus name
    # (same family as the "Co-Chair(s):"/"Board Member(s):" glued-label bugs
    # above, but with an actual officer name rather than a generic label).
    # Confirmed by the 107th/108th Congress's own clean "Congressional Travel
    # and Tourism Caucus" rows, which list the same two officers (Sam Farr,
    # Mark Foley) that this row's name/officer fields split across.
    "Congressional Travel and Tourism Caucus (CTTC) Reps. Mark Foley": "Congressional Travel and Tourism Caucus",
    # Same bug, immediately following row: the preceding row's own "(CTTC)"
    # abbreviation leaked down onto this row's name in addition to a
    # co-chair-name header being glued on. The row's own officers (Melvin
    # Watt, then-CBC chair; Michael Honda, then-CAPAC chair) are a Tri-Caucus
    # (CBC/CHC/CAPAC) officer slate, not a Travel and Tourism one, confirming
    # this is a distinct, genuine caucus ("Congressional Tri-Caucus") rather
    # than a continuation of the Travel and Tourism row above it.
    "Congressional Tri-Caucus (CTTC) Reps. Grace Napolitano": "Congressional Tri-Caucus",
    # Two adjacent caucus rows merged, with the first caucus's own co-chairs
    # header glued in between (same family as the 113th/112th/110th merges
    # above). The row's own listed officers (Tom Reynolds, Tom Davis, Eric
    # Cantor) match exactly the 107th/108th/110th Congress's own clean "House
    # Republican Israel Caucus" officer rows, confirming the collapse target
    # is the second, trailing caucus name; "House Recycling Caucus Co-chairs
    # - Frank Pallone Jr., and Paul Gillmor" is the preceding row's own real
    # name and co-chairs, unaffected (not separately present as its own row
    # in the 109th Congress's extraction, but already attested as a clean
    # name in the 112th/113th rows elsewhere in caucus-officers.csv).
    "House Recycling Caucus Co-chairs - Frank Pallone Jr., and Paul Gillmor House Republican Israel Caucus":
        "House Republican Israel Caucus",
    # A row-split bug, same family as the 113th's "Walz"/"Norton"/etc. above:
    # the preceding "Congressional Global Health Caucus" row's own officer
    # list overflowed into a garbled, multi-name officer field ("Betty
    # McCollum Rep. Joe Schwarz Rep. Vic Snyder Rep. Wayne Gilchrest Rep.
    # Donna"), and the last officer's surname, "Christensen" (Rep. Donna
    # Christensen), spilled over to glue onto the front of the *next* row's
    # real caucus name. The real name survives intact after the spilled
    # surname, and the row's own listed officers (Jerry Moran, Earl Pomeroy)
    # match exactly the 108th Congress's own clean "Congressional Grains
    # Caucus" officer rows, confirming the fix.
    "Christensen Congressional Grains Caucus": "Congressional Grains Caucus",
    # Same row-split family: "Robert Andrews" (a documented officer of the
    # Iran Working Group in the neighboring 110th/111th Congresses) is the
    # preceding "Iran Working Group" row's own second officer, spilled over
    # to glue onto the front of the next row's real caucus name. The row's
    # own listed officers (Gregory Meeks, Tom Tancredo) are not themselves
    # independently attested elsewhere, but the row-split pattern and the
    # recoverable trailing caucus name match this family exactly.
    "Robert Andrews Kenya Caucus": "Kenya Caucus",
    # A CMO-PDF-source typo variant ("on" for "for"), not a glued-label
    # artifact -- same typo-collapse policy as "Problems Solvers Caucus"
    # above. Collapses onto the clean name already searched (status: found)
    # specifically from a 109th-Congress Wayback snapshot of Rep. Doyle's own
    # site, the best-matching already-searched entry for this exact
    # Congress's row.
    "Coalition on Autism Research and Education": "Congressional Coalition for Autism Research and Education",
    # 108th-Congress-specific CMO-PDF (108.pdf) extraction artifacts found
    # while computing #1739's 108th-Congress remaining count. Each was
    # confirmed by matching the row's own listed officer bioguide IDs (or,
    # where a bioguide is blank in the CSV, the officer's name string)
    # against an already-searched manifest entry's officers in another
    # Congress, same method as the "Christensen Congressional Grains
    # Caucus" row-split case above.
    #
    # A contact-info prefix (chair name, staffer, phone extension) glued
    # onto the real caucus name, same family as the phone-number-prefix
    # bugs noted at the top of DROP_NAMES. Row's own officers (Mark Kirk,
    # Rob Andrews) match the 109th/110th/111th Congresses' clean "Iran
    # Working Group" rows exactly.
    "Rep, Mike Ross (Toby Stephens - 53772) Iran Working Group": "Iran Working Group",
    # A CMO-PDF-source typo/variant ("Innitiatives Coalition" for
    # "Initiatives Caucus"), not a glued-label artifact. Row's own officers
    # (Harold Ford, Mark Green) match the 109th Congress's clean
    # "Community Solutions and Initiatives Caucus" rows exactly.
    "Community Solutions and Innitiatives Coalition": "Community Solutions and Initiatives Caucus",
    # The remaining entries below are CMO-PDF-source spelling/punctuation/
    # wording variants (not glued-label artifacts), each confirmed by an
    # officer-bioguide overlap with an already-searched manifest entry:
    "Caucus on India and Indian Americans": "Congressional Caucus on India and Indian-Americans",
    "Congressional Caucus to Control and Fight Methamphetamine": "Congressional Caucus to Fight and Control Methamphetamine",
    "Congressional Human Rights Caucus (CHRC)": "Congressional Human Rights Caucus",
    "Congressional Sex and Violence in the Media Caucus": "Sex and Violence in the Media Caucus",
    "Congressional Ukranian Caucus": "Congressional Ukrainian Caucus",
    "House Navy/Marine Corps Caucus": "Navy-Marine Corps Caucus",
    "House New Democrat Coalition (NDC)": "New Democrat Coalition (NDC)",
    "House Immigration Reform Caucus": "Congressional Immigration Reform Caucus",
    "Malaysia Trade, Security, and Economic Cooperation Caucus": "Malaysia Trade, Security and Economic Cooperation Caucus",
    "School Health and Safety Caucus": "Congressional School Health and Safety Caucus",
    "U.S. - Vietnam Caucus": "U.S.-Vietnam Caucus",
    "Washington Waste Watchers": "Washington Waste Watchers Caucus",
    "Qatari-American Economic, Strategic Defense, Cultural and Educational Partnership Caucus":
        "Qatari-American Economic Strategic Defense, Cultural, and Educational Partnership Caucus",
    "Congressional Caucus on Ethiopia and Ethiopian-Americans": "Congressional Ethiopia and Ethiopian American Caucus",
    "U.S. House Law Enforcement Caucus": "Law Enforcement Caucus",
    "U.S.-Philippines Caucus": "U.S.-Philippines Friendship Caucus",
    "Congressional Entertainment Caucus": "Congressional Entertainment Industries Caucus",
    # 107th-Congress-specific CMO-PDF (107.pdf) spelling/wording/formatting
    # variants (not glued-label artifacts), each confirmed by an
    # officer-bioguide overlap with an already-searched manifest entry,
    # same method as the 108th-Congress block above.
    "Coalition for Autism Research and Education": "Congressional Coalition for Autism Research and Education",
    "The Kashmir Forum": "Kashmir Forum",
    "Pell Grant Caucus": "Congressional Pell Grant Caucus",
    "The School Health & Safety Caucus": "Congressional School Health and Safety Caucus",
    "The Malaysia Trade Security and Economic Cooperation Caucus": "Malaysia Trade, Security and Economic Cooperation Caucus",
    "Strengthening the Mid-Atlantic Region for Tomorrow": "Strengthening the Mid-Atlantic Region for Tomorrow (SMART) Congressional Caucus",
    "The Northeast-Midwest Congressional Coalition": "Northeast-Midwest Congressional Coalition",
    "Congressional Philatelic (Stamp) Caucus": "Philatelic Caucus",
}


def _normalize_name(raw: str) -> str:
    """Fold a curly right-single-quote (U+2019) to a plain apostrophe before
    applying FIX_NAMES/DROP_NAMES. Found while building the 107-118 search
    list (#1739): the same caucus name is CMO-PDF-extracted with either
    quote style depending on the Congress/PDF, producing spurious near-
    duplicate names (13 pairs found across 107-118) that would otherwise be
    searched twice. Checked against the 119th's own curly-quote names: none
    of them collide with a straight-quote twin there, so this is safe for
    both call sites. Done here, not in caucus-officers.csv itself, which is
    out of this issue's scope (same policy as FIX_NAMES/DROP_NAMES above)."""
    return raw.strip().replace("’", "'")


def caucus_names(n: int) -> dict[str, set[str]]:
    """caucus name -> set of chambers its officers served in, for Congress n."""
    out: dict[str, set[str]] = {}
    if not OFFICERS.exists():
        return out
    for r in csv.DictReader(open(OFFICERS, encoding="utf-8")):
        if int(r["congress"]) != n:
            continue
        raw = _normalize_name(r["caucus"])
        name = FIX_NAMES.get(raw, raw)
        if name in DROP_NAMES:
            continue
        out.setdefault(name, set()).add(r["chamber"])
    return out


def load_manifest(n: int) -> dict[str, dict]:
    p = ROSTERS / f"caucus-website-search-{n}.json"
    if not p.exists():
        return {}
    return json.loads(p.read_text(encoding="utf-8"))


def load_shared_manifest(path: Path) -> dict[str, dict]:
    """A single manifest keyed by caucus name, shared across several historical
    Congresses (107th-118th): unlike the 119th's per-Congress manifest, a
    historical caucus's name search result does not depend on which Congress
    it served in -- its (now-dead) site, if it ever had one, is the same
    regardless -- so searching it once and reusing the result across every
    Congress it appears in is the whole point of a shared file (#1739: 2,385
    unique names across 107-118 vs. ~4,460 (congress, name) rows)."""
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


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


def run(congresses: list[int], pause: float, refresh: bool, live: bool,
        shared_manifest: Path | None = None) -> Path:
    rows: list[dict] = []
    if shared_manifest is not None:
        manifest = load_shared_manifest(shared_manifest)
        # One row per unique name across the whole range, not per (congress,
        # name) -- chamber_or_type merges the chambers it served in across
        # every Congress in the range, and a name is searched/reported once
        # even if it recurs across several Congresses.
        merged: dict[str, set[str]] = {}
        for n in congresses:
            for name, chambers in caucus_names(n).items():
                merged.setdefault(name, set()).update(chambers)
        for name, chambers in sorted(merged.items()):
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
                notes = "searched: candidate found but not confirmed as the caucus's own official site"
                if note:
                    notes += f" ({note})"
                if url:
                    notes += f"; candidate (not published as url): {url}"
                rows.append({"caucus": name, "url": "", "chamber_or_type": chamber_or_type, "notes": notes})
            else:
                rows.append({"caucus": name, "url": "", "chamber_or_type": chamber_or_type,
                             "notes": f"searched: no dedicated website found"
                                      f"{' (' + note + ')' if note else ''}"})
    else:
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
    ap.add_argument("--shared-manifest", type=str, default=None,
                     help="path to a single manifest keyed by caucus name, shared across all "
                          "congresses given (one search per unique name, not per congress) -- "
                          "the historical (107-118) mode; omit for the 119th's per-congress "
                          "manifest files")
    a = ap.parse_args()
    for n in a.congress:
        if not 107 <= n <= 119:
            ap.error(f"{n}: data/caucus-officers.csv covers 107-119 only "
                     "(105th-106th: the CMO registry itself has no list that far back)")
    live = (not a.no_live) and a.congress == [119]
    shared = Path(a.shared_manifest) if a.shared_manifest else None
    run(sorted(a.congress), a.pause, a.refresh, live, shared_manifest=shared)


if __name__ == "__main__":
    main()
