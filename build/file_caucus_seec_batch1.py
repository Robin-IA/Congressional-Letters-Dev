#!/usr/bin/env python3
"""One-off: file committee-authored letters read and QA'd by hand for the
caucus-letters project's seec.house.gov batch (2026-12-11) -- harvested via
the caucus-hosts pipeline (#1915).

Host-classification check (qa/QA-analysis-committees-and-caucuses.md
section 0): SEEC is the Sustainable Energy and Environment Coalition, a
House Democratic coalition founded in 2009, co-chaired across this batch's
date range by Reps. Doris Matsui, Mike Quigley and Paul Tonko (plus Gerald
E. Connolly as Chair Emeritus until his death in May 2025) -- confirmed
directly from dozens of this batch's own signature blocks ("Rep. Doris
Matsui / SEEC Co-Chair"), not merely inferred from the hostname. seec.house.
gov is SEEC's own dedicated House site (data/rosters/caucus-websites-
119.csv: "Official House coalition site (SEEC), co-chaired by Matsui,
Quigley, Tonko"), not an outside lookalike.

Scope and holds
-----------------
39 distinct digests in the cache; 6 already in the real corpus or already
filed (dropped before this script's own input); 33 new candidates, all 33
read in full.
  - 1 discard: an SEEC "In the News" press-clip reposting a Morning Consult
    article, not a letter (no addressee/signer of its own).
  - 2 held as duplicate copies of a letter this batch already files under a
    different digest (same filename, re-encoded/re-uploaded after a site
    reorganisation, so Wayback assigned each a distinct digest):
      - NE2WO6LTGUYMK7XUEMA646WL67S55MBW is a genuinely truncated capture
        (Wayback's own response says so: "warning: wayback content
        truncated by length", crawled 1,684,192 bytes, served only
        1,048,576) of the same "22.11.18 Bicameral international climate
        letter" this batch files in full as JJU4GSFWIVSKJ6ALLB3Q52F5K2JMC
        OKD -- qpdf/mutool both confirm the truncated capture's xref/pages
        tree is unrecoverable, so held rather than guessed at.
      - CRUP5Z4K2CUQWV3NDKY7L4WJOTEBC5O2 is a "-compressed" re-upload of
        the same 31 July 2023 EPA power-plant letter this batch files as
        KWBRYWWUXTRFSECIB5MIRTNA5V4TML5L (identical text, confirmed word
        for word).
  - 30 distinct letters filed below: 29 authored by SEEC/its members
    (co-chairs, vice chairs, task-force co-chairs, or plain cosigners), 1
    incoming (a Joint Committee on Taxation-style case does not arise here;
    all 30 are outgoing SEEC/member letters, no "direction" rows needed).

Host classification per-letter: SEEC is one host, so the host-aware
primary tie-break in caucus_letters_to_corpus.py is a no-op in practice for
this batch (every signer on an SEEC-hosted letter is equally host-tied or
equally not); SEEC's own Co-Chairs/Vice Chairs/Task Force Co-Chairs are
filed under their actual titles below regardless.

Institutional topic: the automatic signal
-------------------------------------------
build/caucuses.py's classify() (opening-sentence/letterhead regex for the
spelled-out "Sustainable Energy and (the) Environment(al) Coalition"
phrase) was run directly against this batch's own fetched text for every
digest (not assumed): it auto-detects only 3 of 33
(5CT63WR5ZOENXWWI4GUR5J52P5LT3HSD, CN44CX2K6B3HGNJ2L3OJOJAK2UGBEZPN,
JRQXGDAK2MIXVZMFJ4DKEZQVL6CD73PS) -- those three get no hand-filed topic
row below. Every other letter below that genuinely speaks as SEEC or one
of its task forces (an opening claim, or a signature block carrying an
SEEC/task-force officer title) gets "Sustainable Energy & Environment
Coalition" filed by hand in letter-topics.csv, since the automatic check
does not fire for a signature-block-only mention or for most of this
batch's own opening phrasing ("We write to you as the leadership of
the..."). Letters with no SEEC claim at all in either the body or the
signature block (plain "Member of Congress" signers, no institutional
opening) get no SEEC topic row: 637HIJZV4M6A32OTFVN53GZKIBXQISCL,
CGIC3IN5IIS7ZCEVP66SY6P6MZCEXIFX, HEJM2GPDJNAC47QIAJJN7CC3CGSF3BU3,
JJU4GSFWIVSKJ6ALLB3Q52F5K2JMCOKD, KWBRYWWUXTRFSECIB5MIRTNA5V4TML5L,
MXJU3GCN4SHE7Z22AZIJZEWSMZJ7N3NW, RGCMGF6SDC5PNOP22VO467E3PS5DLP6J,
TIJJLOV32NEHVCMSHO7G3MR7XGZYEJJ7 -- checked individually, not assumed.

Bioguide resolution
--------------------
Every signer resolved against the actual congress-<N>-roster.csv for the
letter's own Congress (build/resolve_seec_signers.py, a thin wrapper
written for this batch: normalised first/last name, middle initial and
suffix tolerant, checked against served_this_congress), not guessed from a
remembered name -- an exact-surname, correct-Congress, correct-chamber
match only. The one OCR'd scan (SHIQKUJWV5EZW2CGWAJSFWWP6YFDM5WB, a 2019
letter with no text layer) had several signatures OCR corrupted past
recognition ("Than Omar", "Jay mi hey", "Nute Dig Bangin", a spurious
"Jarfer" token with no signer behind it); every one was re-read directly
off the rendered page images at 300dpi rather than guessed from the OCR
text, which is how "Than Omar" was confirmed as Ilhan Omar, "Jay mi hey" as
Jerry McNerney (not Jamie Raskin, the OCR's resemblance to), "Nute Dig
Bangin" as Nanette Diaz Barragán, and "Jarfer" as a stray OCR artifact with
no 45th signer to its name (the rendered page shows exactly 10 signers on
that page, not 11).

New vocabulary term
---------------------
None needed: every recipient (agencies, House/Senate committees) and every
subject already has a preferred vocabulary/terms.csv row.

New ROLE_RANK values
-----------------------
Two added to build/committee_letters_to_corpus.py's ROLE_RANK, used
project-wide (letter-authors.csv is one shared file regardless of which
batch's adapter wrote a row): "seec_vice_chair" (14.5, just below the
shared "coalition_co_chair" tier) and "seec_chair_emeritus" (23.5, same
tier convention as "ndc_chair_emeritus"). No existing cross-caucus role
collision found -- SEEC's own task-force co-chairs reuse the existing
generic "task_force_chair" (21), same as the New Democrat Coalition's.

Subject tracing (the furniture-firing trap)
----------------------------------------------
Every topics.tag() hit was traced to the letter's own substantive text
before being kept. Found and dropped:
  - "Abortion" on HM5I3OPZW7J5YETY5XI76CVZYLHGWT2D -- a pure false
    positive; the word "abortion" does not appear anywhere in the letter
    (a PFAS drinking-water standard letter has no reason to).
  - "CBP" on TIJJLOV32NEHVCMSHO7G3MR7XGZYEJJ7 -- the letter's own
    "Community Benefits Plan (CBP)", not Customs and Border Protection.
Kept after tracing: "Vaccines" on HM5I3OPZW7J5YETY5XI76CVZYLHGWT2D is a
genuine single-sentence hit ("reduced vaccine effectiveness" among PFAS's
health harms).

Appends rows to the vocabulary CSVs, same mechanism #23's committee-
letters batches and the other caucus batches used. Run once.
"""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VOCAB = ROOT / "vocabulary"
DISCARD = ROOT / "letters-discarded" / "letters.csv"
HELD = ROOT / "letters-held" / "letters.csv"
SRC = "Claude, caucus-letters seec.house.gov batch 1"

# --- bioguides ---
MATSUI = "M001163"
QUIGLEY = "Q000023"
TONKO = "T000469"
LEVIN = "L000593"
CONNOLLY = "C001078"
CLARKE = "C001067"
BARRAGAN = "B001300"
CLEAVER = "C001061"
SOTO = "S001200"
TOKUDA = "T000487"
PINGREE = "P000597"
HOULAHAN = "H001085"
KRISHNAMOORTHI = "K000391"
GOLDMAN = "G000599"
BARBARA_LEE = "L000551"
CASTOR = "C001066"
NORTON = "N000147"
SCHAKOWSKY = "S001145"
SCHIFF = "S001150"
GRIJALVA = "G000551"
WATSON_COLEMAN = "W000822"
DESAULNIER = "D000623"
BONAMICI = "B001278"
CARBAJAL = "C001112"
PORTER = "P000618"
ESPAILLAT = "E000297"
GOTTHEIMER = "G000583"
MCGOVERN = "M000312"
DANNY_DAVIS = "D000096"
MULLIN = "M001225"
HUFFMAN = "H001068"
MAXINE_WATERS = "W000187"
DINGELL = "D000624"
BROWNLEY = "B001285"
AUCHINCLOSS = "A000148"
ADAM_SMITH = "S000510"
POCAN = "P000607"
GOMEZ = "G000585"
DEBORAH_ROSS = "R000305"
FREDERICA_WILSON = "W000808"
NEGUSE = "N000191"
JAYAPAL = "J000298"
MCCOLLUM = "M001143"
COHEN = "C001068"
ROBERT_GARCIA = "G000598"
TITUS = "T000468"
RASKIN = "R000606"
JUDY_CHU = "C001080"
DEGETTE = "D000197"
TRONE = "T000483"
PETTERSEN = "P000620"
SCHRIER = "S001216"
EARL_BLUMENAUER = "B000574"
STANSBURY = "S001218"
SEAN_CASTEN = "C001117"
SPANBERGER = "S001209"
MCGOVERN2 = MCGOVERN
KILMER = "K000381"
PANETTA = "P000613"
BEYER = "B001292"
BLUNT_ROCHESTER = "B001303"
LANGEVIN = "L000559"
MCEACHIN = "M001200"
TED_LIEU = "L000582"
JASON_CROW = "C001121"
MATT_CARTWRIGHT = "C001090"
ALAN_LOWENTHAL = "L000579"
WELCH = "W000800"
SHEILA_JACKSON_LEE = "J000032"
NIKEMA_WILLIAMS = "W000788"
ANDY_KIM = "K000394"
DWIGHT_EVANS = "E000296"
ILHAN_OMAR = "O000173"
SCOTT_PETERS = "P000608"
DOGGETT = "D000399"
SCHAKOWSKY2 = SCHAKOWSKY
BRADLEY_SCHNEIDER = "S001190"
BOBBY_SCOTT = "S000185"
JEFF_MERKLEY = "M001176"
MARKEY = "M000133"
BOOKER = "B001288"
WHITEHOUSE = "W000802"
MURPHY = "M001169"
SANDERS = "S000033"
BLUMENTHAL = "B001277"
WARREN = "W000817"
WYDEN = "W000779"
TINA_SMITH = "S001203"
BENNET = "B001267"
CARDIN = "C000141"
SCHATZ = "S001194"
CARPER = "C000174"
VAN_HOLLEN = "V000128"
JOHN_SARBANES = "S001168"
BUDZINSKI = "B001315"
CHRIS_DELUZIO = "D000530"
SETH_MAGAZINER = "M001223"
NADLER = "N000002"
YVETTE_CLARKE = "C001067"
MCCLELLAN = "M001227"
THOMPSON_MS = "T000193"
VERONICA_ESCOBAR = "E000299"
GREG_CASAR = "C001131"
ANDRE_CARSON = "C001072"
SUMMER_LEE = "L000602"
ZOE_LOFGREN = "L000397"
LEGER_FERNANDEZ = "L000273"
TAKANO = "T000472"
RITCHIE_TORRES = "T000486"
GLENN_IVEY = "I000058"
OCASIO_CORTEZ = "O000172"
TLAIB = "T000481"
DELIA_RAMIREZ = "R000617"
ANDREA_SALINAS = "S001226"
VAL_HOYLE = "H001094"
TROY_CARTER = "C001125"
ALMA_ADAMS = "A000370"
JUDY_CHU2 = JUDY_CHU
DAN_GOLDMAN = GOLDMAN
SARA_JACOBS = "J000305"
ADRIANO_ESPAILLAT = ESPAILLAT
SYDNEY_KAMLAGER_DOVE = "K000400"
BECCA_BALINT = "B001318"
NANNETTE_BARRAGAN = BARRAGAN
LOUIS_DEJOY_NA = None  # not a member; recipient only
AMO = "A000380"
JACK_REED = "R000122"
CLEO_FIELDS = "F000110"
MAXINE_DEXTER = "D000635"
DAVE_MIN = "M001241"
JOHNNY_OLSZEWSKI = "O000176"
DAVID_PRICE = "P000523"
SUZAN_DELBENE = "D000617"
HARLEY_ROUDA = "R000616"
JERRY_MCNERNEY = "M001166"
PETER_WELCH = WELCH
SUSAN_WILD = "W000826"
JOSEPH_MORELLE = "M001206"
DEBRA_HAALAND = "H001080"
SUSAN_DAVIS = "D000598"
DEBBIE_WASSERMAN_SCHULTZ = "W000797"
ANN_MCLANE_KUSTER = "K000382"
GILBERT_CISNEROS = "C001123"
LATEEFAH_SIMON = "S001231"
JOHN_GARAMENDI = "G000559"
JOHN_LARSON = "L000557"
WESLEY_BELL = "B001324"
EMILY_RANDALL = "R000621"
LAMONICA_MCIVER = "M001229"
JOYCE_BEATTY = "B001281"
NELLIE_POU = "P000621"
RO_KHANNA = "K000389"
DEREK_TRAN = "T000491"
SARAH_ELFRETH = "E000301"
JONATHAN_JACKSON = "J000309"
APRIL_MCCLAIN_DELANEY = "M001232"
JIM_COSTA = "C001059"
JOSH_HARDER = "H001090"
JIM_HIMES = "H001047"
HERBERT_CONAWAY = "C001136"
LAURA_FRIEDMAN = "F000483"
LORI_TRAHAN = "T000482"
YASSAMIN_ANSARI = "A000381"
ABIGAIL_SPANBERGER = SPANBERGER
DERRICK_VAN_ORDEN_NA = None

