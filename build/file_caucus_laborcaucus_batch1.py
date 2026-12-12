#!/usr/bin/env python3
"""One-off: file committee-authored letters read and QA'd by hand for the
caucus-letters project's laborcaucus.house.gov batch (2026-12-12) --
harvested via the caucus-hosts pipeline (#1915).

Host-classification check (qa/QA-analysis-committees-and-caucuses.md
section 0): the Congressional Labor Caucus (CLC) is co-chaired across this
batch's date range by Reps. Mark Pocan, Donald Norcross, Debbie Dingell and
Steven Horsford -- confirmed directly from every one of this batch's own
signature blocks ("Co-Chair, Congressional Labor Caucus"), not merely
inferred from the hostname. laborcaucus.house.gov is the CLC's own
dedicated House site.

Scope
-----
19 distinct digests in the cache; 3 already filed elsewhere (6VJUHUPFHBIK
PDRKNHQBUXVU7DZINAZ5 Amazon oversight, 64NDOY2KVETZTCWLIHGIQ6G2BPUY4R73
NLRB whistleblower, SS5HZ6HJ66EWAPWREVM66546ET76U34G US Steel sale --
dropped before this script's own input); 16 new candidates, all 16 read in
full and filed below (no discards, no holds -- every candidate is a
genuine letter, each with a distinct recipient/date).

One capture (WOGYHVSLOBWLGDXUP3C72LC2JV7ZWGNG, the DOT advisory-committees
letter) has a confirmed Wayback access fault -- CDX lists it as a 200 with
a digest, but id_ replay returns 404/connection-refused, with the same
negative-length index anomaly (-4512015345) as the existing rows in
wayback-issues/access-faults.csv. Logged there as a new row. No alternate
capture exists for this URL, so its text for this batch's QA was read from
the still-live laborcaucus.house.gov copy of the same filename, posted
2025-09-26 and captured four days later -- not guessed, the digest/url/
timestamp filed below are still the actual Wayback capture CDX lists.

Bioguide resolution
--------------------
Every signer resolved by exact-name match against data/members.json
(current roster) or data/backfill-members.json (departed/former members),
with a short alias table for nickname/middle-initial spelling differences
between this batch's own signature blocks and the roster
(build/laborcaucus_scratch/resolve.py) -- not guessed from a remembered
name. "Robert J. Menendez" resolved to the current Rep (NJ-08, M001226),
not the former Senator of the same name (M000639).

Institutional topic: the automatic signal
-------------------------------------------
build/caucuses.py's classify() (opening-sentence/letterhead regex) was run
directly against this batch's own fetched text for every digest: it
auto-detects only 1 of 16 (2Q2YLAMFKXV73HYY5H53QHLILD6GZYC2, the Stellantis
letter, which opens "As members of the Congressional Labor Caucus, we
write..."). Every other letter below carries a CLC officer title in its
signature block only (no opening-sentence claim), so "Congressional Labor
Caucus" is hand-filed as a topic on all 15 of those per READING-SOP.md
Sec.2 / the QA doc's authorship rule #2.

Subject tracing (the furniture-firing trap)
----------------------------------------------
Every topics.tag() hit was traced to the letter's own substantive text
before being kept. Dropped as false positives (traced and rejected, not
assumed):
  - "Water" on QYMXX6OM... -- "Maxine Waters" (a cosigner's surname), not
    the water topic.
  - "Elections" on QYMXX6OM..., YEPNHZEE... and ZK55DE2U... -- a union
    representation/decertification election ("pre-election activities",
    "voted in that election 71-55", "union election"), not the political-
    elections topic.
  - "DOE" on GIRZVTVTBGG... and QYMXX6OM... -- the word "does"/"doesn't",
    not the Department of Energy.
  - "Courts" on CDYXK3QEOKE... -- "federal courts['] precedent", a passing
    legal-authority reference, not a letter about the court system.
  - "Prescription drugs", "Policing", "Arbitration", "Dental care" on
    YEPNHZEE... -- "pre-existing prescriptions" (health-plan continuity),
    "called the Danville police" (a literal 911 call, not a policing-policy
    subject), "arbitrations lost" (one line item in a cost-disclosure
    request), "dental coverage" (one clause comparing benefit plans) -- all
    incidental detail, none a subject of the letter.
  - "Investing" on 2Q2YLAMFK... and OBLR7IW2W... -- "invest in domestic
    production"/"investing in transportation workers", corporate capital
    investment, not the personal/markets Investing topic.
  - "Education" on EZF7S3UKJ... -- "Committee on Education and Workforce",
    a cosigner's (Bobby Scott's) own committee title, not a subject the
    letter discusses.
  - "Taxes" on VBBELBLO2D... -- "tax refunds" delayed as a side effect of
    the EO, one incidental clause, not a tax-policy subject.
  - "Health care" on ZK55DE2U... -- "access to healthcare" named once in
    passing among rising costs, not a health-policy subject of a letter
    about a labor dispute.
  - "Trade" on EZF7S3UKJ... -- "important" (containing "import" as a
    substring), not the word "import" on its own; the letter never
    discusses trade.
  - "Human trafficking" on WOGYHVSLO... -- the literal name of one listed
    DOT advisory committee ("Advisory Committee on Human Trafficking"),
    not a letter about human trafficking policy.
Kept after tracing: "Civil rights" (GIRZVTVTBGG..., genuine: "civil rights
and equal employment opportunity laws", "infringe on civil rights"),
"Housing" (EZF7S3UKJ..., genuine: H-2A housing-cost-shifting provision),
"Veterans" (VBBELBLO2D..., genuine: veterans named among affected federal
workers), "Stock buybacks" (52JAVWYDM..., genuine: Starbucks buybacks
critique), "Gig work" (CDYXK3QEOKE..., genuine: the whole letter is about
the independent-contractor rule), "Oversight" (264MURFIEB..., genuine:
"urge the Commission to conduct a thorough investigation").

New vocabulary terms
---------------------
Three added via vocabulary/reviews.csv (never hand-added to terms.csv,
which is build output, #1731):
  - Viscofan (organization, broader "Companies") -- addressee read from
    the letter's address block.
  - Electronic Arts (organization, broader "Tech industry") -- the subject
    of the FTC letter (EA/PIF-Silver Lake-Affinity Partners acquisition),
    not itself the addressee.
  - House Democratic Commission on AI & The Innovation Economy
    (organization, broader "Legislative branch", same placement as the
    existing "House Democratic Steering and Policy Committee") --
    addressee read from the letter's own address block.

New ROLE_RANK values
-----------------------
None needed: every CLC Co-Chair reuses the existing generic
"coalition_co_chair" (14); every plain signer is a "cosigner" (9); the
three non-CLC officer titles that appear as guest cosigners on one letter
each (Robert C. "Bobby" Scott, Ranking Member of the Committee on
Education and Workforce; Jamie Raskin, Ranking Member of the Judiciary
Committee; Adriano Espaillat, Chair of the Congressional Hispanic Caucus)
reuse the existing generic "ranking_member" (2) for the first two and the
existing guest-tier "chc_chair" (31) for Espaillat -- no new role strings,
no collision. The host-aware primary tie-break in
caucus_letters_to_corpus.py's primary_and_cosigners() still correctly
picks a CLC Co-Chair as primary on every one of these letters regardless
of a guest's numerically higher-ranked title, since none of the three
guests' evidence mentions the Congressional Labor Caucus itself.

Appends rows to the vocabulary CSVs, same mechanism #23's committee-
letters batches and the other caucus batches used. Run once.
"""
import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "build"))
from resolve_laborcaucus_signers import resolve  # noqa: E402

