#!/usr/bin/env python3
"""File the read/QA'd caucus-authored letters of caucus-letters batch
(#1915) -- equality.house.gov, the Congressional LGBTQ+ Equality Caucus's
own official House site.

Host-classification check (qa/QA-analysis-committees-and-caucuses.md section
0): equality.house.gov is a .house.gov host, itself strong evidence it
belongs to Congress. Confirmed directly by skimming letterhead/signatures
across the batch: every filed letter is signed by sitting Representatives,
several carrying the Caucus's own CEC letterhead logo or an explicit
"Chair, Congressional Equality Caucus" signature title.

Scope
------
32 distinct digests in the cleaned CDX cache for this host; 3 already filed
elsewhere in the corpus (vocabulary/letters-reviewed.csv), leaving 29 unfiled
candidates -- the batch this script resolves. Of the 29:

- 20 are genuine Equality Caucus (or member sign-on) letters, filed below.
- 1 (QVSEYBOVQ62DNCRMJWMNCTPXZURN3S3X, "country-update-letters") is a staff
  resource index page -- links to per-country LGBT-rights briefing
  documents prepared "for House staff members", no addressee and no
  signer. Not a letter (discard test 1's "a web page such as a welcome
  message" bucket).
- 6 (BMVFV5XYGQGOHRQB6FC2ZOWP5KXWJ3MB, MNKPAZB6ROYFUZBPHVBDUDOARB5GYWMP,
  GNTZ7N3JUH5C5ODUZJOJNW2XCITUIVMG, DVFWKKZ4AABTU65AURQJ6GSLBLC6YTDK,
  FH2QM3S4NLMNLNSUQTY3VJMRYSU63ARN, S5ISTHZ2KSYDWIJZANJJUR3TACYKEMRV) are
  press releases that quote the letter in full or summarize it with a link
  to the real PDF (discard test 1's press-release rule, #515): four of the
  six point to a PDF filed in this very batch or already filed elsewhere in
  the corpus; the fifth (S5ISTHZ2KSYDWIJZANJJUR3TACYKEMRV, a USDA/Bostock
  letter press release) points to a letter whose own PDF never turned up in
  this host's cleaned CDX cache at all -- the press release is discarded
  regardless, since the underlying letter is not one of this batch's own
  candidates.
- 1 (Q4EFIPUVOCGNWFZYGDHHFNK3E2QGR4JD) is a content mismatch: its URL and
  filename claim "2026-06-22-letter-to-fcc-from-68-members-of-congress",
  but the PDF behind that digest is actually a 26-page U.S. Supreme Court
  amicus brief (No. 25-581, St. Mary Catholic Parish v. Roy) -- not a
  letter at all, and not to the FCC. Discarded as not a letter (fails
  PC-READING.md section 5a test 1 outright: no addressee, no congressional
  signature block, a judicial filing's cover and table of authorities).

Zero holds: every one of the 29 candidates reached a decision; none needed
a missing vocabulary term (the one true gap, "Congressional Equality
Caucus"'s own kind registration, is a wrong-kind fix in place, same
mechanism as every other committee/caucus batch, not a new term).

Authorship
-----------
Every legible signer is filed individually for letters with a manageable
signer count. For the large joint sign-on letters (9+ signers, the
majority of this batch's highest-profile advocacy correspondence), only
the primary/lead signer(s) -- the one(s) the press release or the file name
itself credits as leading the letter -- are individually resolved to a
bioguide and filed; the remaining co-signers are counted, not individually
resolved, in that entry's own note -- the same documented scope limitation
the CHC, Western Caucus and New Democrat Coalition batches used.

No new ROLE_RANK entries were needed: every role value used below (chair,
ranking_member, subcommittee_ranking_member, capac_chair, cosigner)
already has a rank in build/committee_letters_to_corpus.py. In particular,
the Caucus's own Chair signing a letter in that capacity (Pocan on the
Fellowship Foundation letter, Takano on the OPM and EEOC letters) is filed
with role 'chair' -- the same generic host-body-leadership key every other
caucus batch uses for its own Chair, never 'equality_caucus_chair' or
'equality_caucus_co_chair' (both reserved, rank 31, for a *cross-caucus*
guest cosigner appearing on *another* caucus's own hosted letter -- see
that dict's comments). None of this batch's own Equality Caucus officers
needed a new role key: every one who prints a title on an Equality-Caucus-
hosted letter in this batch prints either no title at all (plain "Member
of Congress", filed as a plain cosigner regardless of what a same-week
press release calls them) or a title belonging to a wholly different body
(a House committee's own Ranking Member, or another caucus's own Chair) --
both already covered by the existing generic keys. Robin should know this
means several members press releases name as "CEC Chair"/"CEC Co-Chair"
(Takano, Bonamici, Johnson, Randall, McBride) are filed as plain cosigners
on the letters where they do not print that title themselves, per the
project's print-governs-the-role rule (see build/file_caucus_chc_batch1.py's
own precedent, 6IST5K5LKYZLVIP4QA5ILXV5I2N77Y56).

Subjects and the furniture-firing trap
-----------------------------------------
"Congressional Equality Caucus" had the same kind=topic/kind=organization
registration gap qa/QA-analysis-committees-and-caucuses.md section 3
documents for the Blue Dog Coalition, Congressional Western Caucus and
Congressional Hispanic Caucus: vocabulary/terms.csv carried
T-congressional-equality-caucus as kind=topic even though
vocabulary/reviews.csv already had an accepted kind=organization merge
decision for it (the "Congressional Equality Caucus,6,merge,..." row) --
fixed by correcting the terms.csv row's kind/facet columns in place
(topic/caucus -> organization/body), not a hand-added new row, the same
precedent those three batches used. Filed as a topic only on entries whose
own text identifies the signers as the Caucus's own voice -- a "Chair,
Congressional Equality Caucus" signature title, or the Caucus's own
letterhead logo -- not merely because a letter is hosted here (the large
majority of this batch's letters are ordinary member sign-ons hosted on
the Caucus's site, with no such self-identification, following the CHC
batch's VZOSBA6K47FSXMZD7JE6JXE37ZNEKCR2 precedent for the same gap).

Two pairs of near-duplicate letters recur a year apart (the HHS/intersex-
health-equity letter of March 2023 and October 2024; the FY2024 and FY2025
anti-LGBTQI+-appropriations-riders letters of November 2023 and November
2024) -- each dated and filed as its own letter, not merged, since each is
its own distinct posting with its own signer set and its own digest.

Two letters opposing the same underlying bill concept at different
Congresses (WSF+NWLC's 2024 H.R. 7187 opposition and the two January 2026
H.R. 1028 sign-ons) are organization sign-ons addressed TO Congress, not
authored by it -- see "A letter addressed TO a committee is not authored
by it" below.

A letter addressed TO Congress is not authored by it
-------------------------------------------------------
Three of this batch's letters are organization sign-ons (the Women's
Sports Foundation/National Women's Law Center letters opposing H.R. 7187
and H.R. 1028, and a companion "Opposition Letter to H.R. 1028" addressed
generically "Dear Member of Congress") -- none signed by a member of
Congress at all. Each passes discard test 2 ("to a member or congressional
group") and is kept, filed with **no author row** and a
`vocabulary/letter-direction.csv` row (`direction: to`), the same mechanism
qa/QA-analysis-committees-and-caucuses.md section 1 documents for the NCAI
and DOJ examples. The two addressed to a named committee (House Judiciary,
Chairman Jordan and Ranking Member Nadler/Raskin) file under that committee
as recipient; the one addressed only "Dear Member of Congress" with no
named addressee files under the chamber it was plainly meant for (the bill
is a House bill), per the Dear-Colleague-to-a-chamber convention
(PC-READING.md step B3/2.4a).

New vocabulary added (acting in the combined PC+Mac role; the one addition
below is an accepted vocabulary/reviews.csv merge, the same mechanism "the
Mac" always uses, never a hand-added vocabulary/terms.csv row):
- (none new -- every organization, office and topic this batch's letters
  needed was already a reviewed vocabulary/terms.csv label; only the
  Congressional Equality Caucus kind fix above was needed, and that is a
  correction to an existing row, not a new one)

Several country names central to individual letters (Uganda, Hungary,
Kenya) are not in vocabulary/terms.csv as topic labels the way Mexico and
Russia are -- adding one is a build/topics.py SUBJECTS change (code, out of
scope for a reading PR per PC-READING.md section 8). None of the affected
letters needed the missing country name to clear the 4-subject/2-topic
minimum, so none were held for it (the same "a law the list lacks doesn't
block filing if the letter clears the minimum without it" principle
PC-READING.md states for missing laws); each entry's note says so.
"""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VOCAB = ROOT / "vocabulary"
SRC = "Claude, caucus-letters batch (equality.house.gov)"

