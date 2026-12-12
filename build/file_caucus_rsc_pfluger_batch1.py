#!/usr/bin/env python3
"""File the read/QA'd caucus-authored letters of caucus-letters batch
(#1915) -- rsc-pfluger.house.gov, the Republican Study Committee's own
official House site during August Pfluger's chairmanship (119th Congress),
hosting several letters from earlier chairmanships (Mike Johnson, 116th)
re-published under this host's current evo-subsites URL structure.

Host-classification check (qa/QA-analysis-committees-and-caucuses.md section
0): rsc-pfluger.house.gov is a .house.gov host, itself strong evidence it
belongs to Congress. Confirmed directly: every PDF in this batch is a
Republican Study Committee or RSC-task-force letter, self-identifying as
such in its own first sentence or signature block, and
data/caucus-officers.csv independently confirms August Pfluger (P000048) as
the RSC's House Administration-listed officer for the 119th Congress. This
is the same body as rsc.tomprice.house.gov (filed in a separate batch/PR
for independent review), the RSC under an earlier chair -- same vocabulary
and ROLE_RANK scheme used across both.

Scope
------
11 distinct digests in the cleaned CDX cache for this host (13 raw rows,
2 of them a second capture of the same digest under this host's older
canonical path); 3 already filed or discarded elsewhere in the corpus,
leaving the 8 unfiled candidates this script resolves. All 8 are genuine,
filed below (1 as "direction: to" outside-coalition mail, 7 authored by
sitting members). Zero discards, zero holds.

Dates
-----
Six of the eight are dated letters (27 April / 12 May 2020, or 30 April
2020 for the Coalition letter). The seventh,
FVMM66ORIA74YD6BPR5GC6NWRSOLMZYJ ("RSC BSTF Budget Caps Letter - FINAL"),
carries no date in its own text or file name. Dated from its own content
(PC-READING.md step 5.2): it discusses the Bipartisan Budget Act of 2018 in
the past tense, urges adherence to "current-law discretionary spending
caps for FY 2020 and FY 2021," and treats the Budget Control Act's caps as
still in force and not yet renegotiated -- all of which place it before the
Bipartisan Budget Act of 2019 (enacted August 2019, which raised the
FY2020/FY2021 caps this letter is still urging Congress to hold the line
on). One of its signers, Tom Graves, left Congress 2020-10-04, bounding it
from the other side. Filed with precision "year" and date 2019-06-30 (the
approximate-date convention, #488), source explaining the reasoning; this
is a judgment call on content alone, not a hard date, and is flagged as
such in its own entry below.

Authorship
-----------
Every legible signer is filed individually. One letter
(HQNAAOY3JVRNF5AZ5ZFUITYMCB4CRAUC, the second BSTF letter) and
FVMM66ORIA74YD6BPR5GC6NWRSOLMZYJ are each signed by the Task Force itself
plus several plain members with no stated RSC-wide Chairman alongside them
-- the Task Force Chairman (or, on FVMM66ORIA, the RSC's own Chairman
Mike Johnson, present without a separate Task Force Chairman cosigner) is
primary by the existing ROLE_RANK scheme with no new entries needed.

No new ROLE_RANK entries were needed: "chair" (0) for whoever signs as RSC
Chairman (Mike Johnson throughout this batch), "task_force_chair" (21) for
each Task Force's own Chairman (Andy Barr, Jim Banks, Greg Gianforte, Roger
Marshall, Joe Wilson), and "cosigner" (9) for every plain member who signs
with no stated RSC title.

Furniture-firing false positives caught and dropped (qa/QA-analysis-
subject-analysis.md's "tag() can fire on a letter's furniture" section) --
found across all five 27 April 2020 task-force letters plus the Coalition
letter and the Budget Caps letter, and worth stating once since the same
two traps recur on every one of them:
- "DOE" (Department of Energy): every hit traces to the substring "doe"
  inside the word "does" ("does not jeopardize..."), never to an actual
  Department of Energy mention. The same "DOE"/"does" collision the New
  Democrat Coalition batch already documented for this project (qa/QA-
  committee-caucus-letters-tracker.md's NDC row), recurring here
  independently.
- "Banking": every hit traces to the surname "Banks" (Rep. Jim Banks, the
  RSC Budget & Spending Task Force's own Chairman, named in the
  letterhead's closing signature block or cc'd body text), never to any
  banking-policy content.
Both are dropped from every digest below where they fired.

Subjects: the committee's own name
---------------------------------
"Republican Study Committee" has the same kind=topic/kind=organization
registration gap documented in qa/QA-analysis-committees-and-caucuses.md
section 3 (see this batch's sibling script,
build/file_caucus_rsc_tomprice_batch1.py, for the full explanation and why
this session could not fix vocabulary/terms.csv directly). Filed as a topic
on every letter below: all eight substantively identify themselves as the
RSC's own voice (opening sentence, letterhead, or closing signature block),
including the Coalition letter, which is not RSC's own letter but is
substantively about the RSC's fiscal-responsibility record throughout.

New vocabulary added (acting in the combined PC+Mac role; every addition is
an accepted vocabulary/reviews.csv merge, never a hand-added vocabulary/
terms.csv row) -- all four confirmed directly from the Coalition letter's
own signature block, UIJHH2U6FVVJTZKUAA4CHXTDHSQ6ODJC: ALEC Action, AMAC
Action, American Transparency, ForAmerica (all organization, Nonprofits).
The other 13 organizations the same letter names (Heritage Action for
America, Council for Citizens Against Government Waste, FreedomWorks,
Taxpayers Protection Alliance, R Street Institute, Americans for Tax
Reform, Heartland Institute, Eagle Forum, Texas Public Policy Foundation,
Independent Women's Forum, Independent Women's Voice, American
Conservative Union, National Taxpayers Union, Taxpayers for Common Sense)
were already in the vocabulary.

The Coalition letter itself (UIJHH2U6FVVJTZKUAA4CHXTDHSQ6ODJC) is signed
only by the 17 outside organizations' own executives -- no member of
Congress signs it -- so it is filed with `direction: to`, no author row,
per qa/QA-analysis-committees-and-caucuses.md section 1's rule for mail a
committee's site hosts but did not write. It names RSC Chairman Mike
Johnson and Budget & Spending Task Force Chairman Jim Banks in its body
text (praising their own, separately-filed letter) without either of them
signing or being addressed -- a genuine mention, filed in
vocabulary/letter-mentions.csv, not left loose in topics (qa/QA-analysis-
subject-analysis.md's "three things a member's name can be" rule).

Recipients
----------
All eight letters (including the Coalition letter) are addressed to the
same four congressional leaders -- Speaker Pelosi, Senate Majority Leader
McConnell, House Republican/Minority Leader McCarthy and Senate Minority/
Democratic Leader Schumer -- under varying exact title wordings across
letters (the same four people throughout). Filed using the existing
accepted joint recipient decision "Nancy Pelosi And Mitch McConnell And
Charles E. Schumer And Kevin McCarthy" (vocabulary/reviews.csv, bioguides
P000197;M000355;S000148;M001165), first accepted for the chc.house.gov
batch -- reused here rather than creating a duplicate joint decision for
the same four people.
"""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VOCAB = ROOT / "vocabulary"
SRC = "Claude, caucus-letters batch (rsc-pfluger.house.gov)"
RSC = "Republican Study Committee"
LEADERSHIP = "Nancy Pelosi And Mitch McConnell And Charles E. Schumer And Kevin McCarthy"
LEADERSHIP_CAPACITY = ("As recipients: Speaker Pelosi, Senate Majority Leader McConnell, "
                       "House Republican/Minority Leader McCarthy and Senate Minority/"
                       "Democratic Leader Schumer")

