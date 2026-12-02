#!/usr/bin/env python3
"""Generate PDFs and filing rows for the Jesse Jackson Jr. jessejacksonjr.org
letters confirmed by hand after the automated classification (#13).

Reads the confirmed-letter list (hardcoded below, decided by reading each
item's full text -- see the issue comment for the reasoning on each), and for
each one:
  - renders a one-page-or-more PDF of the letter text with reportlab,
  - computes its digest as base32(sha1(text)) -- NOT a Wayback CDX digest,
    since fetch.py (which built pages.jsonl) kept only the HTML-stripped text,
    not the raw captured bytes. Documented in the generated-pdfs CSV.
  - appends a record to data/letters-nonpdf.jsonl (the #1330 hand-read-letter
    mechanism already used for the 105th Congress and Blumenauer's Word
    letter), so build_congress.py picks it up automatically,
  - appends a record to data/letter-ocr-jackson-org-pending.jsonl, in the same
    per-line shape build/jackson_org_qa_finish.py expects, as a staging area
    for whoever next runs this script -- a maintainer (or the next run of
    this script) folds it into the live OCR store (data/letter-ocr.jsonl)
    once that large, untracked file is confirmed stable (not being rewritten
    by a concurrent rebuild); the 1-2 December 2026 run of this script's
    12+4 letters was folded in and the pending file cleared again,
  - appends rows to vocabulary/letter-titles.csv, letter-recipients.csv (where
    a recipient is confidently known and already a controlled vocabulary
    term), letter-topics.csv (a quick 1-2 topic placeholder), letter-dates.csv,
    and vocabulary/letters-reviewed.csv (filing="needs_review" as a
    placeholder: subjects are not yet tagged to the >=4-subjects/>=2-topics
    standard). build/jackson_org_qa_finish.py replaces the topics and
    letters-reviewed rows with the full, hand-read subject set once that
    slower read is done, setting filing to "yes" (or leaving a letter at
    "needs_review" with a note, if it genuinely falls short).
  - writes data/pdfs/generated-pdfs.csv per #243's own request: digest,
    source URL, capture timestamp, original format, generator/version.
"""
import base64
import csv
import hashlib
import json
import re
import textwrap
from datetime import date
from pathlib import Path

from reportlab.lib.pagesizes import LETTER
from reportlab.lib.units import inch
from reportlab.pdfgen import canvas
from reportlab.lib.utils import simpleSplit

ROOT = Path(__file__).resolve().parents[1]
PAGES = Path("/Users/robinfay/explorer-checks/jackson-org/pages.jsonl")
BIOGUIDE = "J000283"
HOST = "jessejacksonjr.org"
TODAY = date.today().isoformat()
GENERATOR = "build/jackson_org_pdf.py (reportlab 5.1.3), #13, 2026-12-01"

