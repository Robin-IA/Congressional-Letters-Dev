#!/usr/bin/env python3
"""Turn the filed, QA'd caucus letters of issue #1915 into a corpus shard.

    python3 build/caucus_letters_to_corpus.py
    python3 build/caucus_letters_to_corpus.py --dry-run

PR #1916 (piece 1 of #1915) harvested the 90 dedicated-hostname caucus
sites and filed batch 1's 16 new letters (all from
bluedogs-gluesenkampperez.house.gov, the Blue Dog Coalition) into the
shared vocabulary CSVs -- letters-reviewed.csv, letter-authors.csv,
letter-dates.csv, letter-recipients.csv, letter-titles.csv,
letter-topics.csv. None of this has ever reached build_congress.py:
all_letters() only reads data/letters-parsed.jsonl and the
harvest/letters/letters-parsed-*.jsonl shards, and has never heard of
data/caucus-letters-raw.jsonl or the caucus vocabulary rows. This script is
that adapter.

This is the caucus-letters counterpart of build/committee_letters_to_corpus.py
(#23) and uses exactly the same mechanism -- see that module's docstring for
the full explanation of *why* it works. In short: build_congress.py's
sort_letters() gives a record carrying a truthy "format" field direct
bioguide credit, placed by date rather than by address-matching (which
could never work for a caucus host anyway, since address_holders.py maps
*member* sites to the member who held them, and a caucus website is never
any one member's own address).

Each output record carries exactly the fields build_congress.py's format
branch and all_letters() need (see committee_letters_to_corpus.py's
docstring for the full field list); date / date_source / date_best /
date_precision / recipient / recipient_canonical / subject / role are all
left None, deliberately -- build_site.py reads every one of these back by
digest, unconditionally, from the vocabulary CSVs.

## Which records are emitted

Same two-part rule as the committee adapter:

1. Its digest has a row in vocabulary/letters-reviewed.csv ("counts as
   filed" regardless of the filing column's value).
2. Its digest is not already present anywhere in the existing corpus
   (data/letters-parsed.jsonl, data/letters-119-departed-parsed.jsonl,
   data/letters-nonpdf.jsonl, harvest/letters/letters-parsed-*.jsonl --
   the same files build_congress.py's all_letters() reads, and the same
   files committee_letters_to_corpus.py checks). PR #1916 measured this
   directly for the caucus batch: of the 37 distinct digests among the 39
   raw rows, 19 already have a record elsewhere in the corpus under a
   different "key" (the same PDF, independently captured from an
   individual member's own site). This script re-derives that filter from
   the current corpus state rather than hardcoding "19" or "16", so it
   stays correct as the corpus grows and as later caucus batches are
   filed.

NB (same caveat as the committee adapter, repeated here because it matters
just as much): in a fresh worktree, data/letters-parsed.jsonl and the
harvest/letters/*.jsonl shards do not exist (gitignored, generated
locally) -- see the project CLAUDE.md on why build_congress.py itself must
never be run from a worktree. --dry-run always prints which of these paths
it actually found, so a run from the wrong place is never silent about it.

A digest in letters-reviewed.csv with no row at all in
vocabulary/letter-authors.csv is skipped and counted separately: there is
no bioguide to credit the letter to.

## format

Same "pdf" or "html" from the raw record's own mimetype as the committee
adapter, with the same open design question flagged there (build_site.py's
two truthiness checks on "format" can't yet tell "needs the Congress-
placement bypass" apart from "show as excerpt, not thumbnail" -- not
resolved here, for the same reason: this script is the adapter, not a
change to the shared, actively-edited build_site.py).

## Primary signer

Reuses committee_letters_to_corpus.py's ROLE_RANK whole (it already
includes every caucus-letters role from #1916: coalition_chair_*,
coalition_co_chair, task_force_chair, task_force_vice_chair, member,
"posted" and "cosigner") and its host-aware tie-break mechanism
(primary_and_cosigners() / _mentions_committee()), generalised here to
"host organization" rather than "host committee" -- a signer whose own
evidence names the caucus actually hosting the letter outranks a signer
who doesn't, same reasoning as the committee case. With the current data
(one host, Blue Dog Coalition, so every signer is equally host-tied or
equally not), this tie-break is a no-op in practice; it is kept so a
future caucus batch with more than one host (if the "second look" at the
89 quiet hosts in #1915 turns any of them up) is handled the same way
without another rewrite.
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

from committee_letters_to_corpus import _mentions_committee, _role_sort_key

ROOT = Path(__file__).resolve().parents[1]

RAW = ROOT / "data" / "caucus-letters-raw.jsonl"
REVIEWED = ROOT / "vocabulary" / "letters-reviewed.csv"
AUTHORS = ROOT / "vocabulary" / "letter-authors.csv"
TOPICS = ROOT / "vocabulary" / "letter-topics.csv"
OUTPUT = ROOT / "harvest" / "letters" / "letters-parsed-caucus.jsonl"
SOURCE_ISSUE = "#1915"

# The same sources build_congress.py's all_letters() reads (PARSED +
# PARSED_GLOB there), so a digest already filed through the ordinary
# pipeline -- or through the committee-letters adapter -- is never
# re-emitted here. Module-level so tests can point them at fixtures.
EXISTING_PARSED_FILES = [
    ROOT / "data" / "letters-parsed.jsonl",
    ROOT / "data" / "letters-119-departed-parsed.jsonl",
    ROOT / "data" / "letters-nonpdf.jsonl",
]
EXISTING_PARSED_GLOB_DIR = ROOT / "harvest" / "letters"
EXISTING_PARSED_GLOB_PATTERN = "letters-parsed-*.jsonl"


def load_raw(path: Path = RAW) -> list[dict]:
    if not path.exists():
        return []
    out = []
    with path.open(encoding="utf-8") as fh:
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
    path (the normal case in a fresh worktree) contributes nothing rather
    than erroring. ``exclude`` (OUTPUT by default) is dropped from the glob
    match, for the same reason documented in
    committee_letters_to_corpus.py: without it, a second run reads its own
    prior output as "already in the corpus" and silently shrinks itself."""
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


