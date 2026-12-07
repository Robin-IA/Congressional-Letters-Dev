# Reading SOP: one authoritative pass, letter to filing

This is the single, current-state procedure for reading, QA'ing and filing
one letter, reconciled across every document that has ever stated a piece of
it. It is organized by decision, in the order a reader actually makes them,
not by source document. Each section states the rule to follow today and
links to the document(s) it came from for full detail, edge cases and
history.

**Precedence, when something here still looks wrong:** [qa/QA-Analysis-methodology.md](qa/QA-Analysis-methodology.md)
and its six linked `qa/QA-analysis-*.md` documents are the rules; where
[PC-READING.md](PC-READING.md) or [MAC-READING.md](MAC-READING.md) disagree with
them, the `qa/` documents win and the procedure doc is wrong. Everything
below already applies that precedence and, where a real conflict existed,
says so in a **Reconciled** note. Treat any future new decision the same
way: a dated "Robin, \<date\>" note in a `qa/` document or a discard/vocabulary
README beats an earlier, undated or more general statement anywhere else,
including an earlier passage in this same file.

Read [qa/QA-Analysis-methodology.md](qa/QA-Analysis-methodology.md) once at
the start of a reading session; it names every document below and the roles
(contributor/"PC" vs. maintainer/"Mac") that decide who may do what.

## Before anything: is this even in scope

Reading applies to one posting (one URL a letter was captured at), read from
its OCR or text layer, **never from its file name or title**
([QA-analysis-text.md](qa/QA-analysis-text.md) step 0,
[QA-analysis-letter-determination.md](qa/QA-analysis-letter-determination.md)).
Get enough of the text to decide everything below: short letters whole,
longer ones to a defined cap, opening the full record when a decision turns
on the part left out (text.md step 1).

## 0. Is there text to read at all?

Before any QA step runs, the letter must be readable. This gate fires
immediately after harvest/OCR and before step 1 — an unreadable letter never
reaches letter-determination, dating, titling or filing; it is held, with a
clear, stated reason, until it is readable or confirmed unrecoverable.