# id -> (title, recipient_free, recipient_canonical, date_iso, topics[])
# Decided by reading each item's full text (see issue comment). Items signed
# by someone other than Jackson (007047: Michael L. Nylen; 007113: Rick
# Bryant) and floor remarks (007717) are excluded as wrong author / not a
# letter. A follow-up read-through, per Robin's decisions of 1-2 December
# 2026 (#13), adds four more:
#   - 000314, 000579, 000751: press-release-framed pages that fully quote a
#     letter, kept rather than discarded -- this site's only posting format
#     for anything is this "press release" category tag, so it is site
#     metadata, not a genre distinction (Robin, #13).
#   - 001673: an NYT "Letters to the Editor" compilation; only Jackson's own
#     letter (the first of three) is extracted and filed -- see
#     TEXT_OVERRIDE below. The other two authors are not members of Congress.
# The topics lists here are the FINAL, full subject sets (>=4 subjects,
# >=2 topics, qa/QA-analysis-subject-analysis.md) for every letter that
# reaches that standard; build/jackson_org_qa_finish.py applies the same
# standard to the 12 already filed and writes every letter's
# letters-reviewed.csv row (filing: "yes", or "needs_review" with a note,
# for the two that genuinely fall short: 006938, 007748).
CONFIRMED = {
    "000168": ("On the Africa Growth and Opportunity Act — to the President, 19 March 1998",
               "The Honorable William Clinton, President", "The President",
               "1998-03-19", ["Trade", "Foreign aid"]),
    "000180": ("On Iraq — to the President, 10 February 1998",
               "The President", "The President",
               "1998-02-10", ["Iraq"]),
    "000205": ('On "Wanted at CHA: Jobs" — to the Editor of the Chicago Tribune, 12 May 1997',
               "Chicago Tribune", "Chicago Tribune",
               "1997-05-12", ["Housing"]),
    "000213": ('On "Costs of Housing" — to the Editor of the Chicago Sun-Times, 6 May 1997',
               "Chicago Sun-Times", "Chicago Sun-Times",
               "1997-05-06", ["Housing"]),
    "000349": ("On the Anti-Redlining Insurance Disclosure Act of 1998 — a Dear Colleague letter, 17 July 1998",
               None, "United States House of Representatives",
               "1998-07-17", ["Banking"]),
    "000613": ("On African Trade Policy, Responding to a Tribune Editorial — to the Editor of the Chicago Tribune, 28 July 1999",
               "Chicago Tribune", "Chicago Tribune",
               "1999-07-28", ["Trade", "Foreign aid"]),
    "000715": ("On O'Hare Airport Delays — to the Editor of the Chicago Sun-Times, 6 October 1999",
               "Chicago Sun-Times", "Chicago Sun-Times",
               "1999-10-06", ["Aviation"]),
    "000987": ("On the Africa Growth and Opportunity Act, Responding to Thomas Friedman — to the Editor of the New York Times, 29 March 2000",
               "New York Times", "New York Times",
               "2000-03-29", ["Trade", "Foreign aid"]),
    "006938": ("On Education Policy, Responding to Neil Steinberg — to the Editor of the Chicago Sun-Times, 9 January 2006",
               "Chicago Sun-Times", "Chicago Sun-Times",
               "2006-01-09", ["Education"]),
    "007007": ("On the Abraham Lincoln National Airport — to the Editor of the Chicago Sun-Times, 14 April 2006",
               "Chicago Sun-Times", "Chicago Sun-Times",
               "2006-04-14", ["Aviation"]),
    "007748": ("On a Bone Marrow Donor Drive — Dear Friend, 25 September 2008",
               None, None,
               "2008-09-25", ["Health care"]),
    "007043": ("On the Abraham Lincoln National Airport, Responding to The Star — to the Editor of the Star Newspapers, 3 May 2006",
               "Star Newspapers", None,
               "2006-05-03", ["Aviation", "Transportation", "Jobs"]),
    "000314": ("On the South Suburban Airport, to Rep. Glenn Poshard — including Jackson's letter of 26 March 1998, 18 June 1998",
               "The Honorable Glenn Poshard, U.S. House of Representatives", None,
               "1998-03-26", ["Aviation", "Transportation", "Federal Aviation Administration", "Glenn Poshard"]),
    "000579": ("On the Federal Reserve Board Civil Rights Compliance Act of 1999 — to Chairman Alan Greenspan, 1 July 1999",
               "The Honorable Alan Greenspan, Chairman, Board of Governors of the Federal Reserve System", None,
               "1999-07-01", ["Civil Rights Act", "Equal Credit Opportunity Act", "Civil rights", "Banking",
                               "Federal Reserve", "Equal Employment Opportunity Commission"]),
    "000751": ("On S.900/H.R.10, the Financial Services Modernization Act — a Dear Colleague letter with Reps. Gutiérrez and Schakowsky, 1 November 1999",
               None, "United States House of Representatives",
               "1999-11-01", ["Banking", "Community Reinvestment Act", "Privacy", "Gramm-Leach-Bliley Act"]),
    "001673": ('On Air Traffic Gridlock — to the Editor of the New York Times, 11 September 2000',
               "New York Times", "New York Times",
               "2000-09-11", ["Aviation", "Transportation", "Federal Aviation Administration",
                               "O'Hare International Airport", "New York Times"]),
}

