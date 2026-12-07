# #1620 corpus sweep, Group 2: method and result

One of five non-overlapping groups specified in PR #1776's step-3 spec, split
by `int(hashlib.md5(digest.encode()).hexdigest(), 16) % 5 == 2` over
`vocabulary/letters-reviewed.csv`. This group: 15,495 digests. Recorded here
rather than left only in a PR description, per this project's own measurement
discipline (`CLAUDE.md`, "Measurement discipline") — a negative result is
still a result and should not have to be re-run to be believed.

## Method

1. Computed `build/committees.py`'s and `build/caucuses.py`'s `by_digest()`
   — 390 of the group's 15,495 digests already auto-caught (no action
   needed). 15,105 remained; 5 had no usable text (`<50` chars) in either
   `data/letter-text.jsonl` or `data/letter-ocr.jsonl`, leaving 15,100
   actually checked.
2. **Signature-block caucus check**, mirroring `committees.py`'s own
   signature-block rule exactly: same `CLOSING` anchor, the same
   `CHAIR`+`RANK` word check, `OCRFIX` normalization first, and the same
   three exclusions (`ADDRESSEE`/"Honorable", a second `SALUTE` bleeding in,
   `OFFICE_FOOTER`) — but matched against `caucuses.py`'s `CAUCUSES` label
   list (via a `_named_caucus_signing()` helper, the caucus-list twin of
   `committees.py`'s own `_named_signing()`) instead of `committees.py`'s
   `COMMITTEES` list.
3. **Near-miss candidates**: `caucuses.py`'s own `SPEAKS` opening-sentence
   regex run with `_at_start()` returning no label (captured raw body-name
   text), and `committees.py`'s own `OPENS` letterhead pattern run with
   `_named()` returning no label, each tallied by normalized candidate text
   across digests.

All 15,100 were run through steps 2–3 in one pass (this is mechanical
pattern matching, not a line-by-line human read — the "checked" count above
is complete for this group, not a partial pass).

## Result

**One signature-block candidate, not filed.** Digest
`KI5JAI62GFDX6XXJLTGE5PRUHABLJ63L` (2016-06-30, 114th Congress) matched
"House Democratic Caucus" in the closing block. Read by hand: this is a
mass sign-on "Dear Colleague" letter on Social Security/Medicare/budget
policy with roughly 60 individual House Democratic signers; the OCR'd
signature block visibly runs several signers' lines together ("CHRIS VAN
HOLLEN / Chairman, House Democratic Caucus Ranking Member, House Budget
Committee" is two different people's titles merged by OCR — Van Hollen was
Ranking Member of Budget; the House Democratic Caucus chairmanship belongs
to a different signer). Per the filing mechanism's own requirement
(READING-SOP.md §2, step 1/4 here), every candidate must be confirmed
against `data/caucus-officers.csv`/`data/committee-rosters.csv` before
filing — and **`data/caucus-officers.csv` has no rows at all for "House
Democratic Caucus"**: it is the full partisan caucus of the chamber (a
different kind of body from the CMOs the registry tracks), so there is
nothing to confirm a signer's officer status against. Per the procedure,
not filed. Worth a caution for whoever next tunes this rule: mirroring
`committees.py`'s signature-block check onto "House Democratic Caucus"
specifically is liable to produce this same false positive again on any
other mass sign-on letter where one signer's personal title line (chair of
the full party caucus) sits near another signer's "Ranking Member" title —
the rule has no registry to check it against, unlike every other entry in
`CAUCUSES`.

**No near-miss candidate reached the "two or more letters" bar** for a real,
not-yet-recognized committee or caucus. The caucus near-miss tally's top
hits were agency titles ("Chairman of the Federal Communications
Commission", "head of the FTC's Bureau of Consumer Protection") that
happen to end in a word the near-miss filter accepts ("commission") — not
congressional caucuses, and the genuine caucus names it surfaced (e.g.
"Congressional Cannabis Caucus", "Congressional Blockchain Caucus") each
appeared in exactly one letter, below the bar this project already uses for
adding a label to `CAUCUSES` (two or more). The committee near-miss hits
were all OCR-garbled House Energy and Commerce Committee letterheads (an
existing, already-recognized committee split across lines in a way `_named()`
doesn't match) — a recall gap in reading badly-OCR'd letterheads, not a
missing committee.

**No `vocabulary/letter-topics.csv` or `vocabulary/reviews.csv` changes were
needed for this group.**
