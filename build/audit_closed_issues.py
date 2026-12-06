#!/usr/bin/env python3
"""Audit a list of closed GitHub issues for the #1735/#1737 false-closure bug.

For each issue number given, fetches the issue's full body and comments,
extracts every digest mentioned (including truncated "ABCDEF..." forms,
resolved by unique prefix match against the real digest universe), and
checks each one against the current vocabulary CSVs to decide whether it
is genuinely resolved, still broken (the #1735 bug: closed as resolved but
with no real row anywhere), or partial (something exists but does not fully
answer what that issue specifically asked, e.g. a recipient-review issue
where a title exists but the recipient question was never decided).

Usage:
    python3 build/audit_closed_issues.py 549 580 602 ...
    python3 build/audit_closed_issues.py --file issue_numbers.txt
    python3 build/audit_closed_issues.py --file issue_numbers.txt --json out.json

Requires `gh` authenticated against the repo. Results print a per-issue
table and an overall summary; pass --json to also write a machine-readable
report (used by the #1737 sweep).
"""

import argparse
import csv
import json
import re
import subprocess
import sys
from pathlib import Path

REPO = "Robin-IA/Congressional-Letters-Dev"
ROOT = Path(__file__).resolve().parent.parent

FULL_DIGEST_RE = re.compile(r"\b([A-Z2-7]{32})\b")
# Digests are almost always written in backtick code spans, full (32 chars,
# e.g. `WNPUH25WUUROLJK3MHMWIEXQMQAJ22BS`) or truncated to a shorter prefix,
# with or without a trailing ellipsis (both `CVR76XNSG5GD` and `NPZAY32MS...`
# are used in practice).
BACKTICK_TOKEN_RE = re.compile(r"`([A-Z2-7]{6,32})(?:\.\.\.)?`")

RECIPIENT_SHAPE_RE = re.compile(r"recipient review|no addressee", re.I)