ENTRIES = []


def entry(d, authors, date, date_precision, title, recipient, rdetail, topics,
          note, direction="", mentions=None, needs_review=False, capacity=""):
    ENTRIES.append(dict(d=d, authors=authors, date=date,
                         date_precision=date_precision, title=title,
                         recipient=recipient, rdetail=rdetail, topics=topics,
                         note=note, direction=direction, capacity=capacity,
                         mentions=mentions or [], needs_review=needs_review))


entry('Q2LDNLWXCENJQFKHZHVJ65SDGM5HVI2Z',
      [('J000299', 'chair', 'Mike Johnson', "printed '(LA-04) / Chairman, Republican Study Committee'"),
       ('B001282', 'task_force_chair', 'Andy Barr', "printed '(KY-06) / Chairman, RSC American Worker Task Force'")],
      '2020-04-27', 'day',
      "On COVID-19 Worker-Centric Policy Recommendations — to Congressional Leadership, as Chairman of the Republican Study Committee, joined by the American Worker Task Force Chairman, 27 April 2020",
      LEADERSHIP,
      "addressed to Speaker Pelosi, Minority Leader McCarthy, Majority Leader McConnell and Minority Leader Schumer; signed by RSC Chairman Johnson and American Worker Task Force Chairman Barr",
      ['COVID-19', 'Jobs', 'Gig work', 'Health care', 'Education', 'Public health', 'Regulation', 'Taxes', 'Republican Study Committee'],
      "RSC Chairman Johnson and American Worker Task Force Chairman Barr offer 11 COVID-19 recovery recommendations (the NEW GIG Act, worker-upskilling tax deductibility, occupational-licensing reform, housing-voucher portability, and more) to the four congressional leaders.",
      capacity=LEADERSHIP_CAPACITY,
      )

