# QA-analysis-authorship (step 2, REQUIRED)

Part of [QA-Analysis-methodology](QA-Analysis-methodology.md). Establish who
wrote the letter, and file it under its congressional authors.

1. **Read the signers** in the signature block, then the letterhead. A
   printed name is enough; a signature stands in for a missing name. The
   reader sees the end of every long letter, where signers usually are.
2. **The posting member** is the member whose site posted the file. Check that
   they signed or are among the signers.
   - **Among the signers, or the letterhead is theirs and the signers are
     illegible or cut**: the posting member is an author. Note "signers could
     not be checked" when so.
   - **Not among the signers**: title the letter with its real senders and say
     so in the note. Example: Bobby Scott's Dear Colleague endorsing Barbara
     Lee, posted by Lee.
3. **Several members signed**: every legible member signer is an author,
   each their own `letter-authors.csv` row -- no officer title is required
   for a cosigner to be filed; a plain member who signed alongside a chair
   is filed exactly the same way the chair is, just without a role. A
   letter on a committee's or caucus's behalf files under the committee or
   caucus too -- **additively, as a `letter-topics.csv` subject, never in
   place of filing the individual signers**: see
   [READING-SOP.md section 2](../READING-SOP.md#2-author-and-direction) for
   the full mechanism (the automatic `committees.py`/`caucuses.py` signal
   most of the time; a hand-filed topic row only where that signal has a
   known gap), #1620, and the worked example in
   [QA-analysis-committees-and-caucuses](QA-analysis-committees-and-caucuses.md#authorship-every-signer-plus-the-body-itself).
4. **Not by a member** (an agency reply, an organization, a constituent): the
   author is the sender, named in the title ("— Secretary Chao to Senator
   Rounds"); the letter is kept only through letter determination test 2.
5. **Check that each author held office on the letter's date.** Required
   for every letter. Compare the date (step 5) with the author's service:
   - **In Congress?** The member's term at the posting address
     (`data/address-holders.csv`) and their congressional career
     (congress-legislators terms, in `address_holders.career_terms()`).
   - **In the post the letter claims?** A letter signed as a committee's
     chair or ranking member, or as a leader, must fall within that service:
     `data/committee-chairs.csv` (#364; see `build/chairs/README.md` for its
     limits: some mid-Congress changes are missed) and the leadership terms.

   When the date falls **after the author left Congress, the address or the
   post**, or **before they arrived**, one of four things is true. Find
   which, from the OCR:
   1. **The date is wrong**: a misread year, a file-name or upload date.
      Re-date it (QA-analysis-dates); the holder check at merge refuses a date
      that leaves the posting with no holder.
   2. **Another member wrote it and re-posted it** on an address they took
      over. The build credits a later holder's letter to them when the file
      was first captured in their span, they were in Congress on its date, and
      its OCR names them and not the earlier holder, or names neither and the
      earlier holder had already left before the capture
      (`address_holders.later_holder` / `reposted_by`, #1249: Stephanie
      Murphy's letters on `murphy.house.gov` had been credited to Tim Murphy,
      who had resigned). The 12 November 2026 rule does the same when the date
      falls between two holders (Mike Levin at `levin.house.gov`).
   3. **The member's own letter from an earlier office**, re-posted on a
      later site (a House letter on a senator's site): credited to them,
      flagged `earlier_office`.

   4. **An older letter, posted later**: another member's letter, a
      caucus's earlier letters carried from chair to chair, or an agency's or
      company's letter, posted by a member who did not yet hold the address
      on its date (Carter's copy of the 2014 Royce–McCaul–Duncan letter;
      Bonior's of Waxman's 1998 letters). **Record its true date** (Robin,
      17 November 2026, #239, #1284). The build places the posting by the
      file's first capture, under whoever held the address then, flagged
      `posted_later` (`address_holders.place`), and the explorer says
      "Posted later". Title it with its real senders (step 2).

   If none fits, title the letter with its real author, say why in the note,
   and file an issue (label `harvest` for a posting, `dates` for a date).

   **Don't confuse a late Wayback capture with a late letter (#1407).**
   Everything above answers one question: does the *letter's own date* fall
   outside the author's service? A capture or posting date that falls after
   the member left office is a different, much more common situation, and by
   itself it is not a conflict at all — it needs none of the four cases
   above:
   - **A letter the member wrote and posted themselves, while still
     serving, that Wayback simply didn't capture until after they'd left**
     (the office's last site snapshot, or a late crawl of a page that sat
     unchanged for months). The letter's own date is inside their term; only
     the *capture* is late. File it under the Congress covering **the
     letter's own date**, exactly as `congress_of()` already does from the
     date alone — there is nothing to re-route, and no flag to add. This is
     the ordinary case, not an exception: a dateline read correctly (step 4
     of this project's reading order, never the capture/harvest date — see
     [issue #191](https://github.com/Robin-IA/Congressional-Letters-Dev/issues/191)
     on why a harvest date is the least trustworthy source) already produces
     the right Congress on its own.
   - **Contrast** with case 4 above, which is NOT this: there the letter
     itself is someone else's, older, and was *posted by a successor* who
     did not hold the address when it was written — that's a different
     author/address conflict, not a late capture of the author's own
     correctly-dated letter.
   - A member's bio or later career (a later Cabinet post, a governorship, a
     presidency) is never a reason to re-route a letter they wrote while
     serving in Congress — service-after-Congress only matters here if it
     changes *who wrote the letter and when*, not what they did afterward.
     Showing a later office on a member's own page is a separate, bio-display
     idea (#1407), not an authorship or dating rule — nothing in this corpus
     captures a document actually *written* in that later office anyway,
     since it would live on a different, non-congressional host entirely
     (outside this project's harvest scope; see #1719's open scope question
     for the rare case a reference to one turns up via the missing-letter
     search).
6. **Record the direction** (Robin, 17 November 2026, #175). *From
   Congress*: a member or congressional group signed it (the default; no row).
   *To Congress*: written to a member, committee, caucus or chamber by someone
   else. *Neither*: no member at either end, kept as a supplement. To and
   neither are rows in `vocabulary/letter-direction.csv`. Each member's page
   lists **letters written**, **letters received** (to Congress posted on
   their site, and letters addressed to them found elsewhere, "As recipient",
   #352) and **other documents posted**; only letters written are counted as
   the member's.
7. **Names in the record.** Authors are members' vocabulary terms (by
   Bioguide ID). A signer who is not a member (a staff director, a CEO) is not
   an author term; their organization is a subject (step 4). **Check every
   name, office, district or title read from the letter or a page against the
   roster** (#120, Robin, 17 November 2026): a letterhead or masthead can be
   wrong ("Chairman Bob Flores" for Bill Flores). On a mismatch, use the
   roster's member and say both in the note ("letterhead says X; roster says
   Y"). A name read from text is never the only basis for an author.
8. **Consult** [QA-analysis-subject-analysis](QA-analysis-subject-analysis.md)
   for organization names, and [DEDUPLICATION.md](../DEDUPLICATION.md) when the
   same letter is on several members' sites (a shared, multi-author letter).

## Telling a letter written *as* a committee or caucus from one that only names one (#91, #99)

Step 3's "signed on behalf of a committee or caucus" signal
([READING-SOP.md](../READING-SOP.md) §2) can be checked mechanically, not
only by eye, for the two cases the project has built detectors for: a
*committee* (`build/committees.py`, #91) and a *caucus, coalition or task
force* (`build/caucuses.py`, #97/#99). Neither detector is the final word --
a reader can always override from a full read -- but both give a documented,
measured starting point, and a hand-built rule for this signal should match
their method rather than reinvent it.

**A name in the text is not enough.** A letter names a committee or caucus,
is sent *to* one, or cites one in passing ("such as the Congressional Black
Caucus Foundation"); it only speaks *as* the body when the text itself says
so. Both detectors look for the same two kinds of evidence, in order:

1. **The opening sentence, read from the salutation on** -- "As members of
   the Congressional Hispanic Caucus, we write...", "On behalf of the
   Blue Dog Coalition", "We, the undersigned Members of the...". This
   carries most of the weight: most caucus letterheads are images the OCR
   text never captures, so about 530 of the measured openings speak as a
   group against only a few dozen readable letterheads (`caucuses.py`,
   13 November 2026).
2. **The letterhead** -- the page opens with the body's name, a chair named,
   and nothing personal above the date (no district, no member website, no
   "Committee on" naming a different committee). **A member's own
   letterhead listing a caucus they chair is not this** ("CO-CHAIR,
   CONGRESSIONAL SHIPBUILDING CAUCUS" under a member's name and district
   says nothing about the letter it sits on) -- 21 of 25 sampled letterhead
   matches were exactly that before the rule was tightened to require the
   opening-sentence evidence as well.

**Measured precision** (checked by hand, 13 November 2026): opening-sentence
matches were 24/25 and a second sample 25/25 (the one miss congratulated a
newly named chair, since excluded by requiring "as/we/on behalf of" rather
than "your ... as"); all 13 sampled letterhead matches were correct. Applied
to the corpus, 242 letters across 54 caucuses were credited this way (#99,
merged).

**False positives to guard against**, found while building this: a body
named only as the letter's *recipient* ("Dear ... Congressional Western
Caucus"); a body cited as an example rather than speaking ("such as the
Interagency Working Group on..."); and a member's own letterhead listing
caucuses they chair among their committees, addressed above.

**OCR normalization must match `committees.py`'s.** Both detectors run the
same fix before anything else: `OCRFIX` folds OCR's misreadings of the word
"committee" (`COMMllTEE`, `COMMITIEE`, `C0MMITTEE`) back to the correct
spelling before any pattern is matched. A hand-built rule or a new automated
one for this signal needs the same normalization, not a fresh one, or it
will silently miss exactly the scans this one was built to catch.

Run `python build/caucuses.py` or `python build/committees.py` directly for
current counts; `by_digest()` in each caches its result in `data/` and
invalidates itself when the rules or the input text change (`RULES`/`_stamp`
in each module).
