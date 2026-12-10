#!/usr/bin/env python3
"""One-off: corrections found by a full, from-scratch re-verification of #23
committee-letters batch 9 (115 digests, file_batch9.py / PR #1901, merged
2026-12-09), done independently of the earlier subjects-only topup
(file_batch9_topics_topup.py). See the PR body for the full per-digest table.

Two kinds of fix, both append-only (never editing an existing row in place,
per project convention):

1. Subjects (vocabulary/letter-topics.csv): corrected rows for digests where
   re-reading the letter's own substantive text found a tag()-furniture hit
   (a footnote citation, a comparator agency named only once, a keyword
   collision with an unrelated program name) still counted as a subject, or
   a real subject the letter's text supports that was missing. letter-topics
   .csv is last-row-wins per digest (confirmed by test_vocabulary_by_hand.py
   's test_topics_are_topics), so a corrected row here supersedes the
   earlier one for the same digest without touching history.

2. Authorship (vocabulary/letter-authors.csv): co-signers the committee
   letterhead's own signature block names, that file_batch9.py's main()
   never credited at all (it writes exactly one author row per digest,
   regardless of how many are credited in the title/note as "joined by",
   and regardless of co-signers not even mentioned there). letter-authors.csv
   supports many rows per digest elsewhere in the corpus (one digest already
   has 101), so adding a `cosigner` row per additional signer is the
   established mechanism, not a workaround.

   This batch's signature blocks often ran into the dozens of names
   (committee-wide Republican-majority letters); only the small, individually
   hand-confirmed cases are added here (see the PR body for the larger ones
   -- #13, #16, #41, #62, #74 -- flagged but NOT resolved here: ~90 more
   names across those five letters alone, and build/resolve_cosigners.py's
   existing signature-block parser does not handle this committee's
   two-column name/role PDF layout cleanly, so hand-resolving that many
   names reliably was judged out of scope for this pass).

Run once.
"""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VOCAB = ROOT / "vocabulary"
SRC = "Claude, #23 committee-letters batch 9 reverification"

EDWORKFORCE = "House Committee on Education and the Workforce"

# ---------------------------------------------------------------- subjects

