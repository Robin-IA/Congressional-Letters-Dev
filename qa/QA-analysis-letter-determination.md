# QA-analysis-letter-determination (step 1, REQUIRED)

Part of [QA-Analysis-methodology](QA-Analysis-methodology.md). **Every
posting gets this determination**, read from its OCR, never from its file
name or title. Robin's criteria (16–17 November 2026; #411, #496, #515,
#1207). The discard folder and its file are described in
[letters-discarded/README.md](../letters-discarded/README.md).

## Test 1: is it a letter?

A letter has **an addressee** (a person, office, company or organization:
an inside address, a salutation, "Dear Colleague") and **a signer** (a printed
name, or a signature standing in for it). A date and a named recipient are
preferred, not required. The addressee is where the recipient comes from
([QA-analysis-recipients](QA-analysis-recipients.md)).

**Not a letter, whoever posted it** → discard:
- a press or news release, even one quoting a member's letter in full;
- a resolution; a newsletter or report to constituents;
- bill text, a Federal Register page, floor remarks, a speech;
- an issue brief, report, research memorandum or instruction sheet;
- testimony or a statement for a hearing or roundtable, even headed "To:" a
  member; a sworn declaration;
- a ceremonial greeting with no addressee; a web page;
- a blank form or template with blank fields;
- vendor quotes, schedules or forms sent with a funding request;
- an exhibit (bank statement, check, e-mail printout, interview notes);
- a **formulaic compliance filing**: a member's own financial-disclosure
  certification, or a congressionally directed spending (CDS) /
  pecuniary-interest certification required before an earmark request (Senate
  Rule XLIV para. 9) -- these read as addressed to a committee chair and
  signed by a member, so they pass test 1's surface check, but they are a
  member's own routine compliance filing, not committee- or member-authored
  correspondence (#2020, 12 December 2026: 2,136 of these found filed as
  "letters" on `appropriations.senate.gov` alone -- 710 disclosure
  certifications, 1,426 CDS certifications -- a committee site's own
  harvest is where this pattern shows up, since both genres are posted on
  the committee's site by rule, not the member's own).

