# Keeping this current: three choices

The explorer is a snapshot. Three separate decisions keep it from becoming a
historical artefact. They are independent — any one can go ahead without the
others.

**Where this stands.** The first harvest is done — 69,650 letters from 514 of
539 sitting members, roster fetched 30 September 2026. 2026 is being used to
test Archive-It. And the "sitting members only" caveat turns out to be fixable
from the Wayback Machine alone, which changes section 3 from a choice into a
piece of work with nothing blocking it.

---

## 1. Upload directly by users

Today these are Wayback captures: reachable if you already know the URL, absent
from archive.org's search index. Uploading them as items makes them findable by
what is in them, because IA's derive process extracts PDF text on ingest — the
full-text search this project has been missing arrives for free rather than as
an index we build and maintain.

**Open questions, in the order they need answering:**

- **Check across the current collection first.** How much of this is already
  held as items somewhere in the Archive? Uploading 69,650 duplicates would be
  worse than doing nothing.
- **Can we require an archive.org account for user-contributed uploads?** What
  validation sits in front of it — who may upload, what is checked, what is
  rejected?
- **See Brewster's ETD upload** for the pattern actually used: item structure,
  metadata schema, and which collection it lands in. Reconstructing it from
  first principles is wasted work.

**Two design calls if it goes ahead:** one item per member (514 items averaging
~135 files) rather than one per letter; and original URL, capture timestamp and
CDX digest in the item metadata, so the upload does not launder a Wayback
capture into a copy with no stated origin.

> **Recommendation:** worth doing, blocked on a real bug. Zips uploaded to
> `letters-from-congress-data` return 200 from S3 and then never appear, twice,
> with the task queue empty. That is a question for whoever runs S3 ingest.

---

## 2. Annual harvest — 25 October

Re-running `harvest.py` reads what Wayback already holds. It is hours of CDX
querying and seconds of filtering, already resumable, already caching raw rows.
Call it half a day of machine time once a year.

**Why October.** Two reasons that point the same way. US elections are in
November and the new Congress seats in January, so October is the last quiet
moment when the outgoing class's websites are still up. And the roster comes
from `unitedstates/congress-legislators`, which tracks **sitting** members — in
January of every odd year the departing class simply leaves that list.

**Snapshot the roster at every harvest and keep the union of every roster ever
seen.** That turns "sitting members only" from a permanent caveat into something
that heals over time, because each October run captures one more cohort before
it disappears. October of even years is the critical run; odd years are
maintenance.

**Scheduling.** Don't put a once-a-year cron on a laptop — it will silently not
fire. A GitHub Actions workflow on `cron: '0 0 1 10 *'` that runs the harvest and
opens a PR is the right shape, with the caveat that 539 CDX queries from a CI
runner may hit limits differently than from a desk. *(That expression is 1
October; `'0 0 25 10 *'` is the 25th.)*

> **Recommendation:** the harvest itself is done. The snapshot discipline is
> largely solved by something that already exists.
>
> The union of rosters does not have to be accumulated one October at a time:
> both chambers published a member directory every year and those pages are in
> the Wayback Machine (section 3). Because they are **annual**, they catch the
> member who leaves mid-Congress — the case an end-of-Congress crawl cannot see.
> Lindsey Graham is listed every year from 2004 to 2026, including the year he
> left.
>
> What a roster cannot tell you is whether Wayback captured the *letters* before
> a site came down. That is still worth a dated snapshot at each harvest, and
> **472 of the 539 terms end in January 2027**.

---

## 3. Annual crawl — the gap is fillable now

The explorer only knows who is sitting today. Everyone who has left is missing,
and their sites are the material most at risk. Closing that needs a historical
map of member to website, which turns out to exist in the archive we already
use — so this section is work to schedule, not a choice to make.

**Backfill from the chambers' own directories — now.** Both chambers published a
directory of members linking to their official sites, every year, and those
pages are in the Wayback Machine. Read one capture per year and they become
dated rosters: **1,747 distinct member websites, 2003 to 2026.** Our roster of
539 sitting members accounts for 532 of them, leaving **1,215 member sites the
explorer has never touched** — Lindsey Graham among them, listed every year from
2004 to 2026 and absent from the explorer entirely. `build/chamber_rosters.py`
produces this; nothing blocks running it.

The sources, which overlap into one unbroken run per chamber:

| chamber | page | years |
|---|---|---|
| Senate | `contact_information/senators_cfm.cfm` | 2002–2021 |
| Senate | `contact_information/senators_cfm.xml` | 2004–2026 |
| House | `house/MemberWWW.html` | 1999–2004 |
| House | `house/MemberWWW.shtml` | 2004–2011 |
| House | `representatives` | 2011–2026 |

The Senate file is XML and states each member's `bioguide_id`, so those rows
join to our roster without matching on names. The House has no equivalent — the
Clerk's `MemberData.xml` carries bioguide IDs but no websites — so its
directories are parsed as HTML.

Two things make this source better than a crawl, not merely available. It is
**annual**, so it sees a member who leaves mid-Congress, which an
end-of-Congress crawl structurally cannot. And it runs to **2026**.

**Run the Archive-It comparison — this crawl window.** NARA's 119th crawl is
running now, September 2026 to 3 January 2027. An Archive-It test over the same
sites in the same window gives a direct comparison on one corpus, which answers
"what does the biennial crawl miss?" with evidence rather than argument. It only
works if the test runs this year.

**A biennial crawl already exists — and we take nothing from it.** NARA harvests
every congressional website at the end of each Congress, and **the Internet
Archive performs the crawl under contract**: "crawling begins in September every
two years, and continues until January 3 when the new Congress begins." It is
running now — `nara119thcongressionalcrawl` held 513 items on 28 October 2026,
the earliest dated 14 September. The 118th alone preserved over 400,000,000
URLs, 32 TB.

So the annual crawl this project was contemplating largely exists. It is also
closed to us, which is why section 3 is built on the chambers' directories
instead. This is context for the decision, not a source the project draws on.

**Save Page Now remains the wrong tool.** It saves a single page and does not
follow outlinks, so 539 homepages would yield 539 homepages and no letters. With
the crawl already running under contract, there is nothing left for it to do.

> **Recommendation:** run the backfill now — 1,215 sites, no dependency on
> anyone. Use 2026 for the Archive-It comparison while the window is open. Do
> not build an SPN process.
>
> **Why the existing crawl is not the answer.** Its harvests are on archive.org
> as the `naraweb` collection — 15,942 items, one sub-collection per Congress —
> and every item is marked `access-restricted-item`; a request for even the
> small CDX index returns 401. NARA's public access point adds nothing: every
> replay URL tested, in two browsers and in curl, answers a single redirect to
> its homepage. Opening that content is a conversation with NARA, not a
> technical problem, and the backfill does not wait on it.
>
> Worth knowing what the restriction covers: each item carries extracted-text
> files beside the WARCs — the full-text index this project has been missing,
> already built.

---

## In order

1. Backfill the explorer from the chambers' archived directories — 1,215 sites,
   available now, nothing to wait for.
2. Run the Archive-It comparison during the current crawl window — only possible
   this year.
3. Save a dated roster snapshot before January 2027 — 472 terms end that month,
   and a roster cannot tell you whether the letters were captured in time.
4. Upload — the highest value, once the S3 ingest bug is understood.
