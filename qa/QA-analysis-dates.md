# QA-analysis-dates (step 5, REQUIRED)

Part of [QA-Analysis-methodology](QA-Analysis-methodology.md). The dating
order (#172, #488, #506, #652; Robin, 15–17 November 2026), with the tiers
in [METHODOLOGY.md](../METHODOLOGY.md) "Dating".

## The order: stop at the first that works

1. **The letter's own text**: letterhead or dateline. Read through OCR damage
   ("March 3I, 2023" is 31 March 2023). Check the year against the content:
   a dateline that predates what the letter cites is a typo (a 2018 dateline
   on a letter about COVID-19 is 2020; Zinke "Secretary" in January 2017 is
   2018). Say so in `date_source`.
2. **OCR first, if there is no dateline**: a missing date is often the OCR's
   fault. Re-read or re-OCR (QA-analysis-text) before going on.
3. **The content**, when it pins the date: a dated event, an official in
   office, a fiscal year, "the 116th Congress", a letter it replies to. Name
   the evidence.
4. **The file name**, when it carries a date, at the precision it gives,
   never later than the first capture. `date_source`: "file name: <name>".
5. **A received stamp** gives a date no earlier than the letter; mark it
   approximate.
6. **A funding request naming fiscal year N**: year N−1, precision `year`.
7. **Nothing works**: file it anyway, with no date row; the note says
   "date approximate" (#488). **Never hold a letter for its date.**

## How dates are stored

- A full ISO date with a precision: `day`; `month` as YYYY-MM-01; `year` as
  YYYY-06-30 (or the first capture that year).
- Never later than the file's first capture (#652).
- The date must leave the posting with a member who held the address then
  (the holder check at merge). Since 17 November 2026 the true date is still recorded: when a date finds no holder because an
  older letter was posted later (another member's letter, a caucus's earlier
  letters, an agency letter a member re-posted), the build places the posting
  by its first capture, flagged `posted_later` (Robin, 17 November 2026,
  #239, #1284; QA-analysis-authorship step 5, case 4). A date that is simply
  wrong (a misread year) is corrected from the content, never forced.
- Write a `letter-dates.csv` row only when the date differs from the published
  one.

**A letter dated before the 105th Congress (3 January 1997, this project's
own starting point) needs no special rule of its own** (Robin, 15 December
2026, #2163/#2164): the project's coverage is "every Congress from the
105th on," not "every letter dated from the 105th on" — a letter a member,
caucus, or committee posted later, however old, is subject to the same
tests as any other letter (letter determination, authorship,
[QA-analysis-filing-determination](QA-analysis-filing-determination.md)'s
site-connection test for a non-member author), never an extra date-based
cutoff. In practice this mostly collapses the question into "is it
member-authored, or does it pass the site-connection test" regardless of
how old it is — three letters that only survived under the old, broader
rule (a non-member writing to, or about, a member, posted by an unconnected
third party, or to a non-member entirely) were discarded on exactly this
basis (#2163). The still-open `1980 <= year` floor in
`test_vocabulary_by_hand.py`'s `test_dates` is a separate, narrower check
(keeps obvious date-OCR errors out, not a scope rule) and untouched by
this.

## Troubleshooting

**A letter stuck on tier 3 or 4 (scan timestamp or harvest only) is almost
always a text problem, not a dating problem.** Tier 1 only exists where there
is text to read, so the fix is OCR/text recovery, not a better date-guessing
rule. #191 measured this directly: before OCR was available, 40.0% of
postings sat on tier 3/4; once it was, that fell to 2.2%. Before spending
time on a tier-3/4 letter's date, check
[docs/methodologies/ocr-recovery-status.md](../docs/methodologies/ocr-recovery-status.md)'s
recovery order first — most of these letters just need their text recovered,
after which the letterhead settles the date automatically.

**Correcting a digest's date in `letter-dates.csv` does not update a written-
out date anywhere else.** Several other files carry the same date spelled out
in prose -- `letter-topics.csv`'s note, `letters-reviewed.csv`'s note, a
companion/follow-up digest's "see also" note, `letter-titles.csv`'s title
itself -- and none of them derive from `letter-dates.csv` at build time; each
is its own hand-written text. #1932/#1933 corrected
`JAXGOYMHE2M42BBTY63CTAUU5MWENU5T`'s date in `letter-dates.csv` (4 March 2021
-> 7 August 2024) but initially missed that `letter-topics.csv` and
`letters-reviewed.csv` both still wrote out the letter's date in prose, and
got the day wrong there too ("4 August 2024", a transcription slip, not the
corrected "7 August 2024"). **Whenever a digest's date is corrected, grep
every vocabulary file for that digest and fix any other place its date
appears in words, not just the `letter-dates.csv` row** -- and double-check
the written-out date you substitute against the letter's own text again,
rather than retyping a figure from memory.

**`date_best`/the parsed record's raw date is not the date to resolve a
signer or cosigner against.** `build/resolve_cosigners.py`'s `digest_info()`
uses the same letterhead-promoted date `build_site.py` prefers (hand date,
else letterhead, else `date_best`) specifically because the raw `date_best`
was six years wrong on the letter that produced #124's Kamala Harris → Andy
Harris misattribution: a date read straight from the file pushed the true
signer (Harris, the senator) outside her term while pulling a same-surname
House member (Harris, the representative) inside his. Any new tool that
matches a signer, cosigner, or officeholder against a Congress or a date
range should use the same promoted-date order, never the file's raw date
field directly.