RM = "ranking_member"
CHAIR = "chair"
COCHAIR = "coalition_co_chair"
VICECHAIR = "seec_vice_chair"
CHAIR_EMERITUS = "seec_chair_emeritus"
TFCHAIR = "task_force_chair"
COSIGNER = "cosigner"
SENCOSIGNER = "senate_cosigner"

SEEC = "Sustainable Energy & Environment Coalition"

EPA = "Environmental Protection Agency"
OMB = "Office of Management and Budget"
USDA = "Department of Agriculture"
HUD = "Department of Housing and Urban Development"
DOE = "Department of Energy"
DOI = "Department of the Interior"
USPS = "United States Postal Service"
FHFA = "Federal Housing Finance Agency"
HBC = "House Committee on the Budget"
HWM = "House Committee on Ways and Means"
HASC = "House Committee on Armed Services"
HAG = "House Committee on Agriculture"
HAC = "House Committee on Appropriations"
SAC = "Senate Committee on Appropriations"
SFC = "Senate Committee on Finance"
HTI = "House Committee on Transportation and Infrastructure"
HNR = "House Committee on Natural Resources"
HEW = "House Committee on Education and the Workforce"
HEC = "House Committee on Energy and Commerce"
HSST = "House Committee on Science, Space, and Technology"
SCCC = "House Select Committee on the Climate Crisis"
OSTP = "Office of Science and Technology Policy"


def authors_cochairs():
    return [(MATSUI, COCHAIR, "signature block: 'Rep. Doris Matsui / SEEC Co-Chair'; confirmed M001163"),
            (QUIGLEY, COCHAIR, "signature block: 'Rep. Mike Quigley / SEEC Co-Chair'; confirmed Q000023"),
            (TONKO, COCHAIR, "signature block: 'Rep. Paul Tonko / SEEC Co-Chair'; confirmed T000469")]


ENTRIES = []

# 1. MJOX3... EPA power plant carbon rules, 10 March 2023
ENTRIES.append(dict(
    d="MJOX3VTYMILVCZY7DRV2SCLNTJ5LQOCG", date="2023-03-10",
    authors=authors_cochairs() + [
        (LEVIN, TFCHAIR, "signature block: 'Mike Levin / SEEC Clean Energy Deployment Task Force Co-Chair'; confirmed L000593"),
        (CONNOLLY, COSIGNER, "plain 'Member of Congress' signer"),
        (YVETTE_CLARKE, COSIGNER, ""), (BARRAGAN, COSIGNER, ""), (CLEAVER, COSIGNER, ""),
        (SOTO, COSIGNER, ""), (TOKUDA, COSIGNER, ""), (PINGREE, COSIGNER, ""),
        (HOULAHAN, COSIGNER, ""), (KRISHNAMOORTHI, COSIGNER, ""), (GOLDMAN, COSIGNER, ""),
        (BARBARA_LEE, COSIGNER, ""), (CASTOR, COSIGNER, ""), (NORTON, COSIGNER, ""),
        (SCHAKOWSKY, COSIGNER, ""), (SCHIFF, COSIGNER, ""), (GRIJALVA, COSIGNER, ""),
        (WATSON_COLEMAN, COSIGNER, ""), (DESAULNIER, COSIGNER, ""), (BONAMICI, COSIGNER, ""),
        (CARBAJAL, COSIGNER, ""), (PORTER, COSIGNER, ""), (ESPAILLAT, COSIGNER, ""),
        (GOTTHEIMER, COSIGNER, ""), (MCGOVERN, COSIGNER, ""), (DANNY_DAVIS, COSIGNER, ""),
        (MULLIN, COSIGNER, ""), (HUFFMAN, COSIGNER, ""), (MAXINE_WATERS, COSIGNER, ""),
        (DINGELL, COSIGNER, ""), (BROWNLEY, COSIGNER, ""), (AUCHINCLOSS, COSIGNER, ""),
        (ADAM_SMITH, COSIGNER, ""), (POCAN, COSIGNER, ""), (GOMEZ, COSIGNER, ""),
        (DEBORAH_ROSS, COSIGNER, ""), (FREDERICA_WILSON, COSIGNER, ""), (NEGUSE, COSIGNER, ""),
        (JAYAPAL, COSIGNER, ""), (MCCOLLUM, COSIGNER, ""), (COHEN, COSIGNER, ""),
        (ROBERT_GARCIA, COSIGNER, ""), (TITUS, COSIGNER, ""), (RASKIN, COSIGNER, ""),
        (JUDY_CHU, COSIGNER, ""), (DEGETTE, COSIGNER, ""), (TRONE, COSIGNER, ""),
        (PETTERSEN, COSIGNER, ""),
    ],
    recipient=EPA, rsource="addressee 'The Honorable Michael S. Regan, Administrator, U.S. Environmental Protection Agency' read from the letter",
    title="On Carbon Pollution Standards for Power Plants — to Administrator Michael Regan, as SEEC Co-Chairs, 10 March 2023",
    topics=["Climate", "Environmental Protection Agency", "Energy", "Inflation Reduction Act", "Infrastructure Investment and Jobs Act",
            "Pollution", "Transportation", "CHIPS and Science Act", SEEC],
    note="SEEC Co-Chairs Matsui, Quigley and Tonko plus 46 cosigners to EPA Administrator Regan, 10 March 2023, urging EPA finalize strong Section 111 carbon pollution standards for fossil-fuel power plants by early 2024, citing the IRA's funding for EPA's existing CAA authority. Dated 10 March 2023 in the letter's own dateline, read directly. Hand-filed SEEC topic: caucuses.py's classify() returns no match (signature-block titles only, no spelled-out opening claim).",
))

# 2. OBFAIOAIFCYWVUTSPTHHRJJMBYU4CYEK Farm Bill, 24 April 2023
ENTRIES.append(dict(
    d="OBFAIOAIFCYWVUTSPTHHRJJMBYU4CYEK", date="2023-04-24",
    authors=[
        (SCHRIER, COSIGNER, "plain 'Member of Congress' signer; letter's own opening names the SEEC Climate and Agriculture Task Force"),
        (PINGREE, COSIGNER, ""), (TONKO, COSIGNER, ""), (HOULAHAN, COSIGNER, ""),
        (MATSUI, COSIGNER, ""), (EARL_BLUMENAUER, COSIGNER, ""), (GRIJALVA, COSIGNER, ""),
        (STANSBURY, COSIGNER, ""), (HUFFMAN, COSIGNER, ""), (SEAN_CASTEN, COSIGNER, ""),
        (PETTERSEN, COSIGNER, ""), (BROWNLEY, COSIGNER, ""), (SPANBERGER, COSIGNER, ""),
        (MCGOVERN, COSIGNER, ""), (KILMER, COSIGNER, ""), (PANETTA, COSIGNER, ""),
        (BEYER, COSIGNER, ""), (BLUNT_ROCHESTER, COSIGNER, ""),
    ],
    recipient=HAG, rsource="addressees 'The Honorable Glenn Thompson, Chairman' and 'The Honorable David Scott, Ranking Member, House Agriculture Committee' read from the letter",
    title="On Climate-Smart Agriculture Funding in the Farm Bill — to Chairman Glenn Thompson and Ranking Member David Scott, as SEEC Climate and Agriculture Task Force Members, 24 April 2023",
    topics=["Agriculture", "Climate", "Energy", "Inflation Reduction Act", "Department of Agriculture", "Water", SEEC],
    note="18 members of the SEEC Climate and Agriculture Task Force to House Agriculture Committee Chairman Glenn Thompson and Ranking Member David Scott, 24 April 2023, urging the Farm Bill protect nearly $20 billion in IRA climate-smart agriculture/conservation funding. Dated 24 April 2023 in the letter's own dateline, read directly. Hand-filed SEEC topic: classify() returns no match for this phrasing ('as members of the Sustainable Energy and Environment Coalition (SEEC) Climate and Agriculture Task Force').",
))

# 3. VAQ3U... discard handled separately below.

# 4. LCTHO7Z7... NDAA FY23, 18 May 2022
ENTRIES.append(dict(
    d="LCTHO7Z7GLQMLHQB5LL74MZDYODHM2NF", date="2022-05-18",
    authors=[
        (PORTER, TFCHAIR, "signature block: 'Katie Porter / SEEC National Security Task Force Co-Chair'; confirmed P000618"),
        (LANGEVIN, TFCHAIR, "signature block: 'James R. Langevin / SEEC National Security Task Force Co-Chair'; confirmed L000559"),
        (MCEACHIN, COSIGNER, "plain 'Member of Congress' signer"),
        (KILMER, COSIGNER, ""), (DESAULNIER, COSIGNER, ""), (TED_LIEU, COSIGNER, ""),
        (DINGELL, COSIGNER, ""), (JASON_CROW, COSIGNER, ""), (AUCHINCLOSS, COSIGNER, ""),
    ],
    recipient=HASC, rsource="addressees 'The Honorable Adam Smith, Chairman' and 'The Honorable Mike Rogers, Ranking Member, House Armed Services Committee' read from the letter",
    title="On Climate and Energy Security Priorities for the FY23 NDAA — to Chairman Adam Smith and Ranking Member Mike Rogers, as SEEC National Security Task Force Co-Chairs, 18 May 2022",
    topics=["Climate", "Department of Defense", "Defense", "Energy", "National Defense Authorization Act", "Aviation", SEEC],
    note="SEEC National Security Task Force Co-Chairs Porter and Langevin plus 7 cosigners to House Armed Services Committee Chairman Adam Smith and Ranking Member Mike Rogers, 18 May 2022, urging FY23 NDAA investments in DoD energy resilience, sustainable aviation fuel compatibility, and Navy renewable-energy program restoration. Dated 18 May 2022 in the letter's own dateline, read directly. Hand-filed SEEC topic: opening names the Task Force but classify() returns no match.",
))

