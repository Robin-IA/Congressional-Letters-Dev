#!/usr/bin/env python3
"""
Measurement script for issue #1688: candidate drift between already-filed
letter recipient/name-subject data and the CURRENT standard in
qa/QA-analysis-recipients.md.

Read-only. Flags CANDIDATES for a later manual batch; does not fix anything.
Run from the repo root that holds vocabulary/ and letters-vocabulary-needs/
(the live data isn't duplicated into a fresh worktree -- see the script's
companion note in the #1688 report for why).

Usage: python3 qa/audit_1688_recipient_drift.py [--samples N] [--root PATH]
"""
import csv
import re
import sys
import os
import argparse
import random
from collections import Counter

CONGRESS_LABELS = {
    "united states house of representatives",
    "united states senate",
    "united states congress",
}

COMMITTEE_CAUCUS_RE = re.compile(r"\b(committee|caucus)\b", re.I)
SUFFIX_RE = re.compile(r"^(Jr\.?|Sr\.?|II|III|IV|V)$", re.I)


def load_csv(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def norm(s):
    return (s or "").strip()


def make_splitter(known_labels):
    """Build a smart_split(label) closure that splits a compound recipient
    label ('Nancy Pelosi, Kevin McCarthy and Mitch McConnell', 'Department
    of Justice, Food and Drug Administration and Drug Enforcement
    Administration') into its individual names/offices -- preferring a
    greedy longest-known-term-label match first, so a multi-word org name
    that itself contains 'and' ('Food and Drug Administration', 'Health and
    Human Services') is not broken apart. Falls back to a naive comma/'and'
    split for text with no matching known term (role+surname lists like
    'Chairmen Barton and Goodlatte' are a known residual source of noise --
    see the caveat in the printed report)."""
    pairs = sorted(
        ({l.strip().lower(): l.strip() for l in known_labels}).items(),
        key=lambda kv: len(kv[1]), reverse=True,
    )

    def smart_split(label, depth=0):
        label = label.strip(" ,")
        if not label or depth > 8:
            return [label] if label else []
        low = label.lower()
        for cl, orig in pairs:
            if low.startswith(cl):
                rest = label[len(orig):]
                rest = rest.lstrip(" ,")
                rest = re.sub(r"^(and)\s+", "", rest, flags=re.I)
                return [label[: len(orig)]] + smart_split(rest, depth + 1)
        m = re.search(r",|\s+and\s+", label, re.I)
        if m:
            head = label[: m.start()].strip()
            tail = label[m.end():].strip()
            res = [head] if head else []
            return res + smart_split(tail, depth + 1)
        return [label]

    return smart_split


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--samples", type=int, default=5,
                     help="number of example rows to print per category")
    ap.add_argument("--root", default=".",
                     help="repo root containing vocabulary/ and "
                          "letters-vocabulary-needs/ (defaults to cwd)")
    args = ap.parse_args()

    def p(*parts):
        return os.path.join(args.root, *parts)

    terms = load_csv(p("vocabulary", "terms.csv"))
    recipients = load_csv(p("vocabulary", "letter-recipients.csv"))
    topics = load_csv(p("vocabulary", "letter-topics.csv"))
    needs = load_csv(p("letters-vocabulary-needs", "letters.csv"))

    by_label = {}
    for t in terms:
        by_label.setdefault(norm(t["label"]).lower(), t)

    def is_congress_label(label):
        """True if a single (non-compound) label is a Congress 'As recipient'
        case: a member, a committee/caucus, or a chamber/Congress itself."""
        low = norm(label).lower()
        if low in CONGRESS_LABELS:
            return True
        t = by_label.get(low)
        if t is not None:
            if t["kind"] == "member":
                return True
            if t["kind"] == "topic" and t.get("facet") == "caucus":
                return True
            if COMMITTEE_CAUCUS_RE.search(t["label"]):
                return True
        elif COMMITTEE_CAUCUS_RE.search(label):
            return True  # committee/caucus-shaped name not yet in terms.csv
        return False

    def is_person_kind(label):
        t = by_label.get(norm(label).lower())
        return t is not None and t["kind"] == "person"

    known_labels = [
        t["label"] for t in terms if t["kind"] in ("organization", "office", "member")
    ]
    split_compound = make_splitter(known_labels)

    # Build topics-by-digest
    topics_by_digest = {}
    for row in topics:
        d = row["digest"]
        vals = [norm(v) for v in norm(row.get("topics", "")).split(";") if norm(v)]
        topics_by_digest[d] = vals
    topics_lower_by_digest = {
        d: {v.lower() for v in vals} for d, vals in topics_by_digest.items()
    }

    recipients_by_digest = {r["digest"]: r for r in recipients}

    # ---- Category 1: a named private/foreign person filed as recipient
    # where the current rule says an office should have been recorded
    # instead. (Congress members are excluded -- they ARE the recipient
    # under the exception.) Compound labels are split first.
    cat1_person_not_office = []
    for r in recipients:
        label = norm(r["recipient"])
        if not label or label == "(no recipient)":
            continue
        for sub in split_compound(label):
            if is_congress_label(sub):
                continue
            if is_person_kind(sub):
                cat1_person_not_office.append((r["digest"], sub, label))

    # ---- Category 2: a committee/caucus named in letter-topics.csv for a
    # digest that has NO letter-recipients.csv row at all. (Where a
    # recipient row DOES exist -- e.g. the chair+ranking members filed "As
    # recipient" per the current rule -- that is correct behaviour, not
    # drift, so it is excluded rather than flagged.)
    committee_caucus_terms = {
        norm(t["label"]).lower()
        for t in terms
        if (t["kind"] == "topic" and t.get("facet") == "caucus")
        or COMMITTEE_CAUCUS_RE.search(t["label"])
    }
    cat2_committee_topic_no_recipient_row = []
    for d, vals in topics_by_digest.items():
        if d in recipients_by_digest:
            continue
        for v in vals:
            if v.lower() in committee_caucus_terms:
                cat2_committee_topic_no_recipient_row.append((d, v))

    # ---- Category 3: a non-Congress recipient (office/organization/company)
    # whose name was never duplicated into letter-topics.csv as a name
    # subject for the same digest, split for compound ("X and Y") labels.
    cat3_recipient_not_in_topics = []
    for r in recipients:
        label = norm(r["recipient"])
        if not label or label == "(no recipient)":
            continue
        d = r["digest"]
        tset = topics_lower_by_digest.get(d)
        if tset is None:
            continue  # no topics row at all for this digest -- a different gap
        for sub in split_compound(label):
            if is_congress_label(sub):
                continue
            if sub.lower() not in tset:
                cat3_recipient_not_in_topics.append((d, sub, label))

    # ---- Category 4: held letters in letters-vocabulary-needs/letters.csv
    # whose note suggests they might be resolvable today under the ad-hoc
    # committee (#1681) or no-recipient conventions.
    AD_HOC_RE = re.compile(
        r"(no (named )?recipient|no addressee|unnamed|ad[- ]?hoc|dear .*conferees|"
        r"committee|caucus|no (individual )?member named|leadership)",
        re.I,
    )
    cat4_resolvable_holds = []
    for row in needs:
        note = norm(row.get("note", ""))
        if AD_HOC_RE.search(note):
            cat4_resolvable_holds.append((row["digest"], row.get("issue", ""), note[:160]))

    # ---- Category 5: capacity/CC'd consistency -- flag as needing manual
    # sampling; report what can be measured mechanically (prevalence only).
    capacity_filled = sum(1 for r in recipients if norm(r.get("capacity")))
    capacity_blank = len(recipients) - capacity_filled
    cc_marked = sum(1 for r in recipients if "cc only" in norm(r.get("capacity", "")).lower())

    # ---------------- report ----------------
    print("=" * 78)
    print("Issue #1688 -- recipient/name-subject drift measurement")
    print("=" * 78)
    print(f"vocabulary/letter-recipients.csv rows: {len(recipients)}")
    print(f"vocabulary/letter-topics.csv rows:     {len(topics)}")
    print(f"vocabulary/terms.csv rows:             {len(terms)}")
    print(f"letters-vocabulary-needs/letters.csv rows (held): {len(needs)}")
    print()

    table = [
        ("1. Named person (non-Congress) filed as recipient where the current rule "
         "says the office should be recorded instead",
         len(cat1_person_not_office)),
        ("2. Committee/caucus named in letter-topics.csv with NO letter-recipients.csv "
         "row at all for that digest",
         len(cat2_committee_topic_no_recipient_row)),
        ("3. Non-Congress recipient (office/org/company) never duplicated into "
         "letter-topics.csv as a name",
         len(cat3_recipient_not_in_topics)),
        ("4. Held letters whose note suggests resolvability under the now-documented "
         "ad-hoc-committee / no-recipient rules",
         len(cat4_resolvable_holds)),
    ]
    width = 86
    print(f"{'Category':<{width-9}} {'Count':>8}")
    print("-" * width)
    for name, count in table:
        print(f"{name:<{width-9}} {count:>8}")
    print("-" * width)
    print(f"{'TOTAL candidate rows (categories 1-4, not de-duplicated across categories)':<{width-9}} "
          f"{sum(c for _, c in table):>8}")
    print()

    print("Category 5 (capacity/CC'd consistency) -- flagged as needing manual "
          "sampling, not a clean mechanical check: there is no per-row read-date "
          "to split batches before/after 2 December 2026.")
    print(f"  letter-recipients.csv rows with capacity filled: {capacity_filled}")
    print(f"  letter-recipients.csv rows with capacity blank:  {capacity_blank}")
    print(f"  rows with capacity text containing 'cc only':    {cc_marked}")
    print()

    print("NOTE on what is NOT mechanically measured here: the 'vice versa' half of "
          "category 1 (a letter that reads as a Congress 'As recipient' case but was "
          "filed under an office/organization instead) cannot be detected from the "
          "CSVs alone -- it requires reading the letter's own address block. Not "
          "measured; needs manual sampling if Robin wants a signal on it.")
    print("A second residual noise source in categories 1 and 3: a handful of older "
          "recipient rows record a role+surname list ('Chairmen Barton and Goodlatte') "
          "rather than full names, which matches no known term and so isn't "
          "recognised as a single compound entity by the splitter -- expect a small "
          "amount of false-positive noise of this shape in the samples below.")
    print()

    def show(label, rows_, n=None):
        n = n if n is not None else args.samples
        random.seed(1234)
        pool = rows_ if len(rows_) <= n else random.sample(rows_, n)
        print(f"-- sample of {label} (showing {len(pool)} of {len(rows_)}) --")
        for row in pool:
            print("   ", row)
        print()

    show("1. person-kind recipient, non-Congress", cat1_person_not_office)
    show("2. committee/caucus topic, no recipient row at all", cat2_committee_topic_no_recipient_row)
    show("3. recipient missing from letter-topics.csv", cat3_recipient_not_in_topics)
    show("4. held letters possibly resolvable now", cat4_resolvable_holds)

    return 0


if __name__ == "__main__":
    sys.exit(main())
