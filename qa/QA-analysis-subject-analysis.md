# QA-analysis-subject-analysis (step 4, REQUIRED)

Part of [QA-Analysis-methodology](QA-Analysis-methodology.md). Robin,
17 November 2026: **at least 4 subjects per letter, of which at least 2 are
topics** (subjects from the subject list, in addition to names); **no upper
limit**, because names count as subjects. The old limit of 8 is removed.

## What counts as a subject

Two kinds, both recorded in `letter-topics.csv` (`;`-separated):

1. **Topics**: what the letter is **primarily about**, from the subject list
   (`build/topics.py` `SUBJECTS`). Keep to the letter's main matters; a passing
   mention is not a topic.
2. **Names**: every **organization, company, nonprofit, committee, agency or
   office** the letter names as a party or subject, and **laws and bills** it
   names (the Affordable Care Act, the Jones Act, H.R. 2201). A person is never
   a name subject: a CEO or staff member is filed under their organization;
   an official under the office.

A recipient outside Congress (step 3) **is** one of these names: its
organization, company, nonprofit, agency or office, listed with the others.
A member, committee or caucus as recipient is "As recipient" and is not
counted (a committee the letter names is still a name). Authors do not count.

## A class-noun recipient is not a subject (#164)

`recipient_canonical` sometimes falls back to a group noun when an address
block names several people it can't resolve to individuals or one
organization -- "Congressional leadership", "Oil Executives", "Banks",
"Insurers", "Governors", "Retailers", "Airlines", "Social Media Ceos", "Ai
Companies". That noun is a legitimate recipient, but it is **not itself a
subject**, and a letter filed with only that noun and no topic is invisible
to anyone scanning the explorer -- 145 such letters (#164) sat unread until a
reader noticed rows that all said the same recipient and nothing else. Read
any letter whose only subject-shaped text is its own class-noun recipient; it
still needs real topics and names like every other letter, under the 4/2
minimum above.

## A law's name and its general topic both survive tagging

When a letter names a specific act that also matches a broader topic by
keyword (the Foreign Intelligence Surveillance Act names both "Surveillance"
and itself; the Higher Education Act names both "Higher education" and
itself), **both the specific law and the general topic are kept** in
`topics.tag()`'s output, not one in place of the other (#164, confirmed by
`topics.tag()` returning `['Surveillance', 'Foreign Intelligence Surveillance
Act']` and `['Higher Education Act', 'Higher education']`). When adding a new
law term whose name overlaps an existing topic's match words, check that the
tagger keeps both rather than one crowding out the other under the subject
cap.

## `tag()`'s own output is not always a valid subject label (#1787)

`topics.tag(text)` can return a bare agency abbreviation (OMB, FDA, CDC, EPA,
FTC, DHS, DOE) as a match -- these are acronym aliases the tagger recognizes
in the letter's text, not themselves entries in `SUBJECTS` or preferred
organization terms. Writing one straight into `letter-topics.csv` fails
`test_vocabulary_by_hand.py`'s check that every subject is a real term. Use
the spelled-out organization name instead (`Food and Drug Administration`,
not `FDA`) -- check `tag()`'s raw output against `vocabulary/terms.csv`
before writing it, not after. Caught repeatedly across #1787's reading
batches; still worth checking by hand every time, since nothing currently
catches it before the test suite does.

## `tag()` can fire on a letter's furniture, not its content (#23, 9 December 2026)