def host_caucus_names(
    raw_path: Path = RAW, topics_path: Path = TOPICS,
) -> dict[str, str]:
    """host -> the caucus/coalition name that actually hosts it, read off
    its own filed letters, the same way committee_letters_to_corpus.py's
    host_committee_names() does for committee hosts. A caucus's own topic
    rows end in "Caucus" or "Coalition" (see that function's filter, which
    already matches both), so no separate change is needed to reuse it for
    caucus hosts."""
    digest_host: dict[str, str] = {}
    if raw_path.exists():
        with raw_path.open(encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if not line:
                    continue
                rec = json.loads(line)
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


def primary_and_cosigners(
    rows: list[dict], host_name: str | None = None,
) -> tuple[str, list[str]]:
    """The one bioguide this record is credited to, and every other
    co-signer's bioguide. Identical logic to
    committee_letters_to_corpus.py's function of the same name -- see the
    module docstring for why the host-aware tie-break is a no-op with the
    current single-host data but kept for a future multi-host batch."""
    ordered = sorted(
        rows,
        key=lambda r: (
            0 if _mentions_committee(r.get("evidence", ""), host_name) else 1,
            *_role_sort_key(r),
        ),
    )
    primary = ordered[0]["bioguide"]
    cosigners = sorted({r["bioguide"] for r in ordered[1:]} - {primary})
    return primary, cosigners


def build_records(
    raw: list[dict], reviewed: set[str], authors: dict[str, list[dict]],
    already_in_corpus: set[str], host_names: dict[str, str] | None = None,
) -> tuple[list[dict], dict[str, int]]:
    """The output rows, plus counts of what was skipped and why (for the
    --dry-run / stderr report)."""
    host_names = host_names or {}
    stats = {
        "raw_total": len(raw), "not_filed": 0, "already_in_corpus": 0,
        "no_author_row": 0, "emitted": 0,
    }
    out = []
    seen_digests: set[str] = set()
    for rec in raw:
        digest = rec.get("digest")
        if not digest or digest not in reviewed:
            stats["not_filed"] += 1
            continue
        # seen_digests catches a duplicate digest *within this run's own raw
        # file* (39 raw rows but 37 distinct digests here -- the same letter
        # captured at two URLs/timestamps), not just a digest already filed
        # through some other pipeline. Without it, both raw rows would be
        # emitted as separate records for the same digest.
        if digest in already_in_corpus or digest in seen_digests:
            stats["already_in_corpus"] += 1
            continue
        rows = authors.get(digest)
        if not rows:
            stats["no_author_row"] += 1
            continue
        primary, cosigners = primary_and_cosigners(
            rows, host_names.get(rec.get("host") or ""))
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
        seen_digests.add(digest)
        stats["emitted"] += 1
    return out, stats


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--dry-run", action="store_true",
                        help="report counts only; do not write the output shard")
    args = parser.parse_args()

    raw = load_raw(RAW)
    reviewed = filed_digests(REVIEWED)
    authors = authors_by_digest(AUTHORS)
    already = existing_corpus_digests(
        EXISTING_PARSED_FILES, EXISTING_PARSED_GLOB_DIR, EXISTING_PARSED_GLOB_PATTERN,
        OUTPUT)
    host_names = host_caucus_names(RAW, TOPICS)

    print(f"raw caucus captures: {len(raw):,}", file=sys.stderr)
    print(f"letters-reviewed.csv digests: {len(reviewed):,}", file=sys.stderr)
    print(f"digests already elsewhere in the corpus: {len(already):,}", file=sys.stderr)
    for path in EXISTING_PARSED_FILES:
        print(f"  {'found' if path.exists() else 'MISSING'}: {path}", file=sys.stderr)
    glob_matches = (sorted(EXISTING_PARSED_GLOB_DIR.glob(EXISTING_PARSED_GLOB_PATTERN))
                    if EXISTING_PARSED_GLOB_DIR.exists() else [])
    print(f"  {len(glob_matches)} harvest shard(s) matched", file=sys.stderr)

    records, stats = build_records(raw, reviewed, authors, already, host_names)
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