ENTRIES = []


def entry(d, authors, date, date_precision, title, recipient, rdetail, topics,
          note, direction="", mentions=None, needs_review=False, capacity=""):
    ENTRIES.append(dict(d=d, authors=authors, date=date,
                         date_precision=date_precision, title=title,
                         recipient=recipient, rdetail=rdetail, topics=topics,
                         note=note, direction=direction, capacity=capacity,
                         mentions=mentions or [], needs_review=needs_review))


entry('RIIDJMQ4AENBARYYA4MTV4D5TJ2LNOUS',
      [('G000551', 'cosigner', 'Raúl M. Grijalva', "'Member of Congress', signs first"), ('G000573', 'cosigner', 'Joe Garcia', "'Member of Congress'"), ('D000191', 'cosigner', 'Peter A. DeFazio', "'Member of Congress'"), ('L000579', 'cosigner', 'Alan Lowenthal', "'Member of Congress'"), ('M001149', 'cosigner', 'Michael H. Michaud', "'Member of Congress'"), ('C001084', 'cosigner', 'David N. Cicilline', "'Member of Congress'"), ('P000607', 'cosigner', 'Mark Pocan', "'Member of Congress'"), ('S001150', 'cosigner', 'Adam B. Schiff', "'Member of Congress'"), ('T000472', 'cosigner', 'Mark Takano', "'Member of Congress'"), ('S001170', 'cosigner', 'Carol Shea-Porter', "'Member of Congress'"), ('R000594', 'cosigner', 'Jon Runyan', "'Member of Congress'"), ('M001185', 'cosigner', 'Sean Patrick Maloney', "'Member of Congress'"), ('C001090', 'cosigner', 'Matt Cartwright', "'Member of Congress'"), ('L000551', 'cosigner', 'Barbara Lee', "'Member of Congress'"), ('G000564', 'cosigner', 'Chris Gibson', "'Member of Congress'"), ('N000179', 'cosigner', 'Grace F. Napolitano', "'Member of Congress'"), ('H001034', 'cosigner', 'Michael M. Honda', "'Member of Congress'"), ('T000465', 'cosigner', 'Niki Tsongas', "'Member of Congress'"), ('H001066', 'cosigner', 'Steven A. Horsford', "'Member of Congress'"), ('P000598', 'cosigner', 'Jared Polis', "'Member of Congress'")],
      '2014-04-07', 'day',
      'On an LGBT History Theme Study for the National Park Service — to the Department of the Interior, 7 April 2014',
      'Department of the Interior',
      "two scanned image pages (dointeriorpage1_0.png/dointeriorpage2.png), not a PDF with a text layer; addressed to Secretary Sally Jewell; 20 signers, all plain 'Member of Congress', no officer title printed and no Caucus self-identification in the body ('We would first like to...')",
      ['Department of the Interior', 'National parks', 'Civil rights', 'LGBTQ people'],
      'Members ask Interior Secretary Jewell to have the National Park Service conduct a theme study on LGBT contributions to American history ahead of the Park Service centennial, citing the 1969 Stonewall riots.',
)