TOPIC_FIXES = [
    # digest, corrected topics list, note
    ("LMLGMNFJOK7F35RZYXCJ6HP35KUZ5454",
     ["Oversight", "Regulation", "Public health", "Mine Safety and Health Administration", EDWORKFORCE],
     "Reverify: dropped Climate and Privacy (unsupported by text -- letter is about diesel "
     "particulate matter exposure limits for miners, MSHA rulemaking docket; EPA mentioned "
     "once in passing); added Mine Safety and Health Administration (the letter explicitly "
     "asks the docket to carry a copy, MSHA is the actual subject-matter agency)."),

    ("WBIY6CYMVQBX7UUNBIPCLNERX7UXPAWW",
     ["Civil rights", "Oversight", "Regulation", "Equal Employment Opportunity Commission",
      "National Labor Relations Board", "Securities and Exchange Commission",
      "Federal Trade Commission", EDWORKFORCE],
     "Reverify: dropped Elections (no mention of elections anywhere in the text) and Energy "
     "(a tag() hit off 'Federal Energy Regulatory Commission', named only once as a one-line "
     "comparator, not a real subject); added Equal Employment Opportunity Commission (the "
     "letter's own recipient/subject) and National Labor Relations Board (named as a "
     "comparator alongside SEC/FTC)."),

    ("LD5D3TAQMZ4AA5S5MEHY6NPCK34YJKMY",
     ["Oversight", "Regulation", "Environmental Protection Agency", "Courts",
      "Centers for Disease Control", "Retirement", "American Rescue Plan Act",
      "Pension Benefit Guaranty Corporation", EDWORKFORCE],
     "Reverify: dropped Food and Drug Administration and Tobacco (only appear in a case-name "
     "footnote citation, FDA v. Brown & Williamson Tobacco Corp., never discussed in the "
     "letter's own text), Housing and Vaccines (one-line comparator mentions of other "
     "agencies' struck-down policies, not this letter's own subject), and Department of "
     "Health and Human Services (not mentioned anywhere in the text); added Pension Benefit "
     "Guaranty Corporation (the letter's own recipient, named throughout)."),

    ("SFG5BDGH3TBYMIQH2LERYJWJHRZCBDBD",
     ["Regulation", "Oversight", "Federal Trade Commission", "Courts",
      "Environmental Protection Agency", EDWORKFORCE],
     "Reverify: dropped Inflation, Telecom and Higher education -- confirmed by a full-text "
     "search, none of 'inflation', 'telecom', 'higher education', 'college' or 'university' "
     "appears anywhere in the letter. West Virginia v. EPA is argued at length in the body "
     "(not a footnote), so Environmental Protection Agency and Courts both remain."),

    ("KHRRKS75B6WXMV5KIV5PX2EKHFLHHITQ",
     ["Student loans", "Higher education", "COVID-19", "Inflation", "Credit reporting",
      "Cars", "Regulation", "Oversight", EDWORKFORCE],
     "Reverify: dropped Defense (a keyword collision with the regulatory program name "
     "'Borrower Defense to Repayment', not actual defense/military content) and Nonprofits "
     "and Government Accountability Office (both appear only inside footnote citation URLs, "
     "never discussed in the body). Student loans/Higher education/COVID-19/Inflation/Credit "
     "reporting/Cars/Regulation/Oversight all confirmed directly in the text."),
    ("O4IJICGDJAC3WCRNB5GQA66LN2J76MZF",
     ["Regulation", "Labor rights", "Government Accountability Office", "Oversight",
      "Appropriations", "Inflation", "Supply chains", "Taxes", "Transportation",
      "Infrastructure Investment and Jobs Act", "Small Business Administration",
      "Small business", EDWORKFORCE],
     "Reverify: dropped Investing -- the word appears only in an unrelated hearing-title "
     "footnote citation ('Building Back Better: Investing in Improving Schools...'), never "
     "discussed in the letter's own body. Every other subject here (Supply chains, Taxes, "
     "Transportation, IIJA, SBA, Small business) was confirmed by a full-text search to be "
     "substantively discussed, not furniture -- this entry was mostly correct already."),
    ("2NCDBJKOR4IANNWKRDJEIKDIL76OCB4L",
     ["Retirement", "Regulation", "Administrative Procedure Act", EDWORKFORCE],
     "Reverify: dropped Trade -- a tag() keyword collision off 'trade associations' (18 trade "
     "associations jointly commented), not international trade policy (topics.py's own Trade "
     "keywords are 'trade, export, import, usmca, wto', none of which this letter is about)."),

    ("RZQ7M7MI3LNZ3FK3AHWD2LFGURJJSBSH",
     ["Higher education", "Appropriations", "Gun rights", EDWORKFORCE],
     "Reverify: dropped Nominations -- a tag() keyword collision off 'nominated'/'nominees' "
     "used in the context of Truman Scholarship APPLICANT nominations ('If students are not "
     "nominated or do not apply, we cannot select them'), not Senate confirmation nominations "
     "(topics.py's own Nominations keywords are 'nomination, nominee, confirmation')."),

    ("EKPP6ZPN4JBPABWE34VI5QLAIC72OA2F",
     ["Oversight", "Elections", "National Labor Relations Board", EDWORKFORCE],
     "Reverify: dropped Department of Labor -- confirmed by full-text search, it is not "
     "mentioned anywhere in this letter, which is entirely about the NLRB's own Inspector "
     "General and the NLRB's own mail-ballot-election misconduct."),

    ("5PWI534VQMCWN2OX3BARC46O57FYOSOI",
     ["COVID-19", "Regulation", "Centers for Disease Control", "Occupational Safety and Health Act",
      "Labor rights", "Courts", "Public health", "Vaccines", "Government Accountability Office",
      "Small business", EDWORKFORCE],
     "Reverify: dropped Pollution (not mentioned anywhere in the text) and Investing (a false "
     "match on 'investments of business owners' -- safety-compliance spending, not financial "
     "investing). Courts is genuinely grounded ('halted or invalidated by federal courts', not "
     "just the Courtney-masthead collision it first looked like); GAO supports a specific "
     "factual claim in the body (ETS history), not a decorative citation."),

    ("FQ5LMJGVF7WKXZQ23YTWFYP72JT54QP6",
     ["Fair Labor Standards Act", "Regulation", "Nonprofits", "Administrative Procedure Act",
      "Labor rights", "Courts", "Small Business Administration", "Inflation", "Higher education",
      "COVID-19", EDWORKFORCE],
     "Reverify: dropped Student loans -- not mentioned anywhere in the text (confirmed by "
     "full-text search). Inflation, Higher education and Nonprofits all confirmed "
     "substantively discussed."),

    ("D55IQK6KS5GP747EBKQYTXKM6WEW6RAA",
     ["Department of Health and Human Services", "COVID-19", "Centers for Disease Control",
      "Vaccines", "Public health", "Office of Management and Budget",
      "Federal Food, Drug, and Cosmetic Act", EDWORKFORCE],
     "Reverify: dropped Prescription drugs (not mentioned -- a likely tag() false hit off "
     "'Drug' in 'Federal Food, Drug, and Cosmetic Act') and Media (the letter cites many news "
     "articles as evidentiary sources but is not substantively about media as a subject)."),

    ("3NK2HQE55NNA5QZMJ45FD7PGG75RAXIV",
     ["Regulation", "Oversight", "Mine Safety and Health Administration",
      "Occupational Safety and Health Administration", EDWORKFORCE],
     "Reverify: Privacy and Housing are not mentioned anywhere in the text; Surveillance is a "
     "keyword collision on 'medical surveillance' (an OSHA/MSHA health-monitoring term, not "
     "government/FISA surveillance, which is what topics.py's Surveillance keywords actually "
     "mean). Dropping all three left only Regulation + the committee name -- below the "
     "4-subject minimum -- so added Mine Safety and Health Administration and Occupational "
     "Safety and Health Administration (both explicitly, repeatedly named and compared "
     "throughout) and Oversight (the letter's own central framing)."),

    ("STIAQY4WWIAD2APWAUWVOVXTIMVYPJUE",
     ["Regulation", "Agriculture", "Climate", "Small business",
      "Occupational Safety and Health Act", "Labor rights", EDWORKFORCE],
     "Reverify: dropped Water -- it rests on one passing mention inside a quoted witness's "
     "testimony about secondary climate factors ('nearness to large bodies of water, "
     "elevation...'), not a real subject of the letter. Agriculture, Climate, Small business "
     "and the OSH Act are all substantively and repeatedly discussed, and remain."),

    ("263ADY2KN4DZNRE7LCOCDRM5DSKY4LEY",
     ["Oversight", "Crime", "Health care", "Hospitals", "Childcare", "Sexual assault", EDWORKFORCE],
     "Reverify: dropped Policing -- a tag() false hit off a footnote citation's news-article "
     "title ('Police: South San Francisco School Worker Had Sex With Minor'), not about "
     "policing at all."),

    ("MA4VBSVZTYGJHNJZQ6JVEKI2N7CFZ4GS",
     ["Labor rights", "Oversight", "Cars", "Defense", EDWORKFORCE],
     "Reverify: dropped Elections (only a passing date-marker phrase, 'following President "
     "Trump's election', not an election-policy subject) and Dental care (only inside a "
     "footnote URL fragment about general strike benefits, never discussed in the body). "
     "Defense is legitimately grounded -- it's part of the proper noun 'Strike and Defense "
     "Fund,' the UAW fund this whole letter investigates."),

    ("M5ZQMKR35L2J3TNFJI2W3RQMECMX4B5R",
     ["Retirement", "Oversight", "Investing", "Securities and Exchange Commission", "Ethics",
      "Employee Retirement Income Security Act", EDWORKFORCE],
     "Reverify: dropped Nonprofits -- not mentioned anywhere in the text (confirmed by "
     "full-text search). Investing is legitimately grounded here (an SEC filing on retirement "
     "products is substantively discussed), unlike weaker 'Investing' hits found elsewhere in "
     "this batch."),

    ("KYB3GYFJDI46SZKFQL2YSPU5CLIENHGK",
     ["LGBTQ people", "Oversight", "Mental health", "Family Educational Rights and Privacy Act",
      EDWORKFORCE],
     "Reverify: dropped Elementary and Secondary Education Act (never mentioned -- a prior "
     "automated check's 'esea' hit was a false substring match inside 'reSEArch') and Courts "
     "(the same Courtney-masthead collision found elsewhere in this batch, with no real "
     "court/litigation content here). FERPA is genuinely discussed ('may also raise concerns "
     "under Family Educational Rights and Privacy Act (FERPA)')."),

    ("VERXR5KIUFOVYZPMJAQLY5CGSRZIH65A",
     ["Oversight", "Regulation", "Environmental Protection Agency", "Courts",
      "Centers for Disease Control", "Elections", "Ethics", "National Labor Relations Board",
      EDWORKFORCE],
     "Reverify: this is the NLRB-side near-identical companion to LD5D3TAQMZ4AA5S5MEHY6NPCK34"
     "YJKMY (same West Virginia v. EPA argument, different recipient); the same footnote-"
     "citation trap applies (Food and Drug Administration/Tobacco only in a case-name "
     "citation), plus Housing, Department of Health and Human Services and Nominations are not "
     "mentioned anywhere in the text, and Vaccines is only a one-line OSHA-mandate comparator "
     "(dropped for consistency with the companion letter). Unlike the PBGC companion, Elections "
     "and Ethics ARE genuinely grounded here -- this letter substantively discusses NLRB "
     "representation-election interference (Starbucks/Workers United) and Board members' "
     "conflict-of-interest concerns; added National Labor Relations Board as the letter's own "
     "named recipient."),
]

