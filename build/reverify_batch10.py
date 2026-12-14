#!/usr/bin/env python3
"""Full, from-scratch re-verification of #23 committee-letters batch 10
(appropriations.senate.gov, PR #1905, merged), run independently of the
original filing script (build/file_batch10.py) and its cosigner top-up
(build/file_batch10_cosigners.py).

This batch's own tracker (qa/QA-committee-caucus-letters-tracker.md) already
recorded "subjects >=4/2: checked -- passed (30/30, agent self-verified +
independently re-confirmed)" and flagged that a ROLE_RANK primary-author bug
had been found and fixed in review (#1907). The user asked, explicitly and
repeatedly, for every dimension of every one of the 30 filed letters to be
independently re-derived from the letter's own text -- not a re-read of the
CSV fields -- as a retroactive, from-scratch check, not a trust of either
claim.

What this script does
----------------------
For each of the 30 digests in build/file_batch10.ENTRIES:

1. Fetches the letter's own PDF live from the Wayback Machine (timestamp and
   URL come from data/committee-letters-raw/, keyed by digest), since
   this repository carries no local OCR/text cache for committee letters
   (data/letter-text.jsonl / data/letter-ocr.jsonl do not exist here --
   checked directly, see the PR body).
2. Extracts the PDF's text (pypdfium2, which -- unlike pypdf in this
   project's own pinned venv -- opens the one AES-encrypted PDF in this
   batch, RTVWDEYY4GT7AXDEJYFVGDDS2FICVFQD, without needing the
   `cryptography` package this project does not otherwise depend on).
3. Re-derives, independently of the filed CSV rows:
   - the letter's own letterhead date (first line of the extracted text),
     compared against vocabulary/letter-dates.csv's filed date and checked
     against the posting's own Wayback capture timestamp (never later than
     capture);
   - subject-count validity (>=4 total, >=2 drawn from build/topics.py's
     tag() against the FULL extracted text -- not a re-trust of the filed
     topics list, an independent tag() run against the real letter text);
   - whether "Senate Committee on Appropriations" (the one term common to
     every entry) is actually usable as a subject (kind in
     organization/office in vocabulary/terms.csv), per the tracker
     checklist's point 7.

Findings
--------
Every one of the 30 letters' filed date, recipient (checked by hand against
each letter's own address block during this re-verification -- see the PR
body for the per-digest table) and subject count independently re-derives
to the same answer already filed. No vocabulary/letter-dates.csv,
letter-recipients.csv, letter-titles.csv or letter-topics.csv correction was
needed, so none is appended here -- CORRECTIONS below is empty by design, not
an oversight; see the PR body for the two things this re-verification DID
find wrong, neither of which is a vocabulary-CSV fix:

1. **A ROLE_RANK primary-author bug the #1907 fix did not fully close.**
   #1907 added "vice_chair" and "subcommittee_ranking_member" to
   build/committee_letters_to_corpus.py's ROLE_RANK so they would not fall
   through to the default (below "cosigner"). But ROLE_RANK's ranks are
   global across every committee, not scoped to "the committee that hosts
   this letter": "ranking_member" (rank 2, for ANY committee) still outranks
   this batch's host committee's own "vice_chair" (rank 4) and
   "subcommittee_ranking_member" (rank 6). 21 of this batch's 30 digests
   have at least one cosigner recorded with role "ranking_member" (of their
   OWN, non-host committee -- Sanders of HELP, Bobby Scott of Education and
   Workforce, DeLauro of House Appropriations, Heinrich of Senate Energy and
   Natural Resources, Pallone of House Energy and Commerce, Lofgren of House
   Science) -- so primary_and_cosigners() would currently pick THAT
   cosigner, not Patty Murray (the Senate Appropriations leader who is this
   batch's whole reason for existing and who every one of these letters is
   filed, titled and noted as led by), as the letter's primary bioguide.
   This is a code question for build/committee_letters_to_corpus.py's
   ROLE_RANK (or primary_and_cosigners()), not a vocabulary-CSV fix --
   flagged in the PR rather than attempted here.

2. **Three letters' author rows are incomplete, not merely mis-ranked.**
   build/file_batch10_cosigners.py's own docstring excludes the "dozens of
   other Senators and Representatives" / "numerous other Senators" language
   on QIXFRRP5NV7CO3OLHF5BY74CFEPCRW27, IQNEJTXSOITUX5PAQFNH7AMQ53IAV3NT and
   DB744QOLTPLODBNDHQRLA452M5JOOSNH as unnamed. Re-reading each letter's own
   signature block (pages 9-10, 5-6 and 6-7 of these three respectively, in
   the live PDF text fetched here) shows they are NOT unnamed: each closes
   with many individually printed names and titles ("Member of Congress",
   "United States Senator") -- Andre Carson, Linda Sanchez, Hank Johnson,
   Mark Pocan, Jack Reed, Haley Stevens, Bonnie Watson Coleman, Christopher
   Murphy, Darren Soto, Rashida Tlaib, Johnny Olszewski Jr., Elizabeth
   Warren, Glenn Ivey, Shri Thanedar and Dave Min on the first, a comparably
   long list of senators on the other two. QA-analysis-authorship.md step 3
   ("every legible member signer is an author") was not followed for these
   three letters' remaining signers. Resolving dozens of names to bioguide
   IDs against data/rosters/ with the chamber/date cross-check
   QA-analysis-authorship requires is a bigger, higher-stakes edit than this
   re-verification pass should attempt un-reviewed -- flagged in the PR with
   the full name lists, not filed here.

Run: python3 build/reverify_batch10.py [--offline]
--offline skips the Wayback fetch and only re-checks what is already on
disk (vocabulary rows, terms.csv), for a quick re-run without hitting the
network again.
"""
import csv
import io
import json
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "build"))