# 5. JJU4GSFW... bicameral appropriations (House + Senate pages), 18 Nov 2022
ENTRIES.append(dict(
    d="JJU4GSFWIVSKJ6ALLB3Q52F5K2JMCOKD", date="2022-11-18",
    authors=[
        (CONNOLLY, COSIGNER, "plain 'Member of Congress' signer, House page"),
        (MATSUI, COSIGNER, ""), (TONKO, COSIGNER, ""), (MATT_CARTWRIGHT, COSIGNER, ""),
        (ALAN_LOWENTHAL, COSIGNER, ""), (MCEACHIN, COSIGNER, ""), (PINGREE, COSIGNER, ""),
        (QUIGLEY, COSIGNER, ""), (BEYER, COSIGNER, ""), (BARRAGAN, COSIGNER, ""),
        (PORTER, COSIGNER, ""), (WELCH, COSIGNER, ""), (SHEILA_JACKSON_LEE, COSIGNER, ""),
        (NIKEMA_WILLIAMS, COSIGNER, ""), (BROWNLEY, COSIGNER, ""), (BLUNT_ROCHESTER, COSIGNER, ""),
        (EARL_BLUMENAUER, COSIGNER, ""), (TED_LIEU, COSIGNER, ""), (NORTON, COSIGNER, ""),
        (COHEN, COSIGNER, ""), (SEAN_CASTEN, COSIGNER, ""), (ANDY_KIM, COSIGNER, ""),
        (DWIGHT_EVANS, COSIGNER, ""), (BONAMICI, COSIGNER, ""), (ADAM_SMITH, COSIGNER, ""),
        (HUFFMAN, COSIGNER, ""), (SOTO, COSIGNER, ""), (HOULAHAN, COSIGNER, ""),
        (ILHAN_OMAR, COSIGNER, ""), (SCOTT_PETERS, COSIGNER, ""), (DOGGETT, COSIGNER, ""),
        (WATSON_COLEMAN, COSIGNER, ""), (SCHAKOWSKY, COSIGNER, ""), (BRADLEY_SCHNEIDER, COSIGNER, ""),
        (DINGELL, COSIGNER, ""), (DANNY_DAVIS, COSIGNER, ""), (MCGOVERN, COSIGNER, ""),
        (BOBBY_SCOTT, COSIGNER, ""), (RASKIN, COSIGNER, ""),
        (JEFF_MERKLEY, SENCOSIGNER, "plain 'United States Senator' signer, second (Senate) page"),
        (MARKEY, SENCOSIGNER, ""), (BOOKER, SENCOSIGNER, ""), (WHITEHOUSE, SENCOSIGNER, ""),
        (MURPHY, SENCOSIGNER, ""), (SANDERS, SENCOSIGNER, ""), (BLUMENTHAL, SENCOSIGNER, ""),
        (WARREN, SENCOSIGNER, ""), (WYDEN, SENCOSIGNER, ""), (TINA_SMITH, SENCOSIGNER, ""),
        (BENNET, SENCOSIGNER, ""), (CARDIN, SENCOSIGNER, ""), (SCHATZ, SENCOSIGNER, ""),
        (CARPER, SENCOSIGNER, "signature reads 'Tom Charper' in the PDF's own text layer (font-encoding corruption); confirmed as Thomas R. Carper, the only Senate Democrat of that surname serving the 117th Congress"),
        (VAN_HOLLEN, SENCOSIGNER, ""),
    ],
    recipient=HAC, rsource="House page addressed to 'The Honorable Rosa DeLauro, Chair' and 'The Honorable Kay Granger, Ranking Member, House Appropriations Committee' (plus the Senate Appropriations Chairman/Vice Chairman); Senate page separately addressed to Senate leadership and the Senate Appropriations Committee",
    title="On International Climate Funding in FY23 Appropriations — to House and Senate Appropriations Leadership, 18 November 2022",
    topics=["Appropriations", "China", "Climate", "Energy", "Inflation Reduction Act"],
    note="38 House members and 16 Senators (two companion letters on facing pages of the same PDF, same date, same request) to House/Senate Appropriations leadership, 18 November 2022, urging the highest FY23 State and Foreign Operations climate-funding level following COP27 and the IRA. Dated 18 November 2022 in both letters' own dateline, read directly (re-fetched to all 8 pages after an initial 6-page OCR-pass cutoff dropped the Senate signature page). No SEEC topic filed: neither page's opening or signature block makes an institutional SEEC claim (plain 'Member of Congress'/'United States Senator' throughout).",
))

# 6. 2KS3N... National Nature Assessment, 6 June 2023
ENTRIES.append(dict(
    d="2KS3NBVDNCOYHLXGAIRPYCN5Q4QFFDNI", date="2023-06-06",
    authors=[
        (HUFFMAN, COSIGNER, "plain 'Member of Congress' signer; letter's own opening names the SEEC Nature and Oceans Task Force"),
        (NEGUSE, COSIGNER, ""), (MATSUI, COSIGNER, ""), (PINGREE, COSIGNER, ""),
        (BONAMICI, COSIGNER, ""), (SCOTT_PETERS, COSIGNER, ""), (KILMER, COSIGNER, ""),
        (JOHN_SARBANES, COSIGNER, ""), (TOKUDA, COSIGNER, ""), (SOTO, COSIGNER, ""),
        (TED_LIEU, COSIGNER, ""),
    ],
    recipient=OSTP, rsource="addressee 'Dr. Arati Prabhaker, Director, Office of Science and Technology Policy' read from the letter",
    title="On the National Nature Assessment's Scope — to Director Arati Prabhakar, as SEEC Nature and Oceans Task Force Members, 6 June 2023",
    topics=["Climate", "Endangered Species Act", "Energy", "Oceans", "Public health", "Water", SEEC],
    note="11 members of the SEEC Nature and Oceans Task Force to OSTP Director Arati Prabhakar, 6 June 2023, recommending the first National Nature Assessment analyze biodiversity-loss drivers, opportunities and social implications with full Tribal consultation. Dated 6 June 2023 in the letter's own dateline, read directly. A 'Nonprofits' tag() hit traced to the letter's own 'governments, corporations and non-profits' is genuine, kept. Hand-filed SEEC topic: classify() returns no match for 'As Members of the Sustainable Energy and Environment Coalition Nature and Oceans Task Force'.",
))

# 7. TIJJLOV3... DOE Good Jobs Principles, 11 July 2023
ENTRIES.append(dict(
    d="TIJJLOV32NEHVCMSHO7G3MR7XGZYEJJ7", date="2023-07-11",
    authors=[
        (BUDZINSKI, COSIGNER, "plain 'Member of Congress' signer"),
        (BONAMICI, COSIGNER, ""), (DESAULNIER, COSIGNER, ""), (TONKO, COSIGNER, ""),
        (CHRIS_DELUZIO, COSIGNER, ""), (SETH_MAGAZINER, COSIGNER, ""), (DINGELL, COSIGNER, ""),
    ],
    recipient=DOE, rsource="salutation 'Dear Secretary Granholm' read from the letter",
    title="On Good Jobs Principles in DOE Funding Decisions — to Secretary Jennifer Granholm, 11 July 2023",
    topics=["Climate", "Department of Energy", "Energy", "Inflation Reduction Act", "Infrastructure Investment and Jobs Act", "Jobs"],
    note="7 members to DOE Secretary Jennifer Granholm, 11 July 2023, urging DOE weight union labor standards (Good Jobs Principles, Community Benefits Plans) in BIL/IRA funding decisions and scrutinize applicants relocating to 'Right to Work' states. Dated 11 July 2023 in the letter's own dateline, read directly. A 'CBP' tag() hit traced to the letter's own 'Community Benefits Plan (CBP)', not Customs and Border Protection -- dropped. No SEEC topic filed: no institutional SEEC claim anywhere in the letter's text.",
))

# 8+9. KWBRYWW (primary) / CRUP5Z4K (duplicate, held) EPA power plant join letter, 31 July 2023
EPA_JULY31_AUTHORS = [
    (CASTOR, COSIGNER, "plain 'Member of Congress' signer"),
    (LEVIN, COSIGNER, ""), (QUIGLEY, COSIGNER, ""), (MATSUI, COSIGNER, ""), (TONKO, COSIGNER, ""),
    (NADLER, COSIGNER, ""), (MAXINE_WATERS, COSIGNER, ""), (DEBORAH_ROSS, COSIGNER, ""),
    (ESPAILLAT, COSIGNER, ""), (NORTON, COSIGNER, ""), (BARRAGAN, COSIGNER, ""),
    (CLEAVER, COSIGNER, ""), (TED_LIEU, COSIGNER, ""), (PORTER, COSIGNER, ""),
    (YVETTE_CLARKE, COSIGNER, ""), (MULLIN, COSIGNER, ""), (DESAULNIER, COSIGNER, ""),
    (EARL_BLUMENAUER, COSIGNER, ""), (MCCLELLAN, COSIGNER, ""), (SCHAKOWSKY, COSIGNER, ""),
    (PINGREE, COSIGNER, ""), (BROWNLEY, COSIGNER, ""), (CONNOLLY, COSIGNER, ""),
    (MCCOLLUM, COSIGNER, ""), (BARBARA_LEE, COSIGNER, ""), (SETH_MAGAZINER, COSIGNER, ""),
    (THOMPSON_MS, COSIGNER, ""), (VERONICA_ESCOBAR, COSIGNER, ""), (GRIJALVA, COSIGNER, ""),
    (DWIGHT_EVANS, COSIGNER, ""), (GREG_CASAR, COSIGNER, ""), (WATSON_COLEMAN, COSIGNER, ""),
    (POCAN, COSIGNER, ""), (ANDRE_CARSON, COSIGNER, ""), (SUMMER_LEE, COSIGNER, ""),
    (JOHN_SARBANES, COSIGNER, ""), (TOKUDA, COSIGNER, ""), (DINGELL, COSIGNER, ""),
    (ZOE_LOFGREN, COSIGNER, ""), (LEGER_FERNANDEZ, COSIGNER, ""), (TAKANO, COSIGNER, ""),
    (RITCHIE_TORRES, COSIGNER, ""), (RASKIN, COSIGNER, ""), (STANSBURY, COSIGNER, ""),
    (BONAMICI, COSIGNER, ""), (GLENN_IVEY, COSIGNER, ""),
]
ENTRIES.append(dict(
    d="KWBRYWWUXTRFSECIB5MIRTNA5V4TML5L", date="2023-07-31",
    authors=EPA_JULY31_AUTHORS,
    recipient=EPA, rsource="addressee 'The Honorable Michael S. Regan Administrator, U.S. Environmental Protection Agency' read from the letter",
    title="On Supporting the EPA's Power Plant Carbon Pollution Standards — to Administrator Michael Regan, 31 July 2023",
    topics=["Clean Air Act", "Climate", "Environmental Protection Agency", "Inflation Reduction Act", "Jobs", "Pollution", "Public health", "Transportation"],
    note="45 members to EPA Administrator Michael Regan, 31 July 2023, commending EPA's proposed Section 111 carbon-pollution standards for coal and new/existing gas-fired power plants and urging finalization by March 2024 with strong environmental-justice and worker engagement. Dated 31 July 2023 in the letter's own dateline, read directly. Filed as the primary copy -- a byte-for-byte identical '-compressed' re-upload of this same letter (CRUP5Z4K2CUQWV3NDKY7L4WJOTEBC5O2, captured 1 May 2024 at a later URL path) is held, not filed separately (letters-held/README.md's 'duplicate copy' category). No SEEC topic filed: plain 'Member of Congress' signers throughout, no institutional SEEC claim in the text.",
))

