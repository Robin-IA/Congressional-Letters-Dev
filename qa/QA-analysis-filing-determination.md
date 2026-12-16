# QA-analysis-filing-determination: who it's filed under, worked

Part of [QA-Analysis-methodology](QA-Analysis-methodology.md). This document
exists for one purpose: given a letter's author and recipient, decide (a)
whether it belongs to Congress at all (step 1,
[QA-analysis-letter-determination](QA-analysis-letter-determination.md)'s
Test 2) and (b) who it is filed under (step 2,
[QA-analysis-authorship](QA-analysis-authorship.md), and step 3,
[QA-analysis-recipients](QA-analysis-recipients.md)). Those two documents
state the rules; this one is worked examples, so a reader can match a real
letter to the right branch without re-deriving the logic each time.

Written 15 December 2026, from #1646 and the flow chart that resolved it
(Robin).

## The flow chart

```
Is it written by a member of Congress (or several)?
├─ Yes, and every recipient is also a member of Congress
│    → file every writer as author, every addressee as recipient.
├─ Yes, and it's addressed to a committee or caucus
│    → file every writer as author; file the committee/caucus as
│      recipient, and its own members too if that can be determined.
├─ Yes, addressed to anyone/anything else (an agency, a company, the
│   public, "Dear Colleague" to a class of people)
│    → file every writer as author (ordinary case; see
│      QA-analysis-authorship and QA-analysis-recipients for how the
│      recipient side is filed).
└─ No, not written by any member →
   Is it written by a congressional committee or caucus itself, without
   naming its own members individually?
   ├─ Yes → file under the committee/caucus, and under the members too
   │         where that can be determined.
   └─ No, written by a non-member (agency, office, organization, company,
       private citizen, etc.) →
      Is it a supplement to a member's own letter (an enclosure, a reply,
      a document the member's letter cites)?
      ├─ Yes → file as a supplement, linked to the letter it supports
      │         in vocabulary/letter-related.csv.
      └─ No → Is it addressed to one or more members of Congress or a
          congressional committee/caucus?
          ├─ No (non-member to non-member) → DISCARD.
          └─ Yes → Was it found posted on one of its own recipients'
              site (or a co-author's/co-recipient's)?
              ├─ Yes → KEEP. File the author under its own vocabulary
              │         term (office/organization/etc.), never as "part
              │         of Congress." File every named recipient as a
              │         recipient.
              └─ No (found only on an unconnected third party's site)
                  → RAISE AN ISSUE FOR REVIEW. Do not auto-discard or
                    auto-keep — this is rare and each case is its own
                    judgment call.
```

A letter that merely **names** a member, a member's district, or a
congressional delegation, without being addressed to any of them, is kept
regardless of who wrote it — a separate, unconditional clause (Test 2 point
5), not part of this flow chart.

## Worked examples

**1. Member to member** — a letter from one senator to another.
Both are filed: the writer as author, the addressee as recipient (flow
chart's first branch).

**2. Member to committee/caucus** — a member's letter addressed to a House
committee (not their own).
Filed: the member as author, the committee as recipient. The committee's
own members are added as recipients too, where the filing can actually
determine which members sat on it at the letter's date (second branch).

**3. Committee/caucus writing without naming its own members** — a
committee's own form letter or press statement that speaks institutionally
("The Committee on Energy and Commerce writes to...") without listing
which members signed it.
Filed under the committee itself; its sitting members are added if that can
be determined from `data/committee-chairs.csv` or the roster for that
Congress (third branch — this is a case of *authorship*, by the committee
as an institution, not a non-member).

**4. Organization to committee, posted by the committee** — the ordinary
committee-letters case (#23): dozens of organizations co-sign a letter
addressed to, say, the House Science Committee, and the committee's own
site (`democrats.science.house.gov` or similar) posts it.
**Kept** under the non-member branch's final "yes": the author (each
organization) is filed under its own vocabulary term, never as "part of
Congress"; the committee is filed as recipient. This is satisfied because
the posting site (the committee's own) **is** one of the letter's named
recipients — the ordinary, overwhelmingly common shape, not an edge case.

**5. Agency reply to a member, posted by that same member** — FEMA, the
IRS, or any other agency replies to a senator, and that senator's own site
posts the reply.
**Kept**, same branch as #4: the poster (the senator) is the letter's own
recipient. File the agency as author (its own vocabulary term), the senator
as recipient.

**6. Agency reply to a member, posted by a *different*, unconnected member**
— the case that prompted this document. `6HYOEDTQ55E3HXHU6FR5Y6DIRZFNRNGZ`:
FEMA's 10 February 2022 reply to Senator Menendez on the NFIP Risk Rating
2.0 rollout, found only on Senator **Cassidy's** site
(`cassidy.senate.gov/imo/media/doc/NFIP Response Letter.pdf`). Cassidy is
named nowhere in the letter — not as a co-recipient, not as a co-signer,
nothing. FEMA never posted its own reply either.
**Discarded** (#1646, 15 December 2026): the site test fails — the one site
that has it belongs to neither the author (FEMA) nor the recipient
(Menendez). Nothing establishes that Cassidy had any connection to this
letter or permission to post it, and the project can't assume one. Compare
to #5: if Cassidy himself had *also* been named as a recipient (say, a
joint reply to both senators), his own site posting it would satisfy the
site test for him exactly as Menendez's own site would.

**7. Non-member to non-member** — correspondence between two outside
parties that a member happened to post (the Florida agriculture
department's letter to the Army Corps, found on a member's site; #1207).
**Discarded**, flow chart's first "No" leaf: neither party is a member, and
it's not a supplement to anything the posting member wrote.

**8. The borderline raise-an-issue case** — not yet seen in the corpus as
of 15 December 2026, but the shape to watch for: a non-member-authored
letter addressed to a member, found on a site that is neither the author's
nor any named recipient's, where there's at least *some* plausible
connection worth a second look (e.g., the poster is a committee the letter
discusses but doesn't address, or a staffer's personal site). **Don't
auto-discard or auto-keep** — file an issue naming the digest, the posting
site, and what was read, same as any other decision the rules don't cover
(see [QA-Analysis-methodology](QA-Analysis-methodology.md)'s "File an
issue" step). #1646 itself didn't need this treatment only because, once
read closely, nothing connected Cassidy to the letter at all — a cleaner
case than this one will be.