VOCAB = ROOT / "vocabulary"
SRC = "Claude, caucus-letters laborcaucus.house.gov batch 1"
REVIEW_DATE = "2026-12-12"

CLC = "Congressional Labor Caucus"
COCHAIR = "coalition_co_chair"
COSIGNER = "cosigner"
RANKING_MEMBER = "ranking_member"
CHC_CHAIR = "chc_chair"


def b(name: str) -> str:
    bioguide, resolved = resolve(name)
    if not bioguide:
        raise SystemExit(f"UNRESOLVED: {name!r}")
    return bioguide


def cochairs(evidence_tpl="signature block: 'Co-Chair, Congressional Labor Caucus'"):
    return [
        (b("Mark Pocan"), COCHAIR, evidence_tpl),
        (b("Donald Norcross"), COCHAIR, evidence_tpl),
        (b("Debbie Dingell"), COCHAIR, evidence_tpl),
        (b("Steven Horsford"), COCHAIR, evidence_tpl),
    ]


def cosigners(*names):
    return [(b(n), COSIGNER, "plain 'Member of Congress' signer") for n in names]


ENTRIES = []

# 1. FSGLK5 -- Teleperformance, 26 Feb 2026
ENTRIES.append(dict(
    d="FSGLK5VQHQDVQBP7N22HJGDVGYJYVSNB", date="2026-02-26",
    authors=cochairs() + cosigners(
        "Val Hoyle", "Lateefah Simon", "André Carson", "Paul D. Tonko", "John W. Mannion",
        "David Scott", "Jasmine Crockett", "Chris Deluzio", "John Garamendi",
        "Maxwell Alejandro Frost", "April McClain Delaney", "Shri Thanedar",
        "Bennie G. Thompson", "Glenn Ivey", "Eleanor Holmes Norton", "Nydia M. Velázquez",
        "Ilhan Omar", "Veronica Escobar", "Stephen F. Lynch", "Dwight Evans",
        "Andrea Salinas", "Timothy M. Kennedy", "Seth Moulton", "Summer L. Lee",
        "Kevin Mullin", "Emilia Strong Sykes", "Linda T. Sánchez", "Morgan McGarvey",
        "Ted W. Lieu", "Nikki Budzinski", "Kathy Castor", "Adelita S. Grijalva",
        "Maxine Waters", "Kristen McDonald Rivet", "Henry C. \"Hank\" Johnson, Jr.",
        "Ro Khanna", "Dan Goldman", "Rashida Tlaib", "Raja Krishnamoorthi",
        "Mark DeSaulnier", "Donald G. Davis", "Angie Craig", "Greg Casar",
        "Jan Schakowsky", "Pramila Jayapal", "Becca Balint", "Mary Gay Scanlon",
        "Lloyd Doggett", "Herbert C. Conaway, Jr.", "Derek T. Tran", "Danny K. Davis",
        "Brendan F. Boyle", "Seth Magaziner", "Frank J. Mrvan", "Rosa L. DeLauro",
        "Debbie Wasserman Schultz", "Jennifer L. McClellan", "LaMonica McIver",
        "Chellie Pingree", "James R. Walkinshaw", "Nanette Diaz Barragán",
        "Yassamin Ansari",
    ),
    recipient="Teleperformance",
    rsource="addressee 'Daniel Julien, CEO, Teleperformance SE' read from the letter",
    title="On a Neutrality Agreement for LanguageLine/ZP Better Together Interpreters — to CEO Daniel Julien, as Congressional Labor Caucus Co-Chairs, 26 February 2026",
    topics=["Labor rights", "National Labor Relations Board", "Americans with Disabilities Act",
            "Jobs", "Regulation", CLC],
    note="Congressional Labor Caucus Co-Chairs Dingell, Horsford, Norcross and Pocan plus 62 cosigners to Teleperformance CEO Daniel Julien, 26 February 2026, urging the company refrain from interfering with LanguageLine Solutions/ZP Better Together interpreters' union organizing and honor its UNI global agreement, citing ZP's reliance on the federally administered Video Relay Service program (ADA-mandated) as heightening its obligation to good-faith bargaining. Dated 26 February 2026 in the letter's own dateline, read directly. Hand-filed CLC topic: caucuses.py's classify() returns no match (signature-block titles only).",
))

# 2. WOGYHVSL -- DOT advisory committees, 26 Sept 2025
ENTRIES.append(dict(
    d="WOGYHVSLOBWLGDXUP3C72LC2JV7ZWGNG", date="2025-09-26",
    authors=[(b("John Garamendi"), COSIGNER, "plain 'Member of Congress' signer"),
              (b("Chris Deluzio"), COSIGNER, ""), (b("Val Hoyle"), COSIGNER, "")] + cochairs() + cosigners(
        "Jared Huffman", "Frederica S. Wilson", "Jesús G. \"Chuy\" García", "Mark Takano",
        "Rashida Tlaib", "Paul D. Tonko", "Salud Carbajal", "Jerrold Nadler",
        "Mark DeSaulnier", "Maggie Goodlander", "Eleanor Holmes Norton", "Danny K. Davis",
        "Jonathan L. Jackson", "Lateefah Simon", "Dan Goldman", "Delia C. Ramirez",
        "Steve Cohen", "Stephen F. Lynch", "Ro Khanna", "Veronica Escobar",
        "Julia Brownley", "Eric Swalwell", "Pramila Jayapal", "Sylvia R. Garcia",
        "Diana DeGette", "Seth Moulton", "Brittany Pettersen", "Gabe Amo", "Nellie Pou",
        "Chris Pappas", "Kathy Castor", "Nikki Budzinski", "Josh Gottheimer",
        "Alexandria Ocasio-Cortez", "Summer L. Lee", "Laura Friedman", "Dwight Evans",
        "Seth Magaziner", "Andrea Salinas",
    ),
    recipient="Department of Transportation",
    rsource="addressee 'The Honorable Sean Duffy, Secretary, U.S. Department of Transportation' read from the letter",
    title="On the Suspension of Federal Transportation Advisory Committees — to Secretary Sean Duffy, as Congressional Labor Caucus Co-Chairs, 26 September 2025",
    topics=["Transportation", "Aviation", "Railroads", "Regulation", "Jobs",
            "Federal Aviation Administration", CLC],
    note="Congressional Labor Caucus Co-Chairs Dingell, Horsford, Norcross and Pocan plus 41 cosigners to DOT Secretary Sean Duffy, 26 September 2025, urging the Department reconstitute a dozen suspended federal transportation advisory committees (FAA's Aviation Rulemaking Advisory Committee and Air Carrier Access Act Advisory Committee, FRA's Railroad Safety Advisory Committee, FMCSA's Motor Carrier Safety Advisory Committee, among others) and reinstate terminated labor representatives, citing the Railroad Safety Advisory Committee's post-East Palestine derailment safety work. Dated 26 September 2025 in the letter's own dateline, read from the still-live laborcaucus.house.gov copy (see wayback-issues/access-faults.csv: the CDX-listed capture replays 404/connection-refused, same negative-length index anomaly as other 2025-vintage rows there). Hand-filed CLC topic: caucuses.py's classify() returns no match (signature-block titles only). 'Human trafficking' tag() hit traced and dropped: the literal name of one listed advisory committee ('Advisory Committee on Human Trafficking'), not a letter about trafficking policy.",
))

