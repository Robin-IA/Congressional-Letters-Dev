#!/usr/bin/env python3
"""Measurement pass for #1862: re-check every filed letter's authorship
against the *current* standard in qa/QA-analysis-authorship.md.

This is explicitly measure-first (#1862): it makes no changes to any
vocabulary file. It re-runs today's holder-check / committee-detector /
caucus-detector logic (the same modules build_congress.py and
resolve_cosigners.py use -- imported live from --root/build, never
reimplemented) against every already-filed row and reports counts and a
handful of example digests per category, so a human can spot-check the
logic before any fix batches are planned.

    python3 -I build/audit_authorship_1862.py --root /path/to/checkout

``--root`` should be a checkout that actually has the gitignored derived
data this needs to read (data/letters-parsed.jsonl and the
harvest/letters/letters-parsed-*.jsonl shards, data/legislators/*.json,
data/letter-text.jsonl, data/letter-ocr.jsonl) -- typically the Mac's live
checkout, not a fresh worktree (see this repository's own CLAUDE.md on why
a fresh worktree has none of these). This script only reads; it never
writes into --root.

Four categories, matching the issue:

1. holder-check: a "posted" row in vocabulary/letter-authors.csv whose
   bioguide does not match what address_holders.place() computes today for
   any of that digest's actual postings (its URL + the letter's own best
   date + that posting's first capture) -- the #1797 bug class, checked for
   every digest, not just the two hosts #1797 itself sampled by hand.
2. committee/caucus co-authorship: a digest committees.by_digest() or
   caucuses.by_digest() finds speaking AS a committee or caucus, but whose
   letter-authors.csv rows are only the posting member (no chair/ranking
   member/leadership-style role) and whose letter-topics.csv row does not
   name that committee/caucus either.
3. repost-resolution candidates: a "posted" holder-check mismatch (category
   1) whose *computed* attribution is one of the four resolutions
   (after_service/earlier_office/after_move/posted_later) rather than a
   clean "none", and whose recorded note/evidence does not already mention
   that resolution -- i.e. a letter that might need one of the four
   explicit resolutions applied, filed before they were explicit.
4. #1407 candidates: a hand-corrected date (vocabulary/letter-dates.csv)
   whose Congress (by the recorded date) differs from the Congress its
   first capture falls in, where the correction's own note does not mention
   any of the resolution/']#1407 vocabulary -- i.e. a date correction made
   without visibly reasoning about capture-vs-letter-date placement.

Every category's criterion is a *candidate* signal for human review, not a
verdict -- false positives are expected and the point of this pass is to
measure, not fix (#1862).
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT_HERE = Path(__file__).resolve().parents[1]

COMMITTEE_STYLE_ROLES = {
    "chair", "ranking_member", "subcommittee_chair", "subcommittee_ranking_member",
    "vice_chair", "vice_chairman", "acting_chair", "acting_ranking_member",
    "coalition_chair_administration", "coalition_chair_communications",
    "subcommittee_vice_chair",
}
RESOLUTION_WORDS = ("posted_later", "posted later", "earlier_office", "earlier office",
                    "after_service", "after service", "after_move", "after move",
                    "reposted", "later_holder", "later holder", "#1407", "late capture",
                    "captured-by", "captured by")


def load_module(root: Path, name: str):
    import importlib
    build_dir = str(root / "build")
    if build_dir not in sys.path:
        sys.path.insert(0, build_dir)
    return importlib.import_module(name)


def read_csv(path: Path):
    if not path.exists():
        return []
    with path.open(newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def congress_of(date: str, resolve_cosigners) -> int | None:
    return resolve_cosigners.congress_of(date)


def load_postings(root: Path) -> dict[str, list[dict]]:
    """digest -> [{"url":, "host":, "bioguide":, "first_seen":, "date_best":}]
    from every parsed-letters shard this machine has (gitignored, so a fresh
    worktree sees none -- run with --root pointed at a checkout that has
    harvested, same as resolve_cosigners.py's own PARSED/PARSED_GLOB)."""
    paths = [root / "data" / "letters-parsed.jsonl",
             root / "data" / "letters-119-departed-parsed.jsonl",
             *sorted(root.glob("harvest/letters/letters-parsed-*.jsonl"))]
    out: dict[str, list[dict]] = defaultdict(list)
    seen_keys = set()
    for p in paths:
        if not p.exists():
            continue
        with p.open(encoding="utf-8") as fh:
            for line in fh:
                try:
                    rec = json.loads(line)
                except ValueError:
                    continue
                key = rec.get("key")
                if key and key in seen_keys:
                    continue
                if key:
                    seen_keys.add(key)
                d = rec.get("digest")
                if not d or not rec.get("url"):
                    continue
                out[d].append(rec)
    return out


def best_dates(root: Path, resolve_cosigners, letter_text) -> dict[str, str]:
    """digest -> best content date, exactly resolve_cosigners.digest_info()'s
    own order (hand date, else a within-bound letterhead, else the parsed
    date_best) -- reused rather than reimplemented."""
    info = resolve_cosigners.digest_info()
    return {d: m["date"] for d, m in info.items() if m.get("date")}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--root", default=str(ROOT_HERE),
                    help="checkout to read data from (default: this repo's own root, "
                         "which lacks the gitignored derived data on a fresh worktree)")
    ap.add_argument("--examples", type=int, default=6, help="example digests per category")
    ap.add_argument("--json-out", default=None, help="also write the full result as JSON")
    args = ap.parse_args()
    root = Path(args.root).resolve()

    ah = load_module(root, "address_holders")
    committees = load_module(root, "committees")
    caucuses = load_module(root, "caucuses")
    resolve_cosigners = load_module(root, "resolve_cosigners")
    letter_text = load_module(root, "letter_text")

    print(f"reading data from {root}", file=sys.stderr)

    authors_rows = read_csv(root / "vocabulary" / "letter-authors.csv")
    by_digest_authors: dict[str, list[dict]] = defaultdict(list)
    for r in authors_rows:
        by_digest_authors[r["digest"]].append(r)
    print(f"{len(authors_rows):,} letter-authors.csv rows, {len(by_digest_authors):,} digests",
          file=sys.stderr)

    reviewed_rows = read_csv(root / "vocabulary" / "letters-reviewed.csv")
    note_by_digest = {r["digest"]: (r.get("note") or "") for r in reviewed_rows}

    dates_rows = read_csv(root / "vocabulary" / "letter-dates.csv")
    hand_date_by_digest = {r["digest"]: (r.get("date") or "", r.get("source") or "")
                           for r in dates_rows}

    topics_rows = read_csv(root / "vocabulary" / "letter-topics.csv")
    topics_by_digest = {r["digest"]: (r.get("topics") or "") for r in topics_rows}

    print("building the address-holders index (today's code, today's data)...", file=sys.stderr)
    holdings = ah.load() if (root / "data" / "address-holders.csv").exists() else []
    idx = ah.index(holdings)
    print(f"{len(holdings):,} holdings loaded", file=sys.stderr)

    print("loading postings (data/letters-parsed.jsonl + harvest shards)...", file=sys.stderr)
    postings = load_postings(root)
    print(f"{len(postings):,} digests with at least one posting record", file=sys.stderr)

    # ---------------------------------------------------------- category 1/3
    cat1 = []  # holder-check mismatches
    cat3 = []  # repost-resolution candidates (subset of cat1)
    checked_posted_digests = 0
    for digest, rows in by_digest_authors.items():
        posted_bids = {r["bioguide"] for r in rows if r.get("role") == "posted"}
        if not posted_bids:
            continue
        recs = postings.get(digest)
        if not recs:
            continue  # no posting record on this machine to re-check against
        checked_posted_digests += 1
        computed = []
        for rec in recs:
            date = rec.get("date_best") or rec.get("date") or ""
            cap = rec.get("first_seen") or ""
            att = ah.place(idx, rec["url"], date, cap)
            computed.append((rec["url"], date, cap, att))
        computed_bids = {a.bioguide_id for (_, _, _, a) in computed
                         if a.bioguide_id and a.attribution not in ("none", "caucus")}
        if posted_bids & computed_bids:
            continue  # at least one posting matches today's logic -- not a mismatch
        if not computed_bids:
            continue  # today's logic finds nobody either -- nothing to compare against
        attributions = sorted({a.attribution for (_, _, _, a) in computed if a.bioguide_id})
        entry = {
            "digest": digest,
            "recorded_posted": sorted(posted_bids),
            "computed": [{"url": u, "date": d, "first_capture": c,
                          "bioguide_id": a.bioguide_id, "attribution": a.attribution}
                         for (u, d, c, a) in computed],
        }
        # The four explicit repost resolutions (QA-analysis-authorship.md step
        # 5) map to these attribute()/place() strings; "holder" and
        # "rsc_chair" are an ordinary (if reused-host) holder match, not one
        # of the four, so a mismatch there is the plain #1797 bug class
        # (category 1), not an un-applied resolution (category 3).
        is_resolution = any(a in ("after_service", "earlier_office", "after_move", "posted_later")
                           for a in attributions)
        if is_resolution:
            note = note_by_digest.get(digest, "")
            if not any(w in note.lower() for w in RESOLUTION_WORDS):
                cat3.append(entry)
                continue
        cat1.append(entry)

    # -------------------------------------------------------------- category 2
    print("running committees.by_digest() and caucuses.by_digest() (today's detectors)...",
          file=sys.stderr)
    committee_letters = committees.by_digest()
    caucus_letters = caucuses.by_digest()
    cat2 = []
    for digest, (house, senate, why) in committee_letters.items():
        labels = set(house) | set(senate)
        _check_cat2(digest, labels, "committee", by_digest_authors, topics_by_digest, cat2)
    for digest, (labels, rule) in caucus_letters.items():
        _check_cat2(digest, set(labels), "caucus", by_digest_authors, topics_by_digest, cat2)

    # -------------------------------------------------------------- category 4
    cat4 = []
    for digest, (date, source) in hand_date_by_digest.items():
        if not date:
            continue
        recs = postings.get(digest) or []
        caps = [r.get("first_seen") for r in recs if r.get("first_seen")]
        if not caps:
            continue
        n_date = congress_of(date, resolve_cosigners)
        n_caps = {congress_of(c, resolve_cosigners) for c in caps}
        n_caps.discard(None)
        if n_date is None or not n_caps or n_date in n_caps:
            continue
        note = note_by_digest.get(digest, "")
        if any(w in (source + " " + note).lower() for w in RESOLUTION_WORDS):
            continue
        cat4.append({
            "digest": digest, "recorded_date": date, "date_source": source,
            "date_congress": n_date, "capture_congresses": sorted(n_caps),
            "note": note[:200],
        })

    # ----------------------------------------------------------------- report
    report = {
        "root": str(root),
        "digests_with_posted_role": len(by_digest_authors),
        "digests_with_posted_role_checked_against_a_posting_record": checked_posted_digests,
        "category_1_holder_check_mismatches": len(cat1),
        "category_2_committee_caucus_missing_coauthor": len(cat2),
        "category_3_repost_resolution_candidates": len(cat3),
        "category_4_congress_1407_candidates": len(cat4),
    }
    print("\n=== counts ===")
    for k, v in report.items():
        print(f"{k}: {v}")

    for label, rows in (("category 1 (holder-check mismatches)", cat1),
                        ("category 2 (committee/caucus missing co-author)", cat2),
                        ("category 3 (repost-resolution candidates)", cat3),
                        ("category 4 (#1407 Congress-routing candidates)", cat4)):
        print(f"\n=== {label}: {len(rows)} ===")
        for r in rows[:args.examples]:
            print(json.dumps(r, indent=2, default=str))

    if args.json_out:
        Path(args.json_out).write_text(json.dumps(
            {"report": report, "category_1": cat1, "category_2": cat2,
             "category_3": cat3, "category_4": cat4}, indent=2, default=str),
            encoding="utf-8")
        print(f"\nfull result written to {args.json_out}", file=sys.stderr)
    return 0


def _check_cat2(digest, labels, kind, by_digest_authors, topics_by_digest, out):
    if not labels:
        return
    rows = by_digest_authors.get(digest, [])
    has_leadership_role = any(r.get("role") in COMMITTEE_STYLE_ROLES for r in rows)
    topics = (topics_by_digest.get(digest, "") or "").lower()
    named_in_topics = any(lab.lower() in topics for lab in labels)
    if has_leadership_role or named_in_topics:
        return
    out.append({
        "digest": digest, "kind": kind, "labels": sorted(labels),
        "recorded_roles": sorted({r.get("role") for r in rows}),
        "topics": topics_by_digest.get(digest, ""),
    })


if __name__ == "__main__":
    raise SystemExit(main())