entry('N7T67TKV6YENKZ7VRKL36TAABFRWTQWF',
      [('J000299', 'chair', 'Mike Johnson', "printed '(LA-04) / Chairman, Republican Study Committee'"),
       ('B001299', 'task_force_chair', 'Jim Banks', "printed '(IN-03) / Chairman, RSC Budget and Spending Task Force'")],
      '2020-04-27', 'day',
      "On Offsetting COVID-19 Spending and Long-Term Spending Control — to Congressional Leadership, as Chairman of the Republican Study Committee, joined by the Budget and Spending Task Force Chairman, 27 April 2020",
      LEADERSHIP,
      "addressed to Speaker Pelosi, Minority Leader McCarthy, Majority Leader McConnell and Minority Leader Schumer; signed by RSC Chairman Johnson and Budget & Spending Task Force Chairman Banks",
      ['Budget Control Act', 'Budgets', 'CARES Act', 'COVID-19', 'Taxes', 'Office of Management and Budget', 'Republican Study Committee'],
      "RSC Chairman Johnson and Budget & Spending Task Force Chairman Banks urge Congress to offset future COVID-19 deficits (citing the RSC's own FY2020 budget's $10 trillion in reforms) and enact a long-term spending-control mechanism as the Budget Control Act's caps expire. 'DOE' and 'Banking' hits both dropped as furniture -- traced to 'does not' and Rep. Banks's own surname, never real Department of Energy or banking-policy content.",
      capacity=LEADERSHIP_CAPACITY,
      )