# 3. 6ON2SD -- USTR shipbuilding Section 301, 24 March 2025
ENTRIES.append(dict(
    d="6ON2SDQ7AB27OJ7C643NDLBVNN7SBBHG", date="2025-03-24",
    authors=[(b("Rosa L. DeLauro"), COSIGNER, "plain 'Member of Congress' signer"),
              (b("Chris Deluzio"), COSIGNER, ""), (b("John Garamendi"), COSIGNER, ""),
              (b("Val Hoyle"), COSIGNER, "")] + cochairs() + cosigners(
        "Jared Golden", "Joe Courtney", "Stephen F. Lynch", "Henry C. \"Hank\" Johnson, Jr.",
        "Marilyn Strickland", "Mary Gay Scanlon", "Jill Tokuda", "Maxine Waters",
        "Eleanor Holmes Norton", "Frank J. Mrvan", "Cleo Fields", "Nikki Budzinski",
        "Josh Riley", "Brendan F. Boyle", "Hillary J. Scholten", "Danny K. Davis",
        "Jonathan L. Jackson", "Dan Goldman", "Gabe Amo", "Chrissy Houlahan",
        "Seth Magaziner", "Eric Sorensen", "Kim Schrier, M.D.", "Ro Khanna",
        "André Carson", "Frederica S. Wilson", "Chellie Pingree", "Donald G. Davis",
        "John W. Mannion", "Sarah Elfreth", "Greg Casar", "Dwight Evans",
        "Andrea Salinas", "Haley M. Stevens", "Mark DeSaulnier", "James P. McGovern",
        "Juan Vargas", "Robert C. \"Bobby\" Scott", "Gilbert Ray Cisneros, Jr.",
        "Emily Randall", "Jan Schakowsky", "Chris Pappas", "Josh Gottheimer",
        "Brad Sherman", "Janelle S. Bynum", "Raja Krishnamoorthi", "LaMonica McIver",
        "Shri Thanedar", "Thomas R. Suozzi", "Timothy M. Kennedy",
    ),
    recipient="Office of the United States Trade Representative",
    rsource="addressee 'The Honorable Jamieson Greer, Ambassador, Office of the U.S. Trade Representative' read from the letter",
    title="On Section 301 Remedies for China's Shipbuilding Dominance — to Ambassador Jamieson Greer, as Congressional Labor Caucus Co-Chairs, 24 March 2025",
    topics=["China", "Shipbuilding", "Trade", "Defense", "Jobs", "Supply chains", CLC],
    note="Congressional Labor Caucus Co-Chairs Dingell, Horsford, Norcross and Pocan plus 54 cosigners to USTR Ambassador Jamieson Greer, 24 March 2025, supporting USTR's proposed Section 301 remedies (port-entrance fees on Chinese-operated vessels, export requirements, LOGINK restrictions) against China's three-decade targeting of the shipbuilding/maritime/logistics sectors, and urging fee revenue be reinvested in U.S. shipbuilding capacity. Dated 24 March 2025 in the letter's own dateline, read directly. Hand-filed CLC topic: caucuses.py's classify() returns no match (signature-block titles only).",
))

# 4. GIRZVT -- House Democratic Commission on AI, 5 March 2026
ENTRIES.append(dict(
    d="GIRZVTVTBGG5BVC6DM47UBFH4EDTENYU", date="2026-03-05",
    authors=cochairs(),
    recipient="House Democratic Commission on AI & The Innovation Economy",
    rsource="addressees 'The Honorable Ted Lieu, Co-Chair', 'The Honorable Josh Gottheimer, Co-Chair', 'The Honorable Valerie Foushee, Co-Chair', 'The Honorable Zoe Lofgren, Ex Officio Co-Chair' and 'The Honorable Frank Pallone, Jr., Ex Officio Co-Chair, House Democratic Commission on AI & The Innovation Economy' read from the letter",
    title="On Worker Protections in AI Policy — to the House Democratic Commission on AI & The Innovation Economy, as Congressional Labor Caucus Co-Chairs, 5 March 2026",
    topics=["Artificial intelligence", "Civil rights", "Technology", "Regulation", "Jobs",
            "House Democratic Commission on AI & The Innovation Economy", CLC],
    note="Congressional Labor Caucus Co-Chairs Dingell, Horsford, Norcross and Pocan to the House Democratic Commission on AI & The Innovation Economy's five Co-Chairs (Lieu, Gottheimer, Foushee, and Ex Officio Co-Chairs Lofgren and Pallone), 5 March 2026, urging the Commission's AI policy framework center worker collective-bargaining rights, oppose federal preemption of state AI laws, and consult the Labor Caucus's membership. Dated 5 March 2026 in the letter's own dateline, read directly. Hand-filed CLC topic: caucuses.py's classify() returns no match (signature-block titles only). 'DOE' tag() hit traced and dropped: 'does not capitulate' (the word 'does', not Department of Energy). New vocabulary term added via reviews.csv: House Democratic Commission on AI & The Innovation Economy (organization, broader Legislative branch, same placement as the existing House Democratic Steering and Policy Committee).",
))