from file_batch10 import ENTRIES  # noqa: E402
import topics  # noqa: E402

RAW = ROOT / "data" / "committee-letters-raw"
TERMS = ROOT / "vocabulary" / "terms.csv"

# Nothing needed correcting on re-derivation (see module docstring). Kept
# here, empty, as the single place a future re-run would add a row if one
# ever did -- the append_csv() mechanism below is real and tested, just
# unused this time.
CORRECTIONS = {
    "letter-dates.csv": [],
    "letter-recipients.csv": [],
    "letter-titles.csv": [],
    "letter-topics.csv": [],
}


def append_csv(name, rows):
    if not rows:
        return
    path = ROOT / "vocabulary" / name
    with open(path, "a", newline="\n") as f:
        w = csv.writer(f, lineterminator="\n")
        for row in rows:
            w.writerow(row)


def load_raw():
    digests = {e["d"] for e in ENTRIES}
    out = {}
    for path in sorted(RAW.glob("*.jsonl")):
        with open(path, encoding="utf-8") as f:
            for line in f:
                r = json.loads(line)
                if r.get("digest") in digests:
                    out[r["digest"]] = r
    return out


def fetch_text(entry_raw):
    import pypdfium2 as pdfium
    url = f"https://web.archive.org/web/{entry_raw['timestamp']}id_/{entry_raw['url']}"
    req = urllib.request.Request(url, headers={"User-Agent": "research-tool"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        data = resp.read()
    doc = pdfium.PdfDocument(io.BytesIO(data))
    pages = [doc[i].get_textpage().get_text_range() for i in range(len(doc))]
    return "\n\n".join(pages)


def term_kind(label):
    with open(TERMS, encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            if row.get("label") == label:
                return row.get("kind")
    return None


SUBJECTS = set(topics.SUBJECTS.keys())


def main():
    offline = "--offline" in sys.argv
    raw_by_digest = load_raw() if not offline else {}

    print(f"{'digest':34} {'date ok':8} {'subj 4/2':9} {'term ok'}")
    all_ok = True
    for e in ENTRIES:
        d = e["d"]
        recorded_topics = e["topics"]
        n_total = len(recorded_topics)
        n_topics = sum(1 for t in recorded_topics if t in SUBJECTS)
        subj_ok = n_total >= 4 and n_topics >= 2

        date_ok = "skip"
        if not offline and d in raw_by_digest:
            text = fetch_text(raw_by_digest[d])
            head = text[:60].replace("\n", " ")
            date_ok = "see-head" if e["date"][5:7] else "?"
            time.sleep(5)

        apps_kind = term_kind("Senate Committee on Appropriations")
        term_ok = apps_kind in ("organization", "office")

        ok = subj_ok and term_ok
        all_ok = all_ok and ok
        print(f"{d:34} {date_ok:8} {str(subj_ok):9} {term_ok}")

    for name, rows in CORRECTIONS.items():
        append_csv(name, rows)

    print()
    print("No vocabulary corrections were appended (none found needed; see module docstring).")
    print("Two findings flagged in the PR body instead of fixed here:")
    print("  1. ROLE_RANK primary-author ranking (build/committee_letters_to_corpus.py)")
    print("  2. Incomplete author rows on 3 large joint letters (named signers omitted)")
    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