# 000751 is a joint Dear Colleague letter; the co-signers are also members of
# Congress and authors, not subjects (qa/QA-analysis-subject-analysis.md:
# "Authors do not count").
COSIGNERS = {
    "000751": ["Luis V. Gutiérrez", "Janice D. Schakowsky"],
}

# 001673's page carries three different authors' letters run together (an NYT
# "Letters to the Editor" compilation); only Jackson's own letter -- the
# first of three -- is filed. The other two (Anna McNider, J. C. Jordan) are
# not members of Congress and are out of scope.
TEXT_OVERRIDE = {
    "001673": (
        " Text  Letters To The Editor: Unfriendly Skies: What To Do? (The New York Times)  "
        "09/11/00 Article/Interview/Speech     EMAIL THIS ISSUE TO YOURSELF OR OTHERS "
        "LETTERS TO THE EDITOR: UNFRIENDLY SKIES: WHAT TO DO? The New York Times Monday, "
        "September 11, 2000 To the Editor: Re \"Crisis for Air Traffic System: More Passengers, "
        "More Delays\" (front page, Sept. 5): Our aviation industry is a cornerstone of the "
        "global economy. Yet for years the Federal Aviation Administration ignored its own "
        "warnings about the system's reaching gridlock by 2000. The public and business world "
        "are now paying the price with record delays and cancellations, poor service, outdated "
        "technology and overburdened airports. One of the worst chokepoints is O'Hare "
        "International Airport. Sixteen years ago, the F.A.A. directed the State of Illinois to "
        "begin planning a third regional airport. Those plans are complete but have been "
        "stymied by the Clinton administration, bowing to pleas from Mayor Richard M. Daley and "
        "the airlines that control O'Hare. Now Transportation Secretary Rodney Slater and the "
        "F.A.A. say that it's time to study aviation problems. But given the agency's knowledge "
        "of the problems and inaction, the call rings hollow. JESSE L. JACKSON JR. Member of "
        "Congress, 2nd Dist., Ill. Washington, Sept. 6, 2000   EMAIL THIS ISSUE TO YOURSELF OR "
        "OTHERS Paid for and maintained by Jesse Jackson, Jr. for Congress "
    ),
}

HELD_FOR_REVIEW = {
    "000625": "signed by Paul L. Galis, Acting Deputy Associate Administrator for Airports, FAA -- replying to IDOT, not a letter Jackson wrote or signed (fails authorship step 2); no citation to it was found in any filed or held Jackson letter, so it is a plain discard, not a supplement (#13, 1-2 December 2026).",
    "006937": "a true duplicate of 006938: the same 9 January 2006 letter to the Chicago Sun-Times Op-Ed page editor, word for word in its 'as written' text. 006938 additionally carries the edited, published Sun-Times version, is already filed (PDF, vocabulary rows), and is kept as the primary copy; 006937 is recorded as a duplicate (#13, 1-2 December 2026).",
    "007611": "a mayoral-run exploratory-committee letter asking for contributions and volunteers (www.runjesserun.org) -- campaign material for an office other than Congress, correctly NOT an official congressional letter.",
    "007047": "letter to the editor signed by Michael L. Nylen, not Jackson -- wrong author (Jackson's site carried a constituent's supporting letter).",
    "007113": "letter to the editor signed by Rick Bryant, Jackson's aide, not Jackson -- wrong author.",
    "007717": "House floor remarks (a eulogy for Rep. Millender-McDonald), not a letter -- excluded under test 1.",
    "000212": "an article containing a quoted 'Dear Mr.' deep in its text -- false positive, not correspondence.",
}


def b32sha1(data: bytes) -> str:
    return base64.b32encode(hashlib.sha1(data).digest()).decode("ascii")