# 10. HM5I3O... PFAS drinking water standard, 16 Feb 2024
ENTRIES.append(dict(
    d="HM5I3OPZW7J5YETY5XI76CVZYLHGWT2D", date="2024-02-16",
    authors=authors_cochairs() + [
        (BEYER, VICECHAIR, "signature block: 'Rep. Don Beyer / SEEC Vice Chair'; confirmed B001292"),
        (MATT_CARTWRIGHT, VICECHAIR, "signature block: 'Rep. Matt Cartwright / SEEC Vice Chair'; confirmed C001090"),
        (SEAN_CASTEN, VICECHAIR, "signature block: 'Rep. Sean Casten / SEEC Vice Chair'; confirmed C001117"),
        (PINGREE, VICECHAIR, "signature block: 'Rep. Chellie Pingree / SEEC Vice Chair'; confirmed P000597"),
        (PORTER, VICECHAIR, "signature block: 'Rep. Katie Porter / SEEC Vice Chair'; confirmed P000618"),
        (CONNOLLY, CHAIR_EMERITUS, "signature block: 'Rep. Gerald E. Connolly / SEEC Chair Emeritus'; confirmed C001078"),
    ],
    recipient=OMB, rsource="addressee 'The Honorable Richard Revesz, Administrator, Office of Management and Budget, Office of Information and Regulatory Affairs' read from the letter",
    title="On Finalizing the PFAS Drinking Water Standard — to OIRA Administrator Richard Revesz, as SEEC Leadership, 16 February 2024",
    topics=["Environmental Protection Agency", "Office of Management and Budget", "PFAS", "Public health", "Regulation", "Water", "Vaccines", SEEC],
    note="SEEC's 9-member leadership (3 Co-Chairs, 5 Vice Chairs, the Chair Emeritus) to OIRA Administrator Richard Revesz, 16 February 2024, urging swift finalization of EPA's 6-PFAS drinking water standard, citing BIL's $10 billion for emerging-contaminant water-system upgrades. Dated 16 February 2024 in the letter's own dateline, read directly. An 'Abortion' tag() hit is a pure false positive (the word does not appear in the letter) and was dropped; 'Vaccines' traced to a genuine single-sentence hit ('reduced vaccine effectiveness' among PFAS's listed health harms) and kept. Hand-filed SEEC topic: classify() returns no match (signature-block titles only).",
))

# 11. MXJU3G... old-growth forests, 1 April 2024
ENTRIES.append(dict(
    d="MXJU3GCN4SHE7Z22AZIJZEWSMZJ7N3NW", date="2024-04-01",
    authors=[
        (MATSUI, COSIGNER, "plain 'Member of Congress' signer"),
        (HUFFMAN, COSIGNER, ""), (JOHN_SARBANES, COSIGNER, ""), (SUMMER_LEE, COSIGNER, ""),
        (CLEAVER, COSIGNER, ""), (MULLIN, COSIGNER, ""), (MCCOLLUM, COSIGNER, ""),
        (OCASIO_CORTEZ, COSIGNER, ""), (TLAIB, COSIGNER, ""), (BONAMICI, COSIGNER, ""),
        (DELIA_RAMIREZ, COSIGNER, ""), (STANSBURY, COSIGNER, ""), (TRONE, COSIGNER, ""),
        (NADLER, COSIGNER, ""), (PORTER, COSIGNER, ""), (MAXINE_WATERS, COSIGNER, ""),
        (BARRAGAN, COSIGNER, ""), (ANDREA_SALINAS, COSIGNER, ""), (SCHAKOWSKY, COSIGNER, ""),
        (PINGREE, COSIGNER, ""), (BARBARA_LEE, COSIGNER, ""), (CARBAJAL, COSIGNER, ""),
        (SEAN_CASTEN, COSIGNER, ""), (VAL_HOYLE, COSIGNER, ""), (TROY_CARTER, COSIGNER, ""),
        (LEVIN, COSIGNER, ""), (ALMA_ADAMS, COSIGNER, ""), (COHEN, COSIGNER, ""),
        (DESAULNIER, COSIGNER, ""), (JUDY_CHU, COSIGNER, ""), (MCGOVERN, COSIGNER, ""),
        (RASKIN, COSIGNER, ""), (DAN_GOLDMAN, COSIGNER, ""), (TOKUDA, COSIGNER, ""),
        (DINGELL, COSIGNER, ""), (EARL_BLUMENAUER, COSIGNER, ""), (SARA_JACOBS, COSIGNER, ""),
        (WATSON_COLEMAN, COSIGNER, ""), (NEGUSE, COSIGNER, ""), (PETTERSEN, COSIGNER, ""),
        (ADRIANO_ESPAILLAT, COSIGNER, ""), (TED_LIEU, COSIGNER, ""), (SYDNEY_KAMLAGER_DOVE, COSIGNER, ""),
        (BECCA_BALINT, COSIGNER, ""), (GRIJALVA, COSIGNER, ""), (BEYER, COSIGNER, ""),
        (SOTO, COSIGNER, ""),
    ],
    recipient=USDA, rsource="addressee 'The Honorable Tom Vilsack, Secretary, United States Department of Agriculture' read from the letter",
    title="On the U.S. Forest Service's Old-Growth Protection Amendment — to Secretary Tom Vilsack, 1 April 2024",
    topics=["Climate", "Department of Agriculture", "Water", "Wildfires", "Wildlife"],
    note="45 members to USDA Secretary Tom Vilsack, 1 April 2024, supporting the Forest Service's proposed national land-management-plan amendment conserving and recruiting old-growth forest, urging durability, Tribal co-stewardship, and enforceable recruitment standards. Dated 1 April 2024 in the letter's own dateline, read directly. No SEEC topic filed: plain 'Member of Congress' signers, no institutional SEEC claim in the text.",
))

# 12. 5CT63WR5... FHFA building codes, 9 May 2024 (classify() auto-detects SEEC)
ENTRIES.append(dict(
    d="5CT63WR5ZOENXWWI4GUR5J52P5LT3HSD", date="2024-05-09",
    authors=authors_cochairs() + [
        (BEYER, VICECHAIR, "signature block: 'Rep. Don Beyer / SEEC Vice Chair'; confirmed B001292"),
        (MATT_CARTWRIGHT, VICECHAIR, "signature block: 'Rep. Matt Cartwright / SEEC Vice Chair'; confirmed C001090"),
        (SEAN_CASTEN, VICECHAIR, "signature block: 'Rep. Sean Casten / SEEC Vice Chair'; confirmed C001117"),
        (PINGREE, VICECHAIR, "signature block: 'Rep. Chellie Pingree / SEEC Vice Chair'; confirmed P000597"),
        (PORTER, VICECHAIR, "signature block: 'Rep. Katie Porter / SEEC Vice Chair'; confirmed P000618"),
        (CONNOLLY, CHAIR_EMERITUS, "signature block: 'Rep. Gerald E. Connolly / SEEC Chair Emeritus'; confirmed C001078"),
    ],
    recipient=FHFA, rsource="addressee 'The Honorable Sandra Thompson, Director, Federal Housing Finance Agency' read from the letter",
    title="On Energy-Efficient Building Codes for FHFA-Backed Mortgages — to Director Sandra Thompson, as SEEC Leadership, 9 May 2024",
    topics=["Affordability", "Energy efficiency", "Department of Housing and Urban Development", "Housing", "Housing costs", "Investing", "Department of Agriculture", SEEC],
    note="SEEC's 9-member leadership to FHFA Director Sandra Thompson, 9 May 2024, urging Fannie Mae/Freddie Mac-backed new construction meet the 2021 IECC/ASHRAE 90.1-2019 codes HUD and USDA already adopted. Dated 9 May 2024 in the letter's own dateline, read directly. SEEC topic filed automatically by caucuses.py's own classify() ('opening sentence' match) -- no hand row needed/added.",
))

# 13. JRQXGD... USPS NGDV, 9 Feb 2022 (classify() auto-detects SEEC)
ENTRIES.append(dict(
    d="JRQXGDAK2MIXVZMFJ4DKEZQVL6CD73PS", date="2022-02-09",
    authors=[
        (CONNOLLY, COCHAIR, "signature block: 'Rep. Gerald E. Connolly / SEEC Co-Chair'; confirmed C001078"),
        (MATSUI, COCHAIR, "signature block: 'Rep. Doris Matsui / SEEC Co-Chair'; confirmed M001163"),
        (TONKO, COCHAIR, "signature block: 'Rep. Paul Tonko / SEEC Co-Chair'; confirmed T000469"),
        (MATT_CARTWRIGHT, VICECHAIR, "signature block: 'Rep. Matt Cartwright / SEEC Vice Chair'; confirmed C001090"),
        (ALAN_LOWENTHAL, VICECHAIR, "signature block: 'Rep. Alan S. Lowenthal / SEEC Vice Chair'; confirmed L000579"),
        (MCEACHIN, VICECHAIR, "signature block: 'Rep. A. Donald McEachin / SEEC Vice Chair'; confirmed M001200"),
        (PINGREE, VICECHAIR, "signature block: 'Rep. Chellie Pingree / SEEC Vice Chair'; confirmed P000597"),
        (QUIGLEY, VICECHAIR, "signature block: 'Rep. Mike Quigley / SEEC Vice Chair'; confirmed Q000023"),
    ],
    recipient=USPS, rsource="addressee 'Mr. Louis DeJoy, Postmaster General, United States Postal Service' read from the letter",
    title="On the Postal Service's Next Generation Delivery Vehicle Procurement — to Postmaster General Louis DeJoy, as SEEC Leadership, 9 February 2022",
    topics=["Build Back Better Act", "Climate", "Environmental Protection Agency", "National Environmental Policy Act", "Oil and gas", "United States Postal Service", SEEC],
    note="SEEC's 8-member leadership to Postmaster General Louis DeJoy, 9 February 2022, opposing USPS's NEPA-deficient, almost-entirely-fossil-fuel NGDV procurement and urging a supplemental EIS per EPA/CEQ's own findings. Dated 9 February 2022 in the letter's own dateline, read directly. SEEC topic filed automatically by caucuses.py's own classify() -- no hand row needed/added.",
))

# 14. 364DWKM... infrastructure letter to leadership, 12 Aug 2021
ENTRIES.append(dict(
    d="364DWKM624VPXZ2DZEBSYD645Y3AJFKQ", date="2021-08-12",
    authors=[
        (CONNOLLY, COCHAIR, "signature block: 'Rep. Gerald E. Connolly / SEEC Co-Chair'; confirmed C001078"),
        (TONKO, COCHAIR, "signature block: 'Rep. Paul Tonko / SEEC Co-Chair'; confirmed T000469"),
        (MATSUI, COCHAIR, "signature block: 'Rep. Doris Matsui / SEEC Co-Chair'; confirmed M001163"),
    ],
    recipient="Nancy Pelosi", rsource="addressees 'The Honorable Nancy Pelosi, Speaker', 'The Honorable Charles Schumer, Senate Majority Leader' and 'The Honorable Steny Hoyer, House Majority Leader' read from the letter",
    rjoint="Nancy Pelosi and Charles Schumer and Steny Hoyer",
    title="On House Priorities for the Bipartisan Infrastructure Package — to Speaker Pelosi, Majority Leader Schumer and Majority Leader Hoyer, as SEEC Co-Chairs, 12 August 2021",
    topics=["Climate", "Electric grid", "Energy", "Jobs", "Oil and gas", "Pollution", "Transportation", SEEC],
    note="SEEC Co-Chairs Connolly, Tonko and Matsui to Speaker Pelosi, Senate Majority Leader Schumer and House Majority Leader Hoyer, 12 August 2021, urging House INVEST Act climate/equity transportation provisions and NEPA protections be preserved as the bipartisan Senate infrastructure bill moves to conference. Dated 12 August 2021 in the letter's own dateline, read directly. Hand-filed SEEC topic: classify() returns no match (the SEEC mention falls in the second paragraph, outside its opening-sentence window).",
))