**A bundle** (several letters in one file) is decided as a whole: kept if any
letter in it passes test 2, and filed as one record (QA-analysis-text step 4;
Robin, 17 November 2026, #1226).

**Drafts** (Robin, 17 November 2026, #183, #180). A letter posted with its
template placeholders unfilled is still a letter, and kept:
- **Day left blank** ("July ___, 2018", "March XX, 2023") on a letter that is
  otherwise signed and addressed: an ordinary letter, dated to the month
  (QA-analysis-dates). Not a draft.
- **Unfinished draft**: the addressee or the signers are missing: a
  placeholder ("[ADDRESS BLOCK]", "[Company]", "[SIGNATURES]") or blank
  signature lines with no names. A missing date alone ("[DATE]" on a signed,
  addressed letter) is not a draft. Kept and **marked**: the title ends "— a draft"
  (QA-analysis-titles) and the note begins "Draft:". Search the posting
  member's letters for **the version that was sent**; when it is held, link
  the two in `vocabulary/letter-related.csv` with relation `draft_of` (draft
  first). The explorer then shows "Draft of: …" on the draft and "Sent
  version: …" on the letter. A draft is never discarded for being a draft.

**Still a letter**: a member's mail-merge or form letter to a class of people
("Dear Mayor/Chief", "Dear Recommender") is the member's correspondence; file
it with no recipient.

**Still a letter**: a member's **letter to the editor**, addressed to a
newspaper (Robin, 18 November 2026, #1330); the newspaper is a name. A
"welcome to my web page" message is a web page, discarded under test 1;
one that says more than a welcome is read as a letter (#1332).

**Not a letter: an op-ed or column that mentions a newspaper, with no
addressee** (Robin, 8 December 2026, #242). The bullet above is for a letter
genuinely addressed to a newspaper or its editor — test 1's ordinary
addressee requirement, just naming an institution instead of a person. It is
not a carve-out for anything that discusses what a newspaper printed. A
piece that opens straight into argument, with no salutation or addressee at
all, fails test 1 the same as any other unaddressed writing, whatever it is
about. Two examples read and discarded on this basis:
- Blumenauer's `Lettertoeditorillegallogging.doc` (digest
  `F7DSLALE3DWG5PPNKPAX27IN6DEG3YN5`, dated 17 April 2007): opens "The illegal
  timber trade is an affront to..." citing a specific Washington Post article
  by headline and date, and closes with his name, title and city — a
  signature, but no salutation or addressee anywhere in it.
- King's `letter-to-des-moines-register-from-congressman-steve-king` (digest
  `KJEBZ2PE6GZZ2XS5ZLSU73HBWW3KZKIH`, dated 21 May 2004): the site's own
  category is "Column", formatted as a press release ("FOR IMMEDIATE
  RELEASE", with a press contact's name, phone and fax), opening "The Des
  Moines Register has called..." straight into argument. No salutation.

## Test 2: does it belong to Congress?

A letter is **kept** if any one holds:

1. **Written by a member of Congress, or several** — file under every
   member who authored it.
2. **Written by one or more members to one or more other members** — file
   the writers as authors, the addressees as recipients.
3. **Written by a congressional committee or caucus that does not name its
   own members individually** — file under the committee or caucus, and
   under the members too where that can be determined.
4. **Written by a member or members to a congressional committee or
   caucus** — file the writers as authors, the committee or caucus as
   recipient, and the committee's or caucus's own members as recipients
   too where that can be determined.
5. **Names a member, a member's district, or a congressional delegation**
   ("Nevada's congressional delegation"), without being addressed to one —
   kept regardless of who wrote it (unchanged by the 15 December 2026
   narrowing below; this is a different clause from "addressed to a
   member").
6. **A supplement to a member's letter**: an enclosure, a reply, a document
   the member's letter cites, or a letter on the same matter that the
   member posted with their own letter.
7. **Written by a non-member (an agency, office, organization, company,
   etc.) to one or more members or a committee/caucus, AND found posted on
   one of its own recipients' sites** (or a co-author's/co-recipient's):
   file the author under its own vocabulary term, **never as "part of
   Congress"**, and every named recipient as a recipient. (Robin,
   15 December 2026, #1646 — replaces the earlier, broader rule that kept
   *any* letter addressed to a member regardless of who wrote it or who
   posted it.)

**Point 7's site test is separate from what the letter names.** A
non-member-authored letter addressed to a member only belongs to Congress
by having actually reached that member — found on a site that isn't any of
its own authors' or recipients' doesn't establish that, and posting it
there is not something this project can assume was done with anyone's
permission. **A letter that fails point 7 only because of where it was
found, not whether it belongs to Congress, is raised as an issue for
review — never silently discarded**; these are rare, and each one is its
own judgment call, not a pattern to automate. Worked examples for every
point above are in
[QA-analysis-filing-determination](QA-analysis-filing-determination.md).

A letter for which **none** of the above holds is discarded.

**Campaign letters** (Robin, 17 November 2026, #411). A letter written as a
candidate or by a campaign (campaign letterhead or site, "paid for by",
fundraising, a campaign address) is **kept if it was written while its author
was serving in Congress**, and read and filed like any letter, its note saying
"campaign letter". One written **outside that service**, before the author
took office or after they left, is **discarded** ("campaign letter outside
congressional service"). Check the date against the author's service as in
QA-analysis-authorship step 5; a campaign letter with no date is dated by the
usual rules first, and is held for review, not discarded, if its date cannot
be settled.

### The supplement search (required before any test-2 discard)

The letter alone cannot show point 3. Search the OCR of every letter by the
posting member for the letter's distinctive words (sender, subject, case
name), and **read each candidate**:

- A member's letter on the same matter, posted with it → **keep, file, and
  link** in `vocabulary/letter-related.csv` (relation `supports`). Examples:
  the USGS request cited by Cantwell (#1207); HHS's notice to Teaching and
  Mentoring Communities and Cuellar's letter on the grantee; Hua Qu's letter
  to President Trump and Smith's letter to Pompeo on her husband.
- No candidate refers to it → discard, recording in the note what was read
  (`"supplement_checked": true` for the Mac's writer).

`mac_read.py write` runs the search and holds any test-2 discard it finds
candidates for.

## Who decides

The Mac decides discards by these tests (Robin, 17 November 2026). The PC
proposes them in one issue per batch ("Reading batch N: proposed discards").
A discard takes a posting out of the reading, not out of the collection.
