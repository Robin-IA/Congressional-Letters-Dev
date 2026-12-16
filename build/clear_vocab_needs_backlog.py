#!/usr/bin/env python3
"""One-off: clear the highest-impact entries of letters-vocabulary-needs/letters.csv.

Most proposed_subjects in that backlog turn out to already have an accepted
vocabulary/reviews.csv row (added by later committee-letter batches that never
circled back to clear this file) -- they are not missing vocabulary at all,
just unfiled letters. A smaller number of proposed subjects are genuinely new
organizations; those are added as new vocabulary/reviews.csv + hierarchy.csv
rows first, in NEW_TERMS below, so the same pass can file their letters too.

Run once, from ~/ia/congressional-member-letters-vocabneeds (never the live
checkout).
"""
import csv
import sys
from pathlib import Path
from collections import defaultdict

ROOT = Path(__file__).resolve().parents[1]
VOCAB = ROOT / "vocabulary"
NEEDS = ROOT / "letters-vocabulary-needs" / "letters.csv"
FILED_DATE = "2026-12-16"
SRC = "Claude, letters-vocabulary-needs backlog clear (#221)"

# Genuinely missing organizations: (label, kind, broader, reason)
NEW_TERMS = [
    ("Rebuilding America's Middle Class", "organization", "Associations and other organizations",
     "new term needed by the edworkforce.house.gov committee-letter reading, batch 6 (#23): a coalition of community colleges supporting H.R. 2117"),
    ("Council of the Great City Schools", "organization", "Associations and other organizations",
     "new term needed by the edlabor.house.gov committee-letter reading, batch 11 (#23): supporting H.R. 2187"),
    ("Rebuild America's Schools", "organization", "Associations and other organizations",
     "new term needed by the letters-vocabulary-needs backlog clear (#221)"),
    ("American Association of Colleges for Teacher Education", "organization", "Associations and other organizations",
     "new term needed by the letters-vocabulary-needs backlog clear (#221)"),
    ("National Alliance for Public Charter Schools", "organization", "Associations and other organizations",
     "new term needed by the letters-vocabulary-needs backlog clear (#221)"),
    ("Coalition for a Democratic Workplace", "organization", "Associations and other organizations",
     "new term needed by the letters-vocabulary-needs backlog clear (#221)"),
    ("IT Operations LLC", "organization", "Companies",
     "new term needed by the judiciary.house.gov committee-letter reading, batch 6 (#23, #2073): the Ivanka Trump brand's parent company signs its reply as IT Operations LLC"),
    ("Association for Career and Technical Education", "organization", "Associations and other organizations",
     "new term needed by the letters-vocabulary-needs backlog clear (#221)"),
    ("Early Care and Education Consortium", "organization", "Associations and other organizations",
     "new term needed by the letters-vocabulary-needs backlog clear (#221)"),
    ("Californians for School Facilities", "organization", "Associations and other organizations",
     "new term needed by the edlabor.house.gov committee-letter reading, batch 12 (#23, #2073): supporting H.R. 3221"),
    ("Autism National Committee", "organization", "Associations and other organizations",
     "new term needed by the letters-vocabulary-needs backlog clear (#221)"),
    ("Afterschool Alliance", "organization", "Associations and other organizations",
     "new term needed by the letters-vocabulary-needs backlog clear (#221)"),
    ("Opportunity Nation", "organization", "Associations and other organizations",
     "new term needed by the letters-vocabulary-needs backlog clear (#221)"),
    ("Catholic Health East", "organization", "Companies",
     "new term needed by the energycommerce.house.gov committee-letter reading, batch 58 (#23): one of 10 hospital systems asked 21 questions on billing by Chairmen Barton and Whitfield"),
    ("Catholic Health Initiatives", "organization", "Companies",
     "new term needed by the energycommerce.house.gov committee-letter reading, batch 58 (#23): one of 10 hospital systems asked 21 questions on billing by Chairmen Barton and Whitfield"),
    ("Adventist Health", "organization", "Companies",
     "new term needed by the energycommerce.house.gov committee-letter reading, batch 58 (#23): one of 10 hospital systems asked 21 questions on billing by Chairmen Barton and Whitfield"),
    ("Sutter Health", "organization", "Companies",
     "new term needed by the energycommerce.house.gov committee-letter reading, batch 58 (#23): one of 10 hospital systems asked 21 questions on billing by Chairmen Barton and Whitfield"),
]