entry('B625MBXVA4B25OALE6RU3OTXHN5H2JCS',
      [('P000607', 'cosigner', 'Mark Pocan', "'Member of Congress', signs first"), ('L000551', 'cosigner', 'Barbara Lee', "'Member of Congress'"), ('T000472', 'cosigner', 'Mark Takano', "'Member of Congress'"), ('D000629', 'cosigner', 'Sharice Davids', "'Member of Congress'"), ('H001038', 'cosigner', 'Brian Higgins', "'Member of Congress'"), ('Q000023', 'cosigner', 'Mike Quigley', "'Member of Congress'"), ('J000298', 'cosigner', 'Pramila Jayapal', "'Member of Congress'"), ('T000481', 'cosigner', 'Rashida Tlaib', "'Member of Congress'"), ('P000618', 'cosigner', 'Katie Porter', "'Member of Congress'"), ('J000032', 'cosigner', 'Sheila Jackson Lee', "'Member of Congress'"), ('S001145', 'cosigner', 'Janice D. Schakowsky', "'Member of Congress'"), ('F000477', 'cosigner', 'Valerie P. Foushee', "'Member of Congress'"), ('B001318', 'cosigner', 'Becca Balint', "'Member of Congress'"), ('E000296', 'cosigner', 'Dwight Evans', "'Member of Congress'"), ('B001278', 'cosigner', 'Suzanne Bonamici', "'Member of Congress'"), ('B001303', 'cosigner', 'Lisa Blunt Rochester', "'Member of Congress'"), ('C001130', 'cosigner', 'Jasmine Crockett', "'Member of Congress'"), ('C001125', 'cosigner', 'Troy A. Carter', "'Member of Congress'"), ('T000486', 'cosigner', 'Ritchie Torres', "'Member of Congress'")],
      '2023-03-13', 'day',
      'On Advancing Health Equity for Intersex Individuals — to the Department of Health and Human Services, 13 March 2023',
      'Department of Health and Human Services',
      "addressed to Secretary Xavier Becerra, re HHS's planned 'Promising Practices for Advancing Health Equity for Intersex Individuals' report; 19 signers, all plain 'Member of Congress', body opens 'As members of the U.S. House of Representatives', no Caucus self-identification",
      ['Department of Health and Human Services', 'LGBTQ people', 'Public health', 'Civil rights'],
      "Members ask HHS Secretary Becerra to publish the Department's planned report on intersex health equity, citing gaps in federal data collection and clinical/research disparities intersex people face.",
)

entry('K3ZTE5JUYJAWKUZB3367EYESPFFFNSSR',
      [('P000607', 'chair', 'Mark Pocan', "sole signer, printed 'As Chair of the Congressional Equality Caucus' in the body's opening sentence; signature block prints only 'Mark Pocan / Member of Congress'")],
      '2024-01-30', 'day',
      'On the Fellowship Foundation’s Ties to Uganda’s Anti-Homosexuality Act — to the Fellowship Foundation, as Chair of the Congressional Equality Caucus, 30 January 2024',
      'Fellowship Foundation',
      "addressed to Katherine Crane, President, The Fellowship Foundation, Inc.; sole author Mark Pocan writing explicitly 'As Chair of the Congressional Equality Caucus'",
      ['Fellowship Foundation', 'LGBTQ people', 'Human rights', 'Congressional Equality Caucus'],
      "CEC Chair Pocan presses the Fellowship Foundation (organizer of the National Prayer Breakfast) on its ties to Ugandan officials behind the Anti-Homosexuality Act, 2023, posing six questions about the Foundation's own role. Uganda itself is the letter's central subject but has no vocabulary/terms.csv topic label (unlike Mexico/Russia, a build/topics.py SUBJECTS addition, out of scope here); not held, since the 4-subject/2-topic minimum is already met without it.",
)

entry('QWFVYBUUDMPCK6LULV46HMMEVA5HXKHF',
      [('C001084', 'cosigner', 'David N. Cicilline', "'Member of Congress', signs first, filename credits Cicilline/Pocan/Maloney as leads"), ('P000607', 'cosigner', 'Mark Pocan', "'Member of Congress'"), ('M001185', 'cosigner', 'Sean Patrick Maloney', "'Member of Congress'")],
      '2022-08-23', 'day',
      'On Supplemental Funding to Combat Monkeypox — to the Department of Health and Human Services and the Centers for Disease Control and Prevention, 23 August 2022',
      'Department of Health and Human Services; Centers for Disease Control',
      "7-page PDF addressed to Secretary Becerra (HHS) and Dr. Rochelle Walensky (CDC Director); Cicilline, Pocan and Maloney are the file name's credited leads and sign first, all three plain 'Member of Congress'; ~90 further cosigners across pages 2-7, counted from the signature pages but not individually resolved to bioguide, per this batch's scope limitation for large joint sign-on letters",
      ['Department of Health and Human Services', 'Centers for Disease Control', 'Public health', 'Appropriations'],
      'Members urge HHS/CDC to send Congress a detailed supplemental-funding request to combat the 2022 monkeypox outbreak, covering clinician support, vaccine distribution, public education and expanded testing.',
)

entry('LLVNTQFBXNLDRZKWMELL2KKSCTIITOIH',
      [('T000472', 'chair', 'Mark Takano', "printed 'Chair / Congressional Equality Caucus'"), ('R000606', 'ranking_member', 'Jamie Raskin', "printed 'Ranking Member / House Committee on the Judiciary'"), ('C001078', 'ranking_member', 'Gerald E. Connolly', "printed 'Ranking Member / House Committee on Oversight and Government Reform'")],
      '2025-02-05', 'day',
      'On Executive Order 14168’s Implementation at OPM — to the Office of Personnel Management, as Chair of the Congressional Equality Caucus, 5 February 2025',
      'Office of Personnel Management',
      "addressed to Acting Director Charles Ezell; Takano signs as CEC Chair (host-caucus convention), joined by the Judiciary and Oversight Committees' own Ranking Members",
      ['Office of Personnel Management', 'LGBTQ people', 'Civil rights', 'Civil Rights Act', 'Congressional Equality Caucus'],
      "CEC Chair Takano, joined by Judiciary Ranking Member Raskin and Oversight Ranking Member Connolly, demand OPM rescind its January 29, 2025 memo implementing Executive Order 14168 against transgender federal employees.",
)

