#!/usr/bin/env python3
"""Measure how many letters committees.py REJECTS are actually committee
letters (#153).

committees.py was hand-checked at 65 of 65 sampled matches correct --
precision. Nobody has measured recall: of the letters it classifies as NOT
committee stationery, how many actually are? This draws a real random
sample of the rejected letters (seeded, so it is reproducible), writes each
one's text -- the same slice classify() itself looks at, so what you read
is what the rule saw and missed -- to a review file, and leaves the actual
judgment to a human (or an agent) reading them, recorded back in a
judgments CSV.

Usage:
    python3 build/measure_committee_recall.py --sample 120 --out /tmp/review.md
        # writes the sample to review, one entry per rejected letter

    python3 build/measure_committee_recall.py --judgments judgments.csv
        # after judging is recorded in judgments.csv (digest,is_committee,note),
        # reports the recall estimate with a 95% confidence interval

Sampling is over the same population committees.by_digest() scans: every
digest with usable text (>=50 chars) in data/letter-text.jsonl or
data/letter-ocr.jsonl (first file a digest appears in wins, same as
by_digest()), that classify() returns no label for under EITHER chamber
(house.gov and senate.gov -- the same two-pass check by_digest() itself
does, since the real chamber is decided later from the posting host, and a
letter rejected under its own chamber could still be accepted under the
other's committee names if host were unknown; checking both is the
conservative "did the rule reject this outright" test).
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "build"))
import committees  # noqa: E402

SEED = 153  # the issue number, so the sample is reproducible


def usable_texts() -> dict[str, str]:
    """digest -> text, first file a digest appears in wins (committees.py's
    own rule), restricted to the >=50-char usable population it scans."""
    out: dict[str, str] = {}
    for path in committees.TEXTS:
        if not path.exists():
            continue
        with path.open(encoding="utf-8") as fh:
            for line in fh:
                try:
                    r = json.loads(line)
                except ValueError:
                    continue
                d, t = r.get("digest"), r.get("text") or ""
                if not d or d in out or len(t) < 50:
                    continue
                out[d] = t
    return out


def rejected(texts: dict[str, str]) -> list[str]:
    out = []
    for d, t in texts.items():
        house, _ = committees.classify(t, "house.gov")
        senate, _ = committees.classify(t, "senate.gov")
        if not house and not senate:
            out.append(d)
    return out


def hosts_by_digest() -> dict[str, dict]:
    """digest -> one representative parsed record (key/host/bioguide/date),
    for context in the review file only -- not used by classify()."""
    out: dict[str, dict] = {}
    paths = [ROOT / "data" / "letters-parsed.jsonl",
             ROOT / "data" / "letters-119-departed-parsed.jsonl"]
    for path in paths:
        if not path.exists():
            continue
        with path.open(encoding="utf-8") as fh:
            for line in fh:
                try:
                    r = json.loads(line)
                except ValueError:
                    continue
                d = r.get("digest")
                if d and d not in out:
                    out[d] = r
    return out


def wilson_ci(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """Wilson score interval for a proportion k/n, default 95%."""
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    denom = 1 + z * z / n
    centre = p + z * z / (2 * n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return ((centre - half) / denom, (centre + half) / denom)


def cmd_sample(args) -> None:
    texts = usable_texts()
    rej = rejected(texts)
    print(f"{len(texts):,} usable letters (>=50 chars of text); "
          f"{len(rej):,} rejected by committees.py (not committee stationery)",
          file=sys.stderr)
    rng = random.Random(SEED)
    sample = rng.sample(rej, min(args.sample, len(rej)))
    sample.sort()
    meta = hosts_by_digest()

    out_csv = args.out.with_suffix(".csv") if args.out.suffix != ".csv" else args.out
    with out_csv.open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["digest", "is_committee", "note"])
        for d in sample:
            w.writerow([d, "", ""])
    print(f"wrote the blank judgments template to {out_csv}", file=sys.stderr)

    lines = [
        f"# Committee-recall review sample (#153)",
        f"",
        f"{len(sample)} letters, sampled from {len(rej):,} rejected "
        f"(seed {SEED}), out of {len(texts):,} usable letters in all.",
        f"",
        f"Each entry shows the text committees.classify() actually looks at "
        f"(the first 3500 characters). Judge: is this letter, in fact, "
        f"written on a committee's behalf (letterhead, opening sentence, or "
        f"otherwise unmistakably committee business) -- yes or no? Record "
        f"each judgment in {out_csv.name} (is_committee: y/n).",
        f"",
    ]
    for i, d in enumerate(sample, 1):
        r = meta.get(d, {})
        t = texts[d][:3500]
        lines.append(f"## {i}. digest {d}")
        lines.append(f"host: {r.get('host') or r.get('key', '')}  "
                      f"bioguide: {r.get('bioguide', '')}  "
                      f"date: {r.get('date_best') or r.get('date', '')}")
        lines.append("```")
        lines.append(t)
        lines.append("```")
        lines.append("")
    args.out.write_text("\n".join(lines), encoding="utf-8")
    print(f"wrote {len(sample)} entries to {args.out}", file=sys.stderr)


def cmd_report(args) -> None:
    rows = list(csv.DictReader(args.judgments.open(encoding="utf-8")))
    judged = [r for r in rows if (r.get("is_committee") or "").strip()]
    k = sum(1 for r in judged if r["is_committee"].strip().lower().startswith("y"))
    n = len(judged)
    if n == 0:
        print("no judgments recorded yet", file=sys.stderr)
        return
    p = k / n
    lo, hi = wilson_ci(k, n)
    print(f"{k} of {n} judged rejected-letters are actually committee letters "
          f"({p:.1%}, 95% CI {lo:.1%}-{hi:.1%})")
    if n < len(rows):
        print(f"({len(rows) - n} of {len(rows)} sampled rows not yet judged)",
              file=sys.stderr)

    # Project onto the whole corpus, if the caller gives the two corpus
    # counts (usable texts, and how many committees.py currently accepts).
    if args.usable and args.identified is not None:
        rejected_n = args.usable - args.identified
        missed_est = rejected_n * p
        missed_lo = rejected_n * lo
        missed_hi = rejected_n * hi
        true_total = args.identified + missed_est
        true_lo = args.identified + missed_lo
        true_hi = args.identified + missed_hi
        recall = args.identified / true_total if true_total else float("nan")
        # Recall is highest when the true total is smallest (fewest missed)
        # and lowest when the true total is largest (most missed) -- so the
        # CI bounds invert relative to the proportion's.
        recall_hi = args.identified / true_lo if true_lo else float("nan")
        recall_lo = args.identified / true_hi if true_hi else float("nan")
        print(f"\nprojected over {args.usable:,} usable letters, "
              f"{args.identified:,} already identified:")
        print(f"  estimated missed committee letters: {missed_est:,.0f} "
              f"({missed_lo:,.0f}-{missed_hi:,.0f})")
        print(f"  estimated TRUE total committee letters: {true_total:,.0f} "
              f"({true_lo:,.0f}-{true_hi:,.0f})")
        print(f"  measured RECALL: {recall:.1%} (95% CI {recall_lo:.1%}-{recall_hi:.1%})")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)

    sp = sub.add_parser("sample", help="draw and write the review sample")
    sp.add_argument("--sample", type=int, default=120)
    sp.add_argument("--out", type=Path, required=True)
    sp.set_defaults(func=cmd_sample)

    rp = sub.add_parser("report", help="compute recall from judged sample")
    rp.add_argument("--judgments", type=Path, required=True)
    rp.add_argument("--usable", type=int, default=None,
                     help="total usable letters (for the corpus-wide projection)")
    rp.add_argument("--identified", type=int, default=None,
                     help="letters committees.py currently identifies as committee stationery")
    rp.set_defaults(func=cmd_report)

    args = ap.parse_args()
    args.func(args)
    return 0


if __name__ == "__main__":
    sys.exit(main())
