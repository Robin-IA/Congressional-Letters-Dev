#!/usr/bin/env python3
"""Turn the filed, QA'd committee letters of issue #23 into a corpus shard.

    python3 build/committee_letters_to_corpus.py
    python3 build/committee_letters_to_corpus.py --dry-run

Ten batches (PRs #1879, #1884, #1888-#1901) have read and QA'd letters that
committees -- not individual members -- posted on committee websites (hosts
like edworkforce.house.gov, banking.senate.gov). Every filed letter already
has full vocabulary rows: vocabulary/letter-authors.csv (one row per
co-signer, each with a role), letter-dates.csv, letter-recipients.csv,
letter-titles.csv, letter-topics.csv (>=4 subjects, >=2 from tag()), and a
sign-off in letters-reviewed.csv. None of this has ever reached
build_congress.py: all_letters() only reads data/letters-parsed.jsonl and the
harvest/letters/letters-parsed-*.jsonl shards, and has never heard of
data/committee-letters-raw/ or the committee vocabulary. This script is
the adapter.

The mechanism it uses already exists and is not new: build_congress.py's
sort_letters() gives a record carrying a truthy "format" field direct
bioguide credit -- placed in whichever Congress that bioguide actually served
in on the record's date (falling back to the Congress of its own capture
date otherwise) -- instead of the normal address-matching logic, which
committee hosts could never match anyway (address_holders.py maps *member*
sites to the member who held them, and a committee website is never any one
member's own address). #1330 built this for the 105th Congress's hand-read
HTML letters; build/jackson_org_pdf.py is a second, worked example for a
different one-off (#13). This script is a third user of the same mechanism,
generalised to a QA'd batch rather than one script's hardcoded list.

Each output record (one per filed, newly-added raw posting -- see "Which
records are emitted" below) carries exactly the fields build_congress.py's
format branch and all_letters() need:

    bioguide, host, key, url, timestamp, mimetype, length, digest, slug,
    date, date_source, first_seen, date_best, date_precision,
    recipient, recipient_canonical, subject, role, cosigners, qualifiers,
    format, source

date / date_source / date_best / date_precision / recipient /
recipient_canonical / subject / role are all left None, deliberately, same
as jackson_org_pdf.py. build_site.py reads every one of these back by digest,
unconditionally, from the vocabulary CSVs (letter_text.dates_by_hand(),
topics_by_hand(), recipients_by_hand(), by_hand() for titles) -- and
build_congress.sort_letters() applies dates_by_hand() to every record,
format or not, *before* the format branch runs (see the "read = hand.get(...)"
line, ahead of "if rec.get('format')"). Since every one of these records
already has full vocabulary rows, duplicating that data into the record
itself would just be a second copy to go stale. The two fields the format
branch itself actually needs when the hand date is missing -- "first_seen" (as
a fallback capture date) and "digest" (to look the hand date up at all) --
are populated here from the raw capture record, not left blank.

## Which records are emitted

A record is emitted only when BOTH of the following hold:

1. Its digest has a row in vocabulary/letters-reviewed.csv. The task that
   commissioned this script took the literal position that every digest in
   that file "counts as filed", regardless of the "filing" column's value
   (which also carries "unchanged" and a few "needs_review"). That is what
   REVIEWED_MEANS_FILED implements.

2. ITS DIGEST IS NOT ALREADY PRESENT ANYWHERE IN THE EXISTING CORPUS
   (data/letters-parsed.jsonl, data/letters-119-departed-parsed.jsonl,
   data/letters-nonpdf.jsonl, harvest/letters/letters-parsed-*.jsonl -- the
   same files build_congress.py's all_letters() reads). THIS CHECK IS NOT
   IN THE ORIGINAL TASK DESCRIPTION AND WAS ADDED AFTER MEASURING THE REAL
   DATA (2026-12-09, in the main checkout, read-only -- no build script was
   run): of the 579 committee-host digests that have a letters-reviewed.csv
   row, 347 ALREADY have a record elsewhere in the corpus under a different
   "key" -- almost always the same PDF, already filed as an ordinary member
   posting, that also happens to have been mirrored onto a committee's own
   site. Filtering on letters-reviewed.csv membership ALONE -- what the task
   description's own filed-letters count (226) implied doing, and what
   "confirmed directly: none of their digests appear anywhere in
   letters-parsed.jsonl or any harvest shard" was presumably checked against
   -- gives 232 digests on this corpus's current state, 579 does not. See
   the PR description for the exact counts and how they were produced.
   Emitting the 347 already-elsewhere digests as well would not technically
   break anything (the corpus already contains multiple postings of the
   same digest at different addresses, deliberately, and all_letters()
   dedupes by "key" not "digest") -- but it would double-count 347 letters
   that are not new, inflate the explorer's letter total by that much, and
   contradict the "+226ish new letters" the issue has been tracking.

   NB: in a fresh worktree (this one) data/letters-parsed.jsonl and the
   harvest/letters/*.jsonl shards do not exist (gitignored, generated
   locally) -- see the project CLAUDE.md on why build_congress.py itself
   must never be run from a worktree. This script tolerates their absence
   (treats a missing path as contributing no already-known digests), which
   is correct for running it in the main checkout (where they DO exist and
   this check does its job) but means a run from anywhere else would wrongly
   treat everything as new. --dry-run always prints which of these paths it
   actually found, so this is never silent.

A digest in letters-reviewed.csv with no row at all in
vocabulary/letter-authors.csv (2 such digests on this corpus's current
state) is skipped and counted separately: there is no bioguide to credit the
letter to.

## format

Set to "pdf" or "html" (from the raw record's own mimetype) rather than a
bare True/"html" constant, so a future, more targeted patch to
build_site.py's two '"format"' checks (see below) can tell the two apart
without regenerating this shard. Both values are truthy, so both get the
sort_letters() placement bypass this script exists for.

**Open design question, not resolved by this script -- flagged for the
coordinating session (see the PR body):** build_site.py checks
record.get("format") in two places to decide whether a letter shows an
excerpt (opening lines of OCR'd text) instead of a thumbnail image. That
check is on the exact same "format" field sort_letters() needs for Congress
placement, and both are plain truthiness checks on one field -- there is no
second field riding along that could tell them apart. 7,144 of the 7,812
raw committee captures are real application/pdf files (genuinely
thumbnail-able by build/thumbs.py, which keys purely on digest+url+timestamp
and has no host restriction -- read in full 2026-12-09, confirmed). Setting
"format" truthy on those records (required for (1), the Congress-placement
bypass) ALSO makes them excerpt-only in the explorer (an unwanted
side-effect of (2)), the same as the 105th Congress's genuinely-not-a-PDF
hand-read HTML letters. These are NOT cleanly separable without a change to
build_site.py itself (e.g. excerpt-only only when format is truthy AND
mimetype isn't application/pdf) -- a change this script deliberately does
NOT make, to keep this PR to the adapter and its tests, and because
build_site.py is a shared, actively-edited file this script's author has no
way to safely validate against the real corpus from a worktree. The call
made here: accept the downgrade (every committee letter shows as an excerpt
card, real PDF or not) for this PR, flag it prominently, and let the
coordinating session decide whether a small, separate, mimetype-aware patch
to build_site.py is worth making before or after the real shard is
generated and published.
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

RAW = ROOT / "data" / "committee-letters-raw"  # one <host>.jsonl per host
REVIEWED = ROOT / "vocabulary" / "letters-reviewed.csv"
AUTHORS = ROOT / "vocabulary" / "letter-authors.csv"
TOPICS = ROOT / "vocabulary" / "letter-topics.csv"
OUTPUT = ROOT / "harvest" / "letters" / "letters-parsed-committee.jsonl"
SOURCE_ISSUE = "#23"

# The same sources build_congress.py's all_letters() reads (PARSED +
# PARSED_GLOB there), so a digest already filed through the ordinary
# pipeline is never re-emitted here. Module-level so tests can point them at
# fixtures; see the docstring on why a missing path is tolerated rather than
# treated as an error.
EXISTING_PARSED_FILES = [
    ROOT / "data" / "letters-parsed.jsonl",
    ROOT / "data" / "letters-119-departed-parsed.jsonl",
    ROOT / "data" / "letters-nonpdf.jsonl",
]
EXISTING_PARSED_GLOB_DIR = ROOT / "harvest" / "letters"
EXISTING_PARSED_GLOB_PATTERN = "letters-parsed-*.jsonl"

# Primary-signer rule (documented in the module docstring and the PR): the
# role that makes someone the committee's own voice on a letter outranks a
# co-signer's, and a full committee chair outranks a subcommittee chair or a
# ranking member. Ties (e.g. two full committee chairs on a joint House/
# Senate letter) are broken by confidence, then by bioguide for a
# deterministic, reproducible pick. Unknown roles rank last rather than
# erroring, so a future new role value in letter-authors.csv degrades
# gracefully instead of crashing the adapter -- BUT a role falling through to
# that default silently ranks *below* "cosigner", so a committee's own
# leadership can lose primary credit to an actual cosigner with an ordinary,
# already-ranked role (batch 10, appropriations.senate.gov: "vice_chair" and
# "subcommittee_ranking_member" fell through exactly this way before this
# fix, reassigning several letters' primary bioguide away from the Senate
# Appropriations leader who actually signed as the committee's own voice).
# Every role value actually used anywhere in vocabulary/letter-authors.csv
# must have an explicit rank here -- check that file before assuming this
# dict is complete (#23, 9 December 2026).
ROLE_RANK = {
    # A chamber's own party floor leader (Speaker/Minority Leader-level
    # office, not a committee seat at all): outranks every committee-level
    # role below. A chamber leader who co-signs a committee-hosted letter
    # alongside that committee's own chair or ranking member is still filed
    # as their own row, just never picked as a tie-break "primary" over the
    # host committee's own officer (caucus-letters democrats-budget.house.
    # gov batch 1, H6CTONQAJ7IE..., 11 December 2026: Senate/House
    # Democratic Leaders Schumer and Pelosi co-signing alongside five
    # committees' own Ranking Members).
    "democratic_leader": -1,
    # A chamber's own floor leader of either party (build/file_committee_
    # banking_batch7.py, banking.senate.gov batch 7, 2026-12-16: Nancy Pelosi
    # as Speaker and Chuck Schumer as a chamber leader co-signing alongside
    # committee chairs/ranking members) -- same tier and same rationale as
    # "democratic_leader" above, just not limited to one party's leader.
    "chamber_leader": -1,
    "chair": 0,
    # The signer credited as a joint letter's lead author among several
    # co-equal committee chairs/ranking members (build/file_committee_
    # banking_batch7.py: e.g. Carolyn Maloney as House Oversight's own
    # Chairwoman leading a letter Sherrod Brown and Maxine Waters also
    # signed as their own committees' chair/ranking member). Ranked with
    # "chair" since the role is in substance a full-committee chair or
    # ranking member, just labelled "lead" to mark it as the letter's
    # primary signer among several co-equal officers.
    "lead": 0,
    "acting_chair": 1,
    "ranking_member": 2,
    "acting_ranking_member": 3,
    # A full committee's own "Vice Chair[man]" is that committee's minority
    # leader under a naming convention some committees use instead of
    # "Ranking Member" (Senate Appropriations, Senate Select Intelligence,
    # the CECC) -- ranked with the other full-committee leadership roles,
    # above any subcommittee-level role, same as ranking_member is.
    "vice_chair": 4,
    "vice_chairman": 4,
    # The Congressional Western Caucus's own Chairman (build/file_caucus_
    # westerncaucus_batch1.py, westerncaucus.house.gov, 11 December 2026):
    # held by Paul Gosar through the 115th-116th Congresses and Dan Newhouse
    # from the 116th/118th Congress on, per that batch's own letters. Ranked
    # with the other full-body-leadership roles above (same tier as
    # vice_chair) so it outranks a cosigner's unrelated committee-level
    # title such as "subcommittee_chair" when a Natural Resources
    # Subcommittee Chairman cosigns a Caucus-hosted letter the Caucus
    # Chairman also signed -- the same "host body's own leadership
    # outranks a cosigner's title from elsewhere" rule the NDC roles above
    # already state for a narrower sub-body's chair.
    "westerncaucus_chair": 4,
    "subcommittee_chair": 5,
    "subcommittee_ranking_member": 6,
    "subcommittee_vice_chair": 7,
    "posted": 8,
    "cosigner": 9,
    # Caucus-letters roles (build/file_caucus_batch1.py and its successors):
    # a different source file (data/caucus-letters-raw.jsonl) with its own
    # adapter still to be written, but letter-authors.csv is one shared
    # vocabulary file, and this module's test_every_role_actually_used_in_
    # the_real_corpus_has_a_rank check scans it whole, regardless of source
    # -- so every role value any adapter writes needs a rank here, not just
    # this module's own committee roles. Ranked internally consistent with
    # the caucus-letters project's own primary-author rule (Administration
    # > Communications > Policy > Whip > a plain Co-Chair > a task-force
    # Chair/Vice-Chair > a cosigner titled only "Member") -- see that
    # script's module docstring for why.
    "coalition_chair_administration": 10,
    "coalition_chair_communications": 11,
    "coalition_chair_policy": 12,
    "coalition_chair_whip": 13,
    "coalition_co_chair": 14,
    # Sustainable Energy and Environment Coalition roles (build/
    # file_caucus_seec_batch1.py, seec.house.gov, 11 December 2026): read
    # directly off SEEC's own signature blocks across the 116th-119th
    # Congresses. "SEEC Vice Chair" ranks just below the shared "Co-Chair"
    # tier above (several SEEC letters are signed by all three Co-Chairs
    # together, with no stated seniority among them, same as the Blue Dog
    # Coalition's own same-title ties); "SEEC Chair Emeritus" (Gerald E.
    # Connolly, on SEEC's own letters until his death in May 2025) names a
    # past Chair with no current office, so it ranks below a current task-
    # force chair but above a portfolio-less cosigner, the same place
    # "ndc_chair_emeritus" sits for the New Democrat Coalition.
    "seec_vice_chair": 14.5,
    "seec_chair_emeritus": 23.5,
    # New Democrat Coalition roles (build/file_caucus_ndc_batch1.py,
    # newdemocratcoalition.house.gov, 11 December 2026): read directly off
    # that caucus's own signature blocks across many Congresses. The NDC's
    # own Coalition-wide officers (Chair, Vice Chair(s), Whip, Freshman
    # Whip, Freshman Leadership Representative, Leadership Member) rank
    # above the shared, narrower-portfolio "task_force_chair"/
    # "task_force_vice_chair" below -- the same "host body's own general
    # leadership outranks a narrower sub-body's chair" rule
    # qa/QA-analysis-committees-and-caucuses.md states for a host committee
    # vs. a subcommittee. "Chair Emeritus" names a past chair with no
    # current office, so it ranks below a current task-force chair but
    # above a portfolio-less "member". Several signers can share "Vice
    # Chair" on one letter (the NDC elects more than one); ties break on
    # signature-block order, same as the Blue Dog Coalition's own
    # same-title ties.
    "ndc_chair": 15,
    "ndc_vice_chair": 16,
    "ndc_whip": 17,
    "ndc_freshman_whip": 18,
    "ndc_freshman_leadership_representative": 19,
    "ndc_leadership_member": 20,
    "task_force_chair": 21,
    "task_force_vice_chair": 22,
    "ndc_chair_emeritus": 23,
    # The Congressional Progressive Caucus's own role (build/file_caucus_
    # progressives_batch1.py, progressives.house.gov, 13 December 2026): the
    # CPC elects two Co-Chairs at a time rather than a single Chair (Grijalva
    # & Ellison, then Grijalva & Pocan, then Pocan & Jayapal, before Jayapal
    # became sole Chair in January 2021 -- all read directly off this
    # batch's own letters, not assumed). Ranked level with "chair" (0): both
    # are a host body's own single top office, just filled by one person in
    # one caucus's structure and two in another.
    "co_chair": 0,
    "member": 24,
    # Congressional Black Caucus roles (build/file_caucus_cbc_batch1.py,
    # cbc.house.gov, 11 December 2026): read directly off the CBC's own
    # signature blocks across the 114th-119th Congresses. "cbc_chair" is
    # the cross-caucus guest-cosigner tier defined below (with chc_chair/
    # capac_chair) -- NOT a CBC-specific high tier: on CBC's own letters the
    # host-aware tie-break (primary_and_cosigners()'s host_committee
    # parameter) already makes CBC's own chair primary whenever their
    # evidence actually names the Congressional Black Caucus, regardless of
    # ROLE_RANK. An earlier version of this entry gave cbc_chair/chc_chair/
    # capac_chair a high rank (4) for use on CBC's own hosted letters, but
    # that silently broke the one letter here where no signer claims a CBC
    # title at all (NZWKAKHMNQ52U2BGDX7IOK6DKCDXLXNJ, "On Restoring
    # Multilingual Weather Alerts"): at rank 4, chc_chair/capac_chair would
    # outrank a plain cosigner (9) and make Espaillat or Meng primary,
    # contradicting this very batch's own note that the letter is "led by
    # Barragán, with CHC Chair Espaillat and CAPAC Chair Meng among the
    # signers." The guest tier (31, below a plain cosigner) correctly keeps
    # Barragán primary there, so the three keys are left at the shared
    # value below rather than redefined here.
    # The CBC's First Vice Chair and Member-At-Large are its own next-ranking
    # Executive Committee officers, below the Chair but above its narrower
    # task-force/working-group chairs.
    "cbc_first_vice_chair": 4.5,
    "cbc_member_at_large": 4.8,
    # The CBC's own task forces and working groups (Voting Rights, Diversity,
    # Immigration, Judicial Nominations, Census 2020, Health Braintrust...)
    # are narrower sub-bodies, ranked above a plain cosigner (9) -- a task
    # force/working group chair's own letter should outrank an unlabeled
    # cosigner as primary, the same reasoning subcommittee_chair (5) through
    # subcommittee_vice_chair (7) already apply one tier up -- but below the
    # CBC's full-body officers above.
    "cbc_task_force_chair": 7.5,
    "cbc_task_force_co_chair": 7.6,
    "cbc_working_group_chair": 7.7,
    # Democratic Women's Caucus roles (build/file_caucus_dwc_batch1.py,
    # democraticwomenscaucus.house.gov, 11 December 2026): read directly off
    # the Caucus's own signature blocks across the 117th-119th Congresses.
    # Chair (the existing full-body "chair" rank, 0) outranks everything
    # here, same as the host-body rule states for every other caucus. Vice
    # Chair and the chamber-whip roles rank just below Chair; every
    # Task-Force or portfolio Co-Chair/Chair (Policy, Communications,
    # Caregiving, Member Services, Reproductive Health Care, Global Women's
    # Issues, Servicewomen/Women Veterans/Military Families, Diversity and
    # Inclusion) shares one tier below that, since the Caucus's own letters
    # show no consistent seniority among these portfolios; a plain Liaison
    # (to another caucus, to the Senate, or a constituency outreach role)
    # ranks below the Task Force tier but above a bare cosigner; Chair
    # Emerita names a past Chair with no current office, ranking below a
    # current Task Force Co-Chair but above a portfolio-less cosigner, the
    # same place "ndc_chair_emeritus" sits for the New Democrat Coalition.
    "dwc_vice_chair": 25,
    "dwc_chief_whip": 26,
    "dwc_whip": 27,
    "dwc_co_chair": 28,
    "dwc_tf_chair": 28,
    "dwc_tf_cochair": 28,
    "dwc_policy_co_chair": 28,
    "dwc_diversity_chair": 28,
    "cosigner_liaison": 29,
    "dwc_chair_emerita": 30,
    # Other caucuses' own leadership, cosigning a DWC-hosted letter in their
    # own capacity (not a DWC role at all; ranked here only so the role
    # value has a rank, per test_every_role_actually_used... below). The
    # host-body rule means these never outrank a DWC officer on a
    # DWC-hosted letter, but they must still out-rank a plain "cosigner" --
    # a Member of Congress who identifies no title at all -- the same way
    # any officer title does elsewhere in this dict.
    "pro_choice_caucus_co_chair": 31,
    "equality_caucus_co_chair": 31,
    "equality_caucus_chair": 31,
    "capac_chair": 31,
    "chc_chair": 31,
    "cbc_chair": 31,
    "rwc_chair": 31,
    "hac_chair": 31,
    "house_majority_leader": 31,
    "speaker_emerita": 31,
    # A bicameral cosigner with no committee- or caucus-specific role at all
    # (e.g. a Senator cosigning a House caucus's letter): ranks with a plain
    # House "cosigner" (tie-break by signature-block order), not above it.
    "senate_cosigner": 32,
    # Congressional Hispanic Caucus roles (build/file_caucus_chc_batch1.py,
    # chc.house.gov, 11 December 2026): read directly off the CHC's own
    # signature blocks ("Chair", "First Vice Chair", "Second Vice Chair",
    # "Whip, Congressional Hispanic Caucus"). All rank above a plain
    # "cosigner" (9) so the CHC's own officer is picked as primary over an
    # outside committee's chair/ranking member who also co-signs a
    # CHC-hosted letter but is filed as a plain cosigner here (this batch
    # does not attempt cross-committee host-tie-break for those outside
    # titles; see that script's module docstring). The CHC's own Chair is
    # filed under the full-body "chair" role (0), not "chc_chair" --
    # that key is reserved for the CHC's chair cosigning someone else's
    # hosted letter (see the Democratic Women's Caucus roles above).
    "deputy_chair": 5,
    "chc_first_vice_chair": 6,
    "first_vice_chair": 6,
    "chc_second_vice_chair": 7,
    "second_vice_chair": 7,
    # The CHC's portfolio vice chairs (Policy, Communications, Diversity and
    # Inclusion, Member Engagement) are distinct officers from the First/
    # Second Vice Chair, but no tie-break case in this batch required
    # ranking them against each other, so they share one tier, just above
    # the Whip.
    "vice_chair_policy": 7,
    "vice_chair_communications": 7,
    "vice_chair_diversity_inclusion": 7,
    "vice_chair_member_engagement": 7,
    "chc_vice_chair_portfolio": 7,
    "chc_whip": 8,
    "whip": 8,
    "chc_freshman_representative": 10,
    "freshman_representative": 10,
    # The CHC's own internal task forces (e.g. the Immigration Task Force)
    # are narrower than the Caucus's general officers, same tier as a
    # committee's subcommittee-level roles.
    "chc_task_force_chair": 11,
    "immigration_task_force_chair": 11,
    # Congressional Asian Pacific American Caucus roles (build/file_caucus_
    # capac_batch1.py, capac.house.gov, 11 December 2026): read directly off
    # CAPAC's own signature blocks across the 112th-119th Congresses. CAPAC's
    # Chair (the existing full-body "chair" rank, 0), First/Second Vice
    # Chair, Whip, Freshman Representative, Deputy Chair and Immigration
    # Task Force Chair/Co-Chair all reuse the identical generic entries the
    # CHC batch already added above, since CAPAC's own letters use the same
    # title wording. Only the titles the generic entries do not already
    # cover get a new key here:
    # - "Vice Chair" alone (no "First"/"Second"): CAPAC's single pre-2017
    #   title, before the office split in two -- ranked with the First Vice
    #   Chair tier (6), the same office under an earlier name.
    "capac_vice_chair": 6,
    # - The Appropriations, Civil Rights and Housing Task Force chairs:
    #   narrower sub-bodies, same tier as the CHC/NDC task-force entries
    #   above (11).
    "capac_appropriations_task_force_chair": 11,
    "capac_civil_rights_task_force_chair": 11,
    "capac_housing_task_force_chair": 11,
    # - Chair Emeritus: a past Chair with no current office, ranked below a
    #   current task-force chair but above a portfolio-less cosigner, the
    #   same place "ndc_chair_emeritus" sits for the New Democrat Coalition.
    "capac_chair_emeritus": 23,
    # Problem Solvers Caucus roles (build/file_caucus_pc_batch1.py,
    # problemsolverscaucus.house.gov, 12 December 2026): read directly off
    # the Caucus's own signature blocks across the 116th-119th Congresses.
    # Its own bipartisan Co-Chairs (always a Republican and Democrat pair,
    # e.g. "Josh Gottheimer / Problem Solvers Caucus Co-Chair") reuse the
    # shared "coalition_co_chair" tier (14) other caucuses' own Co-Chairs
    # already use. "Vice-Chair" and "Whip" are the Caucus's own next two
    # full-body officer tiers below that, the same place "seec_vice_chair"
    # sits for SEEC's Vice Chairs -- no existing generic key covers them
    # (the shared "vice_chair"/"whip" keys above are reserved for a
    # committee's own Vice Chairman and the CHC's own Whip respectively, a
    # different, unrelated tier). The Caucus's narrower, named portfolios
    # (Infrastructure Co-Chair, China & Foreign Affairs Co-Chair, the AI and
    # Evolving Technologies Working Group's Co-Lead/Vice-Lead/plain Member)
    # reuse the shared "task_force_chair"/"task_force_vice_chair"/"cosigner"
    # tiers already defined above -- a working group "Co-Lead" or "Vice-Lead"
    # is the same shape of narrower, portfolio-specific leadership NDC's and
    # SEEC's own task forces already have a generic key for.
    "psc_vice_chair": 14.5,
    "psc_whip": 14.7,
    # Diabetes Caucus roles (build/file_caucus_small_batch_b.py,
    # diabetescaucus-degette.house.gov, 12 December 2026): read directly
    # off the Caucus's own signature block (Reed/DeGette, "Co-Chair of the
    # Diabetes Caucus"; Brooks/Ruiz/Jenkins/DelBene, "Vice-Chair of the
    # Diabetes Caucus"). The Co-Chairs reuse the shared "coalition_co_chair"
    # tier (14) other caucuses' own Co-Chairs already use; "Vice-Chair" is
    # the Caucus's own next full-body officer tier below that, the same
    # place "seec_vice_chair"/"psc_vice_chair" sit for their own caucuses.
    "diabetes_caucus_vice_chair": 14.5,
    # Main Street Caucus roles (build/file_caucus_small_batch_b.py,
    # mainstreetcaucus.house.gov, 12 December 2026): read directly off one
    # letter's own signature block ("Dusty Johnson, Chair"; "Stephanie
    # Bice, Vice-Chair"). "Chair" reuses the existing full-body "chair"
    # rank (0), the same generic key CAPAC/DWC already reuse for a caucus
    # officer who signs literally "Chair" with no modifier; "Vice-Chair"
    # is this Caucus's own next tier below that, same place as
    # diabetes_caucus_vice_chair above.
    "mainstreetcaucus_vice_chair": 14.5,
    # Whistleblower Protection Caucus roles (build/file_caucus_smallhosts_
    # 2003_2010.py, whistleblower.house.gov, 12 December 2026): read
    # directly off the Caucus's own signature blocks (Speier, Meadows and
    # Rice each sign "Whistleblower Protection Caucus / Co-Chair" on both of
    # this batch's letters, with no further seniority stated among the
    # three). Shares the generic "coalition_co_chair" tier (14) rather than
    # getting its own value, since no existing cross-caucus role collision
    # was found at that tier and all three co-chairs are equally ranked on
    # both of this host's own letters anyway (tie-break by signature-block
    # order, same as any other same-title tie elsewhere in this dict).
    "whistleblower_caucus_co_chair": 14,
}
CONFIDENCE_RANK = {"high": 0, "medium": 1, "": 2}


def _role_sort_key(row: dict) -> tuple:
    return (
        ROLE_RANK.get(row["role"], len(ROLE_RANK)),
        CONFIDENCE_RANK.get(row.get("confidence", ""), len(CONFIDENCE_RANK)),
        row["bioguide"],
    )


def raw_files(path: Path = RAW) -> list[Path]:
    """The harvest files at ``path``: every <host>.jsonl in the directory, or
    ``path`` itself when it is a single file. One file held every host until
    it came within a few MB of GitHub's 100 MB limit (#2022)."""
    if path.is_dir():
        return sorted(path.glob("*.jsonl"))
    return [path] if path.exists() else []


