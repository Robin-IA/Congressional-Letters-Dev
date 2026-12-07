#!/usr/bin/env python3
"""Issue #1786: for every member with a Wikidata Q-id (wired through #1615's
``vocabulary/terms.csv`` ``wikidata_qid`` column), classify what happened after
their last Congressional term:

    python3 build/member_post_congress_status.py        # writes the CSV
    python3 build/member_post_congress_status.py --limit 50 --dry-run

Source: Wikidata's "position held" (P39) statements, queried in batches
against the public SPARQL endpoint (query.wikidata.org). This is
data-gathering only for #1786 -- it does not touch app.js or build the #1785
chip, and it does not change any existing build step.

Classification buckets (see #1786 and #1785):
  died_in_office       -- date of death (P570) falls within/at the end of a
                          Congressional P39 statement, or that statement's own
                          end-cause qualifier (P1534) names death.
  later_office         -- a later P39 position (non-Congressional) starts
                          *after* the last Congressional term ends.
  resigned_for_office   -- a later P39 position starts *before or during* the
                          last Congressional term (overlap), implying they left
                          to take it.
  retired              -- the default: no later P39 position found, not dead
                          at/near the end of their last term. #1786 itself asks
                          whether this bucket needs a CSV row at all -- it is
                          written here (flagged) so the open question has real
                          numbers behind it, not because the question is decided.
  ambiguous            -- data is present but contradictory or too sparse to
                          trust (e.g. an end-of-term date with no qualifiers and
                          a death date more than a year off; a position with no
                          start date at all).

Output: data/member-post-congress-status.csv, columns
  bioguide,name,wikidata_qid,status,role,start_date,end_date,source,note
one row per (member, post-Congress fact) -- a member can have more than one
row (e.g. ambassador, then judge). ``retired`` members get exactly one row
with blank role/dates.
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TERMS = ROOT / "vocabulary" / "terms.csv"
ADDRESS_HOLDERS = ROOT / "data" / "address-holders.csv"
OUT = ROOT / "data" / "member-post-congress-status.csv"

SPARQL_URL = "https://query.wikidata.org/sparql"
USER_AGENT = "congressional-letters-research-script/1.0 (+https://github.com/Robin-IA/Congressional-Letters-Dev)"
BATCH_SIZE = 40
BATCH_DELAY_S = 1.5

# Q-ids for "position held" values that count as *serving in Congress itself*,
# as opposed to a post held before, after, or instead of a Congressional term.
# Collected by checking the position labels returned by the query against this
# set; extend it if the query turns up a Congressional title not listed here.
CONGRESSIONAL_POSITIONS = {
    "Q13218630",  # member of the United States House of Representatives
    "Q4416090",   # United States senator
    "Q21032195",  # Resident Commissioner of Puerto Rico
    "Q16159456",  # non-voting member of the United States House of Representatives
    "Q21523978",  # member of the United States Congress (umbrella, rarely used directly)
    "Q5253588",   # non-voting member of the U.S. House of Representatives
                   # (a separate Q-id from Q16159456's "United States" wording
                   # for the same role -- found via Gregorio Sablan, #1786)
}
# Territorial/DC delegate seats are *also* a Congressional seat, but Wikidata
# models each one as its own, differently-worded P39 label rather than the
# generic Q16159456 -- caught in verification (#1786) when Gregorio Sablan's
# own Delegate term was misread as a separate "resigned/later" office. Since
# there is no single Q-id to allowlist, fall back to label text for these.
CONGRESSIONAL_LABEL_SUBSTRINGS = (
    "Delegate to the United States House of Representatives",
    "Delegate of the Virgin Islands to the United States House",
    "Delegate of American Samoa to the United States House",
    "Delegate of the District of Columbia to the United States House",
    "Delegate of Guam to the United States House",
)


def is_congressional(pos_qid: str, label: str) -> bool:
    return pos_qid in CONGRESSIONAL_POSITIONS or any(
        s in label for s in CONGRESSIONAL_LABEL_SUBSTRINGS)

COLUMNS = ["bioguide", "name", "wikidata_qid", "status", "role",
           "start_date", "end_date", "source", "note"]


def read_members() -> list[dict]:
    """term_id in vocabulary/terms.csv is "M-<bioguide_id>" for kind == member;
    return bioguide/name/qid for every member row with a non-blank
    wikidata_qid (#1615)."""
    out = []
    with open(TERMS, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if row.get("kind") != "member":
                continue
            qid = (row.get("wikidata_qid") or "").strip()
            if not qid:
                continue
            term_id = row["term_id"]
            if not term_id.startswith("M-"):
                continue
            bioguide = term_id[2:]
            out.append({"bioguide": bioguide, "name": row["label"], "qid": qid})
    return out


def read_last_known_term_end() -> dict:
    """bioguide -> latest held_to seen in address-holders.csv, a cross-check
    (not a source of truth) against Wikidata's own end dates for a
    Congressional P39 statement."""
    last_to: dict[str, str] = {}
    if not ADDRESS_HOLDERS.exists():
        return last_to
    with open(ADDRESS_HOLDERS, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            b = row.get("bioguide_id", "")
            to = row.get("held_to", "")
            if b and to and to > last_to.get(b, ""):
                last_to[b] = to
    return last_to


SPARQL_TEMPLATE = """
SELECT ?person ?positionLabel ?position ?start ?end ?endCauseLabel ?death ?causeLabel WHERE {{
  VALUES ?person {{ {values} }}
  OPTIONAL {{ ?person wdt:P570 ?death. }}
  OPTIONAL {{ ?person wdt:P509 ?cause. }}
  ?person p:P39 ?stmt.
  ?stmt ps:P39 ?position.
  OPTIONAL {{ ?stmt pq:P580 ?start. }}
  OPTIONAL {{ ?stmt pq:P582 ?end. }}
  OPTIONAL {{ ?stmt pq:P1534 ?endCause. }}
  SERVICE wikibase:label {{ bd:serviceParam wikibase:language "en". }}
}}
"""


def query_batch(qids: list[str]) -> list[dict]:
    values = " ".join(f"wd:{q}" for q in qids)
    query = SPARQL_TEMPLATE.format(values=values)
    data = urllib.parse.urlencode({"query": query, "format": "json"}).encode()
    req = urllib.request.Request(
        SPARQL_URL, data=data,
        headers={"User-Agent": USER_AGENT, "Accept": "application/sparql-results+json"},
    )
    for attempt in range(5):
        try:
            with urllib.request.urlopen(req, timeout=90) as resp:
                body = json.loads(resp.read())
            return body["results"]["bindings"]
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503, 504) and attempt < 4:
                print(f"    retrying after HTTP {e.code}", file=sys.stderr)
                time.sleep(5 * (attempt + 1))
                continue
            raise
        except (TimeoutError, urllib.error.URLError, OSError) as e:
            if attempt < 4:
                print(f"    retrying after {type(e).__name__}: {e}", file=sys.stderr)
                time.sleep(5 * (attempt + 1))
                continue
            raise
    return []


def qid_from_uri(uri: str) -> str:
    return uri.rsplit("/", 1)[-1]


RAW_CACHE = ROOT / "harvest" / "wikidata-position-held-cache.json"


def fetch_all(qids: list[str], verbose=True, cache_path: Path = RAW_CACHE) -> dict[str, list[dict]]:
    """qid -> list of binding rows (one per P39 statement, repeated death/cause
    fields across rows for that person). Caches raw bindings per Q-id to
    ``cache_path`` after every batch, so a crash (a Wikidata timeout, a dropped
    connection) partway through doesn't throw away the batches already fetched
    -- a re-run skips any Q-id already cached."""
    by_qid: dict[str, list[dict]] = {}
    if cache_path.exists():
        with open(cache_path, encoding="utf-8") as f:
            by_qid = json.load(f)
        if verbose:
            print(f"  resuming: {len(by_qid)} Q-ids already cached in {cache_path}",
                  file=sys.stderr)

    todo = [q for q in qids if q not in by_qid]
    batches = [todo[i:i + BATCH_SIZE] for i in range(0, len(todo), BATCH_SIZE)]
    for i, batch in enumerate(batches):
        if verbose:
            print(f"  batch {i + 1}/{len(batches)} ({len(batch)} Q-ids)...",
                  file=sys.stderr)
        bindings = query_batch(batch)
        batch_by_qid: dict[str, list[dict]] = {}
        for b in bindings:
            person_qid = qid_from_uri(b["person"]["value"])
            batch_by_qid.setdefault(person_qid, []).append(b)
        # Q-ids in this batch with zero P39 statements still count as "done"
        # (no positions found), so they aren't re-queried on resume.
        for q in batch:
            by_qid[q] = batch_by_qid.get(q, [])
        with open(cache_path, "w", encoding="utf-8") as f:
            json.dump(by_qid, f)
        if i < len(batches) - 1:
            time.sleep(BATCH_DELAY_S)
    return by_qid


def classify(member: dict, bindings: list[dict], last_known_end: str) -> list[dict]:
    """Turn one member's raw P39 bindings into 0+ CSV rows."""
    bioguide, name, qid = member["bioguide"], member["name"], member["qid"]
    death = next((b["death"]["value"][:10] for b in bindings if "death" in b), None)
    cause = next((b.get("causeLabel", {}).get("value") for b in bindings if "causeLabel" in b), None)

    congress_starts = []  # start dates of Congressional P39 statements
    congress_ends = []  # end dates of Congressional P39 statements
    congress_end_causes = []
    other_positions = []  # (label, start, end, endCause)
    for b in bindings:
        pos_qid = qid_from_uri(b["position"]["value"]) if "position" in b else ""
        label = b.get("positionLabel", {}).get("value", "")
        start = b["start"]["value"][:10] if "start" in b else ""
        end = b["end"]["value"][:10] if "end" in b else ""
        end_cause = b.get("endCauseLabel", {}).get("value", "")
        if is_congressional(pos_qid, label):
            if start:
                congress_starts.append(start)
            if end:
                congress_ends.append(end)
            if end_cause:
                congress_end_causes.append(end_cause)
        else:
            other_positions.append((label, start, end, end_cause))

    last_congress_end = max(congress_ends) if congress_ends else last_known_end
    first_congress_start = min(congress_starts) if congress_starts else None
    # ~17 of 1,623 members (mostly recently elected -- Thomas Kean Jr., Pat
    # Harrigan, Josh Riley, several Puerto Rico Resident Commissioners --
    # caught in verification, #1786) have NO Wikidata P39 statement this
    # script recognizes as Congressional service at all, even though every
    # one of them is in this corpus because they served. Without a
    # first_congress_start, before_congress() can't tell an early-career
    # state legislature seat from a real post-Congress office -- so rather
    # than guess (and wrongly bucket e.g. Kean's pre-Congress NJ State
    # Senate terms as "resigned for office"), flag every other-position row
    # as ambiguous for these members instead of classifying any of them.
    no_wikidata_congress_data = not congress_starts and not congress_ends

    rows = []

    # --- died in office ---
    died_in_office = False
    death_note = ""
    if death:
        if any("death" in (c or "").lower() for c in congress_end_causes):
            died_in_office = True
            death_note = "Congressional P39 end-cause qualifier (P1534) names death"
        elif last_congress_end:
            try:
                from datetime import date
                d_death = date.fromisoformat(death)
                d_end = date.fromisoformat(last_congress_end)
                delta = abs((d_death - d_end).days)
                if delta <= 14:
                    died_in_office = True
                    death_note = (f"date of death (P570, {death}) within 14 days of "
                                   f"Congressional term end ({last_congress_end})")
            except ValueError:
                pass
    if died_in_office:
        rows.append({
            "bioguide": bioguide, "name": name, "wikidata_qid": qid,
            "status": "died_in_office", "role": "", "start_date": "",
            "end_date": death, "source": "Wikidata P570 (date of death)"
                        + (" + P1534 end cause" if "qualifier" in death_note else ""),
            "note": death_note,
        })
        return rows  # died in office supersedes a later-office reading

    # --- later / concurrent positions ---
    # A position that *started* before the member's first Congressional term
    # began is a pre-political-career (or earlier-career) job -- a state
    # legislature seat, a prior statewide office, even "First Lady" for
    # Hillary Clinton -- not a post-Congress fact, so it is dropped here
    # rather than flagged (comparing on the position's *start* only, since an
    # earlier post can run past the start of a Congressional term during a
    # transition and that overlap doesn't make it a post-Congress fact).
    RESIGN_TOLERANCE_DAYS = 80  # covers an election-to-inauguration gap
    # Internal Congressional honorifics/seniority titles that Wikidata
    # records as a separate P39 statement but that are not a *different*
    # government post -- would otherwise show up as false "resigned/later"
    # rows for every long-serving member who became the chamber's most
    # senior member.
    # Leadership/seniority titles and committee chairs held *within* a
    # chamber -- a conference chair, a caucus vice chair, a committee chair,
    # a whip, the Speaker (or Speaker pro tempore), a floor leader, Senate
    # Conference secretary, the chamber's Dean -- are not a separate
    # government post; Wikidata still records each as its own P39 statement,
    # which otherwise falsely flags e.g. Liz Cheney (House Republican
    # Conference chair), Adam Schiff (House Intelligence Committee chair) or
    # Barbara Mikulski (Senate Democratic Conference secretary) as having
    # "resigned for" or "later held" another office. Caught in verification
    # (#1786). General rule rather than an exhaustive phrase list: a label
    # naming a chamber *and* an internal-leadership word is read as internal,
    # whatever the exact title wording.
    CHAMBER_WORDS = ("United States House", "United States Senate",
                      "U.S. House", "U.S. Senate", "US House", "US Senate",
                      "Congressional")  # e.g. "Congressional Black Caucus"
    INTERNAL_LEADERSHIP_WORDS = ("Caucus", "Conference", "Committee", "Whip",
                                  "Chair", "Speaker", "Dean", "Leader",
                                  "President pro tempore")
    # A bare leadership title with no chamber named at all (Wikidata
    # sometimes drops the object, e.g. Linda Sánchez's "chairperson" with no
    # "...of the Democratic Caucus" attached) -- in this corpus (members of
    # Congress) these are overwhelmingly committee/caucus/conference
    # leadership, so treated the same as the chamber-qualified case rather
    # than left to surface as a false "resigned/later" row.
    BARE_INTERNAL_TITLES = ("chairperson", "chairman", "chair", "vice chair",
                             "vice chairman", "whip", "dean")

    def is_internal_congress_role(label: str) -> bool:
        if label.strip().lower() in BARE_INTERNAL_TITLES:
            return True
        label_lower = label.lower()
        return (any(c.lower() in label_lower for c in CHAMBER_WORDS)
                and any(w.lower() in label_lower for w in INTERNAL_LEADERSHIP_WORDS))

    def before_congress(start: str) -> bool:
        return bool(first_congress_start) and bool(start) and start < first_congress_start

    seen = set()
    for label, start, end, end_cause in other_positions:
        if not label:
            continue
        if is_internal_congress_role(label):
            continue
        # Collapse near-duplicate Wikidata statements for the same office
        # (seen in practice: the same post recorded twice with start dates a
        # day apart) -- keep one, keyed to the day.
        dedup_key = (label, start[:7] if start else "", end[:7] if end else "")
        if dedup_key in seen:
            continue
        seen.add(dedup_key)

        if no_wikidata_congress_data:
            rows.append({
                "bioguide": bioguide, "name": name, "wikidata_qid": qid,
                "status": "ambiguous", "role": label, "start_date": start,
                "end_date": end, "source": "Wikidata P39",
                "note": "this member's Wikidata item carries no P39 statement "
                        "recognized here as Congressional service, so this "
                        "position can't be placed as pre- or post-Congress "
                        "with confidence -- needs a human look",
            })
            continue

        if before_congress(start):
            continue  # pre-Congressional (or earlier-career) role, out of scope for #1786

        # Bare, generic Wikidata class labels with no office named -- seen in
        # practice as noise (e.g. a national party convention "delegate",
        # unrelated to a territorial Congressional delegate seat, which is
        # always labeled with the specific office). Flag rather than bucket.
        if label.strip().lower() in ("delegate", "member", "senator", "intern",
                                       "research assistant"):
            rows.append({
                "bioguide": bioguide, "name": name, "wikidata_qid": qid,
                "status": "ambiguous", "role": label, "start_date": start,
                "end_date": end, "source": "Wikidata P39",
                "note": f"generic/unnamed position label ('{label}') -- likely "
                        f"Wikidata noise (e.g. a party convention delegate), "
                        f"not a named office; needs a human look",
            })
            continue

        if end and start and end < start:
            # Malformed/inconsistent Wikidata dates (seen in practice: Howard
            # Berman's "delegate" statement carries end 1968 before start
            # 1984) -- don't guess which date is wrong, flag it instead.
            rows.append({
                "bioguide": bioguide, "name": name, "wikidata_qid": qid,
                "status": "ambiguous", "role": label, "start_date": start,
                "end_date": end, "source": "Wikidata P39",
                "note": f"end date ({end}) is before start date ({start}) on "
                        f"this statement -- inconsistent Wikidata data, not "
                        f"used for classification",
            })
            continue

        if not start:
            rows.append({
                "bioguide": bioguide, "name": name, "wikidata_qid": qid,
                "status": "ambiguous", "role": label, "start_date": "",
                "end_date": end, "source": "Wikidata P39",
                "note": "no start date (P580) on this position statement; "
                        "cannot place it relative to the last Congressional term",
            })
            continue

        within_tolerance = False
        if last_congress_end:
            try:
                from datetime import date, timedelta
                d_start = date.fromisoformat(start)
                d_end = date.fromisoformat(last_congress_end)
                within_tolerance = d_start <= d_end + timedelta(days=RESIGN_TOLERANCE_DAYS)
            except ValueError:
                within_tolerance = start <= last_congress_end

        if within_tolerance:
            status = "resigned_for_office"
            note = (f"position started ({start}) at/before last known Congressional "
                    f"term end ({last_congress_end}), within the "
                    f"{RESIGN_TOLERANCE_DAYS}-day tolerance used here -- read as "
                    f"leaving Congress to take it (or holding both briefly)")
        else:
            status = "later_office"
            note = (f"position started ({start}), well after last known "
                    f"Congressional term end ({last_congress_end or 'unknown'})")
        rows.append({
            "bioguide": bioguide, "name": name, "wikidata_qid": qid,
            "status": status, "role": label, "start_date": start,
            "end_date": end, "source": "Wikidata P39 (position held)",
            "note": note,
        })

    if not any(r["status"] != "ambiguous" for r in rows):
        rows.append({
            "bioguide": bioguide, "name": name, "wikidata_qid": qid,
            "status": "retired", "role": "", "start_date": "", "end_date": "",
            "source": "Wikidata P39 (no non-Congressional position found)",
            "note": "default bucket -- see #1786's open question on whether "
                     "this needs a row at all",
        })
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=None,
                     help="only process the first N members with a Q-id (testing)")
    ap.add_argument("--dry-run", action="store_true",
                     help="print rows instead of writing the CSV")
    ap.add_argument("--qids", nargs="*", default=None,
                     help="only these Wikidata Q-ids (testing/spot-checks)")
    args = ap.parse_args()

    members = read_members()
    if args.qids:
        wanted = set(args.qids)
        members = [m for m in members if m["qid"] in wanted]
    if args.limit:
        members = members[: args.limit]

    print(f"{len(members)} members with a Wikidata Q-id to query", file=sys.stderr)
    last_known_end = read_last_known_term_end()

    by_qid = fetch_all([m["qid"] for m in members])

    all_rows = []
    for m in members:
        bindings = by_qid.get(m["qid"], [])
        last_end = last_known_end.get(m["bioguide"], "")
        all_rows.extend(classify(m, bindings, last_end))

    if args.dry_run:
        for r in all_rows:
            print(r)
        return

    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS)
        w.writeheader()
        for r in all_rows:
            w.writerow(r)

    from collections import Counter
    counts = Counter(r["status"] for r in all_rows)
    print(f"wrote {len(all_rows)} rows to {OUT}", file=sys.stderr)
    for status, n in counts.most_common():
        print(f"  {status}: {n}", file=sys.stderr)


if __name__ == "__main__":
    main()
