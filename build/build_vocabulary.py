#!/usr/bin/env python3
"""Build the Letters from Congress vocabulary from what the letters already say.

    python3 build/build_vocabulary.py               # writes vocabulary/
    python3 build/build_vocabulary.py --no-wikidata # skip the Wikidata lookups

A controlled vocabulary of its own for these letters, in four kinds:

  member         every member of the 106th-119th Congresses, by Bioguide ID,
                 with the Wikidata item congress-legislators records for them
  organization   agencies, offices, companies and groups the letters are
                 written to
  person         people named as recipients who are not members
  topic          what the letters are about

WHERE EACH COMES FROM
  members        data/rosters/ (who served) and data/legislators/ (the
                 unitedstates/congress-legislators JSON: name forms, Wikidata)
  organizations  the hand-made tables in build/parse_urls.py (RECIPIENTS,
                 OFFICIALS, LEADERSHIP) and build/topics.py (AGENCIES)
  topics         build/topics.py (SUBJECTS)
  candidates     every other recipient the built explorers show three or more
                 times, sorted into organization, person or unclassified by
                 the words in the name. A candidate is a suggestion for a
                 person to accept, never a fact.

STATUS
  preferred      established: a member by Bioguide ID, or a term someone chose
                 by hand in the tables above (source "local")
  candidate      found in the data and not yet reviewed

Wikidata matches for organizations are looked up by name and recorded as
CANDIDATE exactMatch relations, never as the term's identity: a name search
is a lead, not evidence. Members' Wikidata IDs come from congress-legislators
and are recorded as established.

Counts are letters in the published explorers (../explorers/), so they agree
with what a visitor sees. Text-based terms -- organizations and people named
inside the letters -- come once the OCR is done (#40).

THE REVIEWS CONTRACT (#2475, #2486)
  Every row in vocabulary/reviews.csv with status "accepted" (or "proposed"
  under --apply-proposed) and a decision other than "hold" or "reject" MUST
  produce a real preferred term after this script runs -- never silently
  dropped. Before this was enforced, a row only reached the merge/create
  logic below if it already had a matching CANDIDATE term, and a candidate
  only ever came from a published letter's RECIPIENT field -- so a name
  that was a letter's SUBJECT, never its recipient, had no candidate to
  attach to and the accepted decision vanished with no error, no warning,
  silently, on every rebuild. ~4,000 decisions were lost this way before
  it was caught (#2486). The fix: a decision with no real candidate gets a
  synthetic zero-count one instead of being skipped, so it still goes
  through the ordinary merge-into-existing-term or create-new-term path.
  If you touch the reviews loop below, preserve this: an accepted decision
  disappearing from terms.csv after a rebuild is always a bug, never an
  expected outcome -- there is no legitimate reason for one to vanish.

Writes vocabulary/terms.csv, relations.csv, sources.csv and vocabulary.json.
"""
from __future__ import annotations

import argparse
import csv
import json
import hashlib
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "build"))
import address_holders  # noqa: E402
import caucuses  # noqa: E402
import committees  # noqa: E402
import filed_orgs  # noqa: E402
import parse_urls  # noqa: E402
import topics  # noqa: E402

import layout
EXPLORERS = layout.CLASSIC_ROOT  # single definition: build/layout.py
OUT = ROOT / "vocabulary"
WIKIDATA_CACHE = ROOT / "data" / "vocabulary-wikidata-cache.json"
UA = {"User-Agent": "ia-congressional-member-letters/0.1 (vocabulary build)"}
MIN_CANDIDATE = 3

ORG_WORDS = re.compile(
    r"\b(department|dept|agency|administration|commission|bureau|office|service|"
    r"board|council|committee|corporation|corp|inc|company|co|llc|ltd|association|"
    r"assn|bank|university|college|institute|foundation|authority|center|centers|"
    r"group|union|network|airlines?|hospital|fund|court|coalition|alliance|"
    r"society|federation|caucus|delegation|leadership|cabinet|county|city|state|"
    r"states|nations|organization|guard|army|navy|force|corps|council|services|"
    r"health|reserve|exchange|motors|energy|pharma|technologies|platforms|media|"
    r"news|times|post|school|schools|district|police|government|governors|"
    r"mayors|ceos|executives|companies|carriers|providers|manufacturers)\b", re.I)
PERSON_TITLES = re.compile(
    r"^(dr|mr|mrs|ms|miss|secretary|sec|general|gen|ltg|lt|admiral|adm|judge|"
    r"justice|ambassador|amb|governor|gov|mayor|senator|sen|rep|representative|"
    r"chairman|chairwoman|chair|commissioner|director|administrator|president|"
    r"ceo|attorney general|ag)\b\.?\s+\S", re.I)


# related.csv's "relation": what each of the two terms is to the other.
RELATED_AS = {"": ("related", "related"), "formerly": ("formerly", "later")}


def slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:60]


def ordinal(n: int) -> str:
    return f"{n}{'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"


# ------------------------------------------------------------------ the data

RECIPIENT_YEARS: Counter = Counter()   # (recipient, year) -> letters, for split decisions