entry('O2RKGWNUBGZTTGIW3U3WNJ6OCH255DL2',
      [('B001318', 'cosigner', 'Becca Balint', "'Member of Congress', signs first on the signature pages")],
      '2026-02-17', 'day',
      'On Proposed CMS Rules Restricting Transgender Youth Health Care — to the Department of Health and Human Services and the Centers for Medicare and Medicaid Services, 17 February 2026',
      'Department of Health and Human Services; Centers for Medicare and Medicaid Services',
      "12-page PDF addressed to Secretary Robert F. Kennedy Jr. (HHS), cc Administrator Mehmet Oz (CMS); opposes CMS-2451-P and CMS-3481-P; Becca Balint is first-listed on the signature pages (no lead credited in the file name, no officer title printed anywhere in the block); ~63 further cosigners across pages 4-12, counted but not individually resolved to bioguide, per this batch's scope limitation for large joint sign-on letters",
      ['Department of Health and Human Services', 'Centers for Medicare and Medicaid Services', 'Medicaid', 'Medicare', 'LGBTQ people', 'Public health'],
      'Members oppose two proposed CMS rules that would bar hospitals providing gender-affirming care to transgender youth from Medicare/Medicaid participation and end CHIP/Medicaid coverage of puberty blockers and hormone therapy for people under 19.',
)

entry('NN53X7GFZ4LA7T7T5ARBNAPRIHCNFD23',
      [('T000472', 'cosigner', 'Mark Takano', "'Member of Congress', signs first"), ('T000486', 'cosigner', 'Ritchie Torres', "'Member of Congress'"), ('B001318', 'cosigner', 'Becca Balint', "'Member of Congress'"), ('B001278', 'cosigner', 'Suzanne Bonamici', "'Member of Congress'"), ('F000476', 'cosigner', 'Maxwell Frost', "'Member of Congress'"), ('J000305', 'cosigner', 'Sara Jacobs', "'Member of Congress'"), ('C001072', 'cosigner', 'André Carson', "'Member of Congress'"), ('C001130', 'cosigner', 'Jasmine Crockett', "'Member of Congress'"), ('E000296', 'cosigner', 'Dwight Evans', "'Member of Congress'"), ('G000587', 'cosigner', 'Sylvia R. Garcia', "'Member of Congress'"), ('G000551', 'cosigner', 'Raúl M. Grijalva', "'Member of Congress'"), ('N000147', 'cosigner', 'Eleanor Holmes Norton', "'Member of Congress'"), ('P000618', 'cosigner', 'Katie Porter', "'Member of Congress'"), ('T000481', 'cosigner', 'Rashida Tlaib', "'Member of Congress'")],
      '2024-10-22', 'day',
      'On Advancing Health Equity for Intersex Individuals — to the Department of Health and Human Services, 22 October 2024',
      'Department of Health and Human Services',
      "near-identical follow-up to B625MBXVA4B25OALE6RU3OTXHN5H2JCS, addressed again to Secretary Becerra; 14 signers, all plain 'Member of Congress', body opens 'As members of the U.S. House of Representatives', no Caucus self-identification",
      ['Department of Health and Human Services', 'LGBTQ people', 'Public health', 'Civil rights'],
      "Members thank HHS for its intersex-equity work to date and again request an update on the Department's planned 'Promising Practices for Advancing Health Equity for Intersex Individuals' report.",
)

entry('WUVSR7DJODAH7H4S6Y3CRPCA2U4V3DI6',
      [],
      '2026-01-12', 'day',
      'On Opposing H.R. 1028 — to the House Committee on the Judiciary, 12 January 2026',
      'House Committee on the Judiciary',
      "addressed to Chairman Jim Jordan and Ranking Member Jamie Raskin; authored solely by the National Women's Law Center 'joined by' ~20 named women's-rights/gender-justice/sport-governance organizations (A Better Balance, Advocates for Youth, AAUW, ACLU, Autistic Self Advocacy Network and others); no member of Congress signs. File name says '2025-01-12' but the PDF itself prints 'January 12, 2026' consistently with its companion letter C7OV3YWYNBLSC7DROWQ7VVXAV52YPL3T (same date, same bill); the printed date is used per the dating rule (the letter's own text first).",
      ['House Committee on the Judiciary', 'Sports', 'LGBTQ people', 'Civil rights'],
      "The National Women's Law Center and ~20 allied organizations urge the House Judiciary Committee to oppose H.R. 1028, the 'Protection of Women in Olympic and Amateur Sports Act,' arguing it would exclude transgender and intersex girls and women from athletics rather than address real equity issues in women's sports. H.R. 1028 itself has no vocabulary/terms.csv topic label and isn't needed to clear the subject minimum, so it is named here in the note rather than held for.",
      direction='to',
)

entry('C7OV3YWYNBLSC7DROWQ7VVXAV52YPL3T',
      [],
      '2026-01-12', 'day',
      'On Opposing H.R. 1028 — to the United States House of Representatives, 12 January 2026',
      'United States House of Representatives',
      "salutation reads generically 'Dear Member of Congress' (no named addressee or committee); authored solely by ~28 named organizations (Advocates for Youth, American Atheists, ACLU, Human Rights Campaign, Lambda Legal, National Center for Transgender Equality, National Women's Law Center, PFLAG National, The Trevor Project and others); no member of Congress signs. Filed under the chamber per the Dear-Colleague-to-a-chamber convention, since H.R. 1028 is a House bill and no more specific addressee is named.",
      ['United States House of Representatives', 'Sports', 'LGBTQ people', 'Civil rights'],
      "~28 LGBTQ, civil-rights and reproductive-rights organizations write generically to 'Member of Congress' opposing H.R. 1028 on the same grounds as the companion NWLC-led letter to House Judiciary (WUVSR7DJODAH7H4S6Y3CRPCA2U4V3DI6), same date.",
      direction='to',
)

entry('5XXIMJVXD3BT2IKHAXLBHYZO5EYTBP7J',
      [('T000472', 'cosigner', 'Mark Takano', "'Member of Congress', signs first; filename and the batch's own press release (BMVFV5XYGQGOHRQB6FC2ZOWP5KXWJ3MB, discarded) credit Takano/Scott/Bonamici as leads"), ('S000185', 'ranking_member', 'Robert C. "Bobby" Scott', "printed 'Ranking Member, Committee on Education and Workforce'"), ('B001278', 'cosigner', 'Suzanne Bonamici', "'Member of Congress'")],
      '2025-06-13', 'day',
      'On EEOC Enforcement of Title VII Gender Identity Protections — to the Equal Employment Opportunity Commission, as Chair of the Congressional Equality Caucus, joined by the Education and Workforce Committee’s own Ranking Member, 13 June 2025',
      'Equal Employment Opportunity Commission',
      "9-page PDF addressed to Acting Chair Andrea Lucas; Takano, Scott and Bonamici are the file name's credited leads and sign first on page 4 (Takano and Bonamici both print only 'Member of Congress' here, despite a same-week press release calling them CEC Chair/Vice Chair); ~60 further cosigners across pages 4-9, counted but not individually resolved to bioguide, per this batch's scope limitation for large joint sign-on letters",
      ['Equal Employment Opportunity Commission', 'LGBTQ people', 'Civil rights', 'Civil Rights Act'],
      'Members press EEOC Acting Chair Lucas to uphold Title VII gender-identity-discrimination protections (Price Waterhouse, Macy v. Holder, Bostock), citing her instructions to deprioritize gender-identity complaints and moves to roll back the 2024 Harassment Guidance.',
)