entry('4GCERPYR3JQKAPXZHH5PZVLK7W2CYPXA',
      [('J000299', 'chair', 'Mike Johnson', "printed '(LA-04) / Chairman, Republican Study Committee'"),
       ('G000584', 'task_force_chair', 'Greg Gianforte', "printed '(MT-AL) / Chairman, RSC GEAR Task Force'")],
      '2020-04-27', 'day',
      "On Streamlining Federal Hiring, Office Space and Payments During COVID-19 — to Congressional Leadership, as Chairman of the Republican Study Committee, joined by the Government Efficiency, Accountability and Reform Task Force Chairman, 27 April 2020",
      LEADERSHIP,
      "addressed to Speaker Pelosi, Minority Leader McCarthy, Majority Leader McConnell and Minority Leader Schumer; signed by RSC Chairman Johnson and GEAR Task Force Chairman Gianforte",
      ['CARES Act', 'COVID-19', 'Federal workforce', 'Department of Housing and Urban Development', 'Health care', 'Jobs', 'Securities and Exchange Commission', 'Social Security Administration', 'Republican Study Committee'],
      "RSC Chairman Johnson and GEAR Task Force Chairman Gianforte recommend streamlined federal hiring/pay for high-skilled employees, the Eliminate Agency Excess Space Act, the Stopping Improper Payments to Deceased People Act (citing a 6.5-million-deceased-recipient SSA IG finding), and permitting-process reform. 'DOE' dropped as a furniture false positive ('does not').",
      capacity=LEADERSHIP_CAPACITY,
      )

entry('KROT4Z2AMJFGSC2V4UIYB54LLV3Z7SLO',
      [('J000299', 'chair', 'Mike Johnson', "printed '(LA-04) / Chairman, Republican Study Committee'"),
       ('M001198', 'task_force_chair', 'Roger Marshall, M.D.', "printed '(KS-01) / Chairman, RSC Health Care Task Force'")],
      '2020-04-27', 'day',
      "On Health Care Policy Priorities During COVID-19 — to Congressional Leadership, as Chairman of the Republican Study Committee, joined by the Health Care Task Force Chairman, 27 April 2020",
      LEADERSHIP,
      "addressed to Speaker Pelosi, Minority Leader McCarthy, Majority Leader McConnell and Minority Leader Schumer; signed by RSC Chairman Johnson and Health Care Task Force Chairman Marshall",
      ['CARES Act', 'COVID-19', 'Centers for Medicare and Medicaid Services', 'Food and Drug Administration', 'Health care', 'Prescription drugs', 'Telehealth', 'Republican Study Committee'],
      "RSC Chairman Johnson and Health Care Task Force Chairman Marshall recommend suspending the HSA/high-deductible-plan link, FDA fast-tracking tests already approved abroad, onshoring drug manufacturing, EUREKA prize competitions, and expanded telemedicine, citing CARES Act and Trump-administration actions already taken. 'DOE' dropped as furniture (traces to 'does not').",
      capacity=LEADERSHIP_CAPACITY,
      )

entry('5KNNYXJYIJGYISEWSVWNNNMFYBUHUMAX',
      [('J000299', 'chair', 'Mike Johnson', "printed '(LA-04) / Chairman, Republican Study Committee'"),
       ('W000795', 'task_force_chair', 'Joe Wilson', "printed '(SC-02) / Chairman, RSC National Security & Foreign Affairs Task Force'")],
      '2020-04-27', 'day',
      "On Holding China Accountable for COVID-19 — to Congressional Leadership, as Chairman of the Republican Study Committee, joined by the National Security and Foreign Affairs Task Force Chairman, 27 April 2020",
      LEADERSHIP,
      "addressed to Speaker Pelosi, Minority Leader McCarthy, Majority Leader McConnell and Minority Leader Schumer; signed by RSC Chairman Johnson and National Security & Foreign Affairs Task Force Chairman Wilson",
      ['COVID-19', 'China', 'Defense', 'Education', 'Public health', 'World Health Organization', 'Taiwan', 'Republican Study Committee'],
      "RSC Chairman Johnson and National Security & Foreign Affairs Task Force Chairman Wilson press for sanctions on COVID-19 cover-up officials, China Daily restrictions, tighter FARA/Confucius-Institute disclosure, a WHO probe, and Taiwan's WHO observer status, citing Dr. Li Wenliang's arrest and death and Chinese disinformation blaming the U.S. military for the virus. 'Taiwan' and 'Defense' are hand-added (both are 'hand-filed only' entries in build/topics.py's SUBJECTS, with no auto-match words, per that file's own convention) after tracing them to real text ('ensure Taiwan's membership in the WHO'; 'claiming that COVID-19 was created by the U.S. military').",
      capacity=LEADERSHIP_CAPACITY,
      )