def explorer_counts() -> tuple[Counter, Counter, Counter]:
    """Letters per member, per recipient, per topic, as the explorers publish them."""
    per_member, per_recipient, per_topic = Counter(), Counter(), Counter()
    for d in sorted(EXPLORERS.glob("Explorer-Congressional-Letters-*")):
        idx_path = d / "index.json"
        if not idx_path.exists():
            continue
        idx = json.loads(idx_path.read_text(encoding="utf-8"))
        col = {c: i for i, c in enumerate(idx["columns"])}
        for m in idx["members"]:
            path = d / idx.get("data_base", "payload/member/") / f"{m['id']}.json"
            if not path.exists():
                continue
            for r in json.loads(path.read_text(encoding="utf-8")):
                if r[11:12] == ["received"]:  # a copy on a recipient's page (#352)
                    continue
                per_member[m["id"]] += 1
                if r[col["recipient"]]:
                    per_recipient[r[col["recipient"]]] += 1
                    RECIPIENT_YEARS[(r[col["recipient"]], (r[col["date"]] or "")[:4])] += 1
                for t in re.split(r"[;,]", r[col["topics"]] or ""):
                    if t.strip():
                        per_topic[t.strip()] += 1
    return per_member, per_recipient, per_topic


def rosters() -> dict[str, dict]:
    out: dict[str, dict] = {}
    for f in sorted((ROOT / "data" / "rosters").glob("congress*-roster.csv")):
        n = int(re.search(r"congress(\d+)", f.name).group(1))
        for row in csv.DictReader(f.open(encoding="utf-8")):
            m = out.setdefault(row["bioguide_id"], {"name": row["name"], "congresses": [],
                                                     "parties": [], "chambers": []})
            m["congresses"].append(n)
            m["name"] = row["name"]          # the latest Congress's form wins
            for p in re.split(r"\s*→\s*|\s*\(\d{4}-\d\d-\d\d\)\s*", row["party"]):
                if p.strip() and p.strip() not in m["parties"]:
                    m["parties"].append(p.strip())
            if row["chamber"] not in m["chambers"]:
                m["chambers"].append(row["chamber"])
    return out


def legislators() -> dict[str, dict]:
    out = {}
    for name in ("legislators-current.json", "legislators-historical.json"):
        path = ROOT / "data" / "legislators" / name
        if path.exists():
            for leg in json.loads(path.read_text(encoding="utf-8")):
                if leg.get("id", {}).get("bioguide"):
                    out[leg["id"]["bioguide"]] = leg
    return out


ABBREV = {"gov": "governor", "amb": "ambassador", "sec": "secretary", "dept": "department",
          "admin": "administrator", "commr": "commissioner", "gen": "general",
          "ltg": "lieutenant general", "lt": "lieutenant", "adm": "admiral",
          "dr": "doctor", "ed": "education"}


def name_key(label: str) -> str:
    """One key for the spellings of one name: case, punctuation, abbreviations."""
    words = re.sub(r"[^a-z0-9 ]+", " ", label.lower()).split()
    return " ".join(ABBREV.get(w, w) for w in words if w not in ("the", "of", "us", "u", "s"))


# ------------------------------------------------------------- Wikidata leads

US_BODY = re.compile(r"united states|u\.s\.|\bus\b|federal|american", re.I)


def _search(text: str) -> list[dict]:
    q = urllib.parse.urlencode({"action": "wbsearchentities", "search": text,
                                "language": "en", "type": "item", "limit": 5,
                                "format": "json"})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(
                    f"https://www.wikidata.org/w/api.php?{q}", headers=UA), timeout=30) as r:
                return json.load(r).get("search", [])
        except urllib.error.HTTPError as exc:
            if exc.code != 429:
                raise
            time.sleep(20 * (attempt + 1))      # Wikidata asks clients to back off
    raise RuntimeError("rate-limited four times")


def wikidata_lead(label: str, cache: dict) -> dict | None:
    """A Wikidata item for a US federal body's name, as a lead only.

    "Department of Justice" alone finds the Philippines' department first, so
    the search is for the United States body ("United States Department of
    Justice"), and only a hit whose description says it is a US body counts.
    No US hit means no lead, rather than a foreign one.
    """
    if label in cache:
        return cache[label]
    probes = [label] if re.match(r"(united states|the president|u\.s\.)", label, re.I) \
        else [f"United States {label}", label]
    hit = None
    try:
        for probe in probes:
            us = [x for x in _search(probe) if US_BODY.search(x.get("description", ""))]
            time.sleep(1.0)
            if us:
                hit = {"id": us[0]["id"], "label": us[0].get("label", ""),
                       "description": us[0].get("description", "")}
                break
    except Exception as exc:  # noqa: BLE001 - a lead that fails is just no lead
        print(f"  wikidata: {label}: {type(exc).__name__}", file=sys.stderr)
        return None                              # not cached: tried again next build
    cache[label] = hit
    return hit


# -------------------------------------------------------------------- the build