def load_csv(path, key="digest"):
    rows = {}
    full_path = ROOT / path
    if not full_path.exists():
        return rows
    with open(full_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            rows.setdefault(row[key], []).append(row)
    return rows


def load_digest_universe():
    """Every digest that appears anywhere, for prefix resolution."""
    universe = set()
    for path in [
        "vocabulary/letters-reviewed.csv",
        "vocabulary/letter-titles.csv",
        "vocabulary/letter-dates.csv",
        "vocabulary/letter-recipients.csv",
        "letters-discarded/letters.csv",
        "letters-vocabulary-needs/letters.csv",
    ]:
        full_path = ROOT / path
        if not full_path.exists():
            continue
        with open(full_path, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                d = row.get("digest", "")
                if FULL_DIGEST_RE.fullmatch(d):
                    universe.add(d)
    return universe


def fetch_issue(number):
    out = subprocess.run(
        ["gh", "issue", "view", str(number), "--repo", REPO,
         "--json", "number,title,body,comments,state,url"],
        capture_output=True, text=True, check=True,
    )
    return json.loads(out.stdout)


def extract_digests(text, universe):
    """Return (resolved_digests, unresolved_fragments).

    Tokens inside backtick code spans are the primary source (full-length
    or a truncated prefix, with or without a trailing ellipsis); bare
    32-char tokens outside backticks are also picked up as a fallback.
    """
    found = set()
    unresolved = []
    tokens = set(BACKTICK_TOKEN_RE.findall(text)) | set(FULL_DIGEST_RE.findall(text))
    for tok in tokens:
        if len(tok) == 32:
            found.add(tok)
            continue
        matches = [d for d in universe if d.startswith(tok)]
        if len(matches) == 1:
            found.add(matches[0])
        else:
            unresolved.append((tok, matches))
    return found, unresolved


def classify_digest(digest, recipient_shaped, reviewed, titles, dates,
                     recipients, discarded, holds):
    """Return (status, detail) where status in
    {resolved, broken, partial}."""
    if digest in discarded:
        return "resolved", "discarded (" + discarded[digest][0].get("reason", "")[:60] + ")"

    rev_rows = reviewed.get(digest)
    title_rows = titles.get(digest)
    recip_rows = recipients.get(digest)
    hold_rows = holds.get(digest)

    # letters-reviewed.csv's own `title` column is yes/unchanged (a flag,
    # not the text), so "has a real title" means a letter-titles.csv row.
    has_real_title = bool(title_rows)

    filed = False
    if rev_rows:
        last = rev_rows[-1]
        if last.get("filing") in ("yes", "unchanged") and has_real_title:
            filed = True
        elif last.get("filing") == "none":
            # The documented bug signature: blank row, filing:none, and
            # no letter-titles.csv row anywhere = still broken, UNLESS a
            # real title row exists elsewhere (as happened after #1657's
            # title-sweep follow-up), in which case it's actually filed.
            if has_real_title:
                filed = True

    if not rev_rows and has_real_title:
        # No reviewed row at all, but a real title exists somewhere: treat
        # as filed (reviewed.csv row may simply predate/postdate this
        # extraction, or was written under a different process).
        filed = True

    if not filed:
        if hold_rows:
            # Properly tracked as still held for vocabulary, under
            # whichever issue it currently cites -- not silently dropped,
            # but also not resolved by *this* issue's closure.
            cited_issue = hold_rows[-1].get("issue", "")
            return "broken", f"still held (letters-vocabulary-needs, issue {cited_issue}), not filed or discarded"
        return "broken", "no real letters-reviewed+letter-titles row, not discarded, not held"

    # Filed. For a recipient-review-shaped issue, the letter must also have
    # had its recipient question actually answered (a letter-recipients.csv
    # row, including the valid "(no recipient)" answer) -- #502's pattern.
    if recipient_shaped:
        if not recip_rows:
            return "partial", "filed (title exists) but no letter-recipients.csv row: the recipient question was never answered"
        return "resolved", f"filed, recipient={recip_rows[-1].get('recipient')}"

    return "resolved", "filed (reviewed + real title)"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("issues", nargs="*", type=int)
    ap.add_argument("--file", help="file with one issue number per line")
    ap.add_argument("--json", help="write full machine-readable report here")
    args = ap.parse_args()

    issue_numbers = list(args.issues)
    if args.file:
        with open(args.file) as f:
            issue_numbers += [int(line.strip()) for line in f if line.strip()]
    issue_numbers = sorted(set(issue_numbers))
    if not issue_numbers:
        print("no issue numbers given", file=sys.stderr)
        sys.exit(1)

    print(f"Loading vocabulary CSVs from {ROOT} ...", file=sys.stderr)
    reviewed = load_csv("vocabulary/letters-reviewed.csv")
    titles = load_csv("vocabulary/letter-titles.csv")
    dates = load_csv("vocabulary/letter-dates.csv")
    recipients = load_csv("vocabulary/letter-recipients.csv")
    discarded = load_csv("letters-discarded/letters.csv")
    holds = load_csv("letters-vocabulary-needs/letters.csv")
    universe = load_digest_universe()
    print(f"Digest universe: {len(universe)}", file=sys.stderr)

    report = []
    totals = {"resolved": 0, "broken": 0, "partial": 0}
    issue_summary_rows = []

    for n in issue_numbers:
        try:
            issue = fetch_issue(n)
        except subprocess.CalledProcessError as e:
            print(f"#{n}: FAILED to fetch ({e})", file=sys.stderr)
            continue

        text = issue.get("body") or ""
        for c in issue.get("comments", []):
            text += "\n" + (c.get("body") or "")

        recipient_shaped = bool(RECIPIENT_SHAPE_RE.search(issue["title"]))
        digests, unresolved_fragments = extract_digests(text, universe)

        digest_results = {}
        for d in sorted(digests):
            status, detail = classify_digest(
                d, recipient_shaped, reviewed, titles, dates, recipients,
                discarded, holds,
            )
            digest_results[d] = {"status": status, "detail": detail}
            totals[status] += 1

        counts = {"resolved": 0, "broken": 0, "partial": 0}
        for r in digest_results.values():
            counts[r["status"]] += 1

        issue_report = {
            "number": n,
            "title": issue["title"],
            "url": issue.get("url"),
            "recipient_shaped": recipient_shaped,
            "digest_count": len(digest_results),
            "counts": counts,
            "unresolved_fragments": unresolved_fragments,
            "digests": digest_results,
        }
        report.append(issue_report)
        issue_summary_rows.append(issue_report)

        flag = "OK" if counts["broken"] == 0 and counts["partial"] == 0 else "**NEEDS ATTENTION**"
        print(f"#{n} [{issue['title'][:70]}] digests={len(digest_results)} "
              f"resolved={counts['resolved']} broken={counts['broken']} "
              f"partial={counts['partial']}  {flag}")
        if unresolved_fragments:
            print(f"    unresolved truncated fragments: {unresolved_fragments}")
        for d, r in digest_results.items():
            if r["status"] != "resolved":
                print(f"    {d}: {r['status']} -- {r['detail']}")

    print()
    print("=" * 60)
    print(f"Issues checked: {len(report)}")
    print(f"Total digests: {sum(totals.values())}  "
          f"resolved={totals['resolved']} broken={totals['broken']} partial={totals['partial']}")
    issues_with_problems = [r for r in report if r["counts"]["broken"] or r["counts"]["partial"]]
    print(f"Issues with at least one broken/partial digest: {len(issues_with_problems)}")
    for r in issues_with_problems:
        print(f"  #{r['number']}: {r['title']}")

    if args.json:
        with open(args.json, "w") as f:
            json.dump(report, f, indent=2)
        print(f"\nWrote full report to {args.json}")


if __name__ == "__main__":
    main()
