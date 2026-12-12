# QA-analysis-committees-and-caucuses

Worked examples for committee letters (#23) and caucus letters (the
caucus-letters project), to go alongside the member-letter QA docs this
document assumes you've already read
([QA-Analysis-methodology](QA-Analysis-methodology.md),
[QA-analysis-authorship](QA-analysis-authorship.md),
[QA-analysis-recipients](QA-analysis-recipients.md),
[QA-analysis-subject-analysis](QA-analysis-subject-analysis.md)). Those docs
were written with an ordinary member's own letter in mind -- one person,
addressing someone outside Congress, from their own website. A committee or
caucus letter breaks several of those assumptions at once, and the breaks
aren't obvious until you hit them. This document is where to look first.

Written 10 December 2026, after ten committee-letters batches, one caucus
batch, and a full retroactive re-verification of all of them surfaced the
same handful of traps independently, more than once, because nothing had
written them down in one place.

## 0. Before any of that: is this host actually the committee/caucus's own site?

Every section below assumes the harvest already pointed at a real committee
or caucus's own site. That assumption is itself a thing to check, not a
given the harvest's own host list guarantees -- a hostname that *sounds*
like a caucus can belong to an outside organization that merely advocates
for the same cause, and a harvest's allowlist logic can be fooled by the
name alone.

