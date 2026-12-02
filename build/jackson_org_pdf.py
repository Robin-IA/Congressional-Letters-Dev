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
    per-line shape as the OCR store (data/letter-ocr.jsonl) expects for a
    hand-read, non-PDF letter (engine "html"), for a maintainer to fold into
    the live store -- not touched directly here since it is a large,
    untracked file the Mac's own pipeline is writing to concurrently,
  - appends rows to vocabulary/letter-titles.csv, letter-recipients.csv (where
    a recipient is confidently known and already a controlled vocabulary
    term), letter-topics.csv (partial -- see note), letter-dates.csv, and
    vocabulary/letters-reviewed.csv (filing="needs_review": subjects were not
    tagged to the >=4-subjects/>=2-topics standard for every letter, which
    would need a slower, fuller read than this pass did).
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
# Decided by reading each item's full text (see issue comment). Press-release
# -framed items that merely quote a letter in full (000314, 000579, 000751)
# are EXCLUDED here per qa/QA-analysis-letter-determination.md test 1, even
# though 751 was in Robin's own 15 November sample -- flagged for Robin's
# call in the issue comment. Items signed by someone other than Jackson
# (007047: Michael L. Nylen; 007113: Rick Bryant) and floor remarks (007717)
# are excluded as wrong author / not a letter.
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
               "2006-05-03", ["Aviation"]),
}

HELD_FOR_REVIEW = {
    "000314": "press-release framing (\"Statement By Congressman...\", \"-30-\") around a full quoted letter to Rep. Poshard -- discard under letter-determination test 1, or keep because this site never posted the letter on its own? Robin's call.",
    "000579": "same pattern: a \"For Immediate Release\" news item around a full letter to Fed Chairman Greenspan -- same question as 000314.",
    "000751": "same pattern: a news item (\"WASHINGTON, D.C. --\", \"-30-\") around a full Dear Colleague letter from Jackson, Gutierrez and Schakowsky -- Robin's own 15 Nov sample listed this id as a kept letter, so flagged for Robin's decision rather than silently discarded or silently kept.",
    "001673": "an NYT \"Letters to the Editor\" compilation: Jackson's own short letter is the first of three, by three different people, run together on one page. Not exclusively his own letter as posted; held rather than filed as his alone.",
    "000625": "a genuine official letter (to an IDOT project manager, on the Peotone airport) that the automated classifier scored 'low' only because it lacks the literal phrase 'Member of Congress' near a 'Sincerely' -- recall gap, not a precision problem; worth a human look.",
    "006937": "near-duplicate of 006938 (same 'Jackson Responds to Neil Steinberg' letter, different id/heading) -- scored low for the same reason as 000625; check whether it is truly a duplicate before filing separately.",
    "007611": "a mayoral-run exploratory-committee letter asking for contributions and volunteers (www.runjesserun.org) -- campaign material for an office other than Congress, correctly NOT an official congressional letter; kept in the hold list rather than silently dropped so the call is visible.",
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
        text = rec["text"]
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
            "subject": None, "role": None, "cosigners": [], "qualifiers": [],
            "format": "html", "source": "#13",
        })

        gen_rows.append({
            "digest": digest, "source_url": rec["url"], "capture_timestamp": rec["timestamp"],
            "original_format": "html (database page, query/creadpr.cgi)",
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