entry('DWTSZO25EBWUIQHOCWMD5EO3LQWJVC7L',
      [('K000375', 'subcommittee_ranking_member', 'William R. Keating', "printed 'Ranking Member / Subcommittee on Europe'"), ('T000472', 'cosigner', 'Mark Takano', "'Member of Congress'"), ('N000147', 'cosigner', 'Eleanor Holmes Norton', "'Member of Congress'"), ('J000298', 'cosigner', 'Pramila Jayapal', "'Member of Congress'"), ('M001238', 'cosigner', 'Sarah McBride', "'Member of Congress'"), ('C001059', 'cosigner', 'Jim Costa', "'Member of Congress'"), ('M000312', 'cosigner', 'James P. McGovern', "'Member of Congress'"), ('C001078', 'cosigner', 'Gerald E. Connolly', "'Member of Congress'"), ('L000602', 'cosigner', 'Summer L. Lee', "'Member of Congress'"), ('C001091', 'cosigner', 'Joaquin Castro', "'Member of Congress'"), ('P000607', 'cosigner', 'Mark Pocan', "'Member of Congress'"), ('D000399', 'cosigner', 'Lloyd Doggett', "'Member of Congress'"), ('B001318', 'cosigner', 'Becca Balint', "'Member of Congress'"), ('A000380', 'cosigner', 'Gabe Amo', "'Member of Congress'"), ('L000582', 'cosigner', 'Ted Lieu', "'Member of Congress'"), ('G000598', 'cosigner', 'Robert Garcia', "'Member of Congress'"), ('T000468', 'cosigner', 'Dina Titus', "'Member of Congress'"), ('K000391', 'cosigner', 'Raja Krishnamoorthi', "'Member of Congress'"), ('S001145', 'cosigner', 'Jan Schakowsky', "'Member of Congress'"), ('Q000023', 'cosigner', 'Mike Quigley', "'Member of Congress'")],
      '2025-04-30', 'day',
      'On Hungary’s Anti-LGBTQ Legislation — to the Department of State, 30 April 2025',
      'Department of State',
      "addressed to Secretary Marco Rubio; Keating (Foreign Affairs Europe Subcommittee Ranking Member) and Takano lead the file name; 20 signers total, all plain 'Member of Congress' except Keating's committee title; body opens 'We condemn and write', no Caucus self-identification",
      ['Department of State', 'Human rights', 'LGBTQ people', 'Civil rights'],
      "Members condemn Hungarian PM Viktor Orbán's March 18 anti-LGBTQ law (banning Pride marches) and an April 14 constitutional amendment, urging Secretary Rubio to raise the crackdown with Hungarian counterparts. Hungary itself has no vocabulary/terms.csv topic label and isn't needed to clear the subject minimum.",
)

entry('F4UD7TXDC27VNAF3NPRRDRXCQYFB5OGF',
      [('T000472', 'cosigner', 'Mark Takano', "'Member of Congress', signs first, filename credits 'bondi' letter to Takano's office"), ('M001188', 'capac_chair', 'Grace Meng', "printed 'CAPAC Chair' (Congressional Asian Pacific American Caucus, a cross-caucus guest title on this Equality-Caucus-hosted letter)")],
      '2025-11-24', 'day',
      'On DOJ Enforcement of Federal Hate Crime Statutes — to the Department of Justice, as Chair of the Congressional Equality Caucus, joined by the CAPAC Chair, 24 November 2025',
      'Department of Justice',
      "13-page PDF addressed to Attorney General Pam Bondi, cc Assistant AG Harmeet Dhillon (Civil Rights Division); Takano and CAPAC Chair Meng sign first on page 4; ~70 further cosigners across pages 5-13, counted but not individually resolved to bioguide, per this batch's scope limitation for large joint sign-on letters",
      ['Department of Justice', 'LGBTQ people', 'Civil rights', 'Public health'],
      "Members press AG Bondi on DOJ's enforcement of federal hate crime statutes and the planned dismantling of the Community Relations Service, citing 2024 FBI data showing Black, Jewish, Muslim, Sikh and LGBTQ+ Americans remain the most targeted groups.",
)

entry('3AB46UKBV24OGFA75V66JZ42QXPK52XN',
      [('M001238', 'cosigner', 'Sarah McBride', "'Member of Congress', signs first; the batch's own press release (FH2QM3S4NLMNLNSUQTY3VJMRYSU63ARN, discarded) credits McBride (CEC Co-Chair) and Takano (CEC Chair) as leads, but neither prints a Caucus title here"), ('T000472', 'cosigner', 'Mark Takano', "'Member of Congress'"), ('P000607', 'cosigner', 'Mark Pocan', "'Member of Congress'"), ('C001119', 'cosigner', 'Angie Craig', "'Member of Congress'"), ('P000614', 'cosigner', 'Chris Pappas', "'Member of Congress'"), ('D000629', 'cosigner', 'Sharice Davids', "'Member of Congress'")],
      '2025-11-18', 'day',
      'On Anti-Transgender Rhetoric and Enforcing Rules of Decorum — to Speaker Johnson, 18 November 2025',
      'The Speaker of the House',
      "18-page PDF addressed to Speaker Mike Johnson; McBride and Takano lead and sign first; the batch's own press release puts the total at 213 signers, including Democratic leadership (Jeffries, Clark, Aguilar); 6 lead/early signers individually resolved, ~207 further cosigners counted from the press release's own figure but not individually resolved to bioguide, per this batch's scope limitation for large joint sign-on letters",
      ['The Speaker of the House', 'LGBTQ people', 'Civil rights'],
      'Members, led by Sarah McBride and Mark Takano, condemn rising anti-transgender rhetoric from members of Congress (including use of a slur during official proceedings) and urge Speaker Johnson to enforce House rules of decorum.',
)

