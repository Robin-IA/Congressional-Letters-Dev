# QA analysis: congressionalsportsmen.org batch 1 (11 December 2026)

## Scope

The biggest single host from the caucus-hostname re-harvest's new-candidate
set (#1915/#1963): 274 raw candidate rows from `congressionalsportsmen.org`,
deduped against the real corpus. This batch's job was to read, OCR, determine,
QA and file them as letters from Congress, or hold them with a documented
reason, per the project's "every letter here opens as a letter" rule.

## Finding: this host is not, in practice, a source of letters from Congress

`congressionalsportsmen.org` was allowlisted in `build/harvest_caucuses.py`'s
`EXTERNAL_DEDICATED_ALLOWLIST` on the theory that it is "the Congressional
Sportsmen's Caucus [CSC], run by its own permanent secretariat, the
Congressional Sportsmen's Foundation [CSF]" -- i.e. that CSF's site is
effectively the caucus's own site. After fetching and reading 226 of the 274
candidates' text (the rest still fail to fetch -- see "Fetch reliability"
below) and specifically chasing down every filename suggesting Congressional
origin (`csc_*`, `*bipartisan_sportsmens_act*`, `*western-caucus*`,
`*senate_csc*`, `senate_msa_letter*`, `*cong_letter*`, `ryan_and_mccarthy_*`),
not one is a letter signed by a sitting member of Congress. What the host
actually holds:

- **CSF's own advocacy correspondence** (the large majority): comment letters,
  support/opposition letters, and coalition sign-on letters written and signed
  by CSF staff (e.g. "Chris Horton, Senior Director, Fisheries Policy";
  "Jeffrey S. Crane, President") or by a coalition of hunting/fishing/shooting
  *organizations* (NRA, Ducks Unlimited, Safari Club International, etc.) --
  CSF is a 501(c)(3) nonprofit, not Congress.
- **State legislative sportsmen's caucuses**: Massachusetts, New York, Georgia,
  Maryland, North Carolina, South Carolina and others each have their own
  state-level "Legislative Sportsmen's Caucus" of state senators/representatives
  (not U.S. Congress), and CSF hosts their letters too (e.g. the "Atlantic
  States Sportsmen's Caucus Letter" is signed entirely by state legislators).
- **One letter attributed to the Congressional Sportsmen's Caucus itself**:
  `CSC_Letter_Red_Snapper_Amendment_40.pdf` (digests
  `POLY6JI74KLIRJ4STCDGRL4AZXISAU47`, successfully fetched, and
  `6LVJJ4OPQLQWG64HCPPY6Y37SY3OAMR2`, a duplicate capture that still fails to
  fetch), 20 October 2014, opens "As leaders and members of the Congressional
  Sportsmen's Caucus (CSC), we are writing today..." -- genuinely CSC-authored.
  But its signature block is blank: the letter is 2 pages, both have a
  text layer (confirmed directly against the raw PDF with `pypdf`, not just
  the cached extract), and the text simply ends "Sincerely," followed by a cc
  line, with no printed name and no further page to OCR. Unlike the committee-
  letters precedent's illegible-cursive holds, there is no image to recover a
  name from here -- the signature line was never filled in in the document CSF
  posted. **Held, not filed** -- no identifiable author, same principle as
  `build/file_caucus_batch1.py`'s illegible-signature hold
  (`6LW5TIEN32MSEGOO5ZPXABRV5JPYZUQV`).

A handful of captures (4 of the 226 fetched) are "download wrapper" style:
the URL ends `.pdf` but the Wayback capture's mimetype is `text/html` and the
content is the CSF homepage's own navigation chrome, not the file --
`harvest_caucuses.py`'s existing wrapper trap, just on a new host.

## Conclusion: no letters filed from this batch

Zero of the 274 candidates are filed. This is a valid, documented outcome of
the determination step, not a gap in the reading -- every promising lead was
read in full and traced to its actual signer.

## Recommendation: reconsider `congressionalsportsmen.org`'s allowlisting

The allowlist's reasoning (CSF's site IS the caucus's site) is reasonable in
theory but does not hold empirically: at the scale sampled here, the host is
overwhelmingly CSF's own organizational correspondence and state-caucus
material, with a sampled rate of genuine CSC-member-authored, identifiably-
signed letters of **0 out of 274**. Recommend dropping
`congressionalsportsmen.org` from `EXTERNAL_DEDICATED_ALLOWLIST` (or scoping
any future harvest of it to a specific sub-path/pattern if one is ever found
that reliably holds CSC-signed-by-members content, which this batch did not
find) -- left to the project coordinator's judgment since other host batches
from the same re-harvest are still in flight.

## Fetch reliability note

Of 274 candidates, 226 were successfully fetched (text or OCR-ready) and 48
still fail with `Connection refused` from `web.archive.org` after repeated
retries over roughly two hours, independent of any other concurrent Wayback
job (isolated with plain `curl`, see this batch's own session notes) -- this
looks like generic Wayback infrastructure flakiness rather than contention.
The 48 unfetched are overwhelmingly filenames already classified above by
pattern (state-caucus, CSF-prefixed) using the remaining 226 as a
representative sample; none of the still-unfetched 48 match the narrow
Congress-suggestive filename patterns chased down above, except the
already-identified duplicate capture of the one held CSC letter.
