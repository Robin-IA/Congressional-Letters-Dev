#!/usr/bin/env python3
"""Build ``docs/keeping-it-current.md`` as a .docx, for sharing outside the repo.

Why a second form of the same document
--------------------------------------
The Markdown is the readable source and the one to edit when the content
changes. The .docx exists because the decisions in it are taken by people who
do not read the repository, and a Word file is what they can open, comment on
and forward. Nothing downstream reads either file; both are for humans.

The layout is set here rather than by a converter because the document leans on
three things a Markdown-to-Word conversion does not preserve: shaded,
left-ruled recommendation callouts; a fixed-width source table; and inline
monospace for identifiers like ``access-restricted-item``, which the text
depends on being able to quote exactly.

The hazard
----------
**This file restates the Markdown's prose rather than reading it, so the two
can drift**, and they have: a heading once said "Upload the letters to
archive.org" here and "Upload directly by users" there. When you change one,
change the other in the same commit. Reading the .md and rendering it would
remove the hazard at the cost of the three features above; that trade has not
been made.

Usage
-----
``python build/make_decisions_doc.py`` writes ``docs/keeping-it-current.docx``.
Pass a path to write somewhere else. Needs ``python-docx``.
"""
import argparse
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Emu, Inches, Pt, RGBColor

ACCENT = RGBColor(0x1F, 0x38, 0x64)
INK = RGBColor(0x1A, 0x1A, 0x1A)
MUTED = RGBColor(0x59, 0x59, 0x59)
RULE = "C9D3E6"
FILL = "EEF2F9"


# --- low-level XML helpers -------------------------------------------------

def shade(cell, fill):
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    cell._tc.get_or_add_tcPr().append(shd)


def cell_borders(cell, spec):
    """spec: {'left': (size_eighths, color), ...}; missing edges get none."""
    borders = OxmlElement("w:tcBorders")
    for edge in ("top", "left", "bottom", "right"):
        el = OxmlElement("w:%s" % edge)
        if edge in spec:
            size, color = spec[edge]
            el.set(qn("w:val"), "single")
            el.set(qn("w:sz"), str(size))
            el.set(qn("w:color"), color)
        else:
            el.set(qn("w:val"), "nil")
        el.set(qn("w:space"), "0")
        borders.append(el)
    cell._tc.get_or_add_tcPr().append(borders)


def cell_margins(cell, top, left, bottom, right):
    mar = OxmlElement("w:tcMar")
    for edge, val in (("top", top), ("left", left), ("bottom", bottom), ("right", right)):
        el = OxmlElement("w:%s" % edge)
        el.set(qn("w:w"), str(val))
        el.set(qn("w:type"), "dxa")
        mar.append(el)
    cell._tc.get_or_add_tcPr().append(mar)


def para_bottom_rule(par, size=6, color=RULE):
    pBdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), str(size))
    bottom.set(qn("w:space"), "6")
    bottom.set(qn("w:color"), color)
    pBdr.append(bottom)
    par._p.get_or_add_pPr().append(pBdr)


def keep_with_next(par):
    el = OxmlElement("w:keepNext")
    par._p.get_or_add_pPr().append(el)


# --- content helpers -------------------------------------------------------

def runs_into(par, parts):
    """parts: str, or list of (text, kind) where kind in '', 'b', 'i', 'm', 'bm'."""
    if isinstance(parts, str):
        parts = [(parts, "")]
    for text, kind in parts:
        r = par.add_run(text)
        if "b" in kind:
            r.bold = True
        if "i" in kind:
            r.italic = True
        if "m" in kind:
            r.font.name = "Consolas"
            r.font.size = Pt(9.5)
    return par


def body(doc, parts, space_after=7):
    par = doc.add_paragraph()
    par.paragraph_format.space_after = Pt(space_after)
    par.paragraph_format.line_spacing = 1.15
    return runs_into(par, parts)