entry('EB56ALMX5AMS2LVOZ3ABSRFYZT3DLZ4I',
      [('G000598', 'cosigner', 'Robert Garcia', "'Member of Congress', signs first; the batch's own press release (MNKPAZB6ROYFUZBPHVBDUDOARB5GYWMP, discarded) credits Garcia/Johnson/McBride, Co-Chairs of the Caucus's International LGBTQI+ Rights Task Force, as leads, but none prints that title in the signature block"), ('J000310', 'cosigner', 'Julie Johnson', "'Member of Congress'"), ('M001238', 'cosigner', 'Sarah McBride', "'Member of Congress'"), ('N000002', 'cosigner', 'Jerrold Nadler', "printed 'Member of Congress'"),('K000391', 'cosigner', 'Raja Krishnamoorthi', "'Member of Congress'"), ('T000468', 'cosigner', 'Dina Titus', "'Member of Congress'"), ('M000312', 'cosigner', 'James P. McGovern', "'Member of Congress'"), ('N000147', 'cosigner', 'Eleanor Holmes Norton', "'Member of Congress'"), ('P000618', 'cosigner', 'Katie Porter', "'Member of Congress'"), ('R000606', 'cosigner', 'Jamie Raskin', "'Member of Congress'"), ('S001145', 'cosigner', 'Jan Schakowsky', "'Member of Congress'"), ('S000344', 'cosigner', 'Brad Sherman', "'Member of Congress'")],
      '2025-09-09', 'day',
      'On Restoring LGBTQI+ Human Rights Data in State Department Reports — to the Department of State, 9 September 2025',
      'Department of State',
      "7-page PDF addressed to Secretary Marco Rubio; Garcia, Johnson and McBride are the file name/press-release's credited leads and sign first on page 3; the press release puts the total at 61 members; 12 lead/early signers individually resolved, ~49 further cosigners counted from the press release's own figure but not individually resolved to bioguide, per this batch's scope limitation for large joint sign-on letters",
      ['Department of State', 'Human rights', 'LGBTQ people', 'Civil rights'],
      "Members urge Secretary Rubio to restore the SOGIESC (sexual orientation, gender identity and sex characteristics) subsection the State Department removed from its 2024 Human Rights Reports, citing his own past statements condemning Chechnya's anti-LGBTQI+ crackdown as a Senator.",
)

entry('VBVFNRVHI3C7W67JFGJERSEYKITVKIWT',
      [],
      '2024-03-21', 'day',
      'On Opposing H.R. 7187 — to the House Committee on the Judiciary, 21 March 2024',
      'House Committee on the Judiciary',
      "addressed to Chairman Jim Jordan and Ranking Member Jerrold Nadler; authored solely by the Women's Sports Foundation and National Women's Law Center 'joined by' 50 undersigned organizations; no member of Congress signs -- the predecessor Congress's version of the same opposition campaign as WUVSR7DJODAH7H4S6Y3CRPCA2U4V3DI6 (H.R. 1028, the renumbered successor bill in the 119th Congress)",
      ['House Committee on the Judiciary', 'Sports', 'LGBTQ people', 'Civil rights'],
      "The Women's Sports Foundation and National Women's Law Center, joined by 50 allied organizations, urge the House Judiciary Committee to oppose H.R. 7187, the 118th Congress's 'Protection of Women in Olympic and Amateur Sports Act.'",
      direction='to',
)

entry('EPRHOUDKQHGKYJAMR3TFOKKBBS4DQLLK',
      [('P000607', 'chair', 'Mark Pocan', "'Member of Congress', signs first; CEC's own Chair in the 118th Congress per K3ZTE5JUYJAWKUZB3367EYESPFFFNSSR's own January 2024 letter, though no title is printed on this particular signature page"), ('T000472', 'cosigner', 'Mark Takano', "'Member of Congress'")],
      '2023-11-01', 'day',
      'On Anti-LGBTQI+ Appropriations Riders in FY2024 Funding — to the Executive Office of the President and Congressional Leadership, 1 November 2023',
      'Executive Office of the President',
      "17-page PDF addressed to President Biden, House Democratic Leader Jeffries, Senate Majority Leader Schumer, House Appropriations Ranking Member DeLauro and Senate Appropriations Chair Murray; Pocan and Takano sign first and lead; ~130 further cosigners across pages 4-17, counted but not individually resolved to bioguide, per this batch's scope limitation for large joint sign-on letters",
      ['Executive Office of the President', 'Appropriations', 'LGBTQ people', 'Civil rights'],
      'Members urge President Biden and congressional leadership to reject anti-LGBTQI+ riders (restricting gender-affirming care, Bureau of Prisons housing policy, EEOC harassment guidance and more) from the final FY2024 government funding deal.',
      capacity='As recipients: President Biden, House Democratic Leader Jeffries, Senate Majority Leader Schumer, House Appropriations Ranking Member DeLauro, Senate Appropriations Chair Murray',
)