# 5. CDYXK3 -- DOL independent contractor rule, 24 April 2026
ENTRIES.append(dict(
    d="CDYXK3QEOKE2GK43AXI7SJDD4XLOGZBR", date="2026-04-24",
    authors=[(b("Mark Pocan"), COCHAIR, "signature block: 'Co-Chair, Congressional Labor Caucus'"),
              (b("Donald Norcross"), COCHAIR, ""), (b("Debbie Dingell"), COCHAIR, ""),
              (b("Steven Horsford"), COCHAIR, "")] + cosigners(
        "LaMonica McIver", "Jesús G. \"Chuy\" García", "Henry C. \"Hank\" Johnson, Jr.",
        "Jonathan L. Jackson", "Lateefah Simon", "Delia C. Ramirez", "Greg Casar",
        "Andrea Salinas", "Nikema Williams", "Rashida Tlaib", "Jan Schakowsky",
        "John W. Mannion", "Suzanne Bonamici", "Robert J. Menendez", "Mark Takano",
        "Troy A. Carter, Sr.", "Pramila Jayapal", "Mark DeSaulnier", "Paul D. Tonko",
        "Greg Landsman", "Val Hoyle", "Maxine Dexter", "Ilhan Omar", "Summer L. Lee",
        "Dina Titus", "Seth Magaziner", "Raja Krishnamoorthi", "Adelita S. Grijalva",
        "Frank J. Mrvan", "Haley M. Stevens", "Laura Friedman", "Eric Sorensen",
        "Kweisi Mfume", "Judy Chu", "Dwight Evans", "Emily Randall", "Jamie Raskin",
        "Jahana Hayes", "April McClain Delaney", "Mary Gay Scanlon", "James P. McGovern",
        "Brendan F. Boyle", "John Garamendi",
    ),
    recipient="Department of Labor",
    rsource="addressee 'Keith Sonderling, Acting Secretary, United States Department of Labor' read from the letter",
    title="On the Proposed Rescission of the 2024 Independent Contractor Standard — to Acting Secretary Keith Sonderling, as Congressional Labor Caucus Co-Chairs, 24 April 2026",
    topics=["Labor rights", "Gig work", "Fair Labor Standards Act", "Regulation", "Jobs",
            "Courts", CLC],
    note="Congressional Labor Caucus Co-Chairs Pocan, Norcross, Dingell and Horsford plus 43 cosigners to DOL Acting Secretary Keith Sonderling, 24 April 2026, opposing the proposed rescission of the 2024 independent-contractor standard under the FLSA and its replacement with a narrower multifactor test resembling the 2021 rule, warning it will increase worker misclassification. Dated 24 April 2026 in the letter's own dateline, read directly. Hand-filed CLC topic: caucuses.py's classify() returns no match (signature-block titles only). 'Education' tag() hit traced and dropped: 'Committee on Education and Workforce', cosigner Bobby Scott's own committee title in his signature block, not a subject the letter discusses; 'Trade' hit traced and dropped: 'important' (containing the substring 'import'), the letter never discusses trade.",
))

# 6. 7KOU4B -- JBS USA strike, 7 April 2026
ENTRIES.append(dict(
    d="7KOU4BRBG6J23Y63BGRUQJY36IS5R2JJ", date="2026-04-07",
    authors=cochairs(),
    recipient="JBS USA",
    rsource="addressee 'Wesley Batista Filho, JBS USA Chief Executive Officer' read from the letter",
    title="On the UFCW Local 7 Strike at JBS Greeley — to CEO Wesley Batista Filho, as Congressional Labor Caucus Co-Chairs, 7 April 2026",
    topics=["Labor rights", "National Labor Relations Board", "Jobs", CLC],
    note="Congressional Labor Caucus Co-Chairs Norcross, Pocan, Horsford and Dingell to JBS USA CEO Wesley Batista Filho, 7 April 2026, urging JBS resume good-faith bargaining with the 3,800 UFCW Local 7 members on strike at its Greeley, Colorado meatpacking plant since 16 March 2026 (the first meatpacker strike in 40 years). Dated 7 April 2026 in the letter's own dateline, read directly. Hand-filed CLC topic: caucuses.py's classify() returns no match (signature-block titles only).",
))

# 7. YEPNHZ -- Viscofan, 16 Sept 2025
ENTRIES.append(dict(
    d="YEPNHZEEIHZIHLEQOGL45YXEQKGQKPEH", date="2025-09-16",
    authors=[(b("Donald Norcross"), COCHAIR, "signature block: 'Co-Chair, Congressional Labor Caucus'"),
              (b("Steven Horsford"), COCHAIR, ""), (b("Debbie Dingell"), COCHAIR, ""),
              (b("Mark Pocan"), COCHAIR, "")],
    recipient="Viscofan",
    rsource="addressee 'Jose Antonio Canales Garcia, CEO, The Viscofan Group, Viscofan USA' read from the letter",
    title="On the Withdrawal of Union Recognition at Viscofan's Danville Plant — to CEO Jose Antonio Canales Garcia, as Congressional Labor Caucus Co-Chairs, 16 September 2025",
    topics=["Labor rights", "National Labor Relations Board", "Jobs", CLC],
    note="Congressional Labor Caucus Co-Chairs Norcross, Horsford, Dingell and Pocan to Viscofan USA CEO Jose Antonio Canales Garcia, 16 September 2025, urging Viscofan bargain in good faith with UFCW after its May 2025 unilateral withdrawal of union recognition at its Danville, Illinois plant, and asking for documentation of the company's union-related guidance, legal expenditures and benefit-plan comparisons. Dated 16 September 2025 in the letter's own dateline, read directly. Hand-filed CLC topic: caucuses.py's classify() returns no match (signature-block titles only). 'Prescription drugs', 'Policing', 'Elections' and 'Arbitration' tag() hits traced and dropped: 'pre-existing prescriptions' (health-plan continuity), 'called the Danville police' (a literal call to local police, not a policing-policy subject), 'voted in that election 71-55' (a union dues-authorization vote, not a political election), 'arbitrations lost' (one cost-disclosure line item) -- none a subject of the letter. New vocabulary term added via reviews.csv: Viscofan (organization, broader Companies).",
))