# 15. JCWN2BM... FY22 climate appropriations, 20 May 2021
ENTRIES.append(dict(
    d="JCWN2BMF6ZANHV3F7PDJBOK76OQSSZSN", date="2021-05-20",
    authors=[
        (CONNOLLY, COCHAIR, "signature block: 'GERALD E. CONNOLLY / SEEC Co-Chair'; confirmed C001078"),
        (MATSUI, COCHAIR, "signature block: 'DORIS MATSUI / SEEC Co-Chair'; confirmed M001163"),
        (TONKO, COCHAIR, "signature block: 'PAUL D. TONKO / SEEC Co-Chair'; confirmed T000469"),
        (ALAN_LOWENTHAL, VICECHAIR, "signature block: 'ALAN LOWENTHAL / SEEC Vice Chair'; confirmed L000579"),
        (MATT_CARTWRIGHT, VICECHAIR, "signature block: 'MATT CARTWRIGHT / SEEC Vice Chair'; confirmed C001090"),
        (PINGREE, VICECHAIR, "signature block: 'CHELLIE PINGREE / SEEC Vice Chair'; confirmed P000597"),
        (QUIGLEY, VICECHAIR, "signature block: 'MIKE QUIGLEY / SEEC Vice Chair'; confirmed Q000023"),
        (MCEACHIN, VICECHAIR, "signature block: 'A. DONALD MCEACHIN / SEEC Vice Chair'; confirmed M001200"),
    ],
    recipient=HBC, rsource="addressees 'The Honorable John Yarmuth, Chair, House Committee on the Budget' and 'The Honorable Rosa L. DeLauro, Chair, House Committee on Appropriations' read from the letter",
    rjoint="House Committee on the Budget and House Committee on Appropriations",
    title="On FY22 Climate Appropriations — to Chairs John Yarmuth and Rosa DeLauro, as SEEC Leadership, 20 May 2021",
    topics=["Agriculture", "Appropriations", "Climate", "Energy", "Investing", "Jobs", "Water", SEEC, HBC, HAC],
    note="SEEC's 8-member leadership to Budget Chairman John Yarmuth and Appropriations Chairwoman Rosa DeLauro, 20 May 2021, urging a $14 billion increase in FY22 climate investments across appropriations subcommittees. Dated 20 May 2021 in the letter's own dateline, read directly. Hand-filed SEEC topic: classify() returns no match for this phrasing ('The more than 70 members of the Sustainable Energy and Environment Coalition (SEEC) have demonstrated...').",
))

# 16. O7CG6KS... Biden transition, committee chairs, 26 Jan 2021
ENTRIES.append(dict(
    d="O7CG6KSNQGSNTAGV7GXRSVQTM5CA2SHY", date="2021-01-26",
    authors=[
        (MCEACHIN, VICECHAIR, "signature block: 'Rep. A. Donald McEachin / SEEC Vice-Chair'; confirmed M001200"),
        (CONNOLLY, COCHAIR, "signature block: 'Rep. Gerald E. Connolly / SEEC Co-Chair'; confirmed C001078"),
        (MATSUI, COCHAIR, "signature block: 'Rep. Doris Matsui / SEEC Co-Chair'; confirmed M001163"),
        (TONKO, COCHAIR, "signature block: 'Rep. Paul Tonko / SEEC Co-Chair'; confirmed T000469"),
        (ALAN_LOWENTHAL, VICECHAIR, "signature block: 'Rep. Alan S. Lowenthal / SEEC Vice-Chair'; confirmed L000579"),
        (QUIGLEY, VICECHAIR, "signature block: 'Rep. Mike Quigley / SEEC Vice-Chair'; confirmed Q000023"),
        (MATT_CARTWRIGHT, VICECHAIR, "signature block: 'Rep. Matt Cartwright / SEEC Vice-Chair'; confirmed C001090"),
        (PINGREE, VICECHAIR, "signature block: 'Rep. Chellie Pingree / SEEC Vice-Chair'; confirmed P000597"),
    ],
    recipient="Nancy Pelosi", rsource="addressees 'The Honorable Nancy Pelosi, Speaker', 'The Honorable Steny Hoyer, Majority Leader' and the chairs of seven House committees/the Select Committee on the Climate Crisis read from the letter",
    rjoint="Nancy Pelosi and Steny Hoyer and Rosa DeLauro and Frank Pallone and Peter DeFazio and Richard Neal and Robert Scott and Eddie Bernice Johnson and Raul Grijalva and David Scott and Kathy Castor",
    title="On Climate Investments in the COVID-19 Recovery — to Speaker Pelosi, House Leadership and Committee Chairs, as SEEC Leadership, 26 January 2021",
    topics=["Agriculture", "Appropriations", "COVID-19", "Climate", "Education", "Energy", "Jobs", "Transportation", SEEC,
            HAC, HEC, HTI, HWM, HEW, HNR, HAG, HSST, SCCC],
    note="SEEC's 8-member leadership to Speaker Pelosi, Majority Leader Hoyer and the chairs of seven House committees plus the Select Committee on the Climate Crisis, 26 January 2021, urging just climate investments and standards in COVID-19 recovery legislation. Dated 26 January 2021 in the letter's own dateline, read directly. Every addressed committee chair's own committee filed as a topic (recipient-is-a-name convention, #164/#357). Hand-filed SEEC topic: classify() returns no match (the explicit SEEC self-description falls mid-letter, 'As a coalition, SEEC includes members...').",
))

# 17. DJAB546M... Biden-Harris transition letter, 26 Jan 2021
ENTRIES.append(dict(
    d="DJAB546MOR5IBCOFV53XNWYGUNB2I2YI", date="2021-01-26",
    authors=[
        (MCEACHIN, VICECHAIR, "signature block: 'Rep. A. Donald McEachin / SEEC Vice-Chair'; confirmed M001200"),
        (CONNOLLY, COCHAIR, "signature block: 'Rep. Gerald E. Connolly / SEEC Co-Chair'; confirmed C001078"),
        (MATSUI, COCHAIR, "signature block: 'Rep. Doris Matsui / SEEC Co-Chair'; confirmed M001163"),
        (TONKO, COCHAIR, "signature block: 'Rep. Paul Tonko / SEEC Co-Chair'; confirmed T000469"),
        (ALAN_LOWENTHAL, VICECHAIR, "signature block: 'Rep. Alan S. Lowenthal / SEEC Vice-Chair'; confirmed L000579"),
        (QUIGLEY, VICECHAIR, "signature block: 'Rep. Mike Quigley / SEEC Vice-Chair'; confirmed Q000023"),
        (MATT_CARTWRIGHT, VICECHAIR, "signature block: 'Rep. Matt Cartwright / SEEC Vice-Chair'; confirmed C001090"),
        (PINGREE, VICECHAIR, "signature block: 'Rep. Chellie Pingree / SEEC Vice-Chair'; confirmed P000597"),
    ],
    recipient="President Joseph R. Biden", rsource="addressees 'President Joseph R. Biden' and 'Vice President Kamala Harris, The White House' read from the letter",
    rjoint="Joseph R. Biden and Kamala Harris",
    title="On Climate Policy Priorities for the New Administration — to President Biden and Vice President Harris, as SEEC Leadership, 26 January 2021",
    topics=["American Recovery and Reinvestment Act", "COVID-19", "Climate", "Energy", "Investing", "Jobs", "Pollution", SEEC],
    note="SEEC's 8-member leadership to President Biden and Vice President Harris, 26 January 2021, urging climate-smart, equitable COVID-19 recovery investments and standards, with an attached 'SEEC Priorities for Executive Action' policy outline (governance, transportation, power, buildings, industry, forests/agriculture/oceans). Dated 26 January 2021 in the letter's own dateline, read directly. Hand-filed SEEC topic: classify() returns no match (opens 'As the leaders the House Sustainable Energy and Environment Coalition (SEEC)' -- a grammatical slip the regex does not tolerate).",
))

# 18. D5DS36QR... relief and recovery letter, 18 June 2020
ENTRIES.append(dict(
    d="D5DS36QRR4VZITULFVZT5WNQ5YLJK6EL", date="2020-06-18",
    authors=[
        (PINGREE, VICECHAIR, "signature block: 'Rep. Chellie Pingree / SEEC Vice-Chair'; confirmed P000597"),
        (TONKO, COCHAIR, "signature block: 'Rep. Paul Tonko / SEEC Co-Chair'; confirmed T000469"),
        (MATSUI, COCHAIR, "signature block: 'Rep. Doris Matsui / SEEC Co-Chair'; confirmed M001163"),
        (CONNOLLY, COCHAIR, "signature block: 'Rep. Gerald E. Connolly / SEEC Co-Chair'; confirmed C001078"),
        (MCEACHIN, VICECHAIR, "signature block: 'Rep. A. Donald McEachin / SEEC Vice-Chair'; confirmed M001200"),
        (ALAN_LOWENTHAL, VICECHAIR, "signature block: 'Rep. Alan S. Lowenthal / SEEC Vice-Chair'; confirmed L000579"),
        (MATT_CARTWRIGHT, VICECHAIR, "signature block: 'Rep. Matt Cartwright / SEEC Vice-Chair'; confirmed C001090"),
        (QUIGLEY, VICECHAIR, "signature block: 'Rep. Mike Quigley / SEEC Vice-Chair'; confirmed Q000023"),
    ],
    recipient="Nancy Pelosi", rsource="addressees 'The Honorable Nancy Pelosi, Speaker', 'The Honorable Steny Hoyer, Majority Leader' and the chairs of seven House committees/the Select Committee on the Climate Crisis read from the letter",
    rjoint="Nancy Pelosi and Steny Hoyer and Nita Lowey and Frank Pallone and Peter DeFazio and Richard Neal and Robert Scott and Eddie Bernice Johnson and Raul Grijalva and Collin Peterson and Kathy Castor",
    title="On Climate-Smart COVID-19 Relief and Recovery Policy — to Speaker Pelosi, House Leadership and Committee Chairs, as SEEC Leadership, 18 June 2020",
    topics=["Agriculture", "Appropriations", "COVID-19", "Climate", "Education", "Energy", "Jobs", "Transportation", SEEC,
            HAC, HEC, HTI, HWM, HEW, HNR, HAG, HSST, SCCC],
    note="SEEC's 8-member leadership to Speaker Pelosi, Majority Leader Hoyer and the chairs of seven House committees plus the Select Committee on the Climate Crisis, 18 June 2020, urging clean-energy worker relief (ITC/PTC refundability, energy-efficiency tax incentives) and a sustainable-recovery policy framework with an attached policy brief. Dated 18 June 2020 in the letter's own dateline, read directly. Every addressed committee chair's own committee filed as a topic (same convention as O7CG6KS above, a companion letter to the same recipients six months later). Hand-filed SEEC topic: classify() returns no match (opens 'as leaders of the nearly 70-member House Sustainable Energy and Environment Coalition (SEEC), we write to advocate...' -- the 'nearly 70-member' interposition breaks the regex).",
))