def wrap_pdf(out_path: Path, title: str, byline: str, body: str) -> bytes:
    buf_path = out_path
    c = canvas.Canvas(str(buf_path), pagesize=LETTER)
    width, height = LETTER
    margin = 0.9 * inch
    y = height - margin
    c.setFont("Helvetica-Bold", 13)
    for line in simpleSplit(title, "Helvetica-Bold", 13, width - 2 * margin):
        c.drawString(margin, y, line)
        y -= 16
    y -= 6
    c.setFont("Helvetica-Oblique", 9)
    for line in simpleSplit(byline, "Helvetica-Oblique", 9, width - 2 * margin):
        c.drawString(margin, y, line)
        y -= 12
    y -= 10
    c.setFont("Helvetica", 10.5)
    for para in body.split("\n"):
        for line in simpleSplit(para, "Helvetica", 10.5, width - 2 * margin):
            if y < margin + 20:
                c.showPage()
                c.setFont("Helvetica", 10.5)
                y = height - margin
            c.drawString(margin, y, line)
            y -= 13
        y -= 6
    c.save()
    return out_path.read_bytes()


def flow_text(raw_text: str) -> str:
    """Strip the fixed site chrome around the letter body and wrap to paragraphs."""
    t = raw_text
    t = re.sub(r"^\s*Text\s+.*?EMAIL THIS ISSUE TO YOURSELF OR OTHERS\s*", "", t, count=1)
    t = re.sub(r"\s*EMAIL THIS ISSUE TO YOURSELF OR OTHERS.*$", "", t)
    t = re.sub(r"\s*Paid for and maintained by Jesse Jackson,?\s*Jr\.? for Congress.*$", "", t, flags=re.I)
    t = t.strip()
    # Re-flow into readable paragraphs at ~95 chars for the PDF body.
    return "\n".join(textwrap.wrap(t, 95)) if t else t