# 8. 2Q2YLA -- Stellantis, 23 Oct 2024
ENTRIES.append(dict(
    d="2Q2YLAMFKXV73HYY5H53QHLILD6GZYC2", date="2024-10-23",
    # Only 3 of the 4 CLC Co-Chairs signed this one (no Horsford) -- do not
    # use the cochairs() helper, which always returns all 4.
    authors=[
        (b("Debbie Dingell"), COCHAIR, "opening sentence 'As members of the Congressional Labor Caucus, we write...'; signature block: 'Co-Chair, Congressional Labor Caucus'"),
        (b("Mark Pocan"), COCHAIR, ""),
        (b("Donald Norcross"), COCHAIR, ""),
    ] + cosigners(
        "Rashida Tlaib", "Jesús G. \"Chuy\" García", "Shri Thanedar", "Hillary J. Scholten",
        "Cori Bush", "Delia C. Ramirez", "Eleanor Holmes Norton", "Eric Sorensen",
        "Haley M. Stevens", "Timothy M. Kennedy", "Frank J. Mrvan", "Maxine Waters",
        "Pramila Jayapal", "Jan Schakowsky", "Summer L. Lee", "James P. McGovern",
        "André Carson", "Marcy Kaptur", "Mark Takano", "Daniel T. Kildee",
        "Chris Deluzio", "Stephen F. Lynch", "Jamaal Bowman, Ed.D.", "Morgan McGarvey",
        "Danny K. Davis", "Ro Khanna", "Barbara Lee", "Alexandria Ocasio-Cortez",
        "Susan Wild", "Elissa Slotkin", "Thomas R. Suozzi", "Greg Landsman",
        "Katie Porter", "Joyce Beatty", "Val Hoyle", "Bill Foster", "Greg Casar",
        "Nikki Budzinski", "Paul D. Tonko", "Rosa L. DeLauro", "Ayanna Pressley",
        "Shontel M. Brown", "Mark DeSaulnier", "Nancy Pelosi", "Lloyd Doggett",
    ),
    recipient="Stellantis",
    rsource="addressee 'Board of Directors, Stellantis N.V.' read from the letter",
    title="On Stellantis's UAW Contract Commitments and U.S. Layoffs — to the Stellantis Board of Directors, as Congressional Labor Caucus Co-Chairs, 23 October 2024",
    topics=["Jobs", "China", "Cars", "Stock buybacks", "Cost of living", CLC],
    note="Congressional Labor Caucus Co-Chairs Dingell, Pocan and Norcross (opening sentence: 'As members of the Congressional Labor Caucus, we write...') plus 45 cosigners to the Stellantis Board of Directors, 23 October 2024, demanding clarity on Stellantis's 2023 UAW contract commitments (the Belvidere plant, Dodge Durango production) amid layoffs at four U.S. plants, citing $585 million in federal Domestic Manufacturing Conversion Grant funding and CEO Tavares's 56% pay raise. Dated 23 October 2024 in the letter's own dateline, read directly. CLC topic auto-detected by caucuses.py's classify() (opening sentence) -- the only letter in this batch where it fires; no hand-filed row needed. 'Water' tag() hit traced and dropped: cosigner surname 'Maxine Waters', not the water topic; 'Investing' hit traced and dropped: 'invest in domestic production' (corporate capital investment), not the personal/markets topic; 'Elections' hit traced and dropped: 'pre-election activities'/'the election process' refer to a union-organizing election, not a political one.",
))

# 9. EZF7S3 -- DOL H-2A AEWR rule, 1 Dec 2025
ENTRIES.append(dict(
    d="EZF7S3UKJS46SY4LSQN3FCFMA6BGBQKN", date="2025-12-01",
    authors=[(b("Donald Norcross"), COCHAIR, "signature block: 'Co-Chair, Congressional Labor Caucus'"),
              (b("Mark Pocan"), COCHAIR, ""), (b("Debbie Dingell"), COCHAIR, ""),
              (b("Steven Horsford"), COCHAIR, "")] + [
        (b("Robert C. \"Bobby\" Scott"), RANKING_MEMBER, "signature block: 'Ranking Member, Committee on Education and Workforce'"),
        (b("Jamie Raskin"), RANKING_MEMBER, "signature block: 'Ranking Member, House Committee on the Judiciary'"),
        (b("Adriano Espaillat"), CHC_CHAIR, "signature block: 'Chair, Congressional Hispanic Caucus'"),
    ] + cosigners(
        "Pramila Jayapal", "Ilhan Omar", "Eleanor Holmes Norton", "Cleo Fields",
        "Judy Chu", "Bradley Scott Schneider", "Rashida Tlaib", "Lateefah Simon",
        "Sylvia R. Garcia", "Greg Casar", "Mark DeSaulnier", "Delia C. Ramirez",
        "Seth Moulton", "Danny K. Davis", "Alexandria Ocasio-Cortez", "Mark Takano",
        "Ro Khanna", "Summer L. Lee", "Eric Swalwell", "Nikki Budzinski", "Ted W. Lieu",
        "Jan Schakowsky",
    ),
    recipient="Department of Labor",
    rsource="addressee 'The Honorable Lori Chavez-DeRemer, Secretary, U.S. Department of Labor' read from the letter",
    title="On the H-2A Adverse Effect Wage Rate Interim Final Rule — to Secretary Lori Chavez-DeRemer, as Congressional Labor Caucus Co-Chairs, 1 December 2025",
    topics=["Agriculture", "Labor rights", "Housing", "Regulation", "Jobs", CLC],
    note="Congressional Labor Caucus Co-Chairs Norcross, Pocan, Dingell and Horsford, plus Education and Workforce Ranking Member Bobby Scott, Judiciary Ranking Member Jamie Raskin, Congressional Hispanic Caucus Chair Adriano Espaillat, and 22 plain cosigners, to DOL Secretary Lori Chavez-DeRemer, 1 December 2025, urging rescission of DOL's October 2025 Interim Final Rule changing the AEWR methodology, warning it would cut H-2A and American farmworker wages (e.g., California's rate from $19.97 to $13.45/hour) and shift housing costs to workers. Dated 1 December 2025 in the letter's own dateline, read directly. Hand-filed CLC topic: caucuses.py's classify() returns no match (signature-block titles only). Espaillat's and Bobby Scott's/Raskin's own institutional titles filed on their author rows per the authorship convention; no Congressional Hispanic Caucus/Education and Workforce/Judiciary topic row added since the letter does not substantively discuss those bodies. 'Housing' tag() hit traced and kept: genuine (the rule shifts H-2A housing costs onto workers); 'Veterans' not tagged here (none mentioned).",
))