# 19. SHIQKUJWV... 2019 infrastructure letter (OCR'd scan, 44 signers)
ENTRIES.append(dict(
    d="SHIQKUJWV5EZW2CGWAJSFWWP6YFDM5WB", date="2019-03-25",
    authors=[
        (ALAN_LOWENTHAL, COSIGNER, "OCR'd signature, confirmed against the printed name beneath it"),
        (DAVID_PRICE, COSIGNER, ""), (TONKO, COSIGNER, ""), (CONNOLLY, COSIGNER, ""),
        (MATSUI, COSIGNER, ""), (PINGREE, COSIGNER, ""), (MCEACHIN, COSIGNER, ""),
        (JOHN_SARBANES, COSIGNER, ""), (SUZAN_DELBENE, COSIGNER, ""), (MATT_CARTWRIGHT, COSIGNER, ""),
        (QUIGLEY, COSIGNER, ""), (JUDY_CHU, COSIGNER, ""), (SCOTT_PETERS, COSIGNER, ""),
        (DOGGETT, COSIGNER, ""),
        (HARLEY_ROUDA, COSIGNER, "re-read directly off the rendered page image at 300dpi (OCR mis-transcribed the cursive signature; the printed name beneath it is clear)"),
        (JERRY_MCNERNEY, COSIGNER, "re-read directly off the rendered page image: OCR read this signer's name as 'Jay mi hey' (resembling 'Jamie Raskin'), but the rendered image's printed name beneath the signature clearly reads 'Jerry McNerney'"),
        (BONAMICI, COSIGNER, ""), (PETER_WELCH, COSIGNER, ""), (COHEN, COSIGNER, ""),
        (LANGEVIN, COSIGNER, ""), (SUSAN_WILD, COSIGNER, ""), (HUFFMAN, COSIGNER, ""),
        (ILHAN_OMAR, COSIGNER, "re-read directly off the rendered page image (OCR read 'Than Omar')"),
        (GRIJALVA, COSIGNER, ""), (JAYAPAL, COSIGNER, ""), (SOTO, COSIGNER, ""),
        (CARBAJAL, COSIGNER, ""), (POCAN, COSIGNER, ""), (NEGUSE, COSIGNER, ""),
        (KILMER, COSIGNER, ""), (JOSEPH_MORELLE, COSIGNER, ""), (DEBRA_HAALAND, COSIGNER, ""),
        (SUSAN_DAVIS, COSIGNER, ""), (BOBBY_SCOTT, COSIGNER, ""), (SCHRIER, COSIGNER, ""),
        (BEYER, COSIGNER, ""),
        (DEBBIE_WASSERMAN_SCHULTZ, COSIGNER, ""),
        (BARRAGAN, COSIGNER, "re-read directly off the rendered page image (OCR read 'Nute Dig Bangin')"),
        (DESAULNIER, COSIGNER, ""), (MCGOVERN, COSIGNER, ""), (TED_LIEU, COSIGNER, ""),
        (ANN_MCLANE_KUSTER, COSIGNER, ""), (GILBERT_CISNEROS, COSIGNER, ""), (KRISHNAMOORTHI, COSIGNER, ""),
    ],
    recipient="Nancy Pelosi", rsource="addressees 'The Honorable Nancy Pelosi, Speaker', 'The Honorable Steny H. Hoyer, Majority Leader', 'The Honorable Peter A. DeFazio, Chairman, Committee on Transportation and Infrastructure' and 'The Honorable Frank Pallone, Jr., Chairman, Committee on Energy and Commerce' read from the letter",
    rjoint="Nancy Pelosi and Steny Hoyer and Peter DeFazio and Frank Pallone",
    title="On Climate Policy in an Infrastructure Package — to Speaker Pelosi, Majority Leader Hoyer and Committee Chairmen, as SEEC Members, 25 March 2019",
    topics=["Broadband", "Climate", "Energy", "Energy efficiency", "Pollution", "Public health", "Transportation", "Water", SEEC, HTI, HEC],
    note="44 SEEC members to Speaker Pelosi, Majority Leader Hoyer, Transportation Chairman DeFazio and Energy and Commerce Chairman Pallone, 25 March 2019, urging a broad-reaching infrastructure package with a climate 'energy title' covering ports, water systems, grid modernization and broadband, citing the IPCC's 2018 report and SEEC's own Sustainable Infrastructure Proposal. Dated 25 March 2019 in the letterhead's own dateline, read via OCR (scanned, no text layer; renders cleanly at 300dpi, 95% average confidence). Several signatures the OCR text garbled past recognition were re-read directly off the rendered page images rather than guessed: 'Than Omar' -> Ilhan Omar, 'Jay mi hey' -> Jerry McNerney (not Jamie Raskin, despite the OCR text's resemblance), 'Nute Dig Bangin' -> Nanette Diaz Barragán; a spurious 'Jarfer' token in the OCR text has no real signer behind it (the rendered image shows exactly 10 signers on that page, matching the 10 printed names, no 11th). Hand-filed SEEC topic: classify() returns no match (opens 'the members of SEEC believe we need to act immediately', the acronym alone, not the spelled-out phrase).",
))

# 20. TP2SJ3BH... Treasury LICBC comment, 3 Oct 2024
ENTRIES.append(dict(
    d="TP2SJ3BHLIHFVW3A4QI3OHYWSODOCQ72", date="2024-10-03",
    authors=[
        (BUDZINSKI, COSIGNER, "plain 'Member of Congress' signer; letter's own opening names the SEEC Climate Jobs Task Force"),
        (DESAULNIER, COSIGNER, ""), (BONAMICI, COSIGNER, ""), (SETH_MAGAZINER, COSIGNER, ""),
    ],
    recipient="Department of the Treasury", rsource="salutation/RE line 'Secretary Yellen' / 'REG-108920-24 Proposed Rule' read from the letter",
    title="On Expanding the Low-Income Communities Bonus Credit Program — to Secretary Janet Yellen, as SEEC Climate Jobs Task Force Members, 3 October 2024",
    topics=["Climate", "Energy", "Inflation Reduction Act", "Jobs", "Regulation", "Taxes", SEEC],
    note="4 members of the SEEC Climate Jobs Task Force to Treasury Secretary Janet Yellen, 3 October 2024, supporting the proposed LICBC Program expansion and urging a union-labor-standards premium in the application process. Dated 3 October 2024 in the letter's own dateline, read directly. Hand-filed SEEC topic: classify() returns no match for 'As members of the Sustainable Energy & Environment Coalition's (SEEC) Climate Jobs Task Force' (the possessive 's breaks the phrase match).",
))

# 21. JJTIDNAG... Trump day-one rollbacks, 21 Jan 2025
ENTRIES.append(dict(
    d="JJTIDNAGBMIZNKPZP7GJBRE77FUDYZHS", date="2025-01-21",
    authors=authors_cochairs() + [
        (BEYER, VICECHAIR, "signature block: 'Rep. Don Beyer / SEEC Vice Chair'; confirmed B001292"),
        (BONAMICI, VICECHAIR, "signature block: 'Rep. Suzanne Bonamici / SEEC Vice Chair'; confirmed B001278"),
        (SEAN_CASTEN, VICECHAIR, "signature block: 'Rep. Sean Casten / SEEC Vice Chair'; confirmed C001117"),
        (LEVIN, VICECHAIR, "signature block: 'Rep. Mike Levin / SEEC Vice Chair'; confirmed L000593"),
        (PINGREE, VICECHAIR, "signature block: 'Rep. Chellie Pingree / SEEC Vice Chair'; confirmed P000597"),
        (HUFFMAN, "ranking_member", "signature block: 'Jared Huffman / House Natural Resources Committee Ranking Member'; confirmed H001068"),
    ],
    recipient="President Donald J. Trump", rsource="addressee 'The Honorable Donald J. Trump, President of the United States of America, The White House' read from the letter",
    title="On Day-One Environmental Rollbacks — to President Trump, as SEEC and House Natural Resources Committee Democratic Leadership, 21 January 2025",
    topics=["Clean Water Act", "Climate", "Endangered Species Act", "Energy", "National Environmental Policy Act", "Pollution", "Water", SEEC, HNR],
    note="SEEC's 9-member leadership plus House Natural Resources Committee Ranking Member Jared Huffman to President Trump, 21 January 2025, condemning day-one executive actions on NEPA/ESA/Clean Water Act review, environmental justice, vehicle emissions, the Paris Agreement, the social cost of carbon, and offshore wind/fossil-fuel leasing. Dated 21 January 2025 in the letter's own dateline, read directly. House Committee on Natural Resources filed as a topic (Huffman's own committee, recipient-is-a-name convention). Hand-filed SEEC topic: classify() returns no match (signature-block titles only; the opening 'the elected leadership of the House Sustainable Energy and Environment Coalition (SEEC) and House Natural Resources Committee Democrats' is broken by the 'and' clause).",
))

# 22. HZ7G2V5G... impoundment freeze, 5 Feb 2025
ENTRIES.append(dict(
    d="HZ7G2V5G62RJCRJ57XNMTU52MHRCCZF4", date="2025-02-05",
    authors=authors_cochairs() + [
        (BEYER, VICECHAIR, "signature block: 'Rep. Don Beyer / SEEC Vice Chair'; confirmed B001292"),
        (BONAMICI, VICECHAIR, "signature block: 'Rep. Suzanne Bonamici / SEEC Vice Chair'; confirmed B001278"),
        (SEAN_CASTEN, VICECHAIR, "signature block: 'Rep. Sean Casten / SEEC Vice Chair'; confirmed C001117"),
        (LEVIN, VICECHAIR, "signature block: 'Rep. Mike Levin / SEEC Vice Chair'; confirmed L000593"),
        (PINGREE, VICECHAIR, "signature block: 'Rep. Chellie Pingree / SEEC Vice Chair'; confirmed P000597"),
    ],
    recipient="President Donald J. Trump", rsource="addressee 'The Honorable Donald J. Trump, President of the United States of America, The White House' read from the letter",
    title="On the Administration's Federal Funding Freeze — to President Trump, as SEEC Leadership, 5 February 2025",
    topics=["Climate", "Courts", "Environmental Protection Agency", "Energy", "Nonprofits", "Public health", "Solar power", SEEC],
    note="SEEC's 8-member leadership to President Trump, 5 February 2025, demanding immediate compliance with federal law and court orders after the administration's multi-agency impoundment of appropriated clean-energy/weatherization/disaster-resilience funds, with a dozen constituent-impact examples (Georgia, Nebraska, Illinois, Indiana, Alaska, Iowa and others). Dated 5 February 2025 in the letter's own dateline, read directly. Hand-filed SEEC topic: classify() returns no match (signature-block titles only; opens 'the leadership of the House Sustainable Energy and Environment Coalition (SEEC), representing our 90+ member caucus').",
))