def bullet(doc, parts):
    par = doc.add_paragraph(style="List Bullet")
    par.paragraph_format.space_after = Pt(5)
    par.paragraph_format.line_spacing = 1.15
    return runs_into(par, parts)


def numbered(doc, parts):
    par = doc.add_paragraph(style="List Number")
    par.paragraph_format.space_after = Pt(5)
    par.paragraph_format.line_spacing = 1.15
    return runs_into(par, parts)


def heading(doc, text, level):
    par = doc.add_heading(text, level=level)
    pf = par.paragraph_format
    pf.space_before = Pt(16 if level == 2 else 0)
    pf.space_after = Pt(7)
    keep_with_next(par)
    return par


def callout(doc, paragraphs):
    """paragraphs: list of parts-lists. Rendered as a shaded, left-ruled box."""
    table = doc.add_table(rows=1, cols=1)
    table.autofit = False

    # Pin the table to the text column; left at 'auto' Word re-flows it.
    tblPr = table._tbl.tblPr
    for tag in ("w:tblW", "w:tblLayout"):
        existing = tblPr.find(qn(tag))
        if existing is not None:
            tblPr.remove(existing)
    tblW = OxmlElement("w:tblW")
    tblW.set(qn("w:w"), "9360")          # 6.5in at 1440 dxa/in
    tblW.set(qn("w:type"), "dxa")
    tblPr.append(tblW)
    layout = OxmlElement("w:tblLayout")
    layout.set(qn("w:type"), "fixed")
    tblPr.append(layout)

    cell = table.rows[0].cells[0]
    cell.width = Inches(6.5)
    shade(cell, FILL)
    cell_borders(cell, {
        "left": (18, "1F3864"),
        "top": (2, RULE),
        "bottom": (2, RULE),
        "right": (2, RULE),
    })
    cell_margins(cell, 110, 150, 110, 150)

    cell.paragraphs[0]._p.getparent().remove(cell.paragraphs[0]._p)
    for i, parts in enumerate(paragraphs):
        par = cell.add_paragraph()
        par.paragraph_format.space_after = Pt(0 if i == len(paragraphs) - 1 else 6)
        par.paragraph_format.line_spacing = 1.15
        runs_into(par, parts)

    gap = doc.add_paragraph()
    gap.paragraph_format.space_after = Pt(2)
    return table


def datatable(doc, header, rows, widths):
    """A plain reference table. widths in dxa, summing to 9360 (6.5in)."""
    table = doc.add_table(rows=1 + len(rows), cols=len(header))
    table.autofit = False

    tblPr = table._tbl.tblPr
    for tag in ("w:tblW", "w:tblLayout"):
        existing = tblPr.find(qn(tag))
        if existing is not None:
            tblPr.remove(existing)
    tblW = OxmlElement("w:tblW")
    tblW.set(qn("w:w"), "9360")
    tblW.set(qn("w:type"), "dxa")
    tblPr.append(tblW)
    layout = OxmlElement("w:tblLayout")
    layout.set(qn("w:type"), "fixed")
    tblPr.append(layout)

    for r, record in enumerate([header] + rows):
        for c, (text, kind) in enumerate(record):
            cell = table.rows[r].cells[c]
            cell.width = Emu(int(widths[c] * 635))      # dxa -> EMU
            if r == 0:
                shade(cell, FILL)
            cell_borders(cell, {
                "top": (2, RULE), "bottom": (2, RULE),
                "left": (2, RULE), "right": (2, RULE),
            })
            cell_margins(cell, 40, 90, 40, 90)
            par = cell.paragraphs[0]
            par.paragraph_format.space_after = Pt(0)
            par.paragraph_format.line_spacing = 1.1
            runs_into(par, [(text, "b" if r == 0 else kind)])

    gap = doc.add_paragraph()
    gap.paragraph_format.space_after = Pt(2)
    return table


# --- document --------------------------------------------------------------