entry('HQNAAOY3JVRNF5AZ5ZFUITYMCB4CRAUC',
      [('B001299', 'task_force_chair', 'Jim Banks', "printed '(IN-03) / Chairman, RSC Budget and Spending Task Force'; no RSC-wide Chairman co-signs this letter, so Banks is primary by the existing ROLE_RANK scheme"),
       ('E000298', 'cosigner', 'Ron Estes', "printed '(KS-04) / Member of Congress'"),
       ('A000375', 'cosigner', 'Jodey Arrington', "printed '(TX-19) / Member of Congress'"),
       ('K000388', 'cosigner', 'Trent Kelly', "printed '(MS-01) / Member of Congress'"),
       ('L000564', 'cosigner', 'Doug Lamborn', "printed '(CO-05) / Member of Congress'"),
       ('W000815', 'cosigner', 'Brad Wenstrup', "printed '(OH-02) / Member of Congress'"),
       ('S001214', 'cosigner', 'Greg Steube', "printed '(FL-17) / Member of Congress'"),
       ('Y000065', 'cosigner', 'Ted S. Yoho, D.V.M.', "printed '(FL-03) / Member of Congress'")],
      '2020-05-12', 'day',
      "On Opposing Unrestricted Federal Bailouts of State and Local Governments — to Congressional Leadership, as Chairman of the RSC Budget and Spending Task Force, joined by seven members, 12 May 2020",
      LEADERSHIP,
      "addressed to Speaker Pelosi, Republican Leader McCarthy, Majority Leader McConnell and Minority Leader Schumer; signed by Budget & Spending Task Force Chairman Banks and seven plain members",
      ['COVID-19', 'Disasters', 'Education', 'Jobs', 'Medicaid', 'Retirement', 'Taxes', 'Republican Study Committee'],
      "Task Force Chairman Banks and seven members oppose unrestricted federal bailouts of state and local governments, citing New York/Illinois/New Jersey's underfunded pensions and rainy-day funds and the $320+ billion already provided for pandemic response, Medicaid/SNAP, education and childcare. 'Banking' dropped as furniture (traces to Rep. Banks's own surname in the signature block, not banking policy).",
      capacity=LEADERSHIP_CAPACITY,
      )

entry('UIJHH2U6FVVJTZKUAA4CHXTDHSQ6ODJC',
      [],
      '2020-04-30', 'day',
      "On Supporting the RSC's Call for COVID-19 Spending Offsets — a Conservative Coalition to Congressional Leadership, 30 April 2020",
      LEADERSHIP,
      "addressed to Speaker Pelosi, Minority Leader McCarthy, Majority Leader McConnell and Minority Leader Schumer; signed by the leaders of 17 outside conservative/fiscal organizations, no member of Congress -- not the RSC's own letter, mail hosted on its site in support of it (qa/QA-analysis-committees-and-caucuses.md section 1)",
      ['Republican Study Committee', 'Budget Control Act', 'Budgets', 'COVID-19', 'Jobs', 'Taxes',
       'Heritage Action for America', 'Council for Citizens Against Government Waste', 'FreedomWorks',
       'Taxpayers Protection Alliance', 'R Street Institute', 'Americans for Tax Reform', 'Heartland Institute',
       'Eagle Forum', 'Texas Public Policy Foundation', "Independent Women's Forum", "Independent Women's Voice",
       'American Transparency', 'ForAmerica', 'American Conservative Union', 'National Taxpayers Union',
       'ALEC Action', 'Taxpayers for Common Sense', 'AMAC Action'],
      "17 conservative/fiscal organizations (Heritage Action, FreedomWorks, ATR, ALEC Action, AMAC Action and 12 others) applaud and endorse RSC Chairman Johnson and Budget & Spending Task Force Chairman Banks's 27 April letter calling for COVID-19 spending offsets and a long-term spending-control mechanism, citing the RSC's 2011 'Cut, Cap, and Balance' plan.",
      direction='to',
      mentions=[('J000299', 'Mike Johnson', "praised in the body text for his 27 April letter on spending offsets; neither author nor recipient of this letter"),
                ('B001299', 'Jim Banks', "praised in the body text alongside Johnson; neither author nor recipient of this letter")],
      capacity=LEADERSHIP_CAPACITY,
      )