# 23. VSIFFH2M... endangerment finding, 27 Feb 2025
ENTRIES.append(dict(
    d="VSIFFH2MTBJHPISE46OXXPS4CJTZE7WM", date="2025-02-27",
    authors=authors_cochairs() + [
        (BEYER, VICECHAIR, "signature block: 'Rep. Don Beyer / SEEC Vice Chair'; confirmed B001292"),
        (BONAMICI, VICECHAIR, "signature block: 'Rep. Suzanne Bonamici / SEEC Vice Chair'; confirmed B001278"),
        (SEAN_CASTEN, VICECHAIR, "signature block: 'Rep. Sean Casten / SEEC Vice Chair'; confirmed C001117"),
        (LEVIN, VICECHAIR, "signature block: 'Rep. Mike Levin / SEEC Vice Chair'; confirmed L000593"),
        (PINGREE, VICECHAIR, "signature block: 'Rep. Chellie Pingree / SEEC Vice Chair'; confirmed P000597"),
    ],
    recipient=EPA, rsource="addressee 'The Honorable Lee Zeldin Administrator, U.S. Environmental Protection Agency' read from the letter",
    title="On Preserving the Endangerment Finding — to Administrator Lee Zeldin, as SEEC Leadership, 27 February 2025",
    topics=["Clean Air Act", "Climate", "Environmental Protection Agency", "Energy", "Oil and gas", "Pollution", "Public health", SEEC],
    note="SEEC's 8-member leadership to EPA Administrator Lee Zeldin, 27 February 2025, opposing EPA's reported recommendation to rescind the 2009 Endangerment Finding, citing the Clean Air Act's statutory command and the scientific consensus. Dated 27 February 2025 in the letter's own dateline, read directly. Hand-filed SEEC topic: classify() returns no match (opens 'We write to you as the leadership of the House Sustainable Energy and Environment Coalition (SEEC), representing our 99-member caucus').",
))

# 24. O5S5YP3A... DOI Regulatory Reform RFI, 20 June 2025
ENTRIES.append(dict(
    d="O5S5YP3A4VE4MRU33L44FFIRO2Q3S3H4", date="2025-06-20",
    authors=[
        (MATSUI, TFCHAIR, "signature block: 'Doris Matsui / Member of Congress'; letter's opening names her a SEEC Lands, Waters, and Nature Task Force Co-Chair; confirmed M001163"),
        (BEYER, TFCHAIR, "signature block: 'Donald S. Beyer Jr. / Member of Congress'; letter's opening names him a SEEC Lands, Waters, and Nature Task Force Co-Chair; confirmed B001292"),
        (MAXINE_DEXTER, TFCHAIR, "signature block: 'Maxine Dexter / Member of Congress'; letter's opening names her a SEEC Lands, Waters, and Nature Task Force Co-Chair; confirmed D000635"),
    ],
    recipient=DOI, rsource="addressee 'The Honorable Doug Burgum, Secretary, The Department of the Interior' read from the letter",
    title="On DOI's Regulatory Reform Request for Information — to Secretary Doug Burgum, as SEEC Lands, Waters, and Nature Task Force Co-Chairs, 20 June 2025",
    topics=["Department of Energy", "Energy", "Native Americans", "Oil and gas", "Public lands", "Regulation", "Water", "Wildlife", SEEC],
    note="SEEC Lands, Waters, and Nature Task Force Co-Chairs Matsui, Beyer and Dexter to DOI Secretary Doug Burgum, 20 June 2025, opposing DOI's Regulatory Reform RFI as a one-sided deregulation push disguised as efficiency, defending the APA's notice-and-comment requirements. Dated 20 June 2025 in the letter's own dateline, read directly. A 'DOE' tag() hit traced to genuine Department of Energy references, kept. Hand-filed SEEC topic: classify() returns no match (opens 'the Co-Chairs of the House Sustainable Energy and Environment Coalition (SEEC) Lands, Waters, and Nature Task Force').",
))

# 25. CN44CX2K... HUD/USDA building codes, 6 Aug 2025 (classify() auto-detects SEEC)
ENTRIES.append(dict(
    d="CN44CX2K6B3HGNJ2L3OJOJAK2UGBEZPN", date="2025-08-06",
    authors=[
        (DAVE_MIN, TFCHAIR, "signature block: 'Rep. Dave Min / Co-Chair, SEEC Building Resilient Housing Task Force'; confirmed M001241"),
        (JOHNNY_OLSZEWSKI, TFCHAIR, "signature block: 'Rep. Johnny Olszewski, Jr. / Co-Chair, SEEC Building Resilient Housing Task Force'; confirmed O000176"),
    ],
    recipient=HUD, rsource="addressees 'The Honorable Scott Turner, Secretary, U.S. Department of Housing and Urban Development' and 'The Honorable Brooke Rollins, Secretary, Department of Agriculture' read from the letter",
    rjoint="Department of Housing and Urban Development and Department of Agriculture",
    title="On Upholding 2021 IECC/ASHRAE Building Codes — to Secretaries Scott Turner and Brooke Rollins, as SEEC Building Resilient Housing Task Force Co-Chairs, 6 August 2025",
    topics=["Disasters", "Energy efficiency", "Energy Independence and Security Act", "Department of Housing and Urban Development", "Housing costs", "Department of Agriculture", SEEC],
    note="SEEC Building Resilient Housing Task Force Co-Chairs Min and Olszewski to HUD Secretary Scott Turner and USDA Secretary Brooke Rollins, 6 August 2025, urging the agencies not roll back their 2024 Final Determination adopting the 2021 IECC/ASHRAE 90.1-2019 codes, citing DOE cost-benefit analysis and reduced mortgage-default risk. Dated 6 August 2025 in the letter's own dateline, read directly. SEEC topic filed automatically by caucuses.py's own classify() -- no hand row needed/added.",
))

# 26. X3G6TR7G... Roadless Rule, 9 Sept 2025
ENTRIES.append(dict(
    d="X3G6TR7GZVEG35RRIA3LOVDFR53JAF7U", date="2025-09-09",
    authors=[
        (MATSUI, TFCHAIR, "signature block: 'Doris Matsui / Member of Congress'; letter's opening names her a SEEC Lands, Waters, and Nature Task Force Co-Chair; confirmed M001163"),
        (BEYER, TFCHAIR, "signature block: 'Donald S. Beyer Jr. / Member of Congress'; letter's opening names him a SEEC Lands, Waters, and Nature Task Force Co-Chair; confirmed B001292"),
        (MAXINE_DEXTER, TFCHAIR, "signature block: 'Maxine Dexter / Member of Congress'; letter's opening names her a SEEC Lands, Waters, and Nature Task Force Co-Chair; confirmed D000635"),
    ],
    recipient=USDA, rsource="addressee 'The Honorable Brooke Rollins, Secretary, U.S. Department of Agriculture' read from the letter",
    title="On Opposing Rescission of the 2001 Roadless Rule — to Secretary Brooke Rollins, as SEEC Lands, Waters, and Nature Task Force Co-Chairs, 9 September 2025",
    topics=["Native Americans", "Public lands", "Regulation", "Water", "Wildfires", SEEC],
    note="SEEC Lands, Waters, and Nature Task Force Co-Chairs Matsui, Beyer and Dexter to USDA Secretary Brooke Rollins, 9 September 2025, opposing rescission of the Roadless Area Conservation Rule and urging the same robust public-comment process the 2001 rule itself used. Dated 9 September 2025 in the letter's own dateline, read directly. Hand-filed SEEC topic: classify() returns no match (opens 'the Co-Chairs of the House Sustainable Energy and Environment Coalition (SEEC) Lands, Waters, and Nature Task Force', same phrasing as O5S5YP3A above).",
))

# 27. CGIC3IN5... DOE award terminations, 7 Oct 2025 -- no SEEC claim
ENTRIES.append(dict(
    d="CGIC3IN5IIS7ZCEVP66SY6P6MZCEXIFX", date="2025-10-07",
    authors=[
        (LEVIN, COSIGNER, "plain 'Member of Congress' signer"),
        (SEAN_CASTEN, COSIGNER, ""), (HUFFMAN, COSIGNER, ""), (QUIGLEY, COSIGNER, ""),
        (LATEEFAH_SIMON, COSIGNER, ""), (JOHN_GARAMENDI, COSIGNER, ""), (JOHN_LARSON, COSIGNER, ""),
        (WESLEY_BELL, COSIGNER, ""), (EMILY_RANDALL, COSIGNER, ""), (OCASIO_CORTEZ, COSIGNER, ""),
        (ROBERT_GARCIA, COSIGNER, ""), (LAMONICA_MCIVER, COSIGNER, ""), (JOYCE_BEATTY, COSIGNER, ""),
        (TAKANO, COSIGNER, ""), (NELLIE_POU, COSIGNER, ""), (TOKUDA, COSIGNER, ""),
        (RO_KHANNA, COSIGNER, ""), (BECCA_BALINT, COSIGNER, ""), (DELIA_RAMIREZ, COSIGNER, ""),
        (DEREK_TRAN, COSIGNER, ""), (BROWNLEY, COSIGNER, ""), (SARAH_ELFRETH, COSIGNER, ""),
        (JUDY_CHU, COSIGNER, ""), (WATSON_COLEMAN, COSIGNER, ""), (JASON_CROW, COSIGNER, ""),
        (JONATHAN_JACKSON, COSIGNER, ""), (STANSBURY, COSIGNER, ""), (SARA_JACOBS, COSIGNER, ""),
        (APRIL_MCCLAIN_DELANEY, COSIGNER, ""), (JIM_COSTA, COSIGNER, ""), (MULLIN, COSIGNER, ""),
        (NORTON, COSIGNER, ""), (JOSH_HARDER, COSIGNER, ""), (DAVE_MIN, COSIGNER, ""),
        (JIM_HIMES, COSIGNER, ""), (MAXINE_DEXTER, COSIGNER, ""), (HERBERT_CONAWAY, COSIGNER, ""),
        (BUDZINSKI, COSIGNER, ""), (CARBAJAL, COSIGNER, ""), (LAURA_FRIEDMAN, COSIGNER, ""),
        (MCCLELLAN, COSIGNER, ""), (DESAULNIER, COSIGNER, ""), (LORI_TRAHAN, COSIGNER, ""),
        (HOULAHAN, COSIGNER, ""), (SETH_MAGAZINER, COSIGNER, ""), (YASSAMIN_ANSARI, COSIGNER, ""),
        (ANDREA_SALINAS, COSIGNER, ""),
    ],
    recipient=DOE, rsource="addressee 'The Honorable Chris Wright, Secretary, Department of Energy' read from the letter",
    title="On DOE's Termination of 223 Clean Energy Awards — to Secretary Chris Wright, 7 October 2025",
    topics=["China", "Cost of living", "Department of Energy", "Electric grid", "Inflation", "Jobs", "Supply chains"],
    note="46 members to DOE Secretary Chris Wright, 7 October 2025, condemning DOE's termination of 321 financial awards for 223 clean-energy/grid-resilience projects as politically targeted, demanding reinstatement and documentation by 14 October 2025. Dated 7 October 2025 in the letter's own dateline, read directly. No SEEC topic filed: although several signers (Levin, Casten, Huffman, Quigley) are SEEC officers on other letters, here they sign as plain 'Member of Congress' with no institutional SEEC claim in the text.",
))

# 28. O53R4M7N... GHGRP, 7 Nov 2025
ENTRIES.append(dict(
    d="O53R4M7N4RIT3FHEQHZ2NJJ2LISCGJRA", date="2025-11-07",
    authors=[
        (SEAN_CASTEN, VICECHAIR, "signature block: 'Rep. Sean Casten / SEEC Vice Chair'; confirmed C001117"),
        (MATSUI, COCHAIR, "signature block: 'Rep. Doris Matsui / SEEC Co-Chair'; confirmed M001163"),
        (QUIGLEY, COCHAIR, "signature block: 'Rep. Mike Quigley / SEEC Co-Chair'; confirmed Q000023"),
        (TONKO, COCHAIR, "signature block: 'Rep. Paul Tonko / SEEC Co-Chair'; confirmed T000469"),
        (BEYER, VICECHAIR, "signature block: 'Rep. Don Beyer / SEEC Vice Chair'; confirmed B001292"),
        (BONAMICI, VICECHAIR, "signature block: 'Rep. Suzanne Bonamici / SEEC Vice Chair'; confirmed B001278"),
        (LEVIN, VICECHAIR, "signature block: 'Rep. Mike Levin / SEEC Vice Chair'; confirmed L000593"),
        (PINGREE, VICECHAIR, "signature block: 'Rep. Chellie Pingree / SEEC Vice Chair'; confirmed P000597"),
    ],
    recipient=EPA, rsource="addressee 'The Honorable Lee Zeldin, Administrator, U.S. Environmental Protection Agency' read from the letter",
    title="On Ending the Greenhouse Gas Reporting Program — to Administrator Lee Zeldin, as SEEC Leadership, 7 November 2025",
    topics=["Appropriations", "Climate", "Consolidated Appropriations Act", "Environmental Protection Agency", "Investing", "Taxes", SEEC],
    note="SEEC's 8-member leadership to EPA Administrator Lee Zeldin, 7 November 2025, opposing EPA's proposed termination of the Greenhouse Gas Reporting Program as unlawful and part of a broader pattern of federal climate-data suppression, citing its role in energy-tax-credit verification and U.S. manufacturing competitiveness against CBAMs. Dated 7 November 2025 in the letter's own dateline, read directly. Hand-filed SEEC topic: classify() returns no match (signature-block titles only).",
))