On committee-authored letters, `tag()`'s keyword match does not distinguish a
letter's own substantive text from material that surrounds every letter from
that source: the committee's own letterhead and majority/minority member
roster (a term like "Education" or "Banking" fires from the committee's own
name; a member surname can collide with an unrelated subject word, e.g. a
member named Banks), a standard "Definitions and Instructions" appendix many
oversight letters attach (its boilerplate fires generic matches unrelated to
the letter's actual request), footnote/citation text, and a subcommittee's
own title sitting in the signature block (e.g. "...Labor, and Pensions"
firing "Retirement" though the letter never discusses retirement). A hit from
one of these is real `tag()` output and a real, already-accepted vocabulary
term, so it passes `test_vocabulary_by_hand.py` silently -- the mistake is
invisible to any automated check, and it is easy to read a healthy subject
count as evidence the letter was actually read.

Before keeping a `tag()` hit, trace it back to the sentence it matched in the
letter's own substantive text -- the body making its actual request or
argument, not the masthead, member roster, a standard appendix, a footnote,
or the signer's own title block. A hit that resolves only to one of those
is not a subject; drop it and read the body again for what the letter is
actually about. This matters more for committee-authored letters than member
letters, since committee letterhead and its standard appendices repeat
verbatim across hundreds of letters from the same host -- a single
boilerplate block can quietly inflate the subject count on an entire batch at
once, which is how #23's committee-letters batch 9 first surfaced it at
scale.

## A `hierarchy.csv` category placeholder is not a valid subject either (#1787)

A `kind=category` row in `vocabulary/hierarchy.csv` ("State of South Dakota",
"Market Facilitation Program") only places a future term under a broader
heading -- it is not itself an accepted `organization`/`office` term or a
`SUBJECTS` entry, the same gap #1408 and #1582 already established for
filing a term, not just for writing a topic label by hand. Writing a
category placeholder straight into `letter-topics.csv` fails the same
vocabulary-by-hand test the bare-abbreviation trap above does. Promote it
to a real reviewed term first (`reviews.csv`, same as any new organization)
or use the organization/office it actually names.

## A member's name beside a letter is one of three things (2 December 2026)

A member can sit next to a letter for three different reasons, not one
bucket (PR #1427, georgiawebgurl and Robin). Each has its own place --
**never a bare member name left loose in `letter-topics.csv`'s topics
column for one of these reasons when another file already carries it**:

1. **Co-signer or co-author.** Filed in `letter-authors.csv`
   ([QA-analysis-authorship](QA-analysis-authorship.md)). Not a subject;
   never repeated as a bare name in topics.
2. **Recipient, in a capacity.** The member is the letter's addressee, as
   above ("As recipient") -- but when the letter also names the capacity
   they were addressed in (a caucus, a committee, a chairmanship:
   "Elizabeth Warren, Recipient, As Member of the Eastern States Caucus"),
   that capacity is recorded in `letter-recipients.csv`'s `capacity` column
   ([QA-analysis-recipients](QA-analysis-recipients.md)), not invented as a
   second topics-column entry.
3. **Mentioned.** The letter is genuinely *about* this member -- an
   investigation, praise, a bill they sponsored, a retrospective or an
   obituary -- without their being an author or a recipient
   ("Elizabeth Warren, Mentioned in On Banking and Finance issues"). This
   is the one case a sitting member legitimately names a subject
   (`build/letter_text.py`'s `members_to_file_under()`, allowed since
   20 November 2026) -- but it is recorded in `vocabulary/letter-mentions.csv`
   (digest, member, relation, note), not as an unlabelled name sitting next
   to "Veterans" or "Agriculture" in the topics column. A mentioned member
   does not count toward the 4-subject minimum above (the same rule as a
   recipient member, "A recipient... is not counted"): the subject count is
   organizations, companies, agencies, offices, laws and bills, and real
   topics -- not people, whichever of the three reasons put their name
   beside the letter.

A bare member name may still appear in the topics column **only** when none
of the three files above already carries it for that digest -- i.e. it has
not yet been read and classified into one of the three. That is a sign the
letter is due a read, not a feature.

## Steps

1. List the letter's main matters; choose a topic for each from the subject
   list. Do not bend a letter onto a subject that does not fit.
2. List the organizations, companies, nonprofits, committees, agencies,
   offices, and laws and bills it names. Consult
   [QA-analysis-authorship](QA-analysis-authorship.md) and
   [QA-analysis-recipients](QA-analysis-recipients.md) for which names are
   authors and recipients.
3. **Count.** At least 4 in all, and at least 2 of them topics. Short of
   either: read again for the matters and names you passed over. A letter
   that truly falls short (a one-line acknowledgment) says so in its note and
   is marked **Needs Review**.
4. **Check every label** against the vocabulary (`terms.csv` preferred rows,
   `reviews.csv` accepted rows, the subject list) -- but a mechanical,
   batch-scale pass (checking hundreds or thousands of digests at once, not
   reading one letter at a time) must check against the same **validated**
   label sets the build and test suite actually enforce --
   `build/letter_text.py`'s `organizations_to_file_under()` and
   `members_to_file_under()`, `build/topics.py`'s `SUBJECTS` -- not a raw
   read of `terms.csv`'s "preferred" column. `terms.csv` itself can carry a
   stale renamed term ("Facebook" left in place after the project's own
   rename to "Meta (Facebook)"), a person miscategorized as if they were an
   office ("Pope Francis" filed as a person-kind term rather than the office
   he held), or an unreviewed "candidate" row that is really a raw,
   malformed recipient string ("and James P. McGovern") rather than a usable
   label -- a batch script trusting the raw column would file every one of
   these as if they were good labels (caught during issue #1688 category 3's
   mechanical fix, 10 December 2026). **Run the full test suite before
   considering a mechanical batch done** -- it is what actually catches a
   label the validated functions would reject.
5. **Missing term or subject**:
   - **Mac**: add it. A topic goes in `build/topics.py` with its place in the
     hierarchy; a name goes in `reviews.csv` (merge, kind, broader) and
     `hierarchy.csv`. File the letter in the same PR.
   - **PC**: hold the letter (`letters-vocabulary-needs/letters.csv`) and list
     every missing name and subject on the batch's one issue, "Reading batch
     N: vocabulary needed" (label `vocabulary`), names and subjects in their
     own sections.
   - Subjects asked for repeatedly are proposed together (Puerto Rico, North
     Korea, NATO and others, #1250).

## Re-check of letters already filed

Most letters filed before 17 November 2026 fall short of these rules
(#1266 has the counts). They are re-read under these rules on **#1266**.