def load_csv(path):
    with path.open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def append_rows(path, fieldnames, rows):
    if not rows:
        return
    with path.open("a", newline="\n", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        for r in rows:
            w.writerow([r[f] for f in fieldnames])


def main():
    dry_run = "--dry-run" in sys.argv

    # --- Part 1: add the genuinely missing terms ------------------------
    review_rows = load_csv(VOCAB / "reviews.csv")
    review_fields = list(review_rows[0].keys())
    existing_targets = {(r["target"] or "").strip().lower() for r in review_rows
                         if r["decision"] == "merge" and r["kind"] in ("organization", "office")
                         and r["status"] == "accepted"}

    hier_rows = load_csv(VOCAB / "hierarchy.csv")
    hier_terms = {r["term"] for r in hier_rows}

    new_review_rows = []
    new_hier_rows = []
    added_labels = []
    for label, kind, broader, reason in NEW_TERMS:
        if label.lower() in existing_targets:
            print(f"  already accepted, skipping NEW_TERMS entry: {label}", file=sys.stderr)
            continue
        new_review_rows.append({
            "candidate": label, "letters": "", "decision": "merge", "target": label,
            "abbreviation": "", "kind": kind, "broader": broader, "reason": reason,
            "status": "accepted",
        })
        if label not in hier_terms:
            new_hier_rows.append({"term": label, "broader": broader})
        added_labels.append(label)

    if not dry_run:
        append_rows(VOCAB / "reviews.csv", review_fields, new_review_rows)
        append_rows(VOCAB / "hierarchy.csv", ["term", "broader"], new_hier_rows)

    # Recompute the accepted-organization/office set with the new terms folded in.
    accepted_org = dict(existing_targets and {} or {})
    accepted_org = {}
    for r in review_rows + new_review_rows:
        if r["decision"] == "merge" and r["kind"] in ("organization", "office") \
                and r["status"] == "accepted" and (r["target"] or "").strip():
            accepted_org[r["target"].strip().lower()] = r["target"].strip()

    terms_csv_rows = load_csv(VOCAB / "terms.csv")
    preferred = {r["label"].strip().lower(): r["label"].strip() for r in terms_csv_rows
                 if r.get("kind") in ("organization", "office", "member") and r.get("status") == "preferred"}

    def resolve(label):
        key = label.strip().lower()
        return accepted_org.get(key) or preferred.get(key)

    # --- Part 2: find which digests in the backlog are now fully ready --
    needs_rows = load_csv(NEEDS)
    by_digest = defaultdict(list)
    for r in needs_rows:
        by_digest[r["digest"]].append(r)

    already_filed = {r["digest"] for r in load_csv(VOCAB / "letters-reviewed.csv")}

    topic_rows_existing = load_csv(VOCAB / "letter-topics.csv")
    last_topics_by_digest = {}
    for r in topic_rows_existing:
        last_topics_by_digest[r["digest"]] = r["topics"]  # last row wins; file is append-ordered

    to_file = []       # (digest, rows, resolved_labels)
    already_filed_clear = []   # digests already filed elsewhere, safe to drop from backlog
    already_filed_amend = []   # digests already filed elsewhere but missing the resolved topic(s)
    skipped_reasons = defaultdict(int)

    for d, rs in by_digest.items():
        if d in already_filed:
            subj_rows = [r for r in rs if r["proposed_subjects"].strip()
                         and r["proposed_subjects"].strip() != "-"
                         and ";" not in r["proposed_subjects"]]
            if len(subj_rows) == len(rs) and subj_rows:
                resolved = [resolve(r["proposed_subjects"]) for r in subj_rows]
                if all(resolved):
                    existing = (last_topics_by_digest.get(d, "") or "").split(";")
                    existing = [t for t in existing if t.strip()]
                    missing = [lab for lab in resolved if lab not in existing]
                    if missing:
                        already_filed_amend.append((d, existing, missing))
                        continue
            already_filed_clear.append(d)
            continue
        subj_rows = [r for r in rs if r["proposed_subjects"].strip()
                     and r["proposed_subjects"].strip() != "-"
                     and ";" not in r["proposed_subjects"]]
        if len(subj_rows) != len(rs) or not subj_rows:
            skipped_reasons["dash/multi/blank mixed in"] += 1
            continue
        if not all(r["title"].strip() and r["date"].strip() for r in rs):
            skipped_reasons["missing title/date"] += 1
            continue
        resolved = [resolve(r["proposed_subjects"]) for r in subj_rows]
        if all(resolved):
            to_file.append((d, rs, resolved))
        elif any(resolved):
            skipped_reasons["partially resolved (some subjects still missing)"] += 1
        else:
            skipped_reasons["not resolved"] += 1

    print(f"New terms added: {len(added_labels)}")
    print(f"Digests already filed elsewhere, topics already complete (dropping from backlog only): {len(already_filed_clear)}")
    print(f"Digests already filed elsewhere, topics amended with the resolved term: {len(already_filed_amend)}")
    print(f"Digests to file now: {len(to_file)}")
    for reason, n in skipped_reasons.items():
        print(f"  left in backlog ({reason}): {n}")

    # --- Part 3: write the filing rows -----------------------------------
    title_rows, date_rows, topic_rows, reviewed_rows = [], [], [], []
    filed_digest_set = set()
    for d, rs, resolved in to_file:
        base = rs[0]
        existing_topics = [t for t in base["topics"].split(";") if t.strip()]
        all_topics = existing_topics + [lab for lab in resolved if lab not in existing_topics]
        note = base["note"]
        terms_note = ", ".join(sorted(set(resolved)))
        full_note = (f"{note} Filed from the letters-vocabulary-needs backlog clear (#221); "
                     f"vocabulary term(s) already accepted: {terms_note}.")
        title_rows.append({"digest": d, "title": base["title"], "source": SRC})
        date_rows.append({"digest": d, "date": base["date"], "precision": "day", "source": SRC})
        topic_rows.append({"digest": d, "topics": ";".join(all_topics), "source": SRC})
        reviewed_rows.append({"digest": d, "reviewed": FILED_DATE, "title": "yes", "date": "yes",
                               "topics": "yes", "filing": "yes", "note": full_note, "date_audited": ""})
        filed_digest_set.add(d)

    amend_source = "Claude, letters-vocabulary-needs backlog clear (#221): topic added for a vocabulary term accepted after this letter was first filed"
    for d, existing, missing in already_filed_amend:
        topic_rows.append({"digest": d, "topics": ";".join(existing + missing), "source": amend_source})

    if not dry_run:
        append_rows(VOCAB / "letter-titles.csv", ["digest", "title", "source"], title_rows)
        append_rows(VOCAB / "letter-dates.csv", ["digest", "date", "precision", "source"], date_rows)
        append_rows(VOCAB / "letter-topics.csv", ["digest", "topics", "source"], topic_rows)
        append_rows(VOCAB / "letters-reviewed.csv",
                     ["digest", "reviewed", "title", "date", "topics", "filing", "note", "date_audited"],
                     reviewed_rows)

    # --- Part 4: rewrite letters-vocabulary-needs/letters.csv, dropping filed/cleared rows --
    drop_digests = filed_digest_set | set(already_filed_clear) | {d for d, _, _ in already_filed_amend}
    remaining = [r for r in needs_rows if r["digest"] not in drop_digests]
    print(f"Backlog rows before: {len(needs_rows)}, after: {len(remaining)} "
          f"(dropped {len(needs_rows) - len(remaining)} rows across {len(drop_digests)} digests)")

    if not dry_run:
        fieldnames = list(needs_rows[0].keys())
        with NEEDS.open("w", newline="\n", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=fieldnames, lineterminator="\n")
            w.writeheader()
            for r in remaining:
                w.writerow(r)

    print(f"Dry run: {dry_run}")


if __name__ == "__main__":
    main()