entry('FVMM66ORIA74YD6BPR5GC6NWRSOLMZYJ',
      [('J000299', 'chair', 'Mike Johnson', "printed 'RSC Chairman Mike Johnson'; no separate RSC-wide chair/task-force-chair distinction stated on this letter beyond the task force's own collective signature"),
       ('G000560', 'cosigner', 'Tom Graves', "printed 'Rep. Tom Graves'"),
       ('L000564', 'cosigner', 'Doug Lamborn', "printed 'Rep. Doug Lamborn'"),
       ('W000816', 'cosigner', 'Roger Williams', "printed 'Rep. Roger Williams'"),
       ('D000626', 'cosigner', 'Warren Davidson', "printed 'Rep. Warren Davidson'"),
       ('K000388', 'cosigner', 'Trent Kelly', "printed 'Rep. Trent Kelly'"),
       ('W000815', 'cosigner', 'Brad Wenstrup', "printed 'Rep. Brad Wenstrup'"),
       ('Y000065', 'cosigner', 'Ted S. Yoho, D.V.M.', "printed 'Rep. Ted S Yoho, D.V.M.'; rendered/OCR'd signature block, printed names legible even where signatures are cursive-garbled")],
      '2019-06-30', 'year',
      "On Holding the Line on Budget Control Act Discretionary Spending Caps — to Congressional Leadership, as the RSC Budget and Spending Task Force, ~2019",
      LEADERSHIP,
      "addressed to Speaker Pelosi, Senate Majority Leader McConnell, House Republican Leader McCarthy and Senate Democratic Leader Schumer; signed by RSC Chairman Johnson and seven RSC Budget & Spending Task Force members; undated in the text or file name -- dated from content (discusses the Bipartisan Budget Act of 2018 in the past tense and urges holding the FY2020/FY2021 caps the BCA set, placing it before the Bipartisan Budget Act of 2019's August 2019 enactment; signer Tom Graves left Congress 2020-10-04, bounding it from the other side), date approximate (#488)",
      ['Appropriations', 'Bipartisan Budget Act', 'Budget Control Act', 'Budgets', 'Republican Study Committee'],
      "RSC Chairman Johnson and seven Budget & Spending Task Force members urge Congress to hold the line on current-law FY2020/FY2021 discretionary spending caps rather than repeat the Bipartisan Budget Act of 2018's unoffset cap increase, and to extend a long-term spending-control mechanism before the BCA's caps expire. 'Banking' dropped as furniture (traces to Rep. Banks' surname -- though Banks does not sign this particular letter, the same collision recurs via a footnote/citation reference).",
      capacity=LEADERSHIP_CAPACITY,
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
            revw.writerow([d, "2026-12-12", "yes", "yes", "yes", filing,
                           e["note"], ""])
            if e["direction"]:
                dirw.writerow([d, e["direction"], e["rdetail"][:300]])
            for bioguide, name, relation in e["mentions"]:
                mw.writerow([d, name, "mentioned", relation])


if __name__ == "__main__":
    write_entries()
    print(f"wrote {len(ENTRIES)} filed entries, {len(HELD)} held")