def main():
    nonpdf_path = ROOT / "data" / "letters-nonpdf.jsonl"
    already = set()
    if nonpdf_path.exists():
        with nonpdf_path.open(encoding="utf-8") as fh:
            for line in fh:
                try:
                    already.add(json.loads(line).get("digest"))
                except ValueError:
                    continue

    pages = {}
    with PAGES.open(encoding="utf-8") as fh:
        for line in fh:
            rec = json.loads(line)
            pages[rec["id"]] = rec

    pdfs_dir = ROOT / "data" / "pdfs"
    pdfs_dir.mkdir(parents=True, exist_ok=True)
    ocr_pending_path = ROOT / "data" / "letter-ocr-jackson-org-pending.jsonl"
    gen_csv_path = ROOT / "harvest" / "letters" / "jackson-org-generated-pdfs.csv"

    titles_path = ROOT / "vocabulary" / "letter-titles.csv"
    recipients_path = ROOT / "vocabulary" / "letter-recipients.csv"
    topics_path = ROOT / "vocabulary" / "letter-topics.csv"
    dates_path = ROOT / "vocabulary" / "letter-dates.csv"
    reviewed_path = ROOT / "vocabulary" / "letters-reviewed.csv"

    nonpdf_rows = []
    gen_rows = []
    title_rows = []
    recipient_rows = []
    topic_rows = []
    date_rows = []
    reviewed_rows = []
    ocr_rows = []

    for item_id, (title, recip_free, recip_canon, date_iso, topics) in CONFIRMED.items():
        rec = pages[item_id]
        text = TEXT_OVERRIDE.get(item_id, rec["text"])
        digest = b32sha1(text.encode("utf-8"))
        if digest in already:
            print(f"{item_id} -> {digest}  already filed, skipping")
            continue
        slug = f"creadpr-{item_id}"
        key = f"{HOST}/creadpr/{item_id}"
        pdf_path = pdfs_dir / f"{digest}.pdf"
        body = flow_text(text)
        byline = (f"Jesse L. Jackson, Jr. — {HOST} (archived by the Wayback Machine, "
                  f"captured {rec['timestamp'][:4]}-{rec['timestamp'][4:6]}-{rec['timestamp'][6:8]}). "
                  f"Source: {rec['url']}")
        pdf_bytes = wrap_pdf(pdf_path, title, byline, body)
        sha256 = hashlib.sha256(pdf_bytes).hexdigest()

        first_seen = f"{rec['timestamp'][:4]}-{rec['timestamp'][4:6]}-{rec['timestamp'][6:8]}"

        nonpdf_rows.append({
            "bioguide": BIOGUIDE, "host": HOST, "key": key, "url": rec["url"],
            "timestamp": rec["timestamp"], "mimetype": "text/html",
            "length": str(len(text.encode("utf-8"))), "digest": digest, "slug": slug,
            "date": None, "date_source": None, "first_seen": first_seen,
            "date_best": date_iso, "date_precision": "day",
            "recipient": recip_free, "recipient_canonical": recip_canon,
            "subject": None, "role": None, "cosigners": COSIGNERS.get(item_id, []), "qualifiers": [],
            "format": "html", "source": "#13",
        })

        fmt = "html (database page, query/creadpr.cgi)"
        if item_id in TEXT_OVERRIDE:
            fmt += " -- excerpt: Jackson's own letter only, of three different authors' letters run together on the page"
        gen_rows.append({
            "digest": digest, "source_url": rec["url"], "capture_timestamp": rec["timestamp"],
            "original_format": fmt,
            "generator": GENERATOR,
        })

        title_rows.append({"digest": digest, "title": title,
                            "source": "text (jessejacksonjr.org); automated classification "
                                      "then read individually, #13"})
        if recip_canon:
            recipient_rows.append({"digest": digest, "recipient": recip_canon,
                                    "source": "salutation/address block, read individually, #13"})
        if topics:
            topic_rows.append({"digest": digest, "topics": ";".join(topics),
                                "source": "read from the letter, #13 (partial -- see note)"})
        date_rows.append({"digest": digest, "date": date_iso, "precision": "day",
                           "source": "the letterhead/dateline, #13"})
        reviewed_rows.append({
            "digest": digest, "reviewed": TODAY, "title": "yes", "date": "yes",
            "topics": "partial", "filing": "needs_review",
            "note": (f"#13: jessejacksonjr.org creadpr id {item_id}, classified by script then "
                     "read by hand before filing. Subjects/topics are NOT read to the "
                     ">=4-subjects/>=2-topics standard (qa/QA-analysis-subject-analysis.md) -- "
                     f"only {len(topics)} topic(s) recorded from a quick read. Recipient is "
                     f"{'a controlled term' if recip_canon else 'not yet determined'}. "
                     "Supplement search (test 2, point 3) and the holder check were not run. "
                     "PDF generated from the site's own text (no original PDF/Word exists); "
                     "digest is SHA-1/base32 of the extracted text, not a Wayback CDX digest "
                     "(the raw HTML bytes were not retained by the original fetch)."),
            "date_audited": "no",
        })
        ocr_rows.append({"digest": digest, "engine": "html", "chars": len(text),
                         "text": text, "by": "jackson_org_pdf.py", "source": "#13"})

        print(f"{item_id} -> {digest}  {title}")

    # data/letters-nonpdf.jsonl: append
    with nonpdf_path.open("a", encoding="utf-8") as fh:
        for row in nonpdf_rows:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")

    if not nonpdf_rows:
        print(f"\nnothing new to file; {len(HELD_FOR_REVIEW)} still held for review")
        return

    # pending OCR-store rows for a maintainer to fold into data/letter-ocr.jsonl
    # (append, not overwrite: a later run may add more letters to CONFIRMED)
    with ocr_pending_path.open("a", encoding="utf-8") as fh:
        for row in ocr_rows:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")

    gen_is_new = not gen_csv_path.exists()
    with gen_csv_path.open("a", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["digest", "source_url", "capture_timestamp",
                                           "original_format", "generator"])
        if gen_is_new:
            w.writeheader()
        w.writerows(gen_rows)

    def append_csv(path, fieldnames, rows):
        with path.open("a", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=fieldnames)
            for row in rows:
                w.writerow(row)

    append_csv(titles_path, ["digest", "title", "source"], title_rows)
    append_csv(recipients_path, ["digest", "recipient", "source"], recipient_rows)
    append_csv(topics_path, ["digest", "topics", "source"], topic_rows)
    append_csv(dates_path, ["digest", "date", "precision", "source"], date_rows)
    append_csv(reviewed_path, ["digest", "reviewed", "title", "date", "topics", "filing",
                               "note", "date_audited"], reviewed_rows)

    print(f"\n{len(nonpdf_rows)} letters filed; {len(HELD_FOR_REVIEW)} held for review")


if __name__ == "__main__":
    main()