# ----------------------------------------------------------------- authors

AUTHOR_FIXES = [
    # digest, bioguide, role, confidence, evidence
    ("ZDBTH2RCUEPRBLCRCI55JQ5RWZAAOWZ3", "C001108", "cosigner", "high",
     "signature block: 'James Comer, Member of Congress' -- credited as 'joined by Jim Banks' "
     "only in the original filing; Comer also signed (reverify)."),
    ("ZDBTH2RCUEPRBLCRCI55JQ5RWZAAOWZ3", "S001135", "cosigner", "high",
     "signature block: 'Michelle Steele [sic for Steel], Member of Congress' -- not credited "
     "at all in the original filing (reverify)."),
    ("F23UTC3GREA3NHEP3A7MOUKLAAB4SVVZ", "G000576", "cosigner", "high",
     "signature block: 'Glenn Grothman, Member of Congress' -- not credited at all in the "
     "original filing, which named only Burgess Owens (reverify)."),
    ("F23UTC3GREA3NHEP3A7MOUKLAAB4SVVZ", "M001210", "cosigner", "high",
     "signature block: 'Gregory F. Murphy, M.D., Member of Congress' -- not credited at all "
     "in the original filing (reverify)."),
    ("VL5QSHRQBJIMWZOFFIZ2LRXMOVSUKKJA", "G000595", "cosigner", "high",
     "signature block: 'Bob Good, Chairman, Subcommittee on Health, Employment, Labor, and "
     "Pensions' -- not credited at all in the original filing, which named no co-signer "
     "(reverify)."),
    ("EUXOT37X7WATTHB2BTD7CZBB7RLHR3AP", "T000467", "cosigner", "high",
     "signature block: 'Glenn \"GT\" Thompson, Member of Congress' -- not credited at all in "
     "the original filing (reverify)."),
    ("VHRLAE5FNDFY4RXDHAXTGOFEEM6R2XPI", "T000467", "cosigner", "high",
     "signature block: 'Glenn \"GT\" Thompson, Chairman, Committee on Agriculture' -- not "
     "credited at all in the original filing (reverify)."),
    ("T75RLDCWBVPFM24VLXKUBJ5WFNXNMQQ6", "S001196", "cosigner", "high",
     "signature block: 'Elise Stefanik, Member of Congress' -- not credited at all in the "
     "original filing, which named only Aaron Bean (reverify)."),
    ("T75RLDCWBVPFM24VLXKUBJ5WFNXNMQQ6", "W000828", "cosigner", "high",
     "signature block: 'Brandon Williams, Member of Congress' -- not credited at all in the "
     "original filing (reverify)."),
    ("RCT3AHWQFWCK4JAWMUTAPZI35SURSBWN", "M001210", "cosigner", "high",
     "signature block: 'Gregory F. Murphy, M.D., Ranking Member, Subcommittee on Higher "
     "Education and Workforce Investment' -- not credited at all in the original filing "
     "(reverify)."),
    ("MA2YJI74RRNR7A7HIZUXKN6XYQXIKJQW", "W000828", "cosigner", "high",
     "signature block: 'Brandon Williams, Member of Congress' -- not credited at all in the "
     "original filing, which named only Aaron Bean (reverify)."),
    ("6N3VLFFTF7ASEPXU74NC26OUXAU2PJIO", "G000595", "cosigner", "high",
     "signature block: 'Bob Good, Chairman, Subcommittee on Health, Employment, Labor, and "
     "Pensions' -- not credited at all in the original filing (reverify)."),
    ("XNZED6MPKVGBMPLVEELXH7GLSS4VPFTC", "G000595", "cosigner", "high",
     "signature block: 'Bob Good, Chairman, Subcommittee on Health, Employment, Labor, and "
     "Pensions' -- not credited at all in the original filing (reverify)."),
    ("PQJT5J6T56FWSZV2343IBDKRXY2EDHKK", "G000595", "cosigner", "high",
     "signature block: 'Bob Good, Chairman, Subcommittee on Health, Employment, Labor, and "
     "Pensions' -- not credited at all in the original filing (reverify)."),
    ("XL6ADSCQDV57NMZQCRMSRALSPBINHJLG", "A000372", "cosigner", "high",
     "signature block (the letter's own, not its attached enclosure): 'Rick W. Allen, "
     "Chairman, Subcommittee on Health, Employment, Labor, and Pensions' -- not credited at "
     "all in the original filing (reverify)."),
]


def append_csv(path, rows):
    with open(path, "a", newline="\n") as f:
        w = csv.writer(f, lineterminator="\n")
        for row in rows:
            w.writerow(row)


def main():
    topic_rows = [(d, ";".join(topics), note) for d, topics, note in TOPIC_FIXES]
    append_csv(VOCAB / "letter-topics.csv", topic_rows)
    print(f"appended {len(topic_rows)} corrected letter-topics.csv rows (last row wins per digest)")

    append_csv(VOCAB / "letter-authors.csv", AUTHOR_FIXES)
    print(f"appended {len(AUTHOR_FIXES)} letter-authors.csv cosigner rows")


if __name__ == "__main__":
    main()