# 29. HEJM2GPDJ... Louisiana endangerment finding, 3 Sept 2025 -- no SEEC claim
ENTRIES.append(dict(
    d="HEJM2GPDJNAC47QIAJJN7CC3CGSF3BU3", date="2025-09-03",
    authors=[
        (TROY_CARTER, COSIGNER, "plain 'Member of Congress' signer"),
        (CLEO_FIELDS, COSIGNER, ""),
    ],
    recipient=EPA, rsource="addressee 'The Honorable Lee Zeldin, Administrator, U.S. Environmental Protection Agency' read from the letter",
    title="On Preserving the Endangerment Finding — to Administrator Lee Zeldin, from the Louisiana Delegation, 3 September 2025",
    topics=["Climate", "Disasters", "Environmental Protection Agency", "Federal Emergency Management Agency", "Hurricanes", "Public health", "Wildfires"],
    note="Louisiana Representatives Carter and Fields to EPA Administrator Lee Zeldin, 3 September 2025, opposing rescission of the 2009 Endangerment Finding, citing Louisiana's Hurricane Katrina/Rita history and 2024's $29.8 billion in extreme-weather damages. Dated 3 September 2025 in the letter's own dateline, read directly. No SEEC topic filed: no institutional SEEC claim in the text (one of several SEEC-hosted state-delegation letters on this topic; see also 637HIJZV4M6A32OTFVN53GZKIBXQISCL and RGCMGF6SDC5PNOP22VO467E3PS5DLP6J below).",
))

# 30. RGCMGF6S... Nevada endangerment finding, 19 Sept 2025 -- no SEEC claim
ENTRIES.append(dict(
    d="RGCMGF6SDC5PNOP22VO467E3PS5DLP6J", date="2025-09-19",
    authors=[
        (TITUS, COSIGNER, "plain 'Member of Congress' signer"),
    ],
    recipient=EPA, rsource="addressee 'The Honorable Lee M. Zeldin, Administrator, Environmental Protection Agency' read from the letter",
    title="On Preserving the Endangerment Finding — to Administrator Lee Zeldin, from Representative Dina Titus, 19 September 2025",
    topics=["Climate", "Disasters", "Environmental Protection Agency", "Hurricanes", "People with disabilities", "Wildfires"],
    note="Representative Dina Titus to EPA Administrator Lee Zeldin, 19 September 2025, opposing rescission of the 2009 Endangerment Finding, citing Southern Nevada's 526 heat-related deaths in 2024 and Lake Mead's megadrought. Dated 19 September 2025 in the letter's own dateline, read directly. No SEEC topic filed: no institutional SEEC claim in the text (same state-delegation-letter campaign as HEJM2GPDJ and 637HIJZV above/below).",
))

# 31. 637HIJZV... Rhode Island endangerment finding, 17 Sept 2025 -- no SEEC claim
ENTRIES.append(dict(
    d="637HIJZV4M6A32OTFVN53GZKIBXQISCL", date="2025-09-17",
    authors=[
        (AMO, COSIGNER, "plain 'Member of Congress' signer"),
        (WHITEHOUSE, SENCOSIGNER, "plain 'United States Senator' signer"),
        (JACK_REED, SENCOSIGNER, ""),
        (SETH_MAGAZINER, COSIGNER, ""),
    ],
    recipient=EPA, rsource="addressee 'The Honorable Lee Zeldin, Administrator, Environmental Protection Agency' read from the letter",
    title="On Preserving the Endangerment Finding — to Administrator Lee Zeldin, from the Rhode Island Delegation, 17 September 2025",
    topics=["Climate", "Disasters", "Environmental Protection Agency", "Flooding", "Hurricanes", "Pollution", "Public health", "Wildfires"],
    note="Rhode Island's full Congressional delegation (Representatives Amo and Magaziner, Senators Whitehouse and Reed) to EPA Administrator Lee Zeldin, 17 September 2025, opposing rescission of the 2009 Endangerment Finding, citing up to $500 million in Rhode Island extreme-weather costs over five years and Hurricane Ida's $84.6 billion in damages. Dated 17 September 2025 in the letter's own dateline, read directly. No SEEC topic filed: no institutional SEEC claim in the text (same state-delegation-letter campaign as HEJM2GPDJ and RGCMGF6S above).",
))

# 32. ABBQQQODTQ... 179D/45L tax credits, 29 June 2026
ENTRIES.append(dict(
    d="ABBQQQODTQWRZ7VRE45OLWWW3JRM5PE7", date="2026-06-29",
    authors=[
        (DAVE_MIN, TFCHAIR, "signature block: 'Rep. Dave Min / Co-Chair, SEEC Building Resilient Housing Task Force'; confirmed M001241"),
        (JOHNNY_OLSZEWSKI, TFCHAIR, "signature block: 'Rep. Johnny Olszewski, Jr. / Co-Chair, SEEC Building Resilient Housing Task Force'; confirmed O000176"),
    ],
    recipient=HWM, rsource="addressees 'The Honorable Jason Smith, Chairman' and 'The Honorable Richard Neal, Ranking Member, House Committee on Ways and Means' read from the letter",
    title="On Extending the 179D and 45L Energy-Efficiency Tax Credits — to Chairman Jason Smith and Ranking Member Richard Neal, as SEEC Building Resilient Housing Task Force Co-Chairs, 29 June 2026",
    topics=["Affordability", "Energy efficiency", "Housing", "Inflation", "Jobs", "Taxes", "Transportation", SEEC],
    note="SEEC Building Resilient Housing Task Force Co-Chairs Min and Olszewski to Ways and Means Chairman Jason Smith and Ranking Member Richard Neal, 29 June 2026, urging extension of the 179D/45L tax incentives past their 30 June 2026 OBBBA-driven sunset, citing 18% residential electricity-price growth since January 2025. Dated 29 June 2026 in the letter's own dateline, read directly. Hand-filed SEEC topic: classify() returns no match (opens 'As leaders of the House Sustainable Energy and Environment Coalition (SEEC) Building Resilient Housing Task Force', the same task force CN44CX2K above DID auto-match under slightly different phrasing).",
))

# --- discard: a press clip, not a letter ---
DISCARDS = [
    dict(d="VAQ3UPMKZNNVGFSA7E4KJRAGJKJI2N5H",
         title="Group of House Democrats Prepping Letter on Climate Priorities as Leadership Considers Future Pandemic Relief (SEEC In the News clip)",
         reason="web page: SEEC's own 'In the News' press-clip reposting of a 20 May 2020 Morning Consult article about a letter in preparation, with no addressee or signer of its own (test 1)",
         wayback_url="https://web.archive.org/web/20230501144013/https://seec.house.gov/media/in-the-news/group-house-democrats-prepping-letter-climate-priorities-leadership-considers"),
]

# --- held: duplicate copies of a letter this batch files under another digest ---
HELD_ROWS = [
    dict(d="NE2WO6LTGUYMK7XUEMA646WL67S55MBW",
         title="'22.11.18 Bicameral international climate letter' (truncated capture)",
         hold_reason="duplicate copy, not filed separately",
         note="Wayback's own response headers confirm genuine server-side truncation ('warning: wayback content truncated by \"length\"'; x-archive-orig-x-crawler-content-length: 1684192, content-length served: 1048576) -- qpdf and mutool both fail to recover a pages tree from the truncated bytes (\"root of pages tree has no /Kids array\"; \"cannot find startxref\"). The same letter (same filename, same date) is filed in full as JJU4GSFWIVSKJ6ALLB3Q52F5K2JMCOKD, fetched from a later, uncorrupted capture.",
         pr="", decided="11 December 2026", posted_by="Sustainable Energy & Environment Coalition",
         wayback_url="https://web.archive.org/web/20230324181058id_/https://seec.house.gov/sites/sustainableenergyandenvironmentcoalitioncaucus.house.gov/files/22.11.18%20Bicameral%20international%20climate%20letter.pdf",
         author="", recipient=""),
    dict(d="CRUP5Z4K2CUQWV3NDKY7L4WJOTEBC5O2",
         title="'Castor-Levin ... Letter Supporting EPA Power Plant Rule' (compressed re-upload)",
         hold_reason="duplicate copy, not filed separately",
         note="Byte-for-byte identical text (confirmed word for word) to KWBRYWWUXTRFSECIB5MIRTNA5V4TML5L, the 31 July 2023 EPA power-plant letter this batch files -- a '-compressed' re-upload at a later URL path (evo-media-document), same 45 signers, same date. Filed once under the earlier capture's digest; this one held, not re-filed.",
         pr="", decided="11 December 2026", posted_by="Sustainable Energy & Environment Coalition",
         wayback_url="https://web.archive.org/web/20240501225645id_/https://seec.house.gov/sites/evo-subsites/seec.house.gov/files/evo-media-document/castor-levin-support-clean-air-join-letter-supporting-epa-power-plant-rule-compressed.pdf",
         author="", recipient=""),
]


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

    recipients_rows = []
    for e in live:
        recipient = e.get("rjoint") or e["recipient"]
        recipients_rows.append((e["d"], recipient, e["rsource"], e.get("capacity", "")))

    titles_rows = [(e["d"], e["title"], SRC) for e in live]

    topics_rows = [(e["d"], ";".join(e["topics"]), e["note"]) for e in live]

    reviewed_rows = []
    for e in live:
        filing = "needs review" if e.get("needs_review") else "yes"
        reviewed_rows.append((e["d"], "2026-12-11", "yes", "yes", "yes", filing, e["note"], ""))

    discard_rows = [
        (d["d"], d["title"], d["reason"], "", "2026-12-11", "Sustainable Energy & Environment Coalition", d["wayback_url"], "", "")
        for d in DISCARDS
    ]

    held_rows = [
        (h["d"], h["title"], h["hold_reason"], h["note"], h["pr"], h["decided"], h["posted_by"],
         h["wayback_url"], h["author"], h["recipient"])
        for h in HELD_ROWS
    ]

    append_csv(VOCAB / "letter-authors.csv", authors_rows)
    append_csv(VOCAB / "letter-dates.csv", dates_rows)
    append_csv(VOCAB / "letter-recipients.csv", recipients_rows)
    append_csv(VOCAB / "letter-titles.csv", titles_rows)
    append_csv(VOCAB / "letter-topics.csv", topics_rows)
    append_csv(VOCAB / "letters-reviewed.csv", reviewed_rows)
    append_csv(DISCARD, discard_rows)
    append_csv(HELD, held_rows)

    print(f"filed {len(live)} letters; {len(DISCARDS)} discarded; {len(HELD_ROWS)} held as duplicates; "
          f"{sum(len(e.get('authors', [])) for e in live)} author rows")


if __name__ == "__main__":
    main()
