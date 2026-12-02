#!/usr/bin/env python3
"""Hand-check a random sample of resolved cosigner attributions (#41, #124).

Every number resolve_cosigners.py prints is *coverage*: how many letters got
*a* resolution. Nothing in the prior work checked whether those resolutions
are *correct* -- the specific gap #124 named and the prior attempt never
closed. This script does not grade itself: it prints, for each sampled
"cosigner" row in vocabulary/letter-authors.csv, the resolved member, the
evidence resolve_cosigners.py recorded, and the actual signature-block text
the resolution came from, side by side, so a person (or a careful read by
the agent that ran this) can judge each one correct or wrong by reading the
letter, the way #124's own Kamala/Andy Harris case was only caught by
reading the letter.

    python3 build/validate_cosigners.py --sample 50 --seed 41
    python3 build/validate_cosigners.py --sample 50 --seed 41 --json out.json

Prints one block per sampled row: the digest, the resolved bioguide and
name, the chamber/date evidence, and up to 600 characters of the text
starting at the signature block's closing line, so the surname and given
name the matcher read are visible in context. Also runs a cheap, non-human
self-check over the *whole* cosigner table -- that the surname form the
evidence cites literally occurs in the signature block text used -- and
reports how many rows fail even that low bar (a sign of a logic error, not
a judgment call), separately from the hand-checked sample.
"""
from __future__ import annotations

import argparse
import csv
import json
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "build"))
import resolve_cosigners as rc  # noqa: E402

AUTHORS = ROOT / "vocabulary" / "letter-authors.csv"


def load_cosigner_rows() -> list[dict]:
    rows = []
    with AUTHORS.open(encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            if r.get("role") == "cosigner":
                rows.append(r)
    return rows


def member_names() -> dict[str, str]:
    _, _, names = rc.roster_index()
    return names


def excerpt_for(digest: str, sources: dict[str, dict[str, str]]) -> tuple[str, str]:
    """(source label, text snippet from the closing) for a digest, trying
    text then OCR -- the same order resolve_cosigners.py reads them in."""
    for label in ("text", "ocr"):
        text = sources[label].get(digest, "")
        m = rc.CLOSING.search(text or "")
        if m:
            return label, text[m.start():m.end() + 600]
    return "", ""


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--sample", type=int, default=50)
    ap.add_argument("--seed", type=int, default=41)
    ap.add_argument("--json", type=Path, default=None,
                     help="also write the sample (without a verdict) as JSON, for a second reader")
    ap.add_argument("--self-check-only", action="store_true",
                     help="skip the printed sample, run only the whole-table surname self-check")
    args = ap.parse_args()

    rows = load_cosigner_rows()
    print(f"{len(rows):,} cosigner rows in {AUTHORS.relative_to(ROOT)}")

    sources = rc.texts_by_source()
    names = member_names()

    # ---- whole-table self-check: does the cited surname form actually
    # appear in the text the evidence says it came from? This catches a
    # logic error (e.g. citing the wrong source, or a digest/evidence
    # mismatch); it is not a substitute for reading the letters, since a
    # surname appearing is necessary but not sufficient for a correct match.
    def normalize(s: str) -> str:
        # Collapse whitespace and drop the periods a middle initial carries
        # ("G. Warnock" / "G Warnock" / "G.  Warnock" all become "g warnock"),
        # so the check is of substance, not of exact punctuation the
        # surname-form extraction already strips on purpose.
        return re.sub(r"\s+", " ", s.replace(".", "")).strip().lower()

    self_fail = 0
    self_fail_examples: list[str] = []
    for r in rows:
        evidence = r.get("evidence", "")
        label = "ocr" if evidence.startswith("[ocr]") else "text" if evidence.startswith("[text]") else ""
        if not label:
            continue
        text = sources[label].get(r["digest"], "")
        # evidence looks like "[text] surname 'Watson Coleman', Senate, ..."
        start = evidence.find("'")
        end = evidence.find("'", start + 1)
        surname = evidence[start + 1:end] if start >= 0 < end else ""
        if surname and normalize(surname) not in normalize(text):
            self_fail += 1
            if len(self_fail_examples) < 10:
                self_fail_examples.append(f"{r['digest']}: {surname!r} not in its {label} text")
    print(f"self-check: {self_fail:,} of {len(rows):,} cosigner rows cite a surname form "
          f"not present, even loosely normalized, in the source text the evidence names "
          f"-- a logic bug if this is not ~0")
    for ex in self_fail_examples:
        print(f"  {ex}")

    if args.self_check_only:
        return 0

    random.seed(args.seed)
    sample = random.sample(rows, min(args.sample, len(rows)))
    out = []
    for r in sample:
        digest, bid = r["digest"], r["bioguide"]
        label, snippet = excerpt_for(digest, sources)
        entry = {
            "digest": digest,
            "resolved_bioguide": bid,
            "resolved_name": names.get(bid, "(not in current roster index)"),
            "evidence": r.get("evidence", ""),
            "source": label,
            "text_from_closing": snippet,
        }
        out.append(entry)
        print("=" * 100)
        print(f"digest {digest}")
        print(f"resolved -> {bid} ({entry['resolved_name']})")
        print(f"evidence: {entry['evidence']}")
        print(f"--- text from the closing ({label or 'NO TEXT FOUND'}) ---")
        print(snippet or "(no signature-block text found for this digest in either source)")
    print("=" * 100)
    print(f"\n{len(sample)} rows sampled with seed {args.seed} for hand-checking against the text above.")

    if args.json:
        args.json.write_text(json.dumps(out, indent=2), encoding="utf-8")
        print(f"wrote the sample (no verdicts) to {args.json}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
