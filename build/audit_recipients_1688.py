#!/usr/bin/env python3
"""Measurement pass for issue #1688: flag *candidate* drift between every
already-filed letter's recipient/name-subject data and the current standard
in qa/QA-analysis-recipients.md.

This is a measure-first script. It does not read, re-fetch, or fix any
letter -- it scans the already-filed structured CSVs and prints candidate
counts and example digests per category, so a human can spot-check the
logic before any fix batches are planned. See the issue for the five
categories; each is implemented as a best-effort heuristic over the data
that exists today (no raw letter text, no address blocks), so every
category over-flags somewhat by design -- these are candidates for a human
read, not confirmed drift.

Usage:
    python3 build/audit_recipients_1688.py [--examples N] [--json OUT]

Run from the repository root (reads vocabulary/*.csv, letters-vocabulary-
needs/letters.csv and data/members.json relative to the cwd).
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from collections import defaultdict
from datetime import date
from pathlib import Path

ROOT = Path(".")

RECIPIENTS_CSV = ROOT / "vocabulary" / "letter-recipients.csv"
TOPICS_CSV = ROOT / "vocabulary" / "letter-topics.csv"
REVIEWED_CSV = ROOT / "vocabulary" / "letters-reviewed.csv"
HELD_CSV = ROOT / "letters-vocabulary-needs" / "letters.csv"
MEMBERS_JSON = ROOT / "data" / "members.json"
BACKFILL_MEMBERS_JSON = ROOT / "data" / "backfill-members.json"

CAPACITY_RULE_DATE = date(2026, 12, 2)
AD_HOC_RULE_DATE = date(2026, 12, 4)

GROUP_RECIPIENTS = {
    "United States Senate",
    "United States House of Representatives",
    "United States Congress",
}

NON_PERSON_RECIPIENTS = {
    "The President",
    "(no recipient)",
}

# Keywords that mean a recipient string is institutional (office, company,
# committee, caucus, agency, etc.), not a bare person's name -- so it is
# out of scope for category 1 even though it may contain capitalized words.
INSTITUTION_KEYWORDS = [
    "Department", "Committee", "Caucus", "Office of", "Commission",
    "Administration", "Agency", "Bureau", "Board", "Authority",
    "Corporation", "Inc.", "Inc ", "Council", "Association", "Foundation",
    "Institute", "University", "Senate", "House of Representatives",
    "Congress", "Embassy", "Governor of", "Mayor of", "Attorney General",
    "Secretary of", "State of ", "City of ", "County of ", "Agencies",
    "Executives", "Banks", "Leadership", "Service", "Fund", "Authority",
    "Company", "Companies", "Network", "League", "Union", "Center",
    "Centre", "School", "District", "Program", "Group", "Organization",
    "Society", "Alliance", "Coalition", "Federation", "Partnership",
    "Task Force", "Conference", "Caucus", "The White House",
    "National Climate Advisor",
    # Corporate / company-name signals (not an exhaustive list -- this
    # heuristic still cannot distinguish every company name from a person's
    # name, e.g. a two-word company like "JPMorgan Chase"; see the report's
    # note on this category's known false-positive rate).
    "Industries", "Industry", "Corp", "Co.", "LLC", "L.L.C", "Bank",
    "Systems", "Technologies", "Technology", "Holdings", "Partners",
    "Solutions", "Labs", "Laboratories", "Motors", "Airlines", "Airways",
    "Energy", "Power", "Pharmaceuticals", "Health", "Media", "Mobile",
    "Telecom", "Enterprises", "International", "Global", "Manufacturing",
    "Industries", "Chase", "Insurance", "Financial", "Capital", "Trust",
    "Resources", "Communications", "Studios", "Pictures", "Entertainment",
]

# A fairly conservative "looks like a personal name" shape: two to four
# capitalized words/initials, no digits, no institutional keyword present.
NAME_RE = re.compile(
    r"^[A-Z][a-zA-Z.'-]*(?:\s+[A-Z][a-zA-Z.'-]*){1,3}$"
)

# A *tighter* personal-name shape, used for a lower-noise sub-count: a
# middle initial ("Richard F. Smith") or a generational suffix
# ("John Smith Jr.", "... III") is a strong person-name signal that an
# ordinary two-word company name ("Wells Fargo", "Kaiser Permanente",
# "Delta Air Lines") essentially never has. The broad NAME_RE count below
# is reported too, but it is dominated by legitimately-filed company names
# that happen to be two Title Case words with no corporate-suffix keyword
# -- see the report's note on this category's precision.
TIGHT_NAME_RE = re.compile(
    r"^[A-Z][a-zA-Z'-]+(?:\s+[A-Z]\.){1,2}\s+[A-Z][a-zA-Z'-]+"
    r"(?:\s+(?:Jr\.|Sr\.|II|III|IV))?$"
    r"|^[A-Z][a-zA-Z'-]+\s+[A-Z][a-zA-Z'-]+\s+(?:Jr\.|Sr\.|II|III|IV)$"
)


def looks_like_person_name(s: str) -> bool:
    s = s.strip()
    if not s or s in NON_PERSON_RECIPIENTS or s in GROUP_RECIPIENTS:
        return False
    if any(k in s for k in INSTITUTION_KEYWORDS):
        return False
    return bool(NAME_RE.match(s))


def split_joint(recipient: str) -> list[str]:
    """Split a joint recipient field ('X and Y and Z') into entries.

    Only splits when the recipient string as a WHOLE does not already
    carry an institution keyword -- "National Oceanic and Atmospheric
    Administration" or "Department of the Treasury and Department of
    Energy" must never be split into "National Oceanic" / "Atmospheric
    Administration" fragments, which would wrongly look like person names.
    """
    if any(k in recipient for k in INSTITUTION_KEYWORDS):
        return [recipient]
    parts = [p.strip() for p in re.split(r"\s+and\s+", recipient)]
    return parts if len(parts) > 1 else [recipient]


def load_member_roster() -> set[str]:
    names: set[str] = set()
    for path in (MEMBERS_JSON, BACKFILL_MEMBERS_JSON):
        if path.exists():
            data = json.loads(path.read_text(encoding="utf-8"))
            for row in data:
                n = row.get("name")
                if n:
                    names.add(n.strip())
                last = row.get("last")
                if last:
                    names.add(last.strip())
    return names


def load_csv(path: Path) -> list[dict]:
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--examples", type=int, default=6,
                     help="example digests to keep per category (default 6)")
    ap.add_argument("--json", type=Path, default=None,
                     help="optional path to dump the full result as JSON")
    args = ap.parse_args()

    for p in (RECIPIENTS_CSV, TOPICS_CSV, REVIEWED_CSV, HELD_CSV, MEMBERS_JSON):
        if not p.exists():
            print(f"missing expected file: {p}", file=sys.stderr)
            return 1

    roster = load_member_roster()
    recipients = load_csv(RECIPIENTS_CSV)
    topics = load_csv(TOPICS_CSV)
    reviewed = load_csv(REVIEWED_CSV)
    held = load_csv(HELD_CSV)

    topics_by_digest: dict[str, str] = {r["digest"]: r["topics"] for r in topics}
    reviewed_by_digest: dict[str, dict] = {r["digest"]: r for r in reviewed}

    # ---- Category 1: named person filed as recipient where the rule says
    # the office should be recipient instead (or vice versa for Congress).
    cat1_person_not_office = []  # person-shaped recipient, not a Congress member
    cat1_person_not_office_tight = []  # same, but the tighter name shape
    cat1_group_masking_member = []  # generic chamber recipient where a
    # specific member's name also appears in that letter's topics -- a
    # candidate for the vice-versa case (should have been filed by name).

    for row in recipients:
        digest = row["digest"]
        recipient = row["recipient"]
        entries = split_joint(recipient)
        for entry in entries:
            if looks_like_person_name(entry) and entry not in roster:
                cat1_person_not_office.append((digest, recipient, entry))
                if TIGHT_NAME_RE.match(entry):
                    cat1_person_not_office_tight.append((digest, recipient, entry))
                break  # one flag per row is enough for a count
        if recipient in GROUP_RECIPIENTS:
            letter_topics = topics_by_digest.get(digest, "")
            names_in_topics = [t for t in letter_topics.split(";") if t.strip() in roster]
            if names_in_topics:
                cat1_group_masking_member.append((digest, recipient, ";".join(names_in_topics)))

    # ---- Category 2: committee/caucus addressed with no member named,
    # filed some other way before the explicit rule existed (#1681, 4 Dec
    # 2026). Proxy: letters with recipient "(no recipient)", reviewed
    # before the rule date, whose title or topics mention a committee,
    # caucus, or conference body -- these are candidates that might now
    # resolve to that body as recipient under the now-explicit rule.
    committee_word_re = re.compile(r"\b(Committee|Caucus|Conferees|Conference)\b", re.I)
    cat2_no_recipient_committee_like = []
    for row in recipients:
        if row["recipient"] != "(no recipient)":
            continue
        digest = row["digest"]
        rv = reviewed_by_digest.get(digest)
        if not rv or not rv.get("reviewed"):
            continue
        try:
            reviewed_date = date.fromisoformat(rv["reviewed"][:10])
        except ValueError:
            continue
        if reviewed_date >= AD_HOC_RULE_DATE:
            continue  # already read under the current rule
        title = rv.get("title", "") or ""
        letter_topics = topics_by_digest.get(digest, "")
        haystack = f"{title};{letter_topics}"
        if committee_word_re.search(haystack):
            cat2_no_recipient_committee_like.append((digest, title, reviewed_date.isoformat()))

    # ---- Category 3: office/company recipient never duplicated into
    # letter-topics.csv as a name subject (or duplicated inconsistently).
    cat3_missing_from_topics = []
    for row in recipients:
        digest = row["digest"]
        recipient = row["recipient"]
        if recipient in NON_PERSON_RECIPIENTS or recipient in GROUP_RECIPIENTS:
            continue
        entries = split_joint(recipient)
        letter_topics_raw = topics_by_digest.get(digest)
        if letter_topics_raw is None:
            # No topics row at all for a filed letter with a real recipient.
            cat3_missing_from_topics.append((digest, recipient, "(no letter-topics.csv row at all)"))
            continue
        topic_set = {t.strip() for t in letter_topics_raw.split(";")}
        for entry in entries:
            if entry in NON_PERSON_RECIPIENTS or entry in GROUP_RECIPIENTS:
                continue
            if looks_like_person_name(entry) and entry in roster:
                continue  # Congress "As recipient" exception -- not a name-subject duplication case
            if entry not in topic_set:
                cat3_missing_from_topics.append((digest, recipient, entry))
                break

    # ---- Category 4: held letters that might now be resolvable under the
    # ad hoc-committee / no-recipient rules without a new vocabulary term.
    cat4_keywords = re.compile(
        r"\b(conferee|conferees|ad hoc|no addressee|no recipient|unnamed|"
        r"not named|no named|committee|caucus|leadership)\b", re.I
    )
    cat4_resolvable_candidates = []
    for row in held:
        note = row.get("note", "") or ""
        title = row.get("title", "") or ""
        issue = row.get("issue", "") or ""
        if cat4_keywords.search(f"{title} {note}"):
            cat4_resolvable_candidates.append((row.get("digest", ""), title, issue, note[:160]))

    # ---- Category 5: capacity / CC'd handling applied inconsistently
    # across batches read before vs. after 2 December 2026. Proxy: a
    # Congress-member recipient row with a role word ("Chairman",
    # "Ranking Member", "Speaker", "Majority Leader", "Minority Leader",
    # "Whip") in its *source* text but a blank capacity column, reviewed
    # before the capacity rule existed (or with no reviewed row at all).
    role_word_re = re.compile(
        r"\b(Chairman|Chairwoman|Chair|Ranking Member|Speaker|"
        r"Majority Leader|Minority Leader|Whip)\b"
    )
    cat5_capacity_gap_before = 0
    cat5_capacity_gap_after = 0
    cat5_examples = []
    cc_word_re = re.compile(r"\bcc(?:'d|ed|opied| only)?\b|\bcopied to\b", re.I)
    cat5_cc_gap_before = 0
    cat5_cc_gap_after = 0

    for row in recipients:
        digest = row["digest"]
        recipient = row["recipient"]
        source = row.get("source", "") or ""
        capacity = (row.get("capacity") or "").strip()

        # The capacity/CC rules are scoped to *congressional* recipients
        # (a caucus, committee, chairmanship or ranking membership is a
        # Congress-specific concept) -- restrict both checks to rows where
        # the filed recipient is itself a Congress member, so a company
        # officer's "Chairman and CEO" does not get counted.
        is_congress_recipient = any(e in roster for e in split_joint(recipient))
        if not is_congress_recipient:
            continue

        rv = reviewed_by_digest.get(digest)
        reviewed_date = None
        if rv and rv.get("reviewed"):
            try:
                reviewed_date = date.fromisoformat(rv["reviewed"][:10])
            except ValueError:
                reviewed_date = None
        before = reviewed_date is not None and reviewed_date < CAPACITY_RULE_DATE

        if role_word_re.search(source) and not capacity:
            if before:
                cat5_capacity_gap_before += 1
            else:
                cat5_capacity_gap_after += 1
            if len(cat5_examples) < args.examples:
                cat5_examples.append(("capacity", digest, source[:160], "before" if before else "after/unknown"))

        if cc_word_re.search(source) and "cc only" not in capacity.lower():
            if before:
                cat5_cc_gap_before += 1
            else:
                cat5_cc_gap_after += 1
            if len(cat5_examples) < args.examples * 2:
                cat5_examples.append(("cc", digest, source[:160], "before" if before else "after/unknown"))

    def summarize(name, items, n):
        print(f"\n== {name}: {len(items)} candidates ==")
        for ex in items[:n]:
            print("  -", ex)

    print("Issue #1688 recipient-standard measurement")
    print(f"letter-recipients.csv rows: {len(recipients)}")
    print(f"letter-topics.csv rows: {len(topics)}")
    print(f"letters-reviewed.csv rows: {len(reviewed)}")
    print(f"letters-vocabulary-needs/letters.csv rows: {len(held)}")
    print(f"Congress member roster (names + last names): {len(roster)}")

    summarize("Category 1a (broad): person-shaped recipient not in Congress "
              "roster (office should likely be recipient instead) -- NOTE: "
              "dominated by legitimately-filed two-word company names "
              "(\"Wells Fargo\", \"Kaiser Permanente\"); see 1a-tight below",
              cat1_person_not_office, args.examples)
    summarize("Category 1a (tight): the same, restricted to a middle-"
              "initial or generational-suffix name shape (\"Richard F. "
              "Smith\", \"John Smith Jr.\") that ordinary company names "
              "essentially never match -- the more trustworthy sub-count",
              cat1_person_not_office_tight, args.examples)
    summarize("Category 1b: generic chamber recipient where a specific "
              "member also appears in that letter's topics (possible "
              "vice-versa: should be filed under the member's name)",
              cat1_group_masking_member, args.examples)
    summarize("Category 2: '(no recipient)' reviewed before the ad hoc-"
              "committee rule (4 Dec 2026) whose title/topics mention a "
              "committee/caucus/conference body",
              cat2_no_recipient_committee_like, args.examples)
    summarize("Category 3: recipient (office/company/person) not "
              "duplicated into letter-topics.csv as a name subject",
              cat3_missing_from_topics, args.examples)
    summarize("Category 4: held letters whose note/title suggests they "
              "might now resolve under the ad hoc/no-recipient rules",
              cat4_resolvable_candidates, args.examples)

    print(f"\n== Category 5: capacity/CC applied inconsistently ==")
    print(f"  role word in source, blank capacity, reviewed BEFORE 2 Dec 2026: {cat5_capacity_gap_before}")
    print(f"  role word in source, blank capacity, reviewed AFTER/unreviewed: {cat5_capacity_gap_after}")
    print(f"  cc language in source, capacity not marked 'cc only', reviewed BEFORE 2 Dec 2026: {cat5_cc_gap_before}")
    print(f"  cc language in source, capacity not marked 'cc only', reviewed AFTER/unreviewed: {cat5_cc_gap_after}")
    for ex in cat5_examples[:args.examples * 2]:
        print("  -", ex)

    if args.json:
        result = {
            "counts": {
                "letter_recipients_rows": len(recipients),
                "letter_topics_rows": len(topics),
                "letters_reviewed_rows": len(reviewed),
                "letters_vocabulary_needs_rows": len(held),
                "member_roster_names": len(roster),
                "cat1a_person_not_office": len(cat1_person_not_office),
                "cat1a_person_not_office_tight": len(cat1_person_not_office_tight),
                "cat1b_group_masking_member": len(cat1_group_masking_member),
                "cat2_no_recipient_committee_like": len(cat2_no_recipient_committee_like),
                "cat3_missing_from_topics": len(cat3_missing_from_topics),
                "cat4_resolvable_candidates": len(cat4_resolvable_candidates),
                "cat5_capacity_gap_before": cat5_capacity_gap_before,
                "cat5_capacity_gap_after": cat5_capacity_gap_after,
                "cat5_cc_gap_before": cat5_cc_gap_before,
                "cat5_cc_gap_after": cat5_cc_gap_after,
            },
            "examples": {
                "cat1a_person_not_office": cat1_person_not_office[:50],
                "cat1a_person_not_office_tight": cat1_person_not_office_tight[:50],
                "cat1b_group_masking_member": cat1_group_masking_member[:50],
                "cat2_no_recipient_committee_like": cat2_no_recipient_committee_like[:50],
                "cat3_missing_from_topics": cat3_missing_from_topics[:50],
                "cat4_resolvable_candidates": cat4_resolvable_candidates[:50],
                "cat5_examples": cat5_examples,
            },
        }
        args.json.write_text(json.dumps(result, indent=2), encoding="utf-8")
        print(f"\nWrote full result JSON to {args.json}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