1. **Text layer, then OCR** (`build/thumbs.py`'s `extract_text`, then
   `build/ocr_letters.py`). A scan is "readable" once either gives at least
   `MIN_CHARS` (100) usable characters (`progress.py`'s own threshold).
2. **Still 0 usable characters after both?** Run this recovery sequence,
   in order, before holding it — it is nearly always one specific, known
   cause, not a mystery each time (traced from #1522/#1618, 2026-12-03):
   1. **Check the file size against the crawl byte cap signature**
      (exactly 5,242,880 bytes, #559/#398): if it matches, the crawl itself
      truncated the document mid-stream — this is not an image-only scan,
      and no amount of OCR will help the bytes that were never captured.
   2. **Try the salvage decoders** (`build/salvage_scan.py`: G4, JBIG2,
      JPEG2000) — built for exactly the truncated-raster case and worth
      running on any 0-char PDF, not only ones matching the exact byte-cap
      signature.
   3. **Still 0 chars? Check CDX for another capture of the same URL**
      (a plain `url=<exact url>&output=json` lookup — cheap, single-urlkey,
      not a domain scan). If a later or earlier capture exists at a
      different byte length, fetch it (`https://web.archive.org/web/<ts>id_/<url>`)
      and re-run steps 1–2 against it. A capture that recovers the letter is
      written under the **original record's digest** (the one already in
      `letters-raw.jsonl`/`letters-parsed.jsonl`), the same convention
      `thumbs.py`'s own "rescued-from-another-capture" outcome already uses
      — never a new digest for the same logical letter.
   4. **No alternate capture exists, or none of them render either:**
      genuinely unrecoverable through Wayback. File an issue naming the
      digest(s), the URL(s), and precisely *why* — "only one capture, all
      truncated the same way" is a different, more useful finding than "OCR
      failed," and tells the next reader there's nothing left to retry here
      without searching outside Wayback entirely (the sender's current site,
      a co-signer's copy, a committee record). Do not hold these
      individually in `letters-vocabulary-needs/letters.csv`: they are not
      a vocabulary problem, they are a text problem, and belong in the OCR
      issue thread instead.
3. **Report the sweep's scope, not just the one letter.** When this
   recovery runs at all, check the corpus-wide byte-cap signature count at
   the same time (a cheap, local, one-line scan of `data/letter-text.jsonl`)
   so a newly-added truncated letter is never mistaken for a brand-new kind
   of failure.

No text at all, and no recovery path → **held**, not discarded and not
filed. A letter recovered by any means above re-enters at step 1 of this
document as normal.

## 1. Is it a letter?

Two tests, in order
([QA-analysis-letter-determination.md](qa/QA-analysis-letter-determination.md),
[letters-discarded/README.md](letters-discarded/README.md)):

**Test 1 — does it have the shape of a letter?** An addressee (a person,
office, company or organization — an inside address, salutation, or "Dear
Colleague") and a signer (a printed name, or a signature standing in for
one). A date and a named recipient are preferred, never required.

Discard regardless of who posted it: a press/news release (even one quoting
a member's letter in full); a resolution; a newsletter or constituent
report; bill text, a Federal Register page, floor remarks, a speech; an
issue brief, report, research memorandum, **or office instruction sheet**;
testimony, a hearing statement, or a sworn declaration; a ceremonial
greeting with no addressee, or a bare "welcome to my site" web page; a
blank template; vendor quotes/schedules/forms accompanying a funding
request, **or any other form**; an exhibit (bank statement, check, email
printout, interview notes, deposition, database printout); a "Dear
Employer" reference.

> **Reconciled:** `letters-discarded/README.md` (1 December 2026) added
> "office instruction sheet" and "any other form" to the discard list, and
> extended the required supplement-search (below) to *any* resource type a
> letter references, not only another letter. `PC-READING.md` §5a (16–18
> November 2026) and `QA-analysis-letter-determination.md` predate this and
> don't mention either point — the discard README's later, more specific
> language governs.

Not disqualifying: a draft with unfilled placeholders (see Drafts, below); a
mail-merge/form letter to a class of recipients; a member's letter to the
editor (the newspaper is the name); a bundle of several letters in one file
(see Bundles, below); a campaign letter written *while* its author served in
Congress (see Campaign letters, below).

**Test 2 — does it belong to Congress?** Kept if any one holds: (a) written
by a member or congressional group; (b) written *to* a member/group, or
naming one; (c) a supplement to a member's letter — an enclosure, reply, or
document the letter cites, confirmed by **searching the posting member's own
letters, then the Wayback Machine if the corpus doesn't have it**, for
anything that cites it. No candidate found → discard (recording that the
search was done); a candidate found → keep, file, and link in
`letter-related.csv`. Full search procedure:
[QA-analysis-supplements.md](qa/QA-analysis-supplements.md) and, when a
single Wayback lookup isn't conclusive,
[QA-analysis-missing-letter-search.md](qa/QA-analysis-missing-letter-search.md).

Fails both → **discard**. A discard found later to actually support a held
letter is restored and linked, never left discarded
(`letters-discarded/README.md`, #1289).

**Drafts.** Missing addressee or signers (a placeholder like
`[ADDRESS BLOCK]`/`[SIGNATURES]`, or blank signature lines) → kept, title
ends "— a draft", note begins "Draft:", linked to its sent version (if
held) in `letter-related.csv` with relation `draft_of`. A blank day alone
("July ___, 2018") is **not** a draft — file it normally, dated to the
month.

**Bundles.** Several letters in one file → **one record for the whole
bundle**, never split and never filed under just the first letter inside.
Title names the bundle ("On Support for H.R. 3144 — NECA and others to
Speaker Ryan and Representative Newhouse, 12 June 2017"); every sender and
recipient organization/office inside is a name (counts toward subjects);
note begins "Bundle:" and lists each letter inside (sender, recipient,
date). Kept if *any* letter inside passes test 2; a non-letter part (press
release, memo, petition) inside doesn't disqualify it.

**Campaign letters.** Kept, noted "campaign letter", if written while the
author served in Congress. Written before taking office or after leaving →
propose as a discard ("campaign letter outside congressional service"). If
its date can't be settled, hold for review rather than discarding or filing.

**Duplicates.** Decided by [DEDUPLICATION.md](DEDUPLICATION.md): the same
letter posted more than once **by the same member** is a true duplicate (a
type of discard, reason "duplicate: \<primary digest\>", non-primary copy to
`letters-discarded/letters.csv` and `letter-duplicates.csv`); the same
letter posted by **different members** is one shared letter — every posting
stays, credited to its own member, linked via `letter-shared.csv`, never a
duplicate. Not a letter at all (e.g. a bare co-signer list posted
separately) is its own open question, not covered by either path.

**Not reasons to discard, ever:** no text (needs OCR, not a decision); only
part of a letter (goes on #252, left unfiled, not discarded); a true
duplicate (follows DEDUPLICATION.md, not an ad hoc call); no date or no
named recipient (filed anyway, per sections 3 and 4 below).

## 2. Author, and direction

Read the signature block, then the letterhead
([QA-analysis-authorship.md](qa/QA-analysis-authorship.md)). The posting
member is an author if they signed or are among the (legible) signers.

**Several members signed → resolve and file every one of them, no matter
how many.** Robin, 2026-12-03, correcting a shortcut taken on a 48-signer
letter: "file under all cosigners" is not negotiable past some count — a
large signature block is still read name by name to a bioguide and given
its own `letter-authors.csv` row (`role` = `cosigner`). Noting "co-signed
by N others" in the review note instead of resolving them is not an
acceptable substitute, however long the list.

**Signed on behalf of a committee or caucus as a body → files under that
committee/caucus too**, in addition to every individual signer, with
members listed when the letter lists them (#1620, 2026-12-06, settles the
signal and the filing mechanism below; this is purely additive, never a
substitute for the individual-signer rows above).

**The signal** is the letter *speaking as* the body, not merely naming it:
the opening sentence read from the salutation on ("As members of the
Congressional Hispanic Caucus, we write...", "On behalf of the Blue Dog
Coalition"); the letterhead/masthead itself (the page opens with the
body's own name, a chair named, and nothing personal — no district, no
member website, no "Committee on" naming a different committee — above
the date); or closing language naming the body as who is signing
("Co-Chairs, the [X] Caucus", a chairman and ranking member signing
together by title). A body only *named* — as the letter's recipient, cited
in passing ("such as the Congressional Black Caucus Foundation"), or
listed among the committees/caucuses a member chairs on their own personal
letterhead ("CO-CHAIR, CONGRESSIONAL SHIPBUILDING CAUCUS" under a
member's name and district) — is not this case: that letter is filed as
individual cosigners only, per the paragraph above. See
[QA-analysis-authorship's committee/caucus section](qa/QA-analysis-authorship.md#telling-a-letter-written-as-a-committee-or-caucus-from-one-that-only-names-one-91-99)
for the full measured method, its false positives, and its precision.

**Most of this is already automatic, not something a reader files by
hand.** `build/committees.py` and `build/caucuses.py` run the
opening-sentence/letterhead signal over *every* letter with text — not
only letters a human has read — at every build, and `build_site.py` tags a
matched letter with the committee's/caucus's own label as a topic with no
CSV row written for it: a letter that matches one of their known patterns
is cross-filed already, automatically, on the next build, no reading-pass
action needed. `committees.py` also checks the signature block (a
chairman and ranking member signing together by title, since
2026-12-05); `caucuses.py` does not yet — a known gap, so a caucus naming
itself only in the closing, with no opening-sentence or letterhead match,
still needs a human to catch it (below).

**File a row by hand only when the automatic detectors miss it**: the
body speaks for itself only in the closing/signature block (caucuses, the
gap above), or it is a real body speaking for itself that
`caucuses.py`'s hand-curated list (bodies two or more letters spoke as, as
surveyed 2026-11-13) or `committees.py`'s pattern list doesn't yet
recognize. When that happens:

1. **Resolve the exact entity name** against `data/caucus-officers.csv`
   (column `caucus`, the House Administration CMO registry's own spelling,
   matched to the letter's Congress) or `data/committee-rosters.csv`
   (columns `committee`/`subcommittee`) — never the letter's own spelling
   if the registry differs.
2. **Check the body already has a reviewed organization term**:
   `vocabulary/reviews.csv` needs a row with `kind=organization`,
   `status=accepted`, `target=<exact label>`. A `kind=category` row in
   `hierarchy.csv` alone (a hierarchy placeholder, not yet reviewed — the
   Congressional Jewish Caucus and the Congressional-Executive Commission
   on China both started this way) is **not** enough and must be promoted
   the same way (§7) before a letter can be filed under it.
3. **Add the body's exact label to `vocabulary/letter-topics.csv`** for
   that digest: a new appended row carrying the *complete* topic list for
   that digest (its existing subjects plus the body's label) — the file is
   read digest-keyed and the last row for a digest wins
   (`letter_text.topics_by_hand()`), so a digest already filed is amended
   by appending a new, complete row for it, never by editing the earlier
   one in place. This is the one row that actually cross-files the letter;
   nothing else about it changes.
4. **A body worth teaching the automatic detector** (two or more letters
   now speak as it — the same bar `caucuses.py`'s own list already uses)
   is a code change for the maintainer, not something a reading PR makes:
   flag it in the batch's vocabulary issue rather than editing
   `build/caucuses.py` or `build/committees.py` directly.

Not among the signers (an agency
reply, a letter *to* the member) → title names the real sender, and record
**direction** in `letter-direction.csv`: `to` (written to Congress) or
`neither` (no member at either end); a letter *from* Congress, the default
case, gets no direction row.

**Every author must have held office (and any claimed post — committee
chair, leadership role) on the letter's date.** A mismatch means one of:
the date is wrong (re-date it); a later holder re-posted an earlier
member's letter (credit the later holder, flagged `reposted_by`); the
member's own letter from an earlier office, re-posted later (flagged
`earlier_office`); or an older letter simply posted later by someone who
didn't yet hold the address (**keep its true date anyway** — see Dates,
below — flagged `posted_later`). If none of these fit, title it with the
real author, explain in the note, and file an issue.

Check every name, office, district or title against the roster
(`data/rosters/`) before trusting a letterhead — letterheads are sometimes
wrong about their own author.

## 3. Recipient

**A committee or caucus addressed here is a different case from one that
organized and signed the letter itself (§2)** — a letter can be both (a
caucus writing *to* a committee), and the two rows are independent: being
"As recipient" here never substitutes for the §2 cross-file, and vice
versa.

**Not a separate requirement — never hold a letter for want of one.** Read
the address block, then the salutation, then the body
([QA-analysis-recipients.md](qa/QA-analysis-recipients.md), which wins over
any conflicting passage elsewhere).

**Congress (members, a committee, or a caucus) → filed "As recipient"**, in
addition to the authors:

| Found | Record |
| --- | --- |
| One or more members named | each member, "As recipient" (several → a `joint` row of Bioguide IDs in `reviews.csv`) |
| A committee's/caucus's members named (chair + ranking member) | those members "As recipient"; the committee is *also* a name (§4) |
| A committee or caucus, no member named | the committee/caucus itself, "As recipient" |
| No addressee, plainly directed at the posting member by others | that member, "As recipient, from Rep./Sen. X's website" |
| "Dear Colleague" to one chamber | United States Senate / United States House of Representatives |

**Everyone else is a name, not "As recipient"** — an official files under
their **office**, never their personal name ("to Secretary Austin" →
Department of Defense); a company/organization/nonprofit (or its CEO or
staff) files under the **organization**, never the person. No addressee,
written by the member, or a private person → `(no recipient)` (the name
still appears in the title).

**No cap on how many get filed, and it is additive to real subjects — not a
substitute for them** (Robin, 2026-12-03, confirming the existing rule
rather than changing it): a letter to ten CEOs files under all ten
companies in `letter-topics.csv`, *in full*, **plus** its real topic
subjects from `build/topics.py`'s `tag()`. The same applies to several
offices or several members at once — every one is filed, none dropped for
being "secondary." `letter-recipients.csv` still takes exactly one row per
letter (the first-named/primary reviewed term, or a `joint` row for several
members) — but that single row is never the whole story for a
multi-addressee letter: the complete set always lives in `letter-topics.csv`.

No addressee at all, in order: (1) author is the letterhead or the signer
when they differ; (2) read recipient from address block → salutation →
body as above; (3) sits on a member's site who is *not* the author → that
member is the recipient ("As recipient, from Rep./Sen. X's website"); (4)
member *is* the author (an open letter, a notice to constituents/students)
→ `(no recipient)`, files under its author, counts as filed, title still
names who it addresses ("— to high school students"); same treatment for a
letter to a private person; (4a) "Dear Colleague" to one chamber → that
chamber; to named chairs/ranking members or "the conferees" → their
committee(s); (5) **omit** (don't file at all) a "Dear Employer" reference;
(6) a *named* addressee whose office can't be established ("Dear Mr. Hall")
→ hold it.

**Capacity and cc'd members** (added 2 December 2026, no earlier conflicting
rule): when a congressional recipient is addressed in a named capacity (a
caucus, committee, chairmanship), record it in `letter-recipients.csv`'s
`capacity` column rather than inventing a second bare-name entry elsewhere.
A member named only on a cc line is still recorded as a recipient with
`capacity` noting "Recipient, cc only" — but does **not** count toward the
4-subject minimum (§4), the same as any other "As recipient" case.

**Every recipient term must already exist** in `vocabulary/terms.csv` or
`vocabulary/reviews.csv` — never file it under a nearby term. Missing → hold
the letter and list it under Names on the batch's vocabulary issue.

## 4. Subjects

**At least 4 subjects, at least 2 of them topics; no upper limit**
([QA-analysis-subject-analysis.md](qa/QA-analysis-subject-analysis.md)).
Both kinds go in `letter-topics.csv`, `;`-separated:

- **Topics**: what the letter is *primarily* about, from `SUBJECTS` in
  `build/topics.py` (`topics.tag(text)` gives these mechanically, most
  specific first). A passing mention is not a topic.
- **Names**: every organization, company, nonprofit, committee, agency or
  office the letter names as a party or subject, and every law/bill it
  names, by exact vocabulary label. A recipient outside Congress (§3) *is*
  one of these names. A member/committee/caucus as recipient is "As
  recipient" and not counted here (though a committee the letter separately
  *names* still counts). Authors never count.

**A member's name beside a letter is exactly one of three things — never a
fourth, bare entry in the topics column** (added 2 December 2026):

1. **Co-signer/co-author** → `letter-authors.csv` (digest, bioguide, role,
   confidence, evidence). Not a subject.
2. **Recipient, possibly in a capacity** → "As recipient" (§3) plus
   `letter-recipients.csv`'s `capacity` column if a capacity is named. Not a
   bare topics-column entry.
3. **Mentioned** — the letter is genuinely *about* this member (an
   investigation, praise, a bill they sponsored) without being an author or
   recipient → `letter-mentions.csv` (digest, member, relation, note). Does
   **not** count toward the 4-subject minimum.

   > **Reconciled:** `PC-READING.md` §6 (20 November 2026) states this case
   > as "file that member under their own name... the same as an
   > organization" with no mention of `letter-mentions.csv` or of it not
   > counting toward the subject minimum — reading that literally would put
   > a bare member name in `letter-topics.csv` and count it. The later (2
   > December 2026) `QA-analysis-subject-analysis.md` is explicit that this
   > is wrong: a mentioned member goes in `letter-mentions.csv`, not the
   > topics column, and does not count toward the 4. Follow the qa/ document.

A bare member name may sit in `letter-topics.csv` only when none of the
three files above yet carries it for that digest — a sign the letter still
needs to be read, not an accepted fourth case.

**Every label must already be in the vocabulary** — `SUBJECTS`,
`vocabulary/terms.csv`, or `vocabulary/reviews.csv`. Never invent or
approximate one (not "State of New Mexico" for a letter about New Mexico,
not a bare surname, not "Youth" — some states genuinely have no subject
term; leave the state off rather than inventing one). A law the letter is
*about* is a topic by its exact label; one it only cites in passing is not,
and a missing law never counts toward the 4. A bill cited only by number
("H.R. 1234") is left out and noted; Robin reviews these, since one number
names different bills across Congresses.

Short of 4 subjects or 2 topics → read again for matters and names passed
over; a letter that genuinely falls short (a one-line acknowledgment) is
marked **Needs Review**, noted why. Missing term/subject → hold (§6), never
bend the letter onto a subject that doesn't fit.

## 5. Date

Stop at the first that works
([QA-analysis-dates.md](qa/QA-analysis-dates.md), which wins over any
conflicting order elsewhere):

1. **The letter's own text** — letterhead or dateline. Read through OCR
   damage ("March 3I, 2023" = 31 March 2023). A dateline that predates what
   the letter cites is a typo — date it from the content instead.
2. **Re-read/re-OCR** if there's no dateline — often the OCR's fault.
3. **The content**, when it pins the date: a dated event, an official in
   office, a fiscal year, "the 116th Congress," a letter it replies to.
4. **The file name**, at the precision it gives, never later than the
   posting's first capture.
5. **A received stamp** gives a date no earlier than the letter; mark
   approximate.
6. **An undated funding request naming fiscal year N** → year N−1,
   precision `year` (measured: every FY2023–FY2027 earmark request with a
   known date fell in March–May of the prior year).
7. **Nothing works** → file it anyway, no `letter-dates.csv` row, note says
   "date approximate". **Never hold a letter for its date.**

Store a full ISO date with a precision (`day`; `month` as YYYY-MM-01;
`year` as YYYY-06-30 or the first capture that year), never later than the
file's first capture. **An older letter re-posted later keeps its true
date** — the build places the posting by first capture under whoever held
the address then, flagged `posted_later`; only a date that's simply *wrong*
(a misread year) is corrected instead. Write a `letter-dates.csv` row only
when your date differs from the published one.

## 6. Title

**"On Subject — to whom, D Month YYYY"**
([QA-analysis-titles.md](qa/QA-analysis-titles.md)), subject in title case.

- "To whom" is as the letter addresses them — an official by title and name
  ("to Secretary Hagel"), even though the filed *term* is the office; a
  company by name ("to Equifax"), never a CEO's name.
- Sent by someone other than the posting member → name the sender: "On … —
  Secretary Chao to Senator Rounds, 3 May 2018."
- No date → end at the recipient.
- A discard → a few plain words saying what it is, not this form.
- A draft → the usual form plus "— a draft" at the end.
- A bundle → named for the bundle, dated by its first letter inside.

Every word of substance in the title must appear in the letter's own text
(the title guard catches a reading filed under the wrong digest). Older
titles ("Subject — …", no "On") are converted at build time — write new
ones in the current form.

## 7. Holds, issues, and who may resolve what

Hold a letter **only** for a missing vocabulary term/subject, or a decision
no rule above covers — never for a date or a missing addressee (both have
rules). A hold writes exactly one row, in
`letters-vocabulary-needs/letters.csv` (digest, title, date, topics,
proposed_subjects, issue, note), and no other row for that letter.

**Role split** ([QA-Analysis-methodology.md](qa/QA-Analysis-methodology.md)
"Roles" — current terms are contributor/maintainer; today's PC is
contributor, today's Mac is maintainer): a **contributor** holds a letter
and lists it on the batch's issue; a **maintainer** adds the missing term or
subject (with its place in `hierarchy.csv`), files the held letter, and
closes the issue. A contributor never adds a vocabulary term or resolves
its own hold. **One issue per batch** for vocabulary needs ("Reading batch
N: vocabulary needed", label `vocabulary`, sections **Names** and
**Subjects**) and, separately, one issue per batch for proposed discards
("Reading batch N: proposed discards", labels `quality control` and
`reading`). Only maintainers merge; contributors never do.

**How a new organization/office term actually gets added** (found the hard
way, 2026-12-03, after two terms were added by editing `vocabulary/terms.csv`
directly and had to be redone): `vocabulary/terms.csv` — along with
`relations.csv`, `sources.csv`, `vocabulary.json` and `tree.json` — is
**generated** by `build/build_vocabulary.py`, opened in overwrite mode; a
row added there by hand is silently lost the next time anyone runs a real
rebuild, orphaning any letter that cites it. The actual hand-maintained
input for a new reviewed organization is `vocabulary/reviews.csv` — a row
with `decision=merge`, `kind=organization` (or `office`), `status=accepted`,
and `target` set to the exact label to file under. `letter_text.
organizations_to_file_under()` reads `reviews.csv` directly (unioned with
`terms.csv`), so a letter can be filed immediately on the strength of that
row alone, without waiting for a rebuild — and the row also survives the
next real rebuild, which is the whole point. Add a matching `hierarchy.csv`
row (`term,broader`) so the term places correctly once it's generated. A
**committee or caucus already in `hierarchy.csv` with `kind=category`**
(a hierarchy grouping placeholder, not yet a reviewed organization — the
Congressional Jewish Caucus and the Congressional-Executive Commission on
China both started this way) needs the same `reviews.csv` treatment before
it can be used as a cosigned letter's committee/caucus cross-file subject:
`category` alone does not satisfy `organizations_to_file_under()`.

A **missing member term** (someone in `data/rosters/` who isn't yet in
`terms.csv`) is a different kind of gap — `terms.csv`'s member rows come
straight from the rosters, so this means the file is stale relative to a
roster update, not a reviewed-organization decision. Flag it (an issue) for
a real rebuild rather than treat it the same as a new organization; a row
added by hand in the roster's own format is harmless in the meantime (the
next rebuild confirms it, rather than contradicting it), but isn't a
substitute for actually re-running the generator.

> A live interactive session asked to read a batch end-to-end (rather than
> hand batches back and forth between separate PC/Mac sessions) holds both
> roles at once: it may resolve a hold or a discard call itself rather than
> leaving it for a separate maintainer pass — but it must say plainly, in
> the batch's PR body, every vocabulary term it added and every discard it
> decided, so Robin can review each one in a single place, the way a
> maintainer's own decisions are already reviewable in `reviews.csv` and
> `letters-discarded/letters.csv`.

## 8. What "done" means, and what gets written

A letter is **done** when: it has text (OCR or layer); it is a letter (not
discarded, not a true duplicate); its authorship is established; its
recipient, if any, is a reviewed term (or `(no recipient)`); its date is
settled if determinable; it has ≥4 subjects, ≥2 topics; its title is
confirmed and in the current form; and it is published and filed. **A
discard or true duplicate is never done** — both fall under issues
permanently, not as a temporary state.

Files touched, append-only, `\n` line endings, never reordered:

| File | Row | When |
| --- | --- | --- |
| `vocabulary/letter-titles.csv` | `digest,title,source` | every filed letter |
| `vocabulary/letter-topics.csv` | `digest,topics,source` | every filed letter |
| `vocabulary/letter-dates.csv` | `digest,date,precision,source` | only if the date differs from the published one |
| `vocabulary/letter-recipients.csv` | `digest,recipient,source,capacity` | every filed letter with a recipient |
| `vocabulary/letter-authors.csv` | `digest,bioguide,role,confidence,evidence` | every signer who is a member |
| `vocabulary/letter-mentions.csv` | `digest,member,relation,note` | a member mentioned but not author/recipient |
| `vocabulary/letter-direction.csv` | `digest,direction,source` | only `to`/`neither` letters |
| `vocabulary/reviews.csv` | `candidate,letters,decision,target,abbreviation,kind,broader,reason,status` | a `joint` row (several Congress recipients), a new term, an `officeholder`/`split` decision |
| `vocabulary/letter-related.csv` | `digest,related,relation,note` | a supplement/reply/draft link |
| `vocabulary/letter-duplicates.csv` | `digest,same_as,level,similarity,evidence,source` | a true duplicate's non-primary copy |
| `vocabulary/letter-shared.csv` | `group,digest,posted_by` | a shared letter's group |
| `vocabulary/letters-reviewed.csv` | `digest,reviewed,title,date,topics,filing,note,date_audited` | **every** letter read, always |
| `letters-vocabulary-needs/letters.csv` | `digest,title,date,topics,proposed_subjects,issue,note` | a hold — and *only* this row |
| `letters-discarded/letters.csv` | `digest,title,reason,issue,decided,posted_by,wayback_url,author,recipient` | a decided discard (maintainer only) |

`source` is "read from the text of the letter," named by who read it.

## 9. QA checks before any batch is considered finished

All of the following must hold
([QA-Analysis-methodology.md](qa/QA-Analysis-methodology.md) "QA checks"):
title matches its own letter's text; every recipient/subject is an existing
vocabulary term or added in the same PR; ≥4 subjects with ≥2 topics on every
filed letter; every date is a full ISO date with precision, never later
than first capture; `python3 -m unittest discover -s tests` passes; the
holder check passes at merge (every date leaves the posting with a holder,
or is flagged `posted_later`); every discard was decided from the OCR by
both tests, with the supplement search done for test 2; every bundle is one
record noted "Bundle:"; every draft is titled "— a draft" and linked
`draft_of` when its sent version is held; every non-Congress letter has its
`letter-direction.csv` row.

## Related, not reconciled in detail here

[QA-analysis-supplements.md](qa/QA-analysis-supplements.md) and
[QA-analysis-missing-letter-search.md](qa/QA-analysis-missing-letter-search.md)
give the full search procedure referenced in §1 test 2 and
[QA-issues-methodology.md](qa/QA-issues-methodology.md) gives the policy on
what counts as a reportable "issue" (subject) rather than a procedural GitHub
issue — read them directly for that work rather than relying on a summary
here.