def reclaim_diverted(terms: list[dict], relations: list[dict], diverted: dict) -> list[str]:
    """Give a recipient's letters back to its own term (#2875).

    While candidates are sorted, a recipient whose name key matches another
    term's spelling is recorded there as a candidate altLabel ("The White
    House" on "The President", 552 letters) and counted nowhere. If a review
    has since made that recipient a term of its own, its letters belong to it:
    add them, and drop the stray candidate spelling from the other term.
    ``diverted`` is {label: (letters, term_id it was filed under)}. Returns
    the labels reclaimed.
    """
    by_label = {t["label"]: t for t in terms if t["status"] == "preferred"}
    done = []
    for label, (n, other) in diverted.items():
        own = by_label.get(label)
        if not own or own["term_id"] == other:
            continue
        own["letters"] = int(own["letters"] or 0) + n
        relations[:] = [r for r in relations
                        if not (r["term_id"] == other and r["relation"] == "altLabel"
                                and r["value"] == label and r["status"] == "candidate")]
        done.append(label)
    return done


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--no-wikidata", action="store_true")
    ap.add_argument("--apply-proposed", action="store_true",
                    help="preview: apply reviews.csv rows marked proposed as well as accepted")
    args = ap.parse_args()

    per_member, per_recipient, per_topic = explorer_counts()
    if not per_member:
        sys.exit(f"no built explorers under {EXPLORERS}; run build_congress.py first")
    terms: list[dict] = []
    relations: list[dict] = []
    ids: set[str] = set()

    def add(term_id, label, kind, facet, status, source, uri="", letters=0, note=""):
        if term_id in ids:
            # An unreviewed candidate with the same name is this term: a
            # per-letter recipient can publish a committee's own name
            # ("Senate Committee on Rules and Administration") before the
            # committee term is made. Make it the term rather than fail.
            twin = next((t_ for t_ in terms if t_["term_id"] == term_id), None)
            if twin and twin["status"] == "candidate" and twin["label"].lower() == label.lower():
                twin.update(label=label, kind=kind, facet=facet, status=status, source=source,
                            uri=uri or twin["uri"], letters=int(twin["letters"] or 0) + int(letters or 0),
                            note=note)
                terms.remove(twin); terms.append(twin)
                return
            if twin and twin["label"].lower() != label.lower():
                # Two different labels whose slugs agree for 60 characters:
                # long joint recipients ("Department of Agriculture and
                # Department of the Interior and ..."). The later one keeps a
                # stable id from its full label; every existing id stays.
                term_id = term_id[:51] + "-" + hashlib.sha1(label.encode("utf-8")).hexdigest()[:8]
                if term_id not in ids:
                    ids.add(term_id)
                    terms.append({"term_id": term_id, "label": label, "kind": kind, "facet": facet,
                                  "status": status, "source": source, "uri": uri,
                                  "letters": letters, "note": note})
                    return
            raise SystemExit(f"duplicate term_id {term_id}")
        ids.add(term_id)
        terms.append({"term_id": term_id, "label": label, "kind": kind, "facet": facet,
                      "status": status, "source": source, "uri": uri,
                      "letters": letters, "note": note})

    def rel(term_id, relation, value, status="preferred", source="local"):
        relations.append({"term_id": term_id, "relation": relation, "value": value,
                          "status": status, "source": source})


    def promote_or_add(label, kind, facet):
        """The reviewed term for a label a decision names. An unreviewed
        candidate with the same name becomes it -- per-letter recipients
        publish committee names, so "House Committee on the Judiciary" can
        already be a candidate with the very id a new term would take."""
        twin = next((t_ for t_ in terms if t_["status"] == "candidate"
                     and t_["label"].lower() == label.lower()), None)
        if twin:
            twin.update(status="preferred", source="reviewed", kind=kind, facet=facet)
            return twin
        tid = f"{'P' if kind == 'person' else 'O'}-{slug(label)}"
        while tid in ids:
            tid += "-2"
        add(tid, label, kind, facet, "preferred", "reviewed")
        return terms[-1]

    # Members ---------------------------------------------------------------
    legs = legislators()
    for bid, m in sorted(rosters().items(), key=lambda kv: kv[1]["name"].split()[-1]):
        tid = f"M-{bid}"
        cong = sorted(m["congresses"])
        note = (f"{', '.join(m['chambers'])}; {', '.join(m['parties'])}; "
                f"{ordinal(cong[0])}" + (f"-{ordinal(cong[-1])}" if len(cong) > 1 else "")
                + " Congress")
        add(tid, m["name"], "member", "person", "preferred", "Bioguide",
            f"https://bioguide.congress.gov/search/bio/{bid}", per_member.get(bid, 0), note)
        leg = legs.get(bid, {})
        if leg.get("id", {}).get("wikidata"):
            rel(tid, "exactMatch", f"http://www.wikidata.org/entity/{leg['id']['wikidata']}",
                "preferred", "congress-legislators")
        nm = leg.get("name", {})
        forms = {nm.get("official_full", ""),
                 " ".join(x for x in (nm.get("first"), nm.get("middle"), nm.get("last")) if x),
                 " ".join(x for x in (nm.get("nickname"), nm.get("last")) if x)}
        for form in sorted(f for f in forms if f and f != m["name"]):
            rel(tid, "altLabel", form, "preferred", "congress-legislators")
        for c in cong:
            rel(tid, "servedIn", f"{ordinal(c)} Congress", "preferred", "rosters")

    # Organizations: the hand-made tables ---------------------------------
    orgs: dict[str, str] = {}             # label -> term_id

    def org_kind(label: str) -> str:
        if label in ("The President", "The Speaker of the House", "The Vice President"):
            return "office"
        if label in parse_urls.LEADERSHIP or "leadership" in label.lower():
            return "group"
        return "government body"

    for table in (parse_urls.RECIPIENTS, parse_urls.LEADERSHIP, parse_urls.OFFICIALS):
        for label in table:
            if label in orgs:
                continue
            tid = f"O-{slug(label)}"
            orgs[label] = tid
            add(tid, label, "organization", org_kind(label), "preferred", "local", "",
                per_recipient.get(label, 0))
    for label, spellings in parse_urls.RECIPIENTS.items():
        for s in spellings:
            rel(orgs[label], "altLabel", s)
    for label, spellings in parse_urls.LEADERSHIP.items():
        for s in spellings:
            rel(orgs[label], "altLabel", s)
    # OFFICIALS spellings are the surnames of people who held the office:
    # how a letter names the office, not other names for the office.
    for label, names in parse_urls.OFFICIALS.items():
        for s in names:
            rel(orgs[label], "officeHolderName", s)

    # topics.AGENCIES: abbreviation -> words; link to an organization by name.
    for abbr, words in topics.AGENCIES.items():
        full = next((w for w in words if " " in w), "")
        match = next((lab for lab in orgs if lab.lower() == full.lower()), None)
        if not match:
            match = next((lab for lab in orgs if abbr.lower() in
                          [s.lower() for s in parse_urls.RECIPIENTS.get(lab, ())]), None)
        if match:
            tid = orgs[match]
        else:
            label = full.title().replace(" And ", " and ").replace(" Of ", " of ").replace(" The ", " the ") if full else abbr
            tid = f"O-{slug(label)}"
            orgs[label] = tid
            add(tid, label, "organization", "government body", "preferred", "local", "",
                per_recipient.get(label, 0))
        rel(tid, "abbreviation", abbr)
        rel(tid, "taggedAs", abbr, "preferred", "topics.py")

    # Topics ------------------------------------------------------------------
    for label, words in topics.SUBJECTS.items():
        tid = f"T-{slug(label)}"
        add(tid, label, "topic", "subject", "preferred", "local", "", per_topic.get(label, 0))
        for w in words:
            rel(tid, "matchWord", w, "preferred", "topics.py")

    # Caucuses: a topic each, so By topic lists them and the tag finds them.
    # Those found by address (address_holders.CAUCUSES) always; those read
    # from the letters (caucuses.py) once a letter is theirs.
    by_address = set(address_holders.CAUCUSES.values())
    caucus_labels = sorted(by_address | {lab for lab in caucuses.labels()
                                         if per_topic.get(lab, 0)})
    for label in caucus_labels:
        add(f"T-{slug(label)}", label, "topic", "caucus", "preferred", "local", "",
            per_topic.get(label, 0))

    # Candidates: recipients nobody has reviewed ------------------------------
    # Spellings of one name are grouped: "Gov Newsom", "Governor Newsom".
    known = {lab.lower() for lab in orgs}
    # A member's own name is their term, not a candidate: build_site.py sets
    # it as the recipient of a letter addressed to the member who posted it
    # ("Dear Congressman Smith" on Chris Smith's site, #350).
    known |= {t_["label"].lower() for t_ in terms if t_["term_id"].startswith("M-")}
    # A spelling whose key is a known organization's, or one of its spellings',
    # is another name for it ("Dept Of Ed" for the Department of Education):
    # recorded as a candidate altLabel there, not as a new term.
    org_keys = {}
    for lab, tid in orgs.items():
        org_keys.setdefault(name_key(lab), tid)
    for r in relations:
        if r["relation"] in ("altLabel", "abbreviation") and r["term_id"].startswith("O-"):
            v = r["value"]
            # A one-word abbreviation is never expanded for matching: "sec" is
            # the SEC's, and would otherwise claim every "Secretary".
            plain = [w for w in re.sub(r"[^a-z0-9 ]+", " ", v.lower()).split()
                     if w not in ("the", "of", "us", "u", "s")]
            if len(plain) == 1 and name_key(v) != plain[0]:     # "sec", "the sec"
                continue
            org_keys.setdefault(name_key(v), r["term_id"])
    groups: dict[str, Counter] = defaultdict(Counter)
    diverted: dict[str, tuple[int, str]] = {}   # #2875: see reclaim_diverted()
    for label, n in per_recipient.items():
        if label.lower() in known:
            continue
        key = name_key(label)
        if key in org_keys and n >= 1:
            rel(org_keys[key], "altLabel", label, "candidate", f"letters ({n})")
            diverted[label] = (n, org_keys[key])
            continue
        groups[key][label] += n
    surnames = defaultdict(set)
    for bid, m in rosters().items():
        surnames[m["name"].split()[-1].lower()].add(bid)
    # A name someone has reviewed is a term whatever its count: Grassley's
    # 2011 letter to Mental Health America is on two pages, under the
    # MIN_CANDIDATE floor, and its review would otherwise apply to nothing.
    review_file = OUT / "reviews.csv"
    reviewed = ({name_key(r["candidate"]) for r in csv.DictReader(review_file.open(encoding="utf-8"))
                 if r.get("status") == "accepted"} if review_file.exists() else set())
    cand = Counter()
    spellings = {}
    for key, forms in groups.items():
        total = sum(forms.values())
        if total >= MIN_CANDIDATE or key in reviewed:
            label = forms.most_common(1)[0][0]
            cand[label] = total
            spellings[label] = [f for f in forms if f != label]
    for label, n in cand.most_common():
        if PERSON_TITLES.search(label):
            kind, facet = "person", "recipient"
        elif ORG_WORDS.search(label):
            kind, facet = "organization", "recipient"
        elif re.fullmatch(r"[A-Z]{2,6}s?", label):
            kind, facet = "organization", "abbreviation"
        else:
            kind, facet = "unclassified", "recipient"
        prefix = {"person": "P", "organization": "O"}.get(kind, "U")
        tid = f"{prefix}-{slug(label)}"
        if tid in ids:
            tid = f"{tid}-{n}"
        add(tid, label, kind, facet, "candidate", "letters", "", n,
            "a recipient as the file names give it; not reviewed")
        for form in spellings.get(label, []):
            rel(tid, "altLabel", form, "candidate", "letters")
        # A bare surname that exactly one member of these Congresses had.
        words = label.split()
        last = words[-1].lower() if words else ""
        if kind in ("unclassified", "person") and len(surnames.get(last, ())) == 1:
            (bid,) = surnames[last]
            rel(tid, "possibleMember", f"M-{bid}", "candidate", "rosters: the only member with this surname")

    # Wikidata leads for the hand-made organizations ------------------------------
    if not args.no_wikidata:
        cache = json.loads(WIKIDATA_CACHE.read_text()) if WIKIDATA_CACHE.exists() else {}
        for t in terms:
            if t["kind"] == "organization" and t["status"] == "preferred" \
                    and t["facet"] == "government body":
                hit = wikidata_lead(t["label"], cache)
                if hit:
                    rel(t["term_id"], "exactMatch",
                        f"http://www.wikidata.org/entity/{hit['id']}", "candidate",
                        f"Wikidata search: {hit['label']} — {hit['description']}"[:200])
        WIKIDATA_CACHE.write_text(json.dumps(cache, indent=1, ensure_ascii=False), encoding="utf-8")

    # Reviews ------------------------------------------------------------------
    # vocabulary/reviews.csv is made by hand: one row per reviewed candidate.
    # Only rows marked "accepted" are applied (or "proposed" too, with
    # --apply-proposed, to preview). A reviewed candidate stops being a term of
    # its own: it becomes another name, an abbreviation or an office holder's
    # name of the term it was decided to be, and its letters count there.
    extra_hier = []
    review_path = OUT / "reviews.csv"
    reviews = list(csv.DictReader(review_path.open(encoding="utf-8"))) if review_path.exists() else []
    wanted = {"accepted"} | ({"proposed"} if args.apply_proposed else set())
    cand_by_label = {t_["label"]: t_ for t_ in terms if t_["status"] == "candidate"}
    gone: set[str] = set()
    applied = Counter()
    letters_to = Counter()   # member term -> letters addressed to them, from reviews
    # #2875: targets are matched regardless of case, so "ISSA, the ..." and
    # "ISSA, The ..." become one term silently. Say so, so it is on purpose.
    by_case = defaultdict(set)
    for rv in reviews:
        if rv["status"] in wanted and rv["decision"] == "merge" and rv["target"]:
            by_case[rv["target"].lower()].add(rv["target"])
    for spellings in by_case.values():
        if len(spellings) > 1:
            print(f"  review targets differing only in case, made one term: {sorted(spellings)}",
                  file=sys.stderr)
    for rv in reviews:
        if rv["status"] not in wanted or rv["decision"] == "hold":
            continue
        cand = cand_by_label.get(rv["candidate"])
        if cand and cand["term_id"] in gone:
            continue                       # folded in already
        # #2475: a candidate only ever comes from a published letter's
        # RECIPIENT field (explorer_counts()'s per_recipient) -- a name that
        # is a letter's SUBJECT, never its recipient (a committee or agency
        # discussed, not addressed), never becomes a candidate at all, no
        # matter how many times this regenerates. filed_orgs.py already
        # covers the non-government case (a company/nonprofit whose
        # recipient role is blanked and refiled as a topic); this is the
        # government-body case that mechanism doesn't reach. An accepted
        # review is still a real decision, so synthesize a zero-count
        # placeholder rather than silently dropping the row forever -- the
        # letter's own filing already counts its real topic-column usage
        # elsewhere; this only needs to stop discarding the row.
        synthetic = cand is None
        if synthetic:
            cand = {"term_id": None, "label": rv["candidate"], "letters": 0}
        applied[rv["decision"]] += 1
        names = [cand["label"]] if synthetic else (
            [cand["label"]] + [r["value"] for r in relations
                               if r["term_id"] == cand["term_id"] and r["relation"] == "altLabel"])
        if not synthetic:
            gone.add(cand["term_id"])
            # Gone now, so a new term may take the same ID ("Census Bureau" the
            # candidate becomes "Census Bureau" the agency).
            terms.remove(cand)
            ids.discard(cand["term_id"])
            relations[:] = [r for r in relations if r["term_id"] != cand["term_id"]]
        if rv["decision"] == "reject":
            continue
        if rv["decision"] == "split":
            # One name, two people or offices, told apart by the letter's year:
            # "Federal Communications Commission@2014-2017;Environmental
            # Protection Agency@2018-2021". Letters outside every range stay
            # uncounted rather than guessed.
            for part in rv["target"].split(";"):
                label, _, span = part.partition("@")
                lo, _, hi = span.partition("-")
                tgt = next((t_ for t_ in terms if t_["label"] == label.strip()
                            and t_["status"] == "preferred"), None)
                if tgt is None:
                    tgt = promote_or_add(label.strip(), rv["kind"] or "organization", "body")
                    if rv["broader"]:
                        extra_hier.append({"term": label.strip(), "broader": rv["broader"]})
                n = sum(c for (rec, yr), c in RECIPIENT_YEARS.items()
                        if rec == cand["label"] and yr and lo <= yr <= (hi or lo))
                tgt["letters"] = int(tgt["letters"] or 0) + n
                rel(tgt["term_id"], "officeHolderName", f"{cand['label']} ({span})",
                    "preferred", "reviewed")
            continue
        if rv["decision"] in ("member", "joint"):
            # "member": the name is one member of Congress, by Bioguide ID.
            # "joint": the letter was addressed to several at once ("Boehner
            # and Pelosi"), so it belongs to each of them; the target lists
            # them separated by ";", each a Bioguide ID or a reviewed term's
            # label. Every target counts all of the name's letters.
            for part in rv["target"].split(";"):
                part = part.strip()
                if re.fullmatch(r"[A-Z]\d{6}", part):
                    tid = f"M-{part}"
                    letters_to[tid] += int(cand["letters"] or 0)
                else:
                    # "person:Tim Cook" or "organization:X" makes the term
                    # if it does not exist yet; a bare label must exist.
                    kind, _, label = part.partition(":") if ":" in part else ("", "", part)
                    label = label.strip()
                    tgt = next((t_ for t_ in terms if t_["label"] == label
                                and t_["status"] == "preferred"), None)
                    if tgt is None and kind in ("person", "organization"):
                        tgt = promote_or_add(label, kind, "person" if kind == "person" else "body")
                    if tgt is None:
                        print(f"  review {rv['candidate']!r}: no term {label!r}", file=sys.stderr)
                        continue
                    tid = tgt["term_id"]
                    tgt["letters"] = int(tgt["letters"] or 0) + int(cand["letters"] or 0)
                for nm in names:
                    rel(tid, "recipientName", nm, "preferred", "reviewed")
            continue
        # Case-insensitive: two reviews.csv rows for the same org differently
        # cased ("Citgo", "CITGO") must land on one term, not collide on the
        # same slug ((#2475's fix surfaced this -- previously invisible
        # because a target only existed here once something else had already
        # made it a candidate).
        target = next((t_ for t_ in terms if t_["label"].lower() == rv["target"].lower()
                       and t_["status"] == "preferred"), None)
        # An unreviewed term with the target's own name is the same thing:
        # fold it in ("Surface Transportation Board" under "Stb").
        twin = next((t_ for t_ in terms if t_["status"] == "candidate"
                     and t_["label"].lower() == rv["target"].lower()), None)
        twin_letters = 0
        if twin:
            names += [twin["label"]] + [r["value"] for r in relations
                                        if r["term_id"] == twin["term_id"] and r["relation"] == "altLabel"]
            twin_letters = int(twin["letters"] or 0)
            terms.remove(twin)
            ids.discard(twin["term_id"])
            relations[:] = [r for r in relations if r["term_id"] != twin["term_id"]]
            gone.add(twin["term_id"])
        if target is None:
            kind = rv["kind"] or "organization"
            prefix = {"person": "P", "organization": "O"}.get(kind, "O")
            add(f"{prefix}-{slug(rv['target'])}", rv["target"], kind,
                "person" if kind == "person" else "body", "preferred", "reviewed")
            target = terms[-1]
            if rv["broader"]:
                extra_hier.append({"term": rv["target"], "broader": rv["broader"]})
        target["letters"] = int(target["letters"] or 0) + int(cand["letters"] or 0) + twin_letters
        how = "officeHolderName" if rv["decision"] == "officeholder" else "altLabel"
        for nm in names:
            if nm != target["label"]:
                rel(target["term_id"], how, nm, "preferred", "reviewed")
        if rv["abbreviation"]:
            rel(target["term_id"], "abbreviation", rv["abbreviation"], "preferred", "reviewed")
    if gone:
        print(f"  reviews applied: {dict(applied)}", file=sys.stderr)
    reclaimed = reclaim_diverted(terms, relations, diverted)
    if reclaimed:
        print(f"  letters returned to their own terms (#2875): {reclaimed}", file=sys.stderr)

    # Committees ------------------------------------------------------------------
    # One term per committee, for the letters written on its stationery
    # (committees.py reads the letterhead; build_site.py tags the letter with
    # the committee's name) and the letters addressed to it (reviews.csv
    # merges "Sasc" and "Hasc" into the same term). Placed by chamber.
    committee_ids = {}
    for label in committees.labels():
        existing = next((t_ for t_ in terms if t_["label"] == label
                         and t_["status"] == "preferred"), None)
        if not existing and not per_topic.get(label):
            continue
        if not existing:
            add(f"O-{slug(label)}", label, "organization", "government body",
                "preferred", "local")
            existing = terms[-1]
        existing["letters"] = int(existing["letters"] or 0) + per_topic.get(label, 0)
        committee_ids[existing["term_id"]] = label
        if committees.informal(label):
            rel(existing["term_id"], "altLabel", committees.informal(label), "preferred", "local")
        extra_hier.append({"term": label,
                           "broader": f"{committees.chamber(label)} committees"})

    # Companies and other organizations a letter is filed under by hand
    # (vocabulary/letter-topics.csv). Robin, 15 November 2026: a letter to
    # several companies' CEOs is filed under each company, and the company,
    # never the CEO, is the topic. The label is the organization's own, so
    # the letter opens from that organization's page by its tag.
    filed_ids = set()
    # A company that letters now reach only by topic (filed_orgs.py blanks a
    # company recipient) has no candidate left for its review to apply to,
    # so its term is made here, under the review's broader term.
    org_broader = {}
    for rv in reviews:
        if rv["status"] == "accepted" and rv.get("broader"):
            for part in rv["target"].split(";"):
                lab = part.partition("@")[0].split(":", 1)[-1].strip()
                org_broader.setdefault(lab, rv["broader"])
    have = {t_["label"] for t_ in terms if t_["status"] == "preferred"}
    for label in sorted(filed_orgs.nongov_labels()):
        if per_topic.get(filed_orgs.tag_of(label)) and label not in have:
            promote_or_add(label, "organization", "body")
            if org_broader.get(label):
                extra_hier.append({"term": label, "broader": org_broader[label]})
    for t_ in terms:
        if (t_["kind"] == "organization" and t_["status"] == "preferred"
                and t_["term_id"] not in committee_ids
                and per_topic.get(tag := filed_orgs.tag_of(t_["label"]))):
            t_["letters"] = int(t_["letters"] or 0) + per_topic[tag]
            committee_ids[t_["term_id"]] = tag
            filed_ids.add(t_["term_id"])

    # Caucuses sit together under Topics (hierarchy.csv's "Caucuses"), by rule,
    # so a caucus added to address_holders.CAUCUSES or caucuses.py is placed
    # without a new row.
    for label in caucus_labels:
        extra_hier.append({"term": label, "broader": "Caucuses"})

    # The hierarchy --------------------------------------------------------------
    # vocabulary/hierarchy.csv is made by hand: each row a term and the term it
    # sits under. A label there that is not a term yet becomes a category.
    # Members and unreviewed candidates are placed by rule, not by hand.
    # A related term no letter is addressed to (Stellantis, Chrysler's parent)
    # is made here, so hierarchy.csv can place it; related.csv's "kind" says
    # what to make. The links themselves are added below.
    related_path = OUT / "related.csv"
    related_rows = list(csv.DictReader(related_path.open(encoding="utf-8"))) \
        if related_path.exists() else []
    for row in related_rows:
        if row.get("kind") in ("person", "organization") and not any(
                t_["label"] == row["related"] and t_["status"] == "preferred" for t_ in terms):
            add(f"{'P' if row['kind'] == 'person' else 'O'}-{slug(row['related'])}",
                row["related"], row["kind"], "person" if row["kind"] == "person" else "body",
                "preferred", "reviewed")
    by_label = {}
    for t_ in terms:
        if t_["status"] == "preferred":
            by_label.setdefault(t_["label"], t_["term_id"])
    roots = []
    hier = list(csv.DictReader((OUT / "hierarchy.csv").open(encoding="utf-8"))) + extra_hier
    for row in hier:
        for lab in (row["term"], row["broader"]):
            if lab and lab not in by_label:
                tid = f"C-{slug(lab)}"
                add(tid, lab, "category", "group", "preferred", "local")
                by_label[lab] = tid
        if row["broader"]:
            rel(by_label[row["term"]], "broader", by_label[row["broader"]])
        elif row["term"] not in roots:
            roots.append(row["term"])
    # See also: vocabulary/related.csv, made by hand, one row per pair of
    # related terms (Citibank and Citigroup), recorded both ways. A row whose
    # "relation" is "formerly" says the first body used to be the second: the
    # later body shows "Formerly:" and the earlier one "Later:".
    if related_rows:
        for row in related_rows:
            a, b = by_label.get(row["term"]), by_label.get(row["related"])
            if not (a and b):
                print(f"  related.csv: no term for {row['term']!r} or {row['related']!r}",
                      file=sys.stderr)
                continue
            forth, back = RELATED_AS[(row.get("relation") or "").strip()]
            rel(a, forth, b, "preferred", "reviewed")
            rel(b, back, a, "preferred", "reviewed")
    placed = {r["term_id"] for r in relations if r["relation"] == "broader"}
    unplaced = [t_["label"] for t_ in terms if t_["kind"] in ("topic", "organization")
                and t_["status"] == "preferred" and t_["term_id"] not in placed]
    if unplaced:
        print(f"  not in hierarchy.csv, placed under Topics or Unfiled (Recipients): {unplaced}", file=sys.stderr)
        for lab in unplaced:
            kind = next(x["kind"] for x in terms if x["label"] == lab)
            rel(by_label[lab], "broader", by_label["Topics" if kind == "topic" else "Unfiled (Recipients)"])
    chamber_cat = {"Senate": by_label["Senators"], "House": by_label["Representatives"]}
    for b, m in rosters().items():
        for ch in m["chambers"]:
            if ch in chamber_cat:
                rel(f"M-{b}", "broader", chamber_cat[ch])
    cand_cat = {"organization": by_label["Unfiled (Organizations)"],
                "person": by_label["Unfiled (Person)"],
                "unclassified": by_label["Unfiled (Recipients)"]}
    for t_ in terms:
        if t_["status"] == "candidate":
            rel(t_["term_id"], "broader", cand_cat[t_["kind"]], "candidate", "rule: unreviewed")

    # A nested, alphabetical tree for browsing. Members sort by surname.
    legs_last = {b: (l.get("name", {}).get("last") or "") for b, l in legs.items()}
    term_by_id = {t_["term_id"]: t_ for t_ in terms}
    children = defaultdict(list)
    for r in relations:
        if r["relation"] == "broader":
            children[r["value"]].append(r["term_id"])

    def sort_key(tid):
        t_ = term_by_id[tid]
        if t_["kind"] == "member":
            last = legs_last.get(tid[2:]) or t_["label"].split()[-1]
            return (last.lower(), t_["label"].lower())
        return (re.sub(r"^the\s+", "", t_["label"], flags=re.I).lower(), "")

    names_of = defaultdict(set)
    for t_ in terms:
        names_of[t_["term_id"]].add(t_["label"])
    for r in relations:
        if r["relation"] in ("altLabel", "abbreviation", "officeHolderName", "recipientName") \
                and not re.search(r"\(\d{4}-\d{4}\)$", r["value"]):
            names_of[r["term_id"]].add(r["value"])
    # A split name ("Wheeler (2014-2017)") goes with its years.
    for r in relations:
        m = re.fullmatch(r"(.+) \((\d{4})-(\d{4})\)", r["value"])
        if r["relation"] == "officeHolderName" and m:
            names_of[r["term_id"]].add(f"{m.group(1)}@{m.group(2)}-{m.group(3)}")

    # A name split by date matches only in its years, everywhere: the plain
    # "wheeler" the hand-made tables gave both the FCC and the EPA goes.
    dated = {v.split("@")[0].lower() for vs in names_of.values() for v in vs if "@" in v}
    for tid_, vs in names_of.items():
        names_of[tid_] = {v for v in vs if "@" in v or v.lower() not in dated}

    related_of = defaultdict(set)
    for r in relations:
        if r["relation"] in ("related", "formerly", "later") and r["value"] in term_by_id:
            related_of[r["term_id"]].add((r["relation"], r["value"]))
    recipient_names = defaultdict(set)
    for r in relations:
        if r["relation"] == "recipientName" and r["term_id"].startswith("M-"):
            recipient_names[r["term_id"]].add(r["value"])

    def node(tid, seen=()):
        t_ = term_by_id[tid]
        kids = [node(c, seen + (tid,)) for c in sorted(set(children.get(tid, [])), key=sort_key)
                if c not in seen]
        n = {"id": tid, "label": t_["label"], "kind": t_["kind"]}
        # Every name the letters use for an organization or person, so the
        # home page can open exactly its letters: "Navy" and "Secnav" are the
        # Department of the Navy.
        if t_["kind"] in ("organization", "person", "unclassified"):
            nm = names_of.get(tid)
            if nm:
                n["names"] = sorted(nm)
        # A member is found by the letters they wrote, and also by the letters
        # reviews say were addressed to them ("Grassley", "Boehner and
        # Pelosi"): only those reviewed names, never their own label.
        if t_["kind"] == "member":
            nm = recipient_names.get(tid)
            if nm:
                n["names"] = sorted(nm)
                n["to"] = letters_to[tid]
        # A committee is also found by the letters on its stationery, which
        # carry its name as a tag.
        if tid in committee_ids:
            n["tag"] = committee_ids[tid]
            if tid in filed_ids:
                n["filed"] = True
        if t_["status"] != "preferred":
            n["status"] = t_["status"]
        if int(t_["letters"] or 0):
            n["letters"] = int(t_["letters"])
        if related_of.get(tid):
            n["see"] = [{"id": r, "label": term_by_id[r]["label"],
                         **({} if how == "related" else {"as": how})}
                        for how, r in sorted(related_of[tid])]
        if kids:
            n["children"] = kids
        return n
    tree = [node(by_label[r]) for r in roots]

    seen_rel = set()
    deduped = []
    for r in relations:
        key = (r["term_id"], r["relation"], r["value"])
        if key not in seen_rel:
            seen_rel.add(key)
            deduped.append(r)
    relations[:] = deduped

    # Write ------------------------------------------------------------------------
    OUT.mkdir(exist_ok=True)
    # wikidata_qid is hand-curated separately from this script (#2334): a full
    # rebuild used to silently drop it, since it's not one of add()'s fields.
    # Carry it forward by term_id from the terms.csv this run is about to
    # overwrite.
    old_qids: dict[str, str] = {}
    old_terms_path = OUT / "terms.csv"
    if old_terms_path.exists():
        with old_terms_path.open(encoding="utf-8", newline="") as fh:
            for row in csv.DictReader(fh):
                if row.get("wikidata_qid"):
                    old_qids[row["term_id"]] = row["wikidata_qid"]
    terms_fieldnames = list(terms[0])
    terms_fieldnames.insert(terms_fieldnames.index("uri") + 1, "wikidata_qid")
    for t in terms:
        t["wikidata_qid"] = old_qids.get(t["term_id"], "")
    with (OUT / "terms.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=terms_fieldnames, lineterminator="\n")
        w.writeheader(); w.writerows(terms)
    with (OUT / "relations.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(relations[0]), lineterminator="\n")
        w.writeheader(); w.writerows(relations)
    sources = [
        {"source": "Bioguide", "full_name": "Biographical Directory of the United States Congress",
         "uri_pattern": "https://bioguide.congress.gov/search/bio/{id}", "license": "public domain (US government work)"},
        {"source": "congress-legislators", "full_name": "unitedstates/congress-legislators",
         "uri_pattern": "https://github.com/unitedstates/congress-legislators", "license": "CC0 1.0"},
        {"source": "Wikidata", "full_name": "Wikidata",
         "uri_pattern": "http://www.wikidata.org/entity/{id}", "license": "CC0 1.0"},
        {"source": "rosters", "full_name": "This repository's per-Congress rosters, data/rosters/",
         "uri_pattern": "", "license": "derived from congress-legislators"},
        {"source": "topics.py", "full_name": "This repository's topic tagger, build/topics.py",
         "uri_pattern": "", "license": "local"},
        {"source": "local", "full_name": "Chosen by hand in this repository, after checking",
         "uri_pattern": "", "license": "local"},
        {"source": "letters", "full_name": "Recipients as the letters' file names give them",
         "uri_pattern": "", "license": "local"},
    ]
    with (OUT / "sources.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(sources[0]), lineterminator="\n")
        w.writeheader(); w.writerows(sources)
    by_term = defaultdict(list)
    for r in relations:
        by_term[r["term_id"]].append({k: r[k] for k in ("relation", "value", "status", "source")})
    (OUT / "tree.json").write_text(json.dumps(tree, ensure_ascii=False, separators=(",", ":")),
                                   encoding="utf-8")
    (OUT / "vocabulary.json").write_text(json.dumps(
        {"terms": [{**t, "relations": by_term.get(t["term_id"], [])} for t in terms],
         "tree": tree},
        ensure_ascii=False, indent=1), encoding="utf-8")

    tally = Counter((t["kind"], t["status"]) for t in terms)
    for (kind, status), n in sorted(tally.items()):
        print(f"  {kind:13} {status:10} {n:6,}", file=sys.stderr)
    print(f"{len(terms):,} terms, {len(relations):,} relations -> {OUT}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