def load_raw(path: Path = RAW) -> list[dict]:
    out = []
    for file in raw_files(path):
        with file.open(encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if line:
                    out.append(json.loads(line))
    return out


def filed_digests(path: Path = REVIEWED) -> set[str]:
    """Every digest in letters-reviewed.csv -- "counts as filed" regardless
    of the filing column's value (yes / unchanged / needs_review): see the
    module docstring, point 1."""
    if not path.exists():
        return set()
    with path.open(encoding="utf-8", newline="") as fh:
        return {row["digest"] for row in csv.DictReader(fh) if row.get("digest")}


def authors_by_digest(path: Path = AUTHORS) -> dict[str, list[dict]]:
    out: dict[str, list[dict]] = defaultdict(list)
    if not path.exists():
        return out
    with path.open(encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            if row.get("digest") and row.get("bioguide"):
                out[row["digest"]].append(row)
    return out


def existing_corpus_digests(
    files: list[Path] = EXISTING_PARSED_FILES,
    glob_dir: Path = EXISTING_PARSED_GLOB_DIR,
    glob_pattern: str = EXISTING_PARSED_GLOB_PATTERN,
    exclude: Path | None = OUTPUT,
) -> set[str]:
    """Every digest already represented somewhere in the real corpus, read
    from the same files build_congress.py's all_letters() reads. A missing
    path (the normal case in a fresh worktree, which has none of these --
    see the project CLAUDE.md) contributes nothing rather than erroring.

    ``exclude`` (OUTPUT by default) is dropped from the glob match. Without
    this, a second run in the main checkout -- where OUTPUT already exists
    from the first run, and itself matches EXISTING_PARSED_GLOB_PATTERN --
    reads its own prior output as "already in the corpus" and silently
    shrinks the shard to just the digests newly added since the last run.
    Confirmed directly: a second real run with this bug emitted 32 records
    instead of the full ~256; publishing from it would have dropped 200+
    already-live committee letters with no error (#23, 10 December 2026).
    """
    seen: set[str] = set()
    paths = list(files)
    if glob_dir.exists():
        paths += [p for p in sorted(glob_dir.glob(glob_pattern)) if p != exclude]
    for path in paths:
        if not path.exists():
            continue
        with path.open(encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if not line:
                    continue
                try:
                    rec = json.loads(line)
                except ValueError:
                    continue
                digest = rec.get("digest")
                if digest:
                    seen.add(digest)
    return seen


def host_committee_names(
    raw_path: Path = RAW, topics_path: Path = TOPICS,
) -> dict[str, str]:
    """host -> the committee name that actually hosts it, read off its own
    filed letters rather than guessed from the hostname or trusted from
    data/committee-hosts.json (confirmed unreliable: that file's own
    "committee" field names "appropriations.senate.gov" as "House Committee
    on Appropriations" -- right chamber nowhere, wrong chamber in the
    label). Every committee letter's own topics row already carries its
    host committee's exact name as a subject (build/file_batch*.py's own
    convention, e.g. SENATE_APPROPS), so the most common "Committee on"/
    "Select Committee"/caucus-shaped topic among a host's own filed digests
    IS that host's committee name, self-consistently, with no separate
    data source to drift out of sync (#23, 10 December 2026).
    """
    digest_host: dict[str, str] = {}
    for rec in load_raw(raw_path):
        if rec.get("digest") and rec.get("host"):
            digest_host[rec["digest"]] = rec["host"]

    host_counts: dict[str, Counter] = defaultdict(Counter)
    if topics_path.exists():
        with topics_path.open(encoding="utf-8", newline="") as fh:
            for row in csv.reader(fh):
                if not row:
                    continue
                digest = row[0]
                host = digest_host.get(digest)
                if not host:
                    continue
                for topic in (row[1] if len(row) > 1 else "").split(";"):
                    topic = topic.strip()
                    if ("Committee on" in topic or "Select Committee" in topic
                            or topic.endswith(("Caucus", "Coalition"))):
                        host_counts[host][topic] += 1

    return {host: counts.most_common(1)[0][0]
            for host, counts in host_counts.items() if counts}


def _mentions_committee(evidence: str, committee: str | None) -> bool:
    """True when ``evidence`` names ``committee`` as the signer's OWN,
    individually-attributed title -- not just somewhere in the evidence
    text.

    Two things make this precise rather than a bare substring check:

    1. **Signature-restricted.** A joint letter's evidence sometimes quotes
       a shared "opening:" sentence naming every co-signer's committee in
       one breath ("As Vice Chairman of the Senate Committee on Indian
       Affairs and Ranking Member of the Senate Committee on Commerce...")
       before the "signature:"/"signature block:" portion that actually
       names what THIS signer individually signed as. Matching against the
       whole evidence credited a Commerce letter to its Indian Affairs
       Vice Chairman because his own evidence happened to quote that
       shared sentence (confirmed directly against the real letter,
       C6QDHPSOEJFEB6TQM6ML7J4LOHVSDKWN, 10 December 2026) -- his own
       signature line never mentions Commerce at all. When a signature
       marker is present, only the text from its last occurrence onward is
       searched; a row with no such marker (e.g. "rdetail:"-only evidence)
       searches the whole text, same as before.
    2. **Bracket-tolerant.** "[Senate] Committee on X" (the convention for
       an inferred, not printed, chamber word) has its brackets stripped
       before matching, so it still counts as a clean "Senate Committee
       on X" substring.
    """
    if not committee:
        return False
    text = evidence or ""
    marker = max(text.lower().rfind("signature block"), text.lower().rfind("signature"))
    if marker != -1:
        text = text[marker:]
    normalized = text.replace("[", "").replace("]", "")
    return committee in normalized


def primary_and_cosigners(
    rows: list[dict], host_committee: str | None = None,
) -> tuple[str, list[str]]:
    """The one bioguide this record is credited to, and every other
    co-signer's bioguide.

    Primary selection is host-aware, not just role-ranked: a signer whose
    own evidence ties them to the committee that is actually hosting this
    letter outranks every signer who isn't, regardless of ROLE_RANK --
    "the role that makes someone the committee's own voice on a letter
    outranks a co-signer's" (this module's own docstring) means the HOST
    committee's own voice, not whichever signer's role title sounds most
    senior in the abstract. Without this, a joint letter naming several
    full committees' own Ranking Members alongside the host committee's own
    Vice Chair picked a Ranking Member of a DIFFERENT committee as primary
    -- confirmed on 9 of committee-letters batch 10's 30 letters, with
    another ~10-12 where two host-tied cosigners (the Senate and House
    counterparts on a joint subcommittee letter) broke the tie on bioguide
    alone rather than preferring the chamber that actually hosts the
    letter (#23, 10 December 2026). ROLE_RANK (and bioguide, for a tie
    between two equally host-tied or equally non-host-tied signers) still
    decides among signers who are equally host-tied or equally not.
    """
    ordered = sorted(
        rows,
        key=lambda r: (
            0 if _mentions_committee(r.get("evidence", ""), host_committee) else 1,
            *_role_sort_key(r),
        ),
    )
    primary = ordered[0]["bioguide"]
    cosigners = sorted({r["bioguide"] for r in ordered[1:]} - {primary})
    return primary, cosigners


def build_records(
    raw: list[dict], reviewed: set[str], authors: dict[str, list[dict]],
    already_in_corpus: set[str], host_committees: dict[str, str] | None = None,
) -> tuple[list[dict], dict[str, int]]:
    """The output rows, plus counts of what was skipped and why (for the
    --dry-run / stderr report -- idempotency and the exclusion rule above
    are the two things most worth being able to see at a glance)."""
    host_committees = host_committees or {}
    stats = {
        "raw_total": len(raw), "not_filed": 0, "already_in_corpus": 0,
        "no_author_row": 0, "emitted": 0,
    }
    out = []
    for rec in raw:
        digest = rec.get("digest")
        if not digest or digest not in reviewed:
            stats["not_filed"] += 1
            continue
        if digest in already_in_corpus:
            stats["already_in_corpus"] += 1
            continue
        rows = authors.get(digest)
        if not rows:
            stats["no_author_row"] += 1
            continue
        primary, cosigners = primary_and_cosigners(
            rows, host_committees.get(rec.get("host") or ""))
        timestamp = rec.get("timestamp") or ""
        first_seen = (f"{timestamp[:4]}-{timestamp[4:6]}-{timestamp[6:8]}"
                      if len(timestamp) >= 8 else None)
        mimetype = rec.get("mimetype") or ""
        fmt = "pdf" if mimetype.startswith("application/pdf") else "html"
        slug = (rec.get("key") or "").rsplit("/", 1)[-1][:80] or digest
        out.append({
            "bioguide": primary,
            "host": rec.get("host"),
            "key": rec.get("key"),
            "url": rec.get("url"),
            "timestamp": timestamp,
            "mimetype": mimetype,
            "length": rec.get("length"),
            "digest": digest,
            "slug": slug,
            "date": None,
            "date_source": None,
            "first_seen": first_seen,
            "date_best": None,
            "date_precision": None,
            "recipient": None,
            "recipient_canonical": None,
            "subject": None,
            "role": None,
            "cosigners": cosigners,
            "qualifiers": [],
            "format": fmt,
            "source": SOURCE_ISSUE,
        })
        stats["emitted"] += 1
    return out, stats


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--dry-run", action="store_true",
                        help="report counts only; do not write the output shard")
    args = parser.parse_args()

    # Passed explicitly (rather than relying on the functions' own default
    # arguments, which are bound once at import time) so a test that patches
    # the module-level RAW/REVIEWED/AUTHORS/EXISTING_PARSED_* globals is
    # actually honoured here.
    raw = load_raw(RAW)
    reviewed = filed_digests(REVIEWED)
    authors = authors_by_digest(AUTHORS)
    already = existing_corpus_digests(
        EXISTING_PARSED_FILES, EXISTING_PARSED_GLOB_DIR, EXISTING_PARSED_GLOB_PATTERN,
        OUTPUT)
    host_committees = host_committee_names(RAW, TOPICS)

    print(f"raw committee captures: {len(raw):,}", file=sys.stderr)
    print(f"letters-reviewed.csv digests: {len(reviewed):,}", file=sys.stderr)
    print(f"digests already elsewhere in the corpus: {len(already):,}", file=sys.stderr)
    for path in EXISTING_PARSED_FILES:
        print(f"  {'found' if path.exists() else 'MISSING'}: {path}", file=sys.stderr)
    glob_matches = (sorted(EXISTING_PARSED_GLOB_DIR.glob(EXISTING_PARSED_GLOB_PATTERN))
                    if EXISTING_PARSED_GLOB_DIR.exists() else [])
    print(f"  {len(glob_matches)} harvest shard(s) matched", file=sys.stderr)

    records, stats = build_records(raw, reviewed, authors, already, host_committees)
    print(f"not in letters-reviewed.csv: {stats['not_filed']:,}", file=sys.stderr)
    print(f"already represented elsewhere in the corpus: {stats['already_in_corpus']:,}", file=sys.stderr)
    print(f"filed but no letter-authors.csv row: {stats['no_author_row']:,}", file=sys.stderr)
    print(f"emitted: {stats['emitted']:,}", file=sys.stderr)

    if args.dry_run:
        print("--dry-run: not writing", OUTPUT, file=sys.stderr)
        return

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with OUTPUT.open("w", encoding="utf-8") as fh:
        for rec in records:
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
    print(f"wrote {len(records):,} records to {OUTPUT}", file=sys.stderr)


if __name__ == "__main__":
    main()