**Worked example** (caucus re-harvest #1915/#1963, 10 December 2026):
`congressionalsportsmen.org` was the single largest host in the re-harvest,
277 candidate rows -- more than the next two hosts combined. Read in full
(every candidate, not a sample), none qualified as a letter from Congress:

- The large majority were the **Congressional Sportsmen's Foundation**'s
  own advocacy correspondence. CSF is a 501(c)(3) nonprofit that lobbies
  *for* the Congressional Sportsmen's Caucus's agenda -- it is not the
  caucus, and nothing it signs is Congress's own voice, however closely its
  name echoes the caucus's.
- A second share were **state legislative** sportsmen's caucuses
  (Massachusetts, New York, Georgia, Maryland, North Carolina, South
  Carolina, and others) -- state legislators, not U.S. Congress, the same
  "whose letter is it, really" question as Section 1 below asks of a
  signer, just asked of the host first.
- Exactly one letter was genuinely attributable to "leaders and members of
  the Congressional Sportsmen's Caucus" itself -- and its signature block
  was blank on both pages, no printed name recoverable. Held rather than
  guessed at (same principle as `build/file_caucus_batch1.py`'s illegible-
  signature hold), not filed and not discarded.

Full analysis: `qa/QA-analysis-sportsmen-batch1.md`
(Robin-IA/Congressional-Letters-Dev#1972, not merged). The host's sheer size
in the harvest -- the biggest single signal in the whole re-harvest -- is
exactly why it is worth checking first, not last: a wrong host-classification
costs proportionally more the bigger the host is.

**Check this before spending real reading time on a host, not after:**
skim a handful of candidates' own letterhead/signature for the actual
signing entity before committing to read the whole batch. A `.gov` host
(`*.house.gov`, `*.senate.gov`) is itself strong evidence the site belongs
to Congress; a `.org` host earns no such presumption and needs the skim
regardless of how caucus-like its name reads. If the skim turns up the
host's real nature early, that is a finding worth its own PR (recommending
the harvest's host-allowlist be corrected), not a reason to keep reading
candidates that will all discard the same way.

## 1. Authorship: whose letter is it, really?

### Authorship: every signer, plus the body itself

Stated plainly, because two parallel fix passes on #1862 category 2
(10 December 2026) diverged without it: filing a committee- or
caucus-authored letter is **two separate, additive requirements**, neither
a substitute for the other, both required on every digest:

1. **Every legible signer gets their own `letter-authors.csv` row** --
   same rule as any other multi-signer letter
   ([QA-analysis-authorship](QA-analysis-authorship.md) step 3). A signer
   who identifies themselves with an officer title (chair, ranking member,
   vice chair, co-chair...) gets that role recorded; a plain member who
   signed alongside them, with no title of their own, still gets filed --
   as a plain `cosigner` row, no title required, exactly as any other
   cosigner is. **A letter is never "unfileable" for authorship just
   because only one signer (or none) has an identifiable officer title** --
   every legible signer is filed regardless.
2. **The committee/caucus itself gets filed too, in `letter-topics.csv` as
   a subject** -- never in `letter-authors.csv`, which has never once
   carried an institutional entry across the whole corpus; every row there
   is a real member bioguide. Most of the time this is already automatic:
   `build/committees.py`/`build/caucuses.py` run the opening-sentence/
   letterhead/signature-block signal over every letter with text, and
   `build_site.py` merges a match into the live topics column at build
   time with **no CSV row written by hand at all** (READING-SOP.md section
   2, #1620). A hand-filed `letter-topics.csv` row is only needed where
   that automatic signal has a known gap (e.g. `caucuses.py` does not yet
   check the signature block) -- check which case you're in before writing
   a row that build time would have added for free.

**Worked example** (Robin, 10 December 2026): John Smith, Chair of the
Committee on Small Acts, writes to Elon about electric vehicles and Tesla
during the 119th Congress; committee members Tess Johnson and Bradina
Jones sign it too. Filed as: John Smith (`letter-authors.csv`, role "As
Chair of the Committee on Small Acts"), Tess Johnson and Bradina Jones
(`letter-authors.csv`, plain `cosigner` rows, no title), **plus** "Committee
on Small Acts" (`letter-topics.csv`, a name subject, filed whether or not
the automatic signal already caught it), **plus** Electric vehicles and
Tesla as ordinary subjects (Tesla covers Elon as the letter's recipient --
he does not also need filing as a person, same as any other recipient),
plus whatever else the letter substantively discusses.

### The host site is not an address, so the normal holder logic doesn't apply

A member's own letter is credited to whoever's website posted it
(`address_holders.py`). A committee or caucus site was never any one
member's own address -- `edworkforce.house.gov` isn't Chairman Walberg's
personal site, it's the committee's. The entire "holder of this address on
this date" mechanism member letters use doesn't apply, which is why
committee/caucus letters use a different attribution mechanism end to end
(`build/committee_letters_to_corpus.py`, `build/caucus_letters_to_corpus.py`
once written): credited directly to whichever bioguide the letter's own
signature names, placed by the Congress that bioguide actually served in on
the letter's own date -- the same "format"-flagged, hand-attributed
mechanism #1330 built for the 105th Congress's hand-read HTML letters.

### Read authorship from the signature, never assume it from the capture date

A letter captured in 2024 can have been signed in 2003 by someone who no
longer holds that committee seat. Always confirm the signer's role
**against the letter's own date**, cross-checked in
`data/committee-chairs.csv` (committees) or the letter's own signature line
(caucuses, which `data/committee-chairs.csv` doesn't cover at all). Real
example: `5IPRWXKHDJJ2TPNBBWOWJJUQUYVY6CKO`, a House Ethics Committee letter
captured years after it was written, filed under David Dreier (Chairman)
and Martha McSally (Ranking Member) -- the officers of record **on the
letter's own 24 November 2020 date**, not whoever chairs the committee
today.

### Every role gets its own, real rank -- and a new role value needs one immediately

`build/committee_letters_to_corpus.py`'s `ROLE_RANK` dict decides which
co-signer becomes the filed record's primary author. A role with **no**
entry falls through to a default that ranks *below even a plain
cosigner* -- not a safe, conservative default, a silently wrong one. This
has actually happened: `vice_chair`, `subcommittee_ranking_member`, and
`subcommittee_vice_chair` had no rank when committee-letters batch 10
(Senate Appropriations, which titles its own minority leader "Vice Chair"
rather than "Ranking Member") first used them, and it would have
misattributed several letters away from their actual signer to a plain
cosigner. **Whenever a batch introduces a role value `ROLE_RANK` doesn't
already have, add it to the dict in the same PR** -- `test_every_role_
actually_used_in_the_real_corpus_has_a_rank` in
`tests/test_committee_letters_to_corpus.py` checks this mechanically, but
only catches a missing rank, not a wrongly-ordered one; use your judgment
on where a new role sits relative to the existing ones (full-committee
leadership above subcommittee leadership, subcommittee leadership above a
plain cosigner), and say why in the commit, same as the existing entries
do.

Caucus letters introduced a parallel set with their own internal order:
`coalition_chair_administration` > `coalition_chair_communications` >
`coalition_chair_policy` > `coalition_chair_whip` > `coalition_co_chair` >
`task_force_chair`/`task_force_vice_chair` > `member` -- read a few of
`build/file_caucus_batch1.py`'s own entries before assuming a caucus'
portfolio titles rank the same way a different caucus' might; the Blue Dog
Coalition's own order was read directly from which title appears first in
its own letters' signature blocks across many Congresses, not assumed from
the titles' names alone.

### Role rank isn't enough on its own -- it has to know whose letter this is

A joint letter naming several full committees' own Ranking Members
alongside the HOST committee's own Vice Chair picked a Ranking Member of a
completely different committee as primary, because `ROLE_RANK` ranks a
title's seniority in the abstract, with no notion of which committee's own
site is actually hosting the letter. Confirmed on real data: wrong on 9 of
committee-letters batch 10's 30 letters outright, another ~12 where two
equally-ranked cosigners (the Senate and House counterparts on a joint
subcommittee letter) broke the tie alphabetically rather than favoring the
committee whose own site the letter was captured from (10 December 2026,
fixed in `primary_and_cosigners()`'s `host_committee` parameter). **The
rule, stated plainly: the committee whose own site hosts the letter gets
credit for its own voice first, ahead of anyone else's role title**,
however senior that title sounds on its own.

And that host-matching itself has a trap: match only the signer's own
**signature**, never a joint letter's shared **opening** sentence that
names every co-signer's title in one breath ("As Vice Chairman of the
Senate Committee on Indian Affairs and Ranking Member of the Senate
Committee on Commerce..."). Matching the whole evidence credited a Commerce
Committee letter to its Indian Affairs Vice Chairman, because *his*
evidence happened to quote that shared sentence -- his own signature never
mentions Commerce at all (confirmed against the real letter,
`commerce.senate.gov`/`C6QDHPSOEJFEB6TQM6ML7J4LOHVSDKWN`, 10 December
2026).

### One primary author, every other signer named -- but check the project hasn't drifted on this

Batches 1-8 recorded **every** co-signer as their own row in
`letter-authors.csv` (the mechanism `cosigners` relies on to credit a
letter under more than one member's page). Batch 10 initially recorded only
the host committee's own signer and named the rest in the recipient-detail
field instead -- a real completeness gap, caught and fixed in a follow-up
(all of batch 10's named co-signers got their own rows added after the
fact). **Before filing a batch, check which convention the project is
actually using right now** (read a couple of recent, merged batches'
`letter-authors.csv` rows) rather than assuming either one -- the
convention itself has drifted once already, silently, and nothing
mechanical catches a missing cosigner row.

### A letter addressed TO a committee is not authored by it, and belongs in a different file

A committee's own site sometimes hosts mail it *received*, not wrote
(`letters-discarded/README.md`'s test 2, "to a member or congressional
group" -- addressed to Congress is kept, just not as Congress's own
voice). Two real examples, both correctly filed with **no author row**
and a `vocabulary/letter-direction.csv` row instead:

- `2W4QLMGVHFAO47WHW7AZ6X62G3X7BFSQ`: the National Congress of American
  Indians (an outside nonprofit, not a congressional body of any kind)
  writing *to* the House Select Committee on Economic Disparity and
  Fairness in Growth.
- `SICBSI752GC5JP3KBLWE4HEPJUACTGOG`: the Department of Justice (an
  executive-branch agency) replying *to* a prior Senate Aging Committee
  letter.

Both pass test 1 (a real letter: addressee and signer) and test 2 (to a
congressional group), so both are **kept, not discarded** -- `direction:
to`, no author, same as the main corpus already does for incoming
correspondence a member happens to have posted. The harder case this trap
hides: `build/committee_letters_to_corpus.py`'s adapter needs an author row
to emit anything at all, so these two correctly never surface on the
published explorer -- that's not a bug to chase, it's what "no author"
*means* for a received letter. Don't manufacture an author to make one of
these "complete."

A sharper, formulaic version of the same trap: a host that also serves as
the mail drop for **routine compliance filings** addressed to committee
leadership, not authored by the committee at all -- financial-disclosure
certifications and CDS (congressionally-directed-spending)
conflict-of-interest certifications were both found this way on
`appropriations.senate.gov` (batch 10) and are excluded categorically, the
same reasoning as the two individual examples above, just at the scale of
hundreds of nearly-identical filings rather than one letter at a time.

## 2. Recipients: committees and caucuses on both ends

[QA-analysis-recipients](QA-analysis-recipients.md) already covers a member
or committee **as recipient** ("As recipient", not counted as a subject).
What it doesn't cover: a committee letter's recipient is very often another
committee, or several -- "House and Senate Committees on Appropriations",
naming all four chamber leaders at once -- and the "address block, then
salutation, then body" order still applies exactly as written, just reading
a longer, more formal address block than a single constituent letter
usually has.

Read the **whole** address block before settling on a recipient: a letter
to one executive-branch secretary is sometimes **also** cc'd to
congressional leadership, or sent to several companies in one mail-merge
PDF (see "Bundled PDFs" below) -- every one of them is a name the letter
names, and QA-analysis-recipients' "several companies... each one... add
each company's label to the letter's row in `letter-topics.csv`" rule
applies the same way here.

## 3. Subjects and names: the committee/caucus's own name is one of them, if it's wired up right

Section 7 of [QA-analysis-subject-analysis](QA-analysis-subject-analysis.md)
("`tag()` can fire on a letter's furniture, not its content") is the single
most-repeated finding across every committee and caucus batch so far -- it
has recurred independently at least three times (committee batch 9, caucus
batch 1, and again across committee batches 1-10's retroactive
re-verification). **Read that section before filing a single committee or
caucus letter's subjects.** The short version: letterhead, a committee's own
member roster, a standard Definitions/Instructions appendix, footnote
citations, and a subcommittee/coalition title sitting in the signature
block all fire real `tag()` hits that are not the letter's actual subject
matter. Trace every hit back to the sentence it matched in the letter's own
substantive body before keeping it.

**The committee or caucus's own name only counts as a subject if its
vocabulary entry is actually wired up to be used as one.** This gap is
subtler than a missing term -- "Blue Dog Coalition" already had a
`vocabulary/terms.csv` row, just with `kind=topic` instead of
`kind=organization`, so it was in neither `build/topics.py`'s `SUBJECTS`
(where `tag()` looks) nor `build/letter_text.organizations_to_file_under()`
(where a hand-added name subject is checked) -- registered, but usable in
neither mechanism (caucus batch 1, 10 December 2026; the same shape of gap
as #1787's `hierarchy.csv` category placeholder, but not identical: this
one had a real vocabulary row, just the wrong `kind`). Before relying on a
committee or caucus name to anchor the 4-subject minimum, confirm its
`terms.csv` row is `kind=organization` or `office` the same way an agency
name is (`"Senate Committee on Appropriations","organization","body"`) --
not just that a row exists.

**A new committee or caucus name term needs the same vocabulary-addition
step any other new organization does** (`vocabulary/reviews.csv`, with
`kind=organization`): this isn't a separate workflow, just the normal
"Mac adds it" step from
[QA-Analysis-methodology](QA-Analysis-methodology.md#the-vocabulary-rule),
applied to a committee or caucus's own name instead of a company's.

## 4. A document can be more than one letter -- read the whole file before you read any of it

Two of committee-letters batch 5's digests turned out to be a single PDF
bundling **three near-identical letters to three different companies**,
sent the same day in a mail-merge campaign -- the original filing read only
the first letter in each PDF and missed the other two addressees entirely
(`6DI5P3CEBXOPRZNYDBG5C4JM72J3HUXJ`/VIZIENT:
Vizient+Premier+HealthTrust; `U6CG2F3G3ARWT33326QVAQ223EH654QP`/MCKESSON:
McKesson+Cardinal Health+Cencora). `QA-analysis-text`'s step 4 bundle rule
("Every bundle is one record whose note begins 'Bundle:'") already covers
this for the main corpus; the committee/caucus-specific lesson is narrower
and easy to miss precisely because these letters look identical at a
glance: **page through the entire PDF, not just its first page or two,
before concluding you've read "the letter."** A short, formulaic, mail-merge
style letter is exactly the shape most likely to hide a second and third
copy you never scroll to.

## 5. Titles

The established format is the same shape as a member's own letter's title,
with the committee's or caucus's own name doing the "as" work a member's
own office would:

> `"On Subject — to whom, as Title of the Committee/Coalition, D Month YYYY"`

e.g. `"On Supporting the EEOC's Proposed Retiree Health Coverage Rule Under
the ADEA — to the Equal Employment Opportunity Commission, as Chairman of
the House Committee on Education and the Workforce, joined by the Chairman
and Ranking Member of its Subcommittee on Employer-Employee Relations, 11
December 2003"`. A caucus letter follows the identical pattern, substituting
the caucus's own portfolio title: `"On an Economic Analysis of the 2017 Tax
Bills — to the Department of the Treasury, as Co-Chair for Administration
of the Blue Dog Coalition, joined by Henry Cuellar, Daniel Lipinski, and 13
further members, 6 December 2017"`.

## See also

- [QA-committee-caucus-letters-tracker.md](QA-committee-caucus-letters-tracker.md)
  -- the checklist every committee/caucus batch is checked against, and the
  tracker of which batch has actually been checked against which dimension.
- [QA-analysis-subject-analysis](QA-analysis-subject-analysis.md) -- the
  furniture-firing trap in full, including the hierarchy.csv category-
  placeholder trap (#1787) this document's "wrong `kind`" gap is a sibling
  of.
- [QA-analysis-html-letters](QA-analysis-html-letters.md)'s "committee-site
  version of the same problem" section -- when an HTML capture on a
  committee site is the letter itself versus an announcement about one, and
  the display follow-up (a genuinely non-PDF committee letter needs a
  synthesized PDF, via `build/committee_html_to_pdf.py`, before it can get a
  real thumbnail instead of an excerpt card).
- `letters-discarded/README.md` test 2 -- "to a member or congressional
  group" is why an incoming letter is kept, not discarded, even though it
  has no author.
- `letters-held/README.md` -- a posting a batch reads but deliberately does
  not file (an HTML redirect stub, an unresolved signer, a draft superseded
  by a finalized capture, insufficient subjects after tracing `tag()`) gets
  a row here, not just a line in the filing script's own `HELD` dict; see
  the tracker's checklist item 11 for why.