# 10. VBBELB -- Trump EO collective bargaining rescission, 4 April 2025
ENTRIES.append(dict(
    d="VBBELBLO2DMWKK56TH4L27FWT34J6JFV", date="2025-04-04",
    authors=cochairs() + cosigners(
        "Glenn Ivey", "Stephen F. Lynch", "Delia C. Ramirez", "Sarah Elfreth",
        "Henry C. \"Hank\" Johnson, Jr.", "Val Hoyle", "Greg Casar", "Joseph D. Morelle",
        "Jan Schakowsky", "Kristen McDonald Rivet", "Salud Carbajal", "Timothy M. Kennedy",
        "Herbert C. Conaway, Jr.", "Emanuel Cleaver, II", "Sanford D. Bishop, Jr.",
        "Nydia M. Velázquez", "Yvette D. Clarke", "Debbie Wasserman Schultz", "Ro Khanna",
        "Marc A. Veasey", "Morgan McGarvey", "John W. Mannion", "Terri A. Sewell",
        "Betty McCollum", "Angie Craig", "Robin L. Kelly", "Sydney Kamlager-Dove",
        "Lloyd Doggett", "Eric Sorensen", "Lateefah Simon", "Eleanor Holmes Norton",
        "Mary Gay Scanlon", "Sara Jacobs", "Steny H. Hoyer", "Alma S. Adams, Ph.D.",
        "Judy Chu", "Paul D. Tonko", "Frank Pallone, Jr.", "Frederica S. Wilson",
        "Rashida Tlaib", "Haley M. Stevens", "Ayanna Pressley", "Jonathan L. Jackson",
        "Shontel M. Brown", "Seth Magaziner", "Dan Goldman", "Greg Landsman",
        "Marilyn Strickland", "Joe Courtney", "John Garamendi", "Bennie G. Thompson",
        "LaMonica McIver", "Gerald E. Connolly", "Adriano Espaillat", "Jared Huffman",
        "Suzan K. DelBene", "Veronica Escobar", "Danny K. Davis", "Jason Crow",
        "Dwight Evans", "Lois Frankel", "Becca Balint",
    ),
    recipient="The President",
    rsource="addressee 'The Honorable Donald J. Trump, President, The White House' read from the letter",
    title="On Rescinding the Executive Order Excluding Federal Workers from Collective Bargaining — to President Trump, as Congressional Labor Caucus Co-Chairs, 4 April 2025",
    topics=["Federal workforce", "Labor rights", "Oversight", "Jobs", "Veterans", CLC],
    note="Congressional Labor Caucus Co-Chairs Norcross, Pocan, Horsford and Dingell plus 62 cosigners to President Trump, 4 April 2025, demanding rescission of the 27 March 2025 Executive Order excluding 75% of the federal workforce from collective bargaining, arguing it exceeds the President's narrow national-security exclusion authority under 5 U.S.C. 7103(b)(1) and will harm federal workers including nurses, inspectors and veterans. Dated 4 April 2025 in the letter's own dateline, read directly. Hand-filed CLC topic: caucuses.py's classify() returns no match (signature-block titles only). 'Veterans' tag() hit traced and kept: genuine (veterans named among the federal workers who keep the country running and who lose protections); 'Taxes' hit traced and dropped: 'tax refunds' delayed as a side effect, one incidental clause, not a tax-policy subject.",
))

# 11. 32BLGO -- USTR USMCA Joint Review, 3 Nov 2025
ENTRIES.append(dict(
    d="32BLGO73L26VIGFGELGH7SOABF6YURX5", date="2025-11-03",
    authors=cochairs() + cosigners(
        "Chris Deluzio", "Rosa L. DeLauro", "Josh Riley", "John W. Mannion", "Ro Khanna",
        "Delia C. Ramirez", "Eleanor Holmes Norton", "John Garamendi",
        "Alexandria Ocasio-Cortez", "Henry C. \"Hank\" Johnson, Jr.", "Salud Carbajal",
        "Rashida Tlaib", "Pramila Jayapal", "Stephen F. Lynch", "Raja Krishnamoorthi",
        "Shontel M. Brown", "Melanie Stansbury", "Sarah Elfreth", "Glenn Ivey",
        "Lateefah Simon", "Val Hoyle", "Mary Gay Scanlon", "James P. McGovern",
        "Jason Crow", "Brad Sherman", "Paul D. Tonko", "Greg Casar", "Dina Titus",
        "Janelle S. Bynum", "Nikema Williams", "Brendan F. Boyle", "Yvette D. Clarke",
        "Frank J. Mrvan", "Laura Friedman", "Nikki Budzinski", "Jesús G. \"Chuy\" García",
        "Herbert C. Conaway, Jr.", "Dan Goldman", "Summer L. Lee", "LaMonica McIver",
        "Haley M. Stevens", "Troy A. Carter, Sr.", "Johnny Olszewski, Jr.", "Kweisi Mfume",
        "Hillary J. Scholten", "Timothy M. Kennedy",
    ),
    recipient="Office of the United States Trade Representative",
    rsource="addressee 'The Honorable Jamieson Greer, United States Trade Representative' read from the letter",
    title="On Labor Standards in the USMCA Joint Review — to Ambassador Jamieson Greer, as Congressional Labor Caucus Co-Chairs, 3 November 2025",
    topics=["Trade", "Mexico", "China", "Jobs", "Tariffs", "NAFTA", CLC],
    note="Congressional Labor Caucus Co-Chairs Dingell, Horsford, Norcross and Pocan plus 46 cosigners to USTR Ambassador Jamieson Greer, 3 November 2025, urging the 2026 USMCA Joint Review address offshoring, the US-Mexico wage gap, Mexican labor-law enforcement, the Rapid Response Mechanism, forced-labor import bans, Chinese transshipment through Mexico, rules of origin and country-of-origin labeling. Dated 3 November 2025 in the letter's own dateline, read directly. Hand-filed CLC topic: caucuses.py's classify() returns no match (signature-block titles only).",
))

# 12. 52JAVW -- Starbucks, 10 Nov 2025
ENTRIES.append(dict(
    d="52JAVWYDM5W4XCQRNYBI3D7INWNROXO3", date="2025-11-10",
    authors=cochairs() + cosigners(
        "Pramila Jayapal", "Dan Goldman", "Rashida Tlaib", "Lateefah Simon",
        "LaMonica McIver", "Eleanor Holmes Norton", "André Carson", "Alexandria Ocasio-Cortez",
        "Val Hoyle", "Mary Gay Scanlon", "James P. McGovern", "Chris Deluzio",
        "John W. Mannion", "Alma S. Adams, Ph.D.", "Robert Garcia", "Salud Carbajal",
        "Bennie G. Thompson", "Jared Huffman", "Brendan F. Boyle", "Dina Titus",
        "Robin L. Kelly", "Summer L. Lee", "Suhas Subramanyam", "Stephen F. Lynch",
        "John Garamendi", "Kevin Mullin", "Seth Magaziner", "Ro Khanna",
        "Jesús G. \"Chuy\" García", "Maxine Dexter", "Dwight Evans", "Greg Casar",
        "Mark DeSaulnier", "Emily Randall", "Nydia M. Velázquez", "Judy Chu",
        "Timothy M. Kennedy", "Delia C. Ramirez", "Shri Thanedar", "Jan Schakowsky",
        "Diana DeGette", "Maxwell Alejandro Frost", "Henry C. \"Hank\" Johnson, Jr.",
        "Melanie Stansbury", "Ayanna Pressley", "Mark Takano", "Ilhan Omar",
        "Sydney Kamlager-Dove", "Jamie Raskin", "Donald S. Beyer Jr.", "Lauren Underwood",
        "Yassamin Ansari", "Sylvia R. Garcia", "Nanette Diaz Barragán",
        "Sanford D. Bishop, Jr.", "John B. Larson", "Jonathan L. Jackson",
        "Danny K. Davis", "Brad Sherman", "Jimmy Gomez", "Jennifer L. McClellan",
        "Zoe Lofgren",
    ),
    recipient="Starbucks",
    rsource="addressee 'Brian Niccol, CEO, Starbucks Corporation' read from the letter",
    title="On Starbucks's First-Contract Bargaining With Workers United — to CEO Brian Niccol, as Congressional Labor Caucus Co-Chairs, 10 November 2025",
    topics=["Labor rights", "National Labor Relations Board", "Stock buybacks", "Jobs", CLC],
    note="Congressional Labor Caucus Co-Chairs Dingell, Horsford, Norcross and Pocan plus 62 cosigners to Starbucks CEO Brian Niccol, 10 November 2025, urging Starbucks end union-busting and bargain in good faith with Workers United baristas, citing the 33 tentative agreements reached before Niccol's tenure, over 100 new ULP filings since, and Starbucks's $3.6 billion profit and nearly $5 billion in buybacks/dividends against the CEO's $95 million pay. Dated 10 November 2025 in the letter's own dateline, read directly. Hand-filed CLC topic: caucuses.py's classify() returns no match (signature-block titles only). 'Stock buybacks' tag() hit traced and kept: genuine, central to the letter's argument.",
))