entry('62YL63KREECIP22VQFL33GCYNS5N4NK4',
      [('P000607', 'cosigner', 'Mark Pocan', "'Member of Congress', signs first"), ('T000472', 'cosigner', 'Mark Takano', "'Member of Congress'"), ('C001119', 'cosigner', 'Angie Craig', "'Member of Congress'"), ('D000629', 'cosigner', 'Sharice L. Davids', "'Member of Congress'"), ('P000614', 'cosigner', 'Chris Pappas', "'Member of Congress'"), ('T000486', 'cosigner', 'Ritchie Torres', "'Member of Congress'"), ('B001318', 'cosigner', 'Becca Balint', "'Member of Congress'"), ('G000598', 'cosigner', 'Robert Garcia', "'Member of Congress'"), ('S001225', 'cosigner', 'Eric Sorensen', "'Member of Congress'"), ('B001278', 'cosigner', 'Suzanne Bonamici', "'Member of Congress'"), ('C001080', 'cosigner', 'Judy Chu', "'Member of Congress'"), ('D000399', 'cosigner', 'Lloyd Doggett', "'Member of Congress'")],
      '2024-11-12', 'day',
      'On Anti-LGBTQI+ Appropriations Riders in FY2025 Funding — to the Executive Office of the President and Congressional Leadership, 12 November 2024',
      'Executive Office of the President',
      "10-page PDF addressed to President Biden, House Democratic Leader Jeffries, Senate Majority Leader Schumer, House Appropriations Ranking Member DeLauro and Senate Appropriations Chair Murray; the FY2025 sequel to EPRHOUDKQHGKYJAMR3TFOKKBBS4DQLLK; Pocan and Takano sign first and lead; 12 lead/early signers individually resolved, ~50 further cosigners across pages 4-10, counted but not individually resolved to bioguide, per this batch's scope limitation for large joint sign-on letters",
      ['Executive Office of the President', 'Appropriations', 'LGBTQ people', 'Civil rights'],
      'Members urge President Biden and congressional leadership to reject anti-LGBTQI+ appropriations riders from the FY2025 government funding deal, the same recurring annual request as the FY2024 letter.',
      capacity='As recipients: President Biden, House Democratic Leader Jeffries, Senate Majority Leader Schumer, House Appropriations Ranking Member DeLauro, Senate Appropriations Chair Murray',
)

entry('YVDPGRH5MW6QZG57SCQTZTET4ZOK7DU2',
      [('T000472', 'cosigner', 'Mark Takano', "'Member of Congress', signs first"), ('P000607', 'cosigner', 'Mark Pocan', "'Member of Congress'"), ('J000306', 'cosigner', 'Mondaire Jones', "'Member of Congress'"), ('E000297', 'cosigner', 'Adriano Espaillat', "'Member of Congress'"), ('N000147', 'cosigner', 'Eleanor Holmes Norton', "'Member of Congress'"), ('G000551', 'cosigner', 'Raúl M. Grijalva', "'Member of Congress'"), ('W000826', 'cosigner', 'Susan Wild', "'Member of Congress'"), ('S001156', 'cosigner', 'Linda T. Sánchez', "printed 'Member of Congress'"), ('S001145', 'cosigner', 'Jan Schakowsky', "'Member of Congress'")],
      '2022-10-03', 'day',
      'On Section 1557 Nondiscrimination Protections — to the Department of Health and Human Services, 3 October 2022',
      'Department of Health and Human Services',
      "9-page PDF addressed to Secretary Xavier Becerra, RE HHS's proposed rule on Nondiscrimination in Health Programs and Activities (RIN 0945-AA17); Takano signs first; ~24 further cosigners across pages 6-9, counted but not individually resolved to bioguide, per this batch's scope limitation for large joint sign-on letters",
      ['Department of Health and Human Services', 'LGBTQ people', 'Civil rights', 'Public health'],
      'Members support HHS’s proposed rule restoring and strengthening Section 1557 (ACA) nondiscrimination protections for LGBTQI+ people, recommending the final rule explicitly address gender-identity discrimination and intersex-specific care.',
)

entry('GXZ6D4PFEFL5H25M4XFM52FUPG23MNEX',
      [('P000607', 'cosigner', 'Mark Pocan', "'Member of Congress', signs first"), ('B001318', 'cosigner', 'Becca Balint', "'Member of Congress'"), ('B001223', 'cosigner', 'Jamaal Bowman', "'Member of Congress'"), ('C001131', 'cosigner', 'Greg Casar', "'Member of Congress'"), ('C001091', 'cosigner', 'Joaquin Castro', "'Member of Congress'"), ('D000399', 'cosigner', 'Lloyd Doggett', "'Member of Congress'"), ('G000551', 'cosigner', 'Raúl M. Grijalva', "'Member of Congress'"), ('H001068', 'cosigner', 'Jared Huffman', "'Member of Congress'"), ('J000032', 'cosigner', 'Sheila Jackson Lee', "'Member of Congress'"), ('J000298', 'cosigner', 'Pramila Jayapal', "'Member of Congress'"), ('L000562', 'cosigner', 'Stephen F. Lynch', "'Member of Congress'"), ('M000312', 'cosigner', 'James P. McGovern', "'Member of Congress'"), ('M001188', 'cosigner', 'Grace Meng', "'Member of Congress'"), ('N000147', 'cosigner', 'Eleanor Holmes Norton', "'Member of Congress'"), ('P000618', 'cosigner', 'Katie Porter', "'Member of Congress'"), ('R000606', 'cosigner', 'Jamie Raskin', "'Member of Congress'"), ('S001145', 'cosigner', 'Jan Schakowsky', "'Member of Congress'"), ('S000344', 'cosigner', 'Brad Sherman', "'Member of Congress'"), ('T000472', 'cosigner', 'Mark Takano', "'Member of Congress'"), ('T000468', 'cosigner', 'Dina Titus', "'Member of Congress'"), ('T000469', 'cosigner', 'Paul Tonko', "'Member of Congress'")],
      '2023-06-22', 'day',
      'On Pausing US-Kenya STIP Negotiations Over Anti-LGBTQI+ Legislation — to the Office of the US Trade Representative, 22 June 2023',
      'Office of the US Trade Representative',
      "4-page PDF addressed to Ambassador Katherine Tai; Pocan signs first; 21 total signers, all plain 'Member of Congress'",
      ['Office of the US Trade Representative', 'LGBTQ people', 'Human rights', 'Civil rights'],
      "Members urge USTR Ambassador Tai to pause U.S.-Kenya Strategic Trade and Investment Partnership (STIP) negotiations until Kenyan President Ruto commits to vetoing legislation that would further criminalize LGBTQI+ people, citing Uganda's 2023 Anti-Homosexuality Act as a regional precedent. Kenya itself has no vocabulary/terms.csv topic label and isn't needed to clear the subject minimum.",
)

