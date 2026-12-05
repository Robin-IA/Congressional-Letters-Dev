# QA-analysis-recipients (step 3)

Part of [QA-Analysis-methodology](QA-Analysis-methodology.md).

**A recipient is not a separate requirement of the analysis** (Robin,
17 November 2026). It does two jobs:

1. **Letter determination** (step 1): an addressee is part of what makes a
   letter (test 1), and a letter *to* a member or congressional group belongs
   to Congress (test 2).
2. **A name**: every other recipient is a name subject (step 4), filed under
   its organization, company, nonprofit, government agency or government
   office, like any other name the letter carries.

**The exception is Congress.** A letter to members of Congress, or to a
congressional committee or caucus, is listed under the recipient's name,
marked **"As recipient"** (#352), in addition to its authors.

Read the address block, then the salutation, then the body. A letter is never
held for want of a recipient.

## Congress: "As recipient"

| What you find | Record |
| --- | --- |
| A member, or several, named | each member, "As recipient" (several: a `joint` row of Bioguide IDs) |
| A committee's or caucus's members named (a chair and ranking member) | those members, "As recipient"; the committee is also a name (step 4) |
| A committee or caucus, no member named ("To the Committee on Finance") | the committee or caucus, "As recipient" (Robin, 17 November 2026) |
| No addressee, plainly directed at the posting member by others (a support letter for their bill) | the posting member, "As recipient, from Sen. X's website" |
| "Dear Colleague" to one chamber | United States Senate / United States House of Representatives |
| Addressed to both chambers generically ("To the Members of the United States Congress"), not one, even when posted on a single member's site | United States Congress -- a group recipient, not held as an unprecedented cross-chamber case (Robin, #1678) |

## Everyone else: a name

| What you find | Record |
| --- | --- |
| A federal, state, local or foreign official | the **office**, never the person: "to Secretary Austin" → Department of Defense; Governor of Ohio; Mayor of Denver |
| A company, organization or nonprofit, or its CEO or staff | the organization, never the person |
| Several of these | each one |
| No addressee, written by the member (open letter, notice) | none: `(no recipient)` |
| A private person (including a former official writing after leaving office) | none: `(no recipient)`; the name stays in the title |
| A reused form letter addressed generically ("your airline," "your agency") and evidently sent to several different, unnamed recipients, with this posting's own copy not naming which one | none: `(no recipient)` (Robin, #1678) -- not a reason to hold or discard; file on the letter's other merits, with subjects covering what it's about (here: Aviation, Airlines) plus every co-signer |

Each of these is **listed among the letter's names** in `letter-topics.csv`
and counts toward the 4 subjects (step 4). One `letter-recipients.csv` row
still records the first one (or a `joint` row of several offices), because
the explorer shows a government office as the letter's "to" line.

## An ad hoc or unnamed-leadership committee still gets a term (#1681)

The "committee or caucus, no member named" row above covers a **standing**
committee ("the Committee on Finance") cleanly, because it already has a
term. It applies just as much to an **ad hoc body with no standing name and
no chairs named** -- a conference committee addressed only as "Dear Farm
Bill Conferees," with neither a named chair (the committee-merge
convention) nor named individual signers on the other side (the
joint-bioguide convention) to fall back on. Robin's decision (4 December
2026, #1681): **this is still a letter, and the missing convention is not a
reason to hold it** -- file it under the author and under the committee
itself as recipient, the same as any other committee. If no term exists yet
for that body, add one (an ad hoc "`<Name> Conference Committee`" term,
`kind: organization`, `broader: Joint committees`, the same way
`Budget Conference Committee` and `Farm Bill Conference Committee` were
added), rather than treating the absence of an existing term as a reason the
letter can't be filed.

**More generally: a recipient identified only by role, body or
organization -- never a named person -- still gets filed under that
role/body/organization**, the same rule the "Everyone else" table already
states for an office or company. A missing *name* is never a reason to hold
a letter; only a missing *term* is, and a missing term is fixed by adding
one, not by leaving the letter held indefinitely.

**No recipient at all is not disqualifying either.** Per this file's own
opening rule, "a letter is never held for want of a recipient" -- a letter
with no addressee of any kind (an open letter, a public notice, one
genuinely written with nobody named) still gets `(no recipient)` and is
otherwise read and filed on its other merits (author, date, subjects). Only
letter determination itself (test 1/2 in step 1) can disqualify a posting as
not a letter; a recipient gap never does.

