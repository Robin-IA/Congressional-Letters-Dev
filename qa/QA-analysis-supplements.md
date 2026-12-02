# QA-analysis-supplements (linking a resource to its letter, or finding the letter)

Part of [QA-Analysis-methodology](QA-Analysis-methodology.md). Robin,
1 December 2026 (#1402): **any resource of any type that references or
supplements a congressional letter should be linked to its letter** —
an enclosure, a reply, a data appendix, a bundle member naming an earlier
letter, or anything else a member's letter cites or that cites a member's
letter — whether it is a test 2.3 supplement ("It is a supplement to a
member's letter") or a test 1 discard that happens to mention one (a press
release, a form). This is not a new test: both already exist in
[letters-discarded/README.md](../letters-discarded/README.md); this document
makes explicit what to do, either way, when the letter being referenced
cannot be found.

## The procedure

1. **Read the resource in full** ([QA-analysis-text](QA-analysis-text.md)).
   Note everything it says about the letter it supplements or references:
   who wrote or received that letter, its approximate date or Congress,
   its subject, and any distinctive phrase, bill number or quotation.
2. **Search for the originating letter.**
   - **This corpus first**: by the member(s) involved, the date range, the
     recipient and the topic (`vocabulary/letter-topics.csv`,
     `letter-recipients.csv`, a member's own letters).
   - **The Wayback Machine next**, if it is not already held: CDX on the
     named member's site around the stated date, or a search for a
     distinctive phrase the resource quotes. **If a single CDX lookup isn't
     conclusive**, see [QA-analysis-missing-letter-search](QA-analysis-missing-letter-search.md)
     for the Wayback `.gov PDFs` collection-search, the broader web (with a
     `Needs SPN` path for a live find not yet archived), and checking
     several Wayback harvest dates across a year rather than only the
     nearest one.
3. **Found**: link it in `vocabulary/letter-related.csv` (`relation` such as
   `supports`, `enclosure`, `reply`; a `note` explaining the link, the way
   the Cantwell/USGS pair already does). The resource's own disposition
   (filed, if it is itself a letter; discarded, if it is not) is unchanged —
   it is simply no longer a bare, unlinked discard.
4. **Not found**: open an issue for the missing letter, titled plainly
   ("Missing letter: …"), with **everything determinable**:
   - the congressional member(s) involved (author and/or recipient);
   - who else is a likely author or recipient (an agency, a company, an
     office);
   - the topic;
   - the date, or the Congress/session if no closer date is known;
   - every supplemental resource that should be linked to it once found
     (digest, title, Wayback URL) — list them all if more than one
     resource points at the same missing letter.

   Label it `harvest`, `quality control`. Record the discard's `issue`
   column ([letters-discarded/letters.csv](../letters-discarded/README.md))
   with this issue's number, and its `reason` as "supplement; originating
   letter not found, see issue #N" — not a bare discard reason.
5. **If the missing letter is later found** (a fresh harvest, a Wayback
   search, a later reading batch that turns it up): file it as usual, then
   link every resource the issue listed to it in `letter-related.csv`, and
   close the issue.
6. **If the posting member turns out to be only cc'd** on the letter being
   searched for (found while chasing it, or already known) — not its
   addressee or an author — see
   [QA-analysis-recipients](QA-analysis-recipients.md)'s "CC'd" section: file
   an issue rather than leave the resource kept on an unconfirmed guess.

This applies **regardless of the resource's own type, and regardless of
which discard test fails it** — a letter, a data appendix, a bundle, a form,
a memorandum, a press release. Most press releases and forms never mention
a specific letter, so most test-1 discards need nothing further; but one
that does (a press release quoting or describing a letter not filed
anywhere; a form that happens to reference one) gets this same procedure,
not a bare discard. What matters is whether the resource references or
supplements a congressional letter, not which test discarded it or what
kind of document it is.

**The one exception is a true duplicate**: it names the primary copy it
repeats, which is by definition already held, so it is simply recorded in
`letters-discarded/letters.csv` with a reason beginning "duplicate:" — no
search, no missing-letter issue.

## Office instruction sheets

Robin, 1 December 2026: an office instruction sheet is **discarded unless it
was written by a member of Congress to a recipient** — the general
instruction-sheet discard reason in
[letters-discarded/README.md](../letters-discarded/README.md) test 1, made
specific. One written by staff, or by an outside office, for internal use is
not a letter regardless of whether it mentions a member.

## Worked example

"Correspondence among Midland oil engineer Ernest Angelo, Karl Rove and the
EPA about stormwater permits for oil and gas construction, 2002" (#1402): a
bundle naming no member of Congress as author, signer or addressee, but
mentioning "13 Texas members' earlier letter." Under this procedure: search
the 107th Congress's Texas delegation's letters for one on stormwater
permits for oil and gas construction around 2002; if found, link this bundle
to it as a supplement; if not, open a missing-letter issue naming the 13
Texas members as likely authors, EPA as the likely recipient, the topic
(oil and gas construction stormwater permitting), and 2002 (107th Congress),
with this bundle listed as the resource to link once it turns up.
