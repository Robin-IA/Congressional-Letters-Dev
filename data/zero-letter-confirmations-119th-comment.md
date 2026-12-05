Re-derived the current list first: `119th/payload/member/` still holds 529 files against 539 members in `data/members.json` (the 555 in the issue's `members_total` includes 16 more outside the website-confirmed set tracked separately). Same 25 bioguides as the issue's 15 November table -- nothing has changed there since.

Checked each of the 25 against three independent sources: the member's live site, the Wayback `gov-pdf`/`gov` full-text collection search (bare-host query), and a direct CDX check of the host (same filters `build/harvest.py` uses -- `statuscode:200`, `urlkey` contains "letter", not "newsletter" -- restricted to 2025-01-01 onward, since every one of these 25 is a currently-serving 119th member).

## Breakdown

| Outcome | Count |
| --- | --- |
| **Captured but our harvest missed them** | 17 |
| **Publishes none** (true negative) | 8 |
| **Publishes but not captured** | 0 |
| **Harvest found them but criteria rejected them** | 0 |

**17 of 25 are not true negatives.** For 17 members, the same CDX method `build/harvest.py` itself uses finds real letter-shaped 200 captures -- press releases headed "Rep. X sends/leads a letter to..." and, in a few cases, what look like scanned letter images or PDFs of the letter itself -- that are **nowhere in this project's own data**: zero matching rows in `data/letters-raw.jsonl`, and zero in `letters-discarded/letters.csv`. That second check is what rules out "harvest found it but discarded it" -- a discard would show up in that file, and none of these 25 hosts appear there at all. The harvest simply never reached these hosts' candidates, for whatever reason (see the follow-up issue).

One of those 17, Christian Menefee's (TX-18), I read in full: a genuine letter to EPA Administrator Lee Zeldin about the Fifth Ward/Houston Wood Preserving Works site, "Dear Administrator Zeldin," signed and dated -- not a press release, an actual letter, sitting in Wayback since 8 November 2026, never filed. I did not file it (out of this issue's scope) but it's a concrete example of what's being missed.

**8 are true negatives, with different confidence levels:**
- Cleo Fields (LA-6), Mike Haridopolos (FL-8), Josh Riley (NY-19), Craig Goldman (TX-12), Clay Fuller (GA-14): established members with substantial press-release output and no letter-sending language found anywhere I looked. Two of these (Haridopolos, Goldman) have "letter"-matching URLs that are constituent-facing forms (a grant letter-of-support request, a service-academy nomination upload), not authored letters -- worth noting as a real, if narrow, difference from the other 17: the URL pattern matched, but the page was never a candidate letter to begin with.
- Darline Graham (SC, Senate), Everton Blair Jr. (GA-13), Aisha Wahab (CA-14): very recently seated (special elections), thin Wayback coverage so far, and their press-release output is still dominated by "taking the oath of office"-type posts. Lower confidence -- these are "nothing yet" more than "never," and worth re-checking in a few months rather than treating as settled.

**One flagged as unresolved rather than forced into a category**: Josh Riley's site has one ambiguous headline, "Riley Demands Answers From Verizon Over Rural Landline Shutoffs" (Oct 2026), whose URL doesn't contain "letter" at all and whose body text I could not read (the live page renders its article body client-side; the static HTML has no content to check). I'm not counting it as a found letter, but it's exactly the kind of case that a URL-pattern-only search -- ours or mine -- is structurally unable to catch, so I'm surfacing it rather than guessing.

Full per-member evidence (a Wayback timestamp or URL for each) is in `data/zero-letter-confirmations-119th.csv`.

## Follow-up

Opening a narrow issue for the 17-member harvest-reach gap: the finding (zero records anywhere for these 17 hosts despite independently-confirmed captures) is solid, but I don't know the root cause -- whether these hosts were simply never in whatever list `build/harvest.py` was last run against (several are new 119th seats), or something else. Framing it as a measured gap to investigate rather than guessing at a fix.

Not opening separate issues for the two "letter"-shaped-but-actually-a-form cases (Haridopolos, Goldman) since they're correctly non-matches, not bugs -- noted here for the record only.