## A class-noun fallback still needs real subjects (#164)

When an address block names several people `recipient_canonical` can't
resolve to individuals or one organization, it falls back to a group noun --
"Congressional leadership", "Oil Executives", "Banks", "Governors". That
noun is a legitimate recipient and belongs in `letter-topics.csv` like any
other name, but it is not a substitute for the letter's own subjects: see
[QA-analysis-subject-analysis.md](QA-analysis-subject-analysis.md#a-class-noun-recipient-is-not-a-subject-164)
for why a letter can't stop there.

## Capacity (2 December 2026)

When a congressional recipient is addressed **in a named capacity** -- a
caucus, a committee, a chairmanship or ranking membership -- that capacity
is recorded in `letter-recipients.csv`'s `capacity` column (georgiawebgurl's
example: "Elizabeth Warren (Recipient, As Member of the Eastern States
Caucus)"), not re-derived from a second bare name in `letter-topics.csv`
([QA-analysis-subject-analysis](QA-analysis-subject-analysis.md) has the
three-way distinction this is part of). It is blank when no capacity was
read, which is most rows: the column is filled in as letters are read,
including mechanically for a role title ("Chairman", "Ranking Member",
"Speaker", "Majority/Minority Leader" or "Whip") the letter's own address
block states next to the recipient's name, checked against the committee or
caucus the same block names. A mechanically-filled capacity is a best
effort, not a verified reading -- a multi-addressee letter's OCR can
misattribute one addressee's committee to another nearby in the text
(#1427 found "Speaker, Committee on Ways and Means" for Paul Ryan, Ways and
Means being Kevin Brady's, the next addressee down the page) -- so treat a
mechanically-filled capacity the way any unread field is treated, and
correct it by hand when a letter is read properly rather than trusting it
as finished.

A **secondary addressee** -- one of several members a letter is written to,
where only the first became this digest's single `letter-recipients.csv`
row -- keeps its bare name in `letter-topics.csv` exactly as today; there is
no second `letter-recipients.csv` row to attach a capacity to until that
one-row-per-letter design changes. Reading one by hand and finding a
capacity worth recording for them is still worthwhile groundwork for that
future change, even with nowhere to put it today.

## CC'd (2 December 2026)

A member named only on a letter's **cc line** -- not the addressee, not an
author -- is still recorded as a recipient (`letter-recipients.csv`), with
the `capacity` column noting it: "Recipient, cc only" (or, with a role,
"Recipient, cc only, As Member of the Eastern States Caucus", following the
existing capacity format). A cc'd member does **not** count toward the
4-subject minimum, same as any other "As recipient" case
([QA-analysis-subject-analysis](QA-analysis-subject-analysis.md)) -- being
cc'd doesn't make the letter more about them.

Found while chasing #1541 (Sen. Crapo's site held a Western Governors'
Association letter to Senate EPW leadership that cc'd him, among others, and
had been filed only as "kept as presumed supplement" with no confirmed
relation -- cc status was never checked). **Whenever a letter or
supplemented resource's only connection to the member whose site posted it
is a cc, and that resource was filed as a presumed supplement or otherwise
kept without the relation being confirmed, file an issue** rather than
leaving it as an unconfirmed guess or silently treating the cc the same as
a true addressee -- being cc'd explains *why* the posting member's office
kept a copy, but does not by itself confirm the letter belongs to them
the way being the addressee or an author would. The issue follows
[QA-analysis-supplements](QA-analysis-supplements.md)'s own missing-letter
issue format (the cc'd member, the true author/addressee if known, the
topic and date, and which resource(s) are kept pending a confirmed
relation).

## Terms

- The term must exist. The Mac adds a missing one (kind `organization` or
  `office`, a `broader` node in the house form: "Florida Attorney General",
  "Governor of X", "Embassy of X", "U.S. Embassy in X", "Mayor of X",
  "X state government agencies", "X local government and agencies"); the PC
  holds the letter and lists the name in the **Names** section of the batch's
  "vocabulary needed" issue, as for any other name.
- A label never ends in a parenthetical ("Mayor of Chicago", not "Mayor of
  Chicago (Illinois)"): the matcher strips it.
- An official's name is kept searchable as an `officeholder` row on the office,
  and in the title.