# 13. OBLR7I -- House T&I Surface Transportation Reauthorization, 5 Nov 2025
ENTRIES.append(dict(
    d="OBLR7IW2WO6B2OSEGGYDA3A5WUHDCPKW", date="2025-11-05",
    authors=cochairs() + cosigners(
        "Val Hoyle", "Chris Deluzio", "John Garamendi", "Lateefah Simon",
        "Stephen F. Lynch", "Pramila Jayapal", "Dan Goldman",
        "Henry C. \"Hank\" Johnson, Jr.", "Frank J. Mrvan", "Patrick Ryan",
        "Shontel M. Brown", "Yassamin Ansari", "Rashida Tlaib", "Sarah Elfreth",
        "LaMonica McIver", "Melanie Stansbury", "Josh Riley", "Jesús G. \"Chuy\" García",
        "Nikki Budzinski", "Andrea Salinas", "James P. McGovern", "André Carson",
        "Delia C. Ramirez", "Sarah McBride", "Gilbert Ray Cisneros, Jr.", "Jamie Raskin",
        "George Latimer", "Maxine Dexter", "Mark DeSaulnier", "Robert J. Menendez",
        "Shri Thanedar", "Mary Gay Scanlon", "Alexandria Ocasio-Cortez", "Morgan McGarvey",
        "Thomas R. Suozzi", "Judy Chu", "John W. Mannion", "Eric Swalwell",
        "Greg Landsman", "Laura Friedman", "Ilhan Omar", "Summer L. Lee",
        "Emilia Strong Sykes", "Suzanne Bonamici", "Josh Gottheimer", "Raja Krishnamoorthi",
    ),
    recipient="House Committee on Transportation and Infrastructure",
    rsource="addressees 'The Honorable Sam Graves, Chair' and 'The Honorable Rick Larsen, Ranking Member, Committee on Transportation & Infrastructure' read from the letter",
    title="On Labor Priorities for Surface Transportation Reauthorization — to Chair Sam Graves and Ranking Member Rick Larsen, as Congressional Labor Caucus Co-Chairs, 5 November 2025",
    topics=["Transportation", "Railroads", "Autonomous vehicles",
            "Infrastructure Investment and Jobs Act", "Jobs", CLC],
    note="Congressional Labor Caucus Co-Chairs Pocan, Norcross, Horsford and Dingell plus 46 cosigners to House T&I Committee Chair Sam Graves and Ranking Member Rick Larsen, 5 November 2025, urging the Surface Transportation Reauthorization bill include Davis-Bacon/PLA/apprenticeship labor standards, Buy America requirements, autonomous-vehicle safety standards, rail worker protections under the RLA/RUIA/RRA, and transit/rail operator safety provisions. Dated 5 November 2025 in the letter's own dateline, read directly. Hand-filed CLC topic: caucuses.py's classify() returns no match (signature-block titles only). 'Investing' tag() hit traced and dropped: 'investing in transportation workers' (a section heading, corporate/program investment), not the personal/markets Investing topic.",
))

# 14. 264MUR -- FTC Electronic Arts acquisition, 22 Jan 2026
ENTRIES.append(dict(
    d="264MURFIEBYJLZ5T76L74XHVF5JEETXU", date="2026-01-22",
    authors=cochairs() + cosigners(
        "Val Hoyle", "John W. Mannion", "Alma S. Adams, Ph.D.", "Deborah K. Ross",
        "Henry C. \"Hank\" Johnson, Jr.", "Chris Deluzio", "Delia C. Ramirez",
        "Morgan McGarvey", "Robert Garcia", "Maxine Dexter", "Maxwell Alejandro Frost",
        "Jesús G. \"Chuy\" García", "Bennie G. Thompson", "Nikki Budzinski",
        "Lloyd Doggett", "Darren Soto", "Greg Landsman", "Rashida Tlaib", "Greg Casar",
        "Summer L. Lee", "Dwight Evans", "Ilhan Omar", "Eric Sorensen", "Patrick Ryan",
        "Pramila Jayapal", "Debbie Wasserman Schultz", "David Scott", "Zoe Lofgren",
        "Lateefah Simon", "Raja Krishnamoorthi", "Mark DeSaulnier", "Angie Craig",
        "Robin L. Kelly", "Robert J. Menendez", "Adelita S. Grijalva", "Jan Schakowsky",
        "Donald G. Davis", "Haley M. Stevens", "George Latimer", "Herbert C. Conaway, Jr.",
        "Josh Riley", "Linda T. Sánchez",
    ),
    recipient="Federal Trade Commission",
    rsource="addressee 'The Honorable Andrew N. Ferguson, Chair of the Federal Trade Commission' read from the letter",
    title="On Labor-Market Review of the Electronic Arts Acquisition — to FTC Chairman Andrew Ferguson, as Congressional Labor Caucus Co-Chairs, 22 January 2026",
    topics=["Technology", "Oversight", "Jobs", "Electronic Arts", "Federal Trade Commission", CLC],
    note="Congressional Labor Caucus Co-Chairs Dingell, Horsford, Norcross and Pocan plus 42 cosigners to FTC Chairman Andrew Ferguson, 22 January 2026, urging thorough antitrust/labor-market scrutiny of the proposed $20+ billion debt-financed acquisition of Electronic Arts by Saudi Arabia's Public Investment Fund, Silver Lake and Affinity Partners, citing EA's 1,700+ U.S. layoffs since 2023 and the buyers' cross-ownership in sports/entertainment (WME, TKO, LIV Golf). Dated 22 January 2026 in the letter's own dateline, read directly. Hand-filed CLC topic: caucuses.py's classify() returns no match (signature-block titles only). 'Oversight' tag() hit traced and kept: genuine ('urge the Commission to conduct a thorough investigation'). New vocabulary term added via reviews.csv: Electronic Arts (organization, broader Tech industry) -- the letter's subject, not its addressee.",
))