def build(path):
    doc = Document()

    section = doc.sections[0]
    section.page_width = Inches(8.5)
    section.page_height = Inches(11)
    for attr in ("top_margin", "bottom_margin", "left_margin", "right_margin"):
        setattr(section, attr, Inches(0.75))

    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(10.5)
    normal.font.color.rgb = INK
    normal.paragraph_format.space_after = Pt(7)
    normal.paragraph_format.line_spacing = 1.15

    for name, size in (("Heading 1", 17), ("Heading 2", 13)):
        st = doc.styles[name]
        st.font.name = "Calibri"
        st.font.size = Pt(size)
        st.font.bold = True
        st.font.color.rgb = ACCENT

    for name in ("List Bullet", "List Number"):
        st = doc.styles[name]
        st.font.name = "Calibri"
        st.font.size = Pt(10.5)
        st.font.color.rgb = INK

    # Title block
    heading(doc, "Letters from Congress: keeping it current", 1)
    sub = doc.add_paragraph()
    sub.paragraph_format.space_after = Pt(13)
    r = sub.add_run("Three choices · 27 October 2026 · draft for discussion")
    r.font.size = Pt(9.5)
    r.font.color.rgb = MUTED
    para_bottom_rule(sub)

    body(doc, "The explorer is a snapshot. Three separate decisions keep it from becoming "
              "a historical artefact. They are independent — any one can go ahead "
              "without the others.")

    body(doc, [
        ("Where this stands. ", "b"),
        ("The first harvest is done — 69,650 letters from 514 of 539 sitting members, "
         "roster fetched 30 September 2026. 2026 is being used to test Archive-It. And "
         "the “sitting members only” caveat turns out to be fixable from the Wayback "
         "Machine alone, which changes section 3 from a choice into a piece of work "
         "with nothing blocking it.", ""),
    ], space_after=10)

    # ---- 1 -----------------------------------------------------------------
    heading(doc, "1. Upload directly by users", 2)

    body(doc, "Today these are Wayback captures: reachable if you already know the URL, "
              "absent from archive.org’s search index. Uploading them as items makes "
              "them findable by what is in them, because IA’s derive process extracts "
              "PDF text on ingest — the full-text search this project has been missing "
              "arrives for free rather than as an index we build and maintain.")

    body(doc, [("Questions to explore, in the order they need answering:", "b")], space_after=5)

    bullet(doc, [
        ("Check across the current collection first. ", "b"),
        ("How much of this is already held as items somewhere in the Archive? Uploading "
         "69,650 duplicates would be worse than doing nothing.", ""),
    ])
    bullet(doc, [
        ("Can we require an archive.org account? ", "b"),
        ("What validation sits in front of a user upload — who may upload, what is "
         "checked, what is rejected?", ""),
    ])
    bullet(doc, [
        ("See Brewster’s ETD upload ", "b"),
        ("for the pattern actually in use: item structure, metadata schema, and which "
         "collection it lands in. Reconstructing it from first principles is wasted work.", ""),
    ])

    body(doc, [
        ("Two design calls if it goes ahead: ", ""),
        ("one item per member", "b"),
        (" (514 items averaging ~135 files) rather than one per letter; and ", ""),
        ("original URL, capture timestamp and CDX digest in the item metadata", "b"),
        (", so the upload does not launder a Wayback capture into a copy with no stated "
         "origin.", ""),
    ])

    callout(doc, [[
        ("Recommendation: ", "b"),
        ("worth doing, blocked on a real bug. Zips uploaded to the existing item return "
         "200 from S3 and then never appear, twice, with the task queue empty. That is a "
         "question for whoever runs S3 ingest.", ""),
    ]])

    # ---- 2 -----------------------------------------------------------------
    heading(doc, "2. Annual harvest — 25 October", 2)

    body(doc, "Re-running the harvest reads what Wayback already holds. It is hours of CDX "
              "querying and seconds of filtering, already resumable, already caching raw "
              "rows. Call it half a day of machine time once a year.")

    body(doc, [
        ("Why October. ", "b"),
        ("Two reasons that point the same way. US elections are in November and the new "
         "Congress seats in January, so October is the last quiet moment when the outgoing "
         "class’s websites are still up. And the roster comes from ", ""),
        ("unitedstates/congress-legislators", "m"),
        (", which tracks ", ""),
        ("sitting", "b"),
        (" members — in January of every odd year the departing class simply leaves "
         "that list.", ""),
    ])

    body(doc, [
        ("Snapshot the roster at every harvest and keep the union of every roster ever "
         "seen.", "b"),
        (" That turns “sitting members only” from a permanent caveat into "
         "something that heals over time, because each October run captures one more "
         "cohort before it disappears. October of even years is the critical run; odd "
         "years are maintenance.", ""),
    ])

    body(doc, [
        ("Scheduling. ", "b"),
        ("Don’t put a once-a-year cron on a laptop — it will silently not fire. "
         "A GitHub Actions workflow on ", ""),
        ("cron: '0 0 1 10 *'", "m"),
        (" that runs the harvest and opens a pull request is the right shape, with the "
         "caveat that 539 CDX queries from a CI runner may hit limits differently than "
         "from a desk. ", ""),
        ("(That expression is 1 October; ", "i"),
        ("'0 0 25 10 *'", "mi"),
        (" is the 25th.)", "i"),
    ])

    callout(doc, [
        [
            ("Recommendation: ", "b"),
            ("the harvest itself is done. The snapshot discipline is largely solved by "
             "something that already exists.", ""),
        ],
        [
            ("The union of rosters does not have to be accumulated one October at a "
             "time: both chambers published a member directory every year and those "
             "pages are in the Wayback Machine (section 3). Because they are ", ""),
            ("annual", "b"),
            (", they catch the member who leaves mid-Congress — the case an "
             "end-of-Congress crawl cannot see. Lindsey Graham is listed every year "
             "from 2004 to 2026, including the year he left.", ""),
        ],
        [
            ("What a roster cannot tell you is whether Wayback captured the ", ""),
            ("letters", "i"),
            (" before a site came down. That is still worth a dated snapshot at each "
             "harvest, and ", ""),
            ("472 of the 539 terms end in January 2027", "b"),
            (".", ""),
        ],
    ])

    # ---- 3 -----------------------------------------------------------------
    heading(doc, "3. Annual crawl — the gap is fillable now", 2)

    body(doc, [
        ("The explorer only knows who is sitting today. Everyone who has left is "
         "missing, and their sites are the material most at risk. Closing that needs a "
         "historical map of member to website, which turns out to exist in the archive "
         "we already use — so this section is work to schedule, not a choice to make.", ""),
    ])

    body(doc, [
        ("Backfill from the chambers’ own directories — now. ", "b"),
        ("Both chambers published a directory of members linking to their official "
         "sites, every year, and those pages are in the Wayback Machine. Read one "
         "capture per year and they become dated rosters: ", ""),
        ("1,747 distinct member websites, 2003 to 2026", "b"),
        (". Our roster of 539 sitting members accounts for 532 of them, leaving ", ""),
        ("1,215 member sites the explorer has never touched", "b"),
        (" — Lindsey Graham among them, listed every year from 2004 to 2026 and absent "
         "from the explorer entirely. ", ""),
        ("build/chamber_rosters.py", "m"),
        (" produces this; nothing blocks running it.", ""),
    ])

    datatable(
        doc,
        [("Chamber", ""), ("Page", ""), ("Years", "")],
        [[(chamber, ""), (page, "m"), (years, "")] for chamber, page, years in (
            ("Senate", "contact_information/senators_cfm.cfm", "2002–2021"),
            ("Senate", "contact_information/senators_cfm.xml", "2004–2026"),
            ("House", "house/MemberWWW.html", "1999–2004"),
            ("House", "house/MemberWWW.shtml", "2004–2011"),
            ("House", "representatives", "2011–2026"),
        )],
        widths=[1100, 6460, 1800],
    )

    body(doc, [
        ("The Senate file is XML and states each member’s ", ""),
        ("bioguide_id", "m"),
        (", so those rows join to our roster without matching on names. The House has "
         "no equivalent — the Clerk’s ", ""),
        ("MemberData.xml", "m"),
        (" carries bioguide IDs but no websites — so its directories are parsed as "
         "HTML. Two things make this source better than a crawl, not merely "
         "available: it is ", ""),
        ("annual", "b"),
        (", so it sees a member who leaves mid-Congress, which an end-of-Congress "
         "crawl structurally cannot; and it runs to ", ""),
        ("2026", "b"),
        (".", ""),
    ])

    body(doc, [
        ("Run the Archive-It comparison — this crawl window. ", "b"),
        ("NARA’s 119th crawl is running now, September 2026 to 3 January 2027. An "
         "Archive-It test over the same sites in the same window gives a direct "
         "comparison on one corpus, which answers “what does the biennial crawl "
         "miss?” with evidence rather than argument. It only works if the test runs "
         "this year.", ""),
    ])

    body(doc, [
        ("A biennial crawl already exists — and we take nothing from it. ", "b"),
        ("NARA harvests every congressional website at the end of each Congress, and ", ""),
        ("the Internet Archive performs the crawl under contract", "b"),
        (": “crawling begins in September every two years, and continues until "
         "January 3 when the new Congress begins.” It is running now — ", ""),
        ("nara119thcongressionalcrawl", "m"),
        (" held 513 items on 28 October 2026, the earliest dated 14 September. The "
         "118th alone preserved over 400,000,000 URLs, 32 TB. So the annual crawl this "
         "project was contemplating largely exists. It is also closed to us, which is "
         "why this section is built on the chambers’ directories instead. This is "
         "context for the decision, not a source the project draws on.", ""),
    ])

    body(doc, [
        ("Save Page Now remains the wrong tool. ", "b"),
        ("It saves a single page and does not follow outlinks, so 539 homepages would "
         "yield 539 homepages and no letters. With the crawl already running under "
         "contract, there is nothing left for it to do.", ""),
    ])

    callout(doc, [
        [
            ("Recommendation: ", "b"),
            ("run the backfill now — 1,215 sites, no dependency on anyone. Use 2026 "
             "for the Archive-It comparison while the window is open. Do not build an "
             "SPN process.", ""),
        ],
        [
            ("Why the existing crawl is not the answer. ", "b"),
            ("Its harvests are on archive.org as the ", ""),
            ("naraweb", "m"),
            (" collection — 15,942 items, one sub-collection per Congress — and every "
             "item is marked ", ""),
            ("access-restricted-item", "m"),
            ("; a request for even the small CDX index returns 401. NARA’s public "
             "access point adds nothing: every replay URL tested, in two browsers and "
             "in curl, answers a single redirect to its homepage. Opening that content "
             "is a conversation with NARA, not a technical problem, and the backfill "
             "does not wait on it.", ""),
        ],
        [
            ("Worth knowing what that restriction covers: each item carries "
             "extracted-text files beside the WARCs — the full-text index this project "
             "has been missing, already built.", ""),
        ],
    ])

    # ---- order -------------------------------------------------------------
    heading(doc, "In order", 2)

    numbered(doc, "Backfill the explorer from the chambers’ archived directories "
                  "— 1,215 sites, available now, nothing to wait for.")
    numbered(doc, "Run the Archive-It comparison during the current crawl window — "
                  "only possible this year.")
    numbered(doc, "Save a dated roster snapshot before January 2027 — 472 terms end "
                  "that month, and a roster cannot tell you whether the letters were "
                  "captured in time.")
    numbered(doc, "Upload — the highest value, once the S3 ingest bug is understood.")

    doc.save(path)
    print("wrote", path)


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("out", type=Path, nargs="?",
                    default=root / "docs" / "keeping-it-current.docx")
    args = ap.parse_args()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    build(str(args.out))


if __name__ == "__main__":
    main()