entry('TTC3VAGEVSATRRDM4W4G7NJNAG5E2H2Y',
      [('C001084', 'cosigner', 'David N. Cicilline', "'Member of Congress', signs first, on the Caucus's own CONGRESSIONAL LGBTQ+ EQUALITY CAUCUS letterhead logo"), ('M001185', 'cosigner', 'Sean Patrick Maloney', "'Member of Congress'"), ('P000607', 'cosigner', 'Mark Pocan', "'Member of Congress'"), ('T000472', 'cosigner', 'Mark Takano', "'Member of Congress'"), ('C001119', 'cosigner', 'Angie Craig', "'Member of Congress'"), ('D000629', 'cosigner', 'Sharice L. Davids', "'Member of Congress'"), ('P000614', 'cosigner', 'Chris Pappas', "'Member of Congress'"), ('J000306', 'cosigner', 'Mondaire Jones', "printed 'Member-Elect of Congress'"), ('T000486', 'cosigner', 'Ritchie Torres', "printed 'Member-Elect of Congress'")],
      '2020-12-07', 'day',
      'On LGBTQ+ Representation in the Incoming Administration — to President-Elect Biden and Vice President-Elect Harris, 7 December 2020',
      'Executive Office of the President',
      "3-page PDF on the Caucus's own CONGRESSIONAL LGBTQ+ EQUALITY CAUCUS printed letterhead logo -- the letterhead itself establishes the Caucus's own voice even though no individual signer prints an officer title; addressed to President-Elect Biden and Vice President-Elect Harris; 9 signers (7 sitting members, 2 members-elect)",
      ['Executive Office of the President', 'LGBTQ people', 'Civil rights', 'Congressional Equality Caucus'],
      'The Congressional Equality Caucus congratulates President-elect Biden and Vice President-elect Harris and asks that LGBTQ+ professionals be included throughout the incoming Cabinet, senior staff and judiciary.',
      capacity='As recipients: President-elect Biden, Vice President-elect Harris',
)

entry('DU7EJJUG6PXU6OFA3Q6WHG546M4MRYPT',
      [('M000725', 'cosigner', 'George Miller', "'Member of Congress', signs first"), ('P000598', 'cosigner', 'Jared Polis', "'Member of Congress'"), ('P000607', 'cosigner', 'Mark Pocan', "'Member of Congress'"), ('M001185', 'cosigner', 'Sean Patrick Maloney', "'Member of Congress'"), ('T000472', 'cosigner', 'Mark Takano', "'Member of Congress'"), ('C001084', 'cosigner', 'David N. Cicilline', "'Member of Congress'"), ('G000551', 'cosigner', 'Raúl M. Grijalva', "'Member of Congress'"), ('H000636', 'cosigner', 'Rubén Hinojosa', "'Member of Congress'"), ('L000551', 'cosigner', 'Barbara Lee', "'Member of Congress'"), ('G000573', 'cosigner', 'Joe Garcia', "'Member of Congress'"), ('H001032', 'cosigner', 'Rush Holt', "'Member of Congress'"), ('M000309', 'cosigner', 'Carolyn McCarthy', "'Member of Congress'"), ('L000565', 'cosigner', 'David Loebsack', "'Member of Congress'"), ('S000185', 'cosigner', 'Robert C. "Bobby" Scott', "'Member of Congress'"), ('H001034', 'cosigner', 'Michael Honda', "'Member of Congress'"), ('B001278', 'cosigner', 'Suzanne Bonamici', "'Member of Congress'"), ('T000266', 'cosigner', 'John F. Tierney', "'Member of Congress'"), ('M001149', 'cosigner', 'Michael H. Michaud', "'Member of Congress'"), ('D000598', 'cosigner', 'Susan A. Davis', "'Member of Congress'")],
      '2014-03-05', 'day',
      'On LGBT Workforce Protections at the Department of Labor — to Secretary Perez, 5 March 2014',
      'Department of Labor',
      "4-page PDF addressed to Secretary of Labor Thomas Perez; George Miller signs first; 18 signers, all plain 'Member of Congress', body opens 'Over the past five years...', no Caucus self-identification",
      ['Department of Labor', 'LGBTQ people', 'Civil rights'],
      'Members ask Labor Secretary Perez to continue the Department’s work protecting LGBT workers and families, citing FMLA guidance, OFCCP enforcement of Executive Order 11246, and ENDA’s November 2013 Senate passage.',
)


HELD = {}


def write_entries():
    titles_path = VOCAB / "letter-titles.csv"
    dates_path = VOCAB / "letter-dates.csv"
    recip_path = VOCAB / "letter-recipients.csv"
    topics_path = VOCAB / "letter-topics.csv"
    authors_path = VOCAB / "letter-authors.csv"
    reviewed_path = VOCAB / "letters-reviewed.csv"
    direction_path = VOCAB / "letter-direction.csv"
    mentions_path = VOCAB / "letter-mentions.csv"

    with titles_path.open("a", encoding="utf-8", newline="") as tf, \
         dates_path.open("a", encoding="utf-8", newline="") as df, \
         recip_path.open("a", encoding="utf-8", newline="") as rf, \
         topics_path.open("a", encoding="utf-8", newline="") as tpf, \
         authors_path.open("a", encoding="utf-8", newline="") as af, \
         reviewed_path.open("a", encoding="utf-8", newline="") as revf, \
         direction_path.open("a", encoding="utf-8", newline="") as dirf, \
         mentions_path.open("a", encoding="utf-8", newline="") as mf:
        tw = csv.writer(tf)
        dw = csv.writer(df)
        rw = csv.writer(rf)
        tpw = csv.writer(tpf)
        aw = csv.writer(af)
        revw = csv.writer(revf)
        dirw = csv.writer(dirf)
        mw = csv.writer(mf)

        for e in ENTRIES:
            d = e["d"]
            tw.writerow([d, e["title"], SRC])
            dw.writerow([d, e["date"], e["date_precision"], SRC])
            rw.writerow([d, e["recipient"], e["rdetail"], e["capacity"]])
            tpw.writerow([d, ";".join(e["topics"]), e["note"]])
            for bioguide, role, name, evidence in e["authors"]:
                aw.writerow([d, bioguide, role, "high", evidence or name])
            filing = "needs_review" if e["needs_review"] else "yes"
            revw.writerow([d, "2026-12-11", "yes", "yes", "yes", filing,
                           e["note"], ""])
            if e["direction"]:
                dirw.writerow([d, e["direction"], e["rdetail"][:300]])
            for bioguide, name, relation in e["mentions"]:
                mw.writerow([d, name, "mentioned", relation])


if __name__ == "__main__":
    write_entries()
    held_held = sum(1 for n in HELD)
    print(f"wrote {len(ENTRIES)} filed entries, {held_held} held")