# 15. ZK55DE -- REI, 27 April 2026
ENTRIES.append(dict(
    d="ZK55DE2UY673VAWTSBM7FOH362BUXD6J", date="2026-04-27",
    authors=[(b("Nikki Budzinski"), COSIGNER, "plain 'Member of Congress' signer"),
              (b("Dan Goldman"), COSIGNER, "")] + cochairs() + cosigners(
        "Stephen F. Lynch", "Eleanor Holmes Norton", "Jan Schakowsky", "Jonathan L. Jackson",
        "Raja Krishnamoorthi", "Emanuel Cleaver, II", "Alma S. Adams, Ph.D.",
        "Greg Landsman", "Seth Magaziner", "Lateefah Simon", "Shontel M. Brown",
        "John Garamendi", "Paul D. Tonko", "Brendan F. Boyle", "Sean Casten",
        "Jesús G. \"Chuy\" García", "Rashida Tlaib", "Chris Deluzio", "Dwight Evans",
        "Greg Casar", "Shri Thanedar", "Danny K. Davis", "Mark DeSaulnier",
        "André Carson", "James P. McGovern", "Grace Meng", "Henry C. \"Hank\" Johnson, Jr.",
        "Jerrold Nadler", "Rick Larsen", "Alexandria Ocasio-Cortez", "Val Hoyle",
        "Darren Soto", "Summer L. Lee", "Ritchie Torres", "Delia C. Ramirez",
    ),
    recipient="REI",
    rsource="addressee 'Chris Carr, Chair, Board of Directors, REI' read from the letter",
    title="On Stalled First-Contract Bargaining With REI's Unionized Stores — to Board Chair Chris Carr, as Congressional Labor Caucus Co-Chairs, 27 April 2026",
    topics=["Labor rights", "National Labor Relations Board", "Jobs", CLC],
    note="Congressional Labor Caucus Co-Chairs Norcross, Pocan, Dingell and Horsford plus 37 cosigners to REI Board Chair Chris Carr, 27 April 2026, a follow-up to their 24 January 2025 letter urging REI return to the bargaining table at its 11 unionized stores after workers rejected the company's first contract offer by 98.5% and REI declared impasse, also raising member-governance concerns (barred from annual meetings, unable to question the board). Dated 27 April 2026 in the letter's own dateline, read directly. Hand-filed CLC topic: caucuses.py's classify() returns no match (signature-block titles only). 'Elections' tag() hit traced and dropped: 'four years since the first union election', a union-organizing election, not a political one; 'Health care' hit traced and dropped: 'access to healthcare' named once in passing among rising costs, not a health-policy subject of this labor-dispute letter.",
))

# 16. QYMXX6OM -- Delta Air Lines neutrality agreement, 12 Feb 2024
ENTRIES.append(dict(
    d="QYMXX6OMSSSDEBJALA7GEHISVUH7A4WS", date="2024-02-12",
    authors=[(b("Donald Norcross"), COCHAIR, "signature block: 'Co-Chair, Congressional Labor Caucus'"),
              (b("Mark Pocan"), COCHAIR, ""), (b("Debbie Dingell"), COCHAIR, "")] + cosigners(
        "Jan Schakowsky", "Val Hoyle", "Eleanor Holmes Norton", "Adriano Espaillat",
        "Rashida Tlaib", "Pramila Jayapal", "Ro Khanna", "André Carson", "Barbara Lee",
        "Maxine Waters", "Katie Porter", "Dan Goldman", "Wiley Nickel", "Mary Gay Scanlon",
        "Nikki Budzinski", "Adam B. Schiff", "Gerald E. Connolly", "Jason Crow",
        "Brian Fitzpatrick", "Betty McCollum", "Robert J. Menendez", "Danny K. Davis",
        "Chris Deluzio", "Alma S. Adams, Ph.D.", "Robert Garcia", "Seth Magaziner",
        "Emanuel Cleaver, II", "Debbie Wasserman Schultz", "Kevin Mullin",
        "Jesús G. \"Chuy\" García", "Summer L. Lee", "Dina Titus", "Valerie P. Foushee",
        "Grace F. Napolitano", "Donald M. Payne, Jr.", "Jamaal Bowman, Ed.D.",
        "Ayanna Pressley", "Ritchie Torres", "Bradley Scott Schneider", "Brad Sherman",
        "Andrea Salinas", "Patrick Ryan", "Josh Gottheimer", "John Garamendi", "Judy Chu", "Greg Casar",
        "Donald S. Beyer Jr.", "Frank J. Mrvan", "Brendan F. Boyle", "Sean Casten",
        "Maxwell Alejandro Frost", "Delia C. Ramirez", "Marcy Kaptur",
        "Sheila Cherfilus-McCormick", "Lloyd Doggett",
    ),
    recipient="Delta Air Lines",
    rsource="addressee 'Mr. Ed Bastian, CEO, Delta Air Lines' read from the letter",
    title="On a Neutrality Agreement for Delta's Union Organizing — to CEO Ed Bastian, as Congressional Labor Caucus Co-Chairs, 12 February 2024",
    topics=["Labor rights", "National Labor Relations Board", "Jobs", CLC],
    note="Congressional Labor Caucus Co-Chairs Norcross, Pocan and Dingell plus 55 cosigners to Delta Air Lines CEO Ed Bastian, 12 February 2024, urging Delta adopt a neutrality agreement for flight attendants, fleet service workers and technicians organizing since November 2022, citing the Railway Labor Act's non-interference duty and past Delta anti-union tactics. Dated 12 February 2024 in the letter's own dateline, read directly. Hand-filed CLC topic: caucuses.py's classify() returns no match (signature-block titles only). 'Water' tag() hit traced and dropped: cosigner surname 'Maxine Waters', not the water topic; 'Elections' hit traced and dropped: 'pre-election activities'/'the election process', a union-organizing election, not a political one.",
))


def append_csv(path, rows):
    with open(path, "a", newline="\n") as f:
        w = csv.writer(f, lineterminator="\n")
        for row in rows:
            w.writerow(row)


def main():
    live = ENTRIES

    authors_rows = []
    for e in live:
        for (bioguide, role, evidence) in e.get("authors", []):
            authors_rows.append((e["d"], bioguide, role, "high", evidence))

    dates_rows = [(e["d"], e["date"], "day", SRC) for e in live]

    recipients_rows = [(e["d"], e["recipient"], e["rsource"], "") for e in live]

    titles_rows = [(e["d"], e["title"], SRC) for e in live]

    topics_rows = [(e["d"], ";".join(e["topics"]), e["note"]) for e in live]

    reviewed_rows = [(e["d"], REVIEW_DATE, "yes", "yes", "yes", "yes", e["note"], "") for e in live]

    append_csv(VOCAB / "letter-authors.csv", authors_rows)
    append_csv(VOCAB / "letter-dates.csv", dates_rows)
    append_csv(VOCAB / "letter-recipients.csv", recipients_rows)
    append_csv(VOCAB / "letter-titles.csv", titles_rows)
    append_csv(VOCAB / "letter-topics.csv", topics_rows)
    append_csv(VOCAB / "letters-reviewed.csv", reviewed_rows)

    print(f"Filed {len(live)} letters: {sum(len(e['authors']) for e in live)} author rows.")


if __name__ == "__main__":
    main()
