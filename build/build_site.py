#!/usr/bin/env python3
"""Bake the parsed letters into the JSON the explorer reads.

Shape, and where each part lives
--------------------------------
Laid out the way internetarchivecanada/etd-viewer is: a small static page in
the repository, and the bulk of the data in an archive.org item that the page
streams client-side. Items serve ``Access-Control-Allow-Origin: *``, so the
browser can read them directly — that one header is what makes the whole
arrangement work, and it is why the ETD viewer can say "no server, no build".

    index.json                   IN THE REPO. Every member, their counts and
                                 spans, the facets, the year histogram. ~150 KB,
                                 so the page paints immediately.
    payload/member/<id>.json     IN AN ARCHIVE.ORG ITEM. One member's letters,
                                 fetched when that member is opened. ~21 MB.
    thumbs/<digest>.webp         IN THE REPO for now. Rendered first pages,
                                 ~1.3 GB when complete.

``payload/`` is gitignored and uploaded by ``build/upload_item.py``. Keeping
it out of the repository is not tidiness: 1.3 GB of thumbnails does not belong
in a Pages repository, which is exactly why the North Korea explorer keeps its
screenshots on an item too.

A visitor loads the small index and then one member at a time.

Letters are arrays rather than objects, with the column order carried in
index.json so the page and the build cannot disagree about it.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
import urllib.parse
from collections import Counter, defaultdict
from datetime import date as date_type, datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from topics import AGENCIES, SUBJECTS, tag as tag_topics  # noqa: E402
from thumbs import SUFFIX  # noqa: E402
import caucuses  # noqa: E402
import letter_text  # noqa: E402
import filed_orgs  # noqa: E402
import committees  # noqa: E402

# Read as capitals, not as words. Agency abbreviations come from the topics
# vocabulary so the two cannot drift; the rest are the ones this corpus
# actually contains.
#
# The risky ones are the two-letter pairs that are also English words, and
# they are here deliberately: in letters from congressional offices "us" is
# the United States, "ag" is the Attorney General, "va" is Veterans Affairs
# and "un" is the United Nations far more often than any of them is the word.
# Matching is on a whole token, so "unavailable" is never touched — only a
# standalone "un".
ACRONYMS = set(AGENCIES) | {
    "ODNI", "DNI", "NSA", "OIG", "IG", "AI", "UN", "US", "AG", "FY", "JTF",
    "NYC", "ATF", "DEA", "TSA", "CISA", "GSA", "NRC", "FERC", "NTSB", "USCIS",
    "SNAP", "LIHEAP", "PPP", "ACA", "BLM", "NPS", "USFS", "CBO", "CRS",
    "FOIA", "NDAA", "USMCA", "WTO", "PBM", "PFAS", "COVID", "HUD", "SSI",
    "SSDI", "CHIP", "GAO", "OMB", "EEOC", "FHFA", "FDIC", "NLRB", "USAID",
    "ICE", "CBP", "DOD", "DOE", "DOT", "DHS", "DOJ", "FBI", "EPA", "FEMA",
    "HHS", "CDC", "FDA", "VA", "IRS", "SEC", "FCC", "FTC", "FAA", "NIH",
    "NOAA", "SBA", "USDA", "USPS", "SSA", "CMS", "NASA", "PACER", "ROTC",
    "AFROTC", "STEM", "LNG", "EV", "AV", "UAV", "PBS", "NPR", "GI",
}

# Lower case inside a title, never at the front.
MINOR = {"a", "an", "and", "as", "at", "but", "by", "for", "from", "in",
         "into", "nor", "of", "on", "or", "over", "per", "the", "to", "up",
         "via", "vs", "with"}


_RECIPIENT_TOPICS: dict[str, list[str]] | None = None


def recipient_topics() -> dict[str, list[str]]:
    """Recipient name (lower case) -> the topics every letter to it carries.

    vocabulary/recipient-topics.csv, made by hand: ``recipient`` is the name
    as the letters give it (their recipient_canonical, as in Not yet
    reviewed), ``topics`` the topic labels separated by ";". Topic labels must
    be topics.SUBJECTS labels, so the vocabulary and hierarchy know them.
    """
    global _RECIPIENT_TOPICS
    if _RECIPIENT_TOPICS is None:
        _RECIPIENT_TOPICS = {}
        path = Path(__file__).resolve().parents[1] / "vocabulary" / "recipient-topics.csv"
        if path.exists():
            with path.open(encoding="utf-8") as handle:
                for row in csv.DictReader(handle):
                    labels = [t.strip() for t in row["topics"].split(";") if t.strip()]
                    unknown = [t for t in labels if t not in SUBJECTS]
                    if unknown:
                        raise SystemExit(f"recipient-topics.csv: {row['recipient']!r}: "
                                         f"not a topic: {unknown}")
                    _RECIPIENT_TOPICS[row["recipient"].strip().lower()] = labels
    return _RECIPIENT_TOPICS


def _split_vocabulary() -> set[str]:
    """Words a run-together token may be broken into.

    Taken from the topics vocabulary rather than written out again, plus the
    connectives a file name uses and the state codes that turn up inside one.
    """
    words = {w for mapping in (SUBJECTS, AGENCIES) for forms in mapping.values()
             for form in forms for w in form.split() if len(w) >= 2}
    words |= {w.lower() for w in ACRONYMS}
    words |= MINOR | STATE_PREFIX
    words |= {
        "letter", "letters", "support", "request", "requesting", "funding",
        "funds", "oversight", "response", "report", "act", "bill", "committee",
        "hearing", "program", "grant", "grants", "service", "services",
        "department", "office", "director", "secretary", "administration",
        "agency", "county", "city", "state", "federal", "national", "security",
        "briefing", "briefings", "investigation", "investigations", "civil",
        "rights", "right", "resignation", "nomination", "meeting", "mayor",
        "price", "gouging", "shops", "stops", "massachusetts", "website",
        "congressman", "congresswoman", "senator", "chairman", "members",
    }
    return words


# Built on first use rather than at import: it draws on STATE_PREFIX and
# STOPWORDS, which are defined further down beside the rest of the subject
# tidying, and a module that only works if its constants happen to be in the
# right order is a trap for the next edit.
_SPLITTABLE: set[str] | None = None


def splittable() -> set[str]:
    global _SPLITTABLE
    if _SPLITTABLE is None:
        _SPLITTABLE = _split_vocabulary()
    return _SPLITTABLE


def split_run_together(token: str) -> list[str] | None:
    """Break ``todojonmncivilrightsinvestigation`` into words, or give up.

    All or nothing, and deliberately hard to satisfy. Most long tokens in this
    corpus are simply long words — appropriations, infrastructure,
    implementation, transportation — and mangling those to rescue the handful
    of genuine run-togethers would be a bad trade. So: sixteen characters
    before it is even considered, every piece has to be a known word, and it
    has to come apart into at least three of them.
    """
    if len(token) < 16 or not token.isalpha():
        return None
    vocabulary = splittable()
    lowered = token.lower()
    pieces: list[str] = []
    i = 0
    while i < len(lowered):
        for size in range(min(len(lowered) - i, 18), 1, -1):
            candidate = lowered[i:i + size]
            if candidate in vocabulary:
                pieces.append(candidate)
                i += size
                break
        else:
            return None
    return pieces if len(pieces) >= 3 else None


FISCAL_YEAR = re.compile(r"^(fy)(\d{2,4})$", re.IGNORECASE)


def recase(word: str) -> str:
    bare = word.strip(".,;:()[]")
    if bare.upper() in ACRONYMS:
        return word.replace(bare, bare.upper())
    # "fy23" is a fiscal year, and reads as one only in capitals.
    match = FISCAL_YEAR.match(bare)
    if match:
        return word.replace(bare, "FY" + match.group(2))
    # A state code that is a state and nothing else. STATE_PREFIX already
    # excludes the ones that are words or agencies, which is why this can
    # safely shout: MN, not Mn.
    if bare.lower() in STATE_PREFIX:
        return word.replace(bare, bare.upper())
    if any(ch.isdigit() for ch in word):
        # 301, h.r.1 — leave the shape alone beyond the first letter.
        return word[0].upper() + word[1:] if word[0].isalpha() else word
    return word[:1].upper() + word[1:]

# How good a date is, best first. Used to decide when one posting of a letter
# can take another posting's date.
PRECISION_RANK = {"letterhead": 0, "day": 1, "month": 2, "scanned": 3, "captured-by": 4}


def pick_recipient(hand: str | None, canonical: str | None, salutation: str | None,
                   poster: str) -> str | None:
    """The letter's recipient: a reader's from the address block (#357), then
    the file name's, then the salutation's. A reader's "(no recipient)"
    (#502) is final: an open letter shows none, and nothing is guessed."""
    if hand == letter_text.NO_RECIPIENT:
        return None
    recipient = hand or canonical or None
    if not recipient and salutation:
        # "Dear Congressman Smith" on Chris Smith's own site is a letter
        # to Chris Smith: the posting member settles a surname that a
        # name alone cannot (#349). Otherwise the salutation as written.
        recipient = poster_if_named(salutation, poster) or salutation
    return recipient


def _after(iso: str, timestamp: str | None) -> bool:
    """True when a date falls after the capture that holds it.

    A file that existed when it was captured cannot be dated later, so a
    letterhead reading later than its own capture has been misread. The same
    guard the Mac added to the sibling dates in #171, applied here.
    """
    if not timestamp or len(timestamp) < 8:
        return False
    return iso > f"{timestamp[:4]}-{timestamp[4:6]}-{timestamp[6:8]}"


def earliest_captures(lines) -> dict[str, str]:
    """digest -> the earliest capture (YYYY-MM-DD) of any posting of that file.

    The file existed by then, wherever it was posted, so no date for any of
    its postings can be later (#652). Each posting otherwise knows only its
    own capture: Bost's road-safety letters, one file at five bost.house.gov
    paths captured in 2021, 2024 and 2025, were published in three Congresses;
    Dove Creek's letter, captured in 2023, was dated October 2024 from the
    /wp-content/uploads/2024/10/ folder it was re-uploaded to.
    """
    out: dict[str, str] = {}
    for line in lines:
        try:
            r = json.loads(line)
        except ValueError:
            continue
        digest = r.get("digest")
        seen = (r.get("first_seen") or "")[:10]
        if not seen and len(r.get("timestamp") or "") >= 8:
            ts = r["timestamp"]
            seen = f"{ts[:4]}-{ts[4:6]}-{ts[6:8]}"
        if digest and seen and (digest not in out or seen < out[digest]):
            out[digest] = seen
    return out


def dates_from_siblings(lines) -> dict[str, tuple[str, str]]:
    """digest -> (date, precision) a letter's other postings agree on.

    The digest is a hash of the PDF, so two records sharing one are the same
    document, posted at two addresses. The same document has one date -- but
    only one member may have put that date in the file name, and the postings
    at the addresses that did not are dated by their capture, which is an
    upper bound rather than a date. 3,913 postings of 2,216 letters are
    dated worse than a byte-identical sibling; 1,495 of them sit more than a
    year out, and the worst by 7,980 days.

    The rule is deliberately timid, because a date in a file name can itself
    be wrong (#126 counts 768 contradicted by their own letterheads):

    * a posting is only promoted to a **strictly better precision**, never
      sideways;
    * and only when **every** posting at that better precision agrees on the
      date. 6,913 letters have day-precision siblings that contradict each
      other, and not one of them is touched here -- disagreement among file
      names is a question for a reader, not something to resolve by picking.

    A date read from the letter itself (vocabulary/letter-dates.csv) still
    outranks this, as it outranks everything.
    """
    by_digest: dict[str, list[tuple[int, str]]] = defaultdict(list)
    for line in lines:
        try:
            r = json.loads(line)
        except ValueError:
            continue
        digest, date = r.get("digest"), (r.get("date_best") or "")[:10]
        if digest and date:
            by_digest[digest].append(
                (PRECISION_RANK.get(r.get("date_precision"), 4), date))

    out: dict[str, tuple[str, str]] = {}
    rank_name = {v: k for k, v in PRECISION_RANK.items()}
    for digest, seen in by_digest.items():
        if len(seen) < 2:
            continue
        best = min(rank for rank, _ in seen)
        if best >= PRECISION_RANK["captured-by"]:
            continue                       # nothing here beats a capture
        agreed = {date for rank, date in seen if rank == best}
        if len(agreed) != 1:
            continue                       # the good postings disagree: leave them
        if not any(rank > best for rank, _ in seen):
            continue                       # nothing to promote
        out[digest] = (agreed.pop(), rank_name[best])
    return out



MEMBER_SALUTATION = re.compile(
    r"^(?:the\s+)?(?:honorable\s+)?(?:senator|sen\.?|congressman|congresswoman|representative|rep\.?|"
    r"chairman|chairwoman|chair|ranking member|mr\.?|ms\.?|mrs\.?)\s+(.+)$", re.I)


def poster_if_named(salutation: str, poster: str) -> str:
    """The posting member's name when a one-person salutation names them by
    title and surname ("Congressman Smith" on Christopher H. Smith's site),
    else ''."""
    m = MEMBER_SALUTATION.match(salutation.strip())
    if not m or re.search(r"\band\b|,|&", m.group(1), re.I):
        return ""
    words = [w for w in re.sub(r"[^\w\s'-]", " ", poster).split()
             if w.lower().strip(".") not in ("jr", "sr", "ii", "iii", "iv")]
    named = m.group(1).split()
    if words and named and named[-1].lower().strip(".") == words[-1].lower():
        return poster
    return ""

COLUMNS = ["key", "timestamp", "kind", "date", "precision", "recipient",
           "subject", "topics", "cosigners", "digest", "url",
           # "" from Congress; "to" written to Congress; "neither" no member at
           # either end; "received" a copy on the page of a member the letter
           # was addressed to (#175, #352); "cosigned" a copy on the page of a
           # member whose resolved, service-date-verified signature is in the
           # letter's signature block, who did not post it themselves (#41)
           "direction",
           # The opening of a letter that is not a PDF, so the page can show it
           # as a text card in place of a thumbnail (#1330); "" for the rest.
           "excerpt",
           # Set only on a "cosigned" copy: the bioguide of the member whose
           # site actually posted the file (#41).
           "poster",
           # Every OTHER resolved signer's bioguide, comma-joined: on the
           # poster's own row, their cosigners; on a "cosigned" copy, the
           # other cosigners (not this page's own member, not the poster) (#41).
           "signers",
           # The subset of "topics" found by searching the letter's own full
           # text (letter_text.by_digest()) — as opposed to caucus/committee
           # attribution, rule-based tagging from the subject/recipient
           # fields, hand review or recipient-implied topics, which also feed
           # "topics" but are not in this column. The explorer UI (app.js's
           # topicTags()) uses it to mark a topic chip "Mentioned in the
           # letter" (#1521); "topics" itself is unchanged and still carries
           # every source merged together. New columns go at the end: some
           # scripts (fetch_pdfs.py) read a row by fixed position
           # (test_columns_read_by_position_keep_their_place).
           "text_topics"]

EXCERPT_CHARS = 420


def nonpdf_format_digests(lines) -> set[str]:
    """Every digest, among records carrying a truthy "format" field, whose
    format isn't literally "pdf" -- the only ones that actually lack a
    renderable page and need an excerpt in its place.

    "format" is overloaded: build_congress.sort_letters() also uses a bare
    truthy "format" to recognise a hand-attributed record (a letter credited
    to its author directly rather than by address) -- #1330's 105th Congress
    HTML letters first, now also #23's committee letters
    (build/committee_letters_to_corpus.py), most of which are genuine PDFs.
    Those must still get a normal thumbnail, not fall into excerpt-only
    display just because the field is present (#23, 9 December 2026)."""
    out: set[str] = set()
    for line in lines:
        if '"format"' not in line:
            continue
        try:
            rec = json.loads(line)
        except ValueError:
            continue
        if rec.get("format") not in (None, "", "pdf"):
            out.add(rec.get("digest") or "")
    return out


def nonpdf_excerpts(digests: set[str], store: Path) -> dict[str, str]:
    """digest -> the opening of its text, from the OCR store (engine html, word
    or pdf-text rows written when the letter was read). Only the few non-PDF
    letters are asked for, so the store is scanned by digest before parsing."""
    out: dict[str, str] = {}
    if not digests or not store.exists():
        return out
    with store.open(encoding="utf-8") as handle:
        for line in handle:
            if line[12:44] not in digests:
                continue
            try:
                row = json.loads(line)
            except ValueError:
                continue
            text = (row.get("text") or "").strip()
            if len(text) > len(out.get(row["digest"], "")):
                out[row["digest"]] = text
    for digest, text in out.items():
        cut = text[:EXCERPT_CHARS]
        out[digest] = cut + ("…" if len(text) > EXCERPT_CHARS else "")
    return out


# How each relation in vocabulary/letter-related.csv reads on the two letters
# it joins: (on the first file, on the second).
RELATION_LABELS = {"supports": ("Supports", "Supporting document"),
                   # an unfinished draft and the letter as sent (#183, #180)
                   "draft_of": ("Draft of", "Sent version"),
                   # a later page posted as its own file: Harkin's nebraska-leg-2.pdf
                   # beside nebraska-leg-1.pdf, a signatories list beside its letter (#252)
                   "part_of": ("Part of", "Other part"),
                   # a member's later letter following up their earlier one,
                   # which it names by date: "my letter of March 3" (#1289)
                   "follows_up": ("Follows up", "Followed up by"),
                   # the same letter, different files, posted by different members
                   # (build/dedup_shared.py, #41, DEDUPLICATION.md level 2)
                   "shared": ("Also posted by", "Also posted by")}


def related_notes(by_member: dict, links: list) -> dict[str, list[list[str]]]:
    """For each linked digest, [label, other letter's title, its Wayback URL].

    Both ends must be in this Congress's explorer: the link opens the other
    letter's PDF, as the letter's own row does, so a missing end gives no note
    rather than a dead link.
    """
    k, t, s, d, u = (COLUMNS.index(c) for c in ("key", "timestamp", "subject", "digest", "url"))
    at: dict[str, tuple[str, str]] = {}
    for rows in by_member.values():
        for row in rows:
            if row[d] and row[d] not in at:
                at[row[d]] = (row[s] or "the letter",
                              f"https://web.archive.org/web/{row[t]}id_/{row[u] or row[k]}")
    notes: dict[str, list[list[str]]] = {}
    for digest, other, relation in links:
        forward, back = RELATION_LABELS.get(relation, ("Related", "Related"))
        if digest in at and other in at:
            notes.setdefault(digest, []).append([forward, *at[other]])
            notes.setdefault(other, []).append([back, *at[digest]])
    return notes


VOCABULARY = Path(__file__).resolve().parents[1] / "vocabulary"


# Titles that make an alternative name a person's: "Chairman Mica", "Speaker Ryan".
PERSON_TITLES = set("""administrator ambassador chair chairman chairmen chairwoman
    commissioner director leader leaders madam madame mr mrs ms pres president
    secretary senator senators speaker""".split())


def other_spelling(form: str, label: str, surnames: set[str]) -> bool:
    """Whether ``form`` is another way to write the organization ``label``.

    "California Labor & Workforce Development Agency" and "House Judiciary
    Committee" are. Two kinds of alternative name are not, for a search: one
    word alone ("state", "finance", "help", "who" mean other things, and
    search_acronyms() answers for acronyms), and the people who once ran the
    place ("Chairman Mica", "Boehner And Cantor").
    """
    words = re.findall(r"[a-z0-9]+", form.lower())
    extra = set(words) - set(re.findall(r"[a-z0-9]+", label.lower()))
    return len(words) > 1 and not (extra & surnames or extra and PERSON_TITLES & set(words))


def search_vocabulary(search_rows: list) -> list[list]:
    """The controlled vocabulary, cut down to what the search page needs (#1449).

    One entry per tag a letter in this Congress actually carries:
    ``[tag, name, forms, broader]``. ``tag`` is the string in a search row's
    topics; ``name`` the organization's full name where the tag is an
    abbreviation ("EPA" -> "Environmental Protection Agency"), else "";
    ``forms`` the other words that mean it (topics.py's match words, the
    organization's alternative names); ``broader`` the tag it sits under in
    vocabulary/hierarchy.csv, if that is also a tag here.

    The tags come from topics.py, the same table that tagged the letters, so a
    suggestion can only ever name a tag the rows carry. The names and the
    hierarchy come from the vocabulary files and are optional: without them the
    page still maps "coronavirus" to COVID-19, it just has no broader terms.
    """
    present: Counter = Counter()
    for row in search_rows:
        for t in (row[6] or "").split(","):
            if t:
                present[t] += 1

    names: dict[str, str] = {}
    alt: dict[str, set[str]] = defaultdict(set)
    terms_csv, relations_csv = VOCABULARY / "terms.csv", VOCABULARY / "relations.csv"
    if terms_csv.exists() and relations_csv.exists():
        with terms_csv.open(newline="", encoding="utf-8") as fh:
            terms = [r for r in csv.DictReader(fh) if r["status"] == "preferred"]
        label_of = {r["term_id"]: r["label"] for r in terms}
        # Most organizations are filed under their own name, with no short tag.
        own_name = {r["term_id"]: r["label"] for r in terms
                    if r["kind"] == "organization" and r["label"] in present}
        surnames = {r["label"].lower().split()[-1] for r in terms if r["kind"] == "member"}
        with relations_csv.open(newline="", encoding="utf-8") as fh:
            relations = [r for r in csv.DictReader(fh) if r["status"] == "preferred"]
        tag_of = {r["term_id"]: r["value"] for r in relations if r["relation"] == "taggedAs"}
        for tid, t in tag_of.items():
            if tid in label_of:
                names[t] = label_of[tid]
        for r in relations:
            # officeHolderName is left out on purpose: "jackson" and "regan"
            # are people first, and a search for one is not a search for EPA.
            if r["term_id"] in tag_of and r["relation"] in ("altLabel", "abbreviation"):
                alt[tag_of[r["term_id"]]].add(r["value"])
            elif (r["term_id"] in own_name and r["relation"] == "altLabel"
                    and other_spelling(r["value"], own_name[r["term_id"]], surnames)):
                alt[own_name[r["term_id"]]].add(r["value"])

    # hierarchy.csv is by label; an organization's row is under its full name.
    by_label = {**{t: t for t in SUBJECTS}, **{n: t for t, n in names.items()}}
    broader: dict[str, str] = {}
    hierarchy = VOCABULARY / "hierarchy.csv"
    if hierarchy.exists():
        with hierarchy.open(newline="", encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                child, parent = by_label.get(r["term"]), by_label.get(r["broader"] or "")
                if child and parent and child != parent:
                    broader.setdefault(child, parent)

    out: list[list] = []
    for t in sorted(present, key=lambda t: (-present[t], t)):
        forms = set(SUBJECTS.get(t, ())) | set(AGENCIES.get(t, ())) | alt.get(t, set())
        forms = sorted({f for f in forms if f.lower() != t.lower()})
        parent = broader.get(t, "")
        out.append([t, names.get(t, ""), forms, parent if parent in present else ""])
    return out


WORDS = re.compile(r"[a-z0-9&]+")


def search_acronyms(search_rows: list, search_recipients: list) -> dict[str, list[list]]:
    """What a short search might stand for: acronym -> [[meaning, tag, forms], ...] (#1448).

    A search for "ice" or "ai" matches every description with those letters in
    it -- justice, service, said, Maine -- and buries the letters that use the
    acronym. The page uses this to say what it stands for and to put those
    letters first: tagged with ``tag``, or using the acronym as a word, or one
    of ``forms``.

    In order of precedence: vocabulary/acronyms.csv, made by hand, for
    acronyms no organization stands behind ("AI", and "SI" for
    superintelligence; Robin, #1448); the abbreviations of the vocabulary's
    preferred organizations; topics.AGENCIES. Only acronyms this Congress's
    letters use as a word, or whose tag they carry, are kept.
    """
    present = {t for row in search_rows for t in (row[6] or "").split(",") if t}
    used: set[str] = set()
    for row in search_rows:
        used.update(WORDS.findall(row[4].lower()))
    for name in search_recipients:
        used.update(WORDS.findall(name.lower()))

    out: dict[str, list[list]] = {}

    def add(acronym: str, meaning: str, tag: str, forms) -> None:
        key = acronym.strip().upper()
        if not key or not meaning or key == meaning.strip().upper():
            return
        tag = tag if tag in present else ""
        if not tag and key.lower() not in used:
            return
        forms = {f.lower() for f in forms if len(f) > len(key)} - {key.lower()}
        for m in out.get(key, []):
            # One meaning per thing: a second source for the same tag or name
            # only adds words for it ("Homeland Security" is DHS's).
            if m[0].lower() == meaning.lower() or (tag and m[1] == tag):
                m[2] = sorted(set(m[2]) | forms)
                return
        out.setdefault(key, []).append([meaning, tag, sorted(forms)])

    hand = VOCABULARY / "acronyms.csv"
    if hand.exists():
        with hand.open(newline="", encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                tag = (r.get("tag") or "").strip()
                if tag and tag not in SUBJECTS and tag not in AGENCIES:
                    raise SystemExit(f"acronyms.csv: {r['acronym']!r}: not a topic: {tag!r}")
                forms = [f.strip() for f in (r.get("forms") or "").split("|") if f.strip()]
                add(r["acronym"], r["meaning"].strip(), tag, [r["meaning"], *forms])

    terms_csv, relations_csv = VOCABULARY / "terms.csv", VOCABULARY / "relations.csv"
    if terms_csv.exists() and relations_csv.exists():
        with terms_csv.open(newline="", encoding="utf-8") as fh:
            label_of = {r["term_id"]: r["label"] for r in csv.DictReader(fh)
                        if r["status"] == "preferred"}
        with relations_csv.open(newline="", encoding="utf-8") as fh:
            relations = [r for r in csv.DictReader(fh) if r["status"] == "preferred"]
        tag_of = {r["term_id"]: r["value"] for r in relations if r["relation"] == "taggedAs"}
        alts: dict[str, list[str]] = defaultdict(list)
        for r in relations:
            if r["relation"] == "altLabel":
                alts[r["term_id"]].append(r["value"])
        for r in relations:
            if r["relation"] == "abbreviation" and r["term_id"] in label_of:
                tid = r["term_id"]
                add(r["value"], label_of[tid], tag_of.get(tid, ""), [label_of[tid], *alts[tid]])

    for abbr, forms in AGENCIES.items():
        if abbr.isupper():
            add(abbr, max(forms, key=len).title().replace(" And ", " and ").replace(" Of ", " of ")
                .replace(" For ", " for "), abbr, forms)
    return out


def member_names(bioguides) -> dict[str, list[str]]:
    """Other names the vocabulary has for these members: Bioguide ID -> names.

    From congress-legislators by way of vocabulary/relations.csv, so a search
    for "Bernie Sanders" finds Bernard Sanders (#1449). Empty without the file.
    """
    wanted = {f"M-{b}": b for b in bioguides}
    out: dict[str, list[str]] = {}
    path = VOCABULARY / "relations.csv"
    if not path.exists():
        return out
    with path.open(newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if (r["relation"] == "altLabel" and r["status"] == "preferred"
                    and r["term_id"] in wanted):
                out.setdefault(wanted[r["term_id"]], []).append(r["value"])
    return out


def link_url(record: dict) -> str:
    """The address to replay the letter from, when ``key`` will not do (#107).

    ``key`` is an identity: harvest.canonical() drops a cache-busting hex
    prefix, a ``?download=`` and similar, and the Wayback Machine does not
    forgive a removed path component. It does forgive scheme, ``www``,
    case and percent-encoding, so the observed URL is written only when it
    differs from ``key`` by more than those -- 6.5% of rows, not all of them.
    """
    url = record.get("url") or ""
    light = re.sub(r"^https?://", "", url)
    light = re.sub(r"^www\.", "", light)
    light = re.sub(r":80(/|$)", r"\1", light)
    if not url or urllib.parse.unquote(light).rstrip("/").lower() == record.get("key"):
        return ""
    return light

# Words that say nothing about a letter and make a subject read like debris.
STOPWORDS = {
    "letter", "letters", "final", "signed", "copy", "pdf", "doc", "docx",
    "the", "a", "an", "and", "or", "for", "with", "from", "to", "of", "on",
    "in", "at", "by", "re", "fw", "cc", "v1", "v2", "draft", "attachment",
    # Chuck Grassley's initials, on hundreds of his file names
    # ("2011-05-04-ceg-letter-to-..."): the member column already says whose.
    "ceg",
}

# Debris a file name carries that a reader has no use for. The example that
# started this was
#
#     Mn liheap funds version 04 50 pm
#
# where the only words that mean anything are "liheap funds" — LIHEAP being
# the Low Income Home Energy Assistance Program, which is exactly what the
# letter is about. "version 04 50 pm" is the moment somebody pressed save.
#
# Every pattern here was counted against the corpus before it was added, and
# the ones that looked obvious and were not are recorded below.
SCRUB = (
    # One office's document system stamps its own id on the front:
    # "Quill l19597 uccs afrotc". 277 of them. The bare word is left alone —
    # Quill Corp v. North Dakota is a real subject for a letter about tax.
    re.compile(r"\bquill\s+l\s*\d+\b", re.I),
    # "version 03 47 pm", "version #2 10 50 am": 469 subjects carried one.
    #
    # THE CLOCK GOES FIRST. With the version pattern ahead of it, its trailing
    # \d* ate the hour — "version 04" — and left "50 pm" behind, so
    # "Mn liheap funds version 04 50 pm" tidied to "Liheap funds 50", which is
    # worse than what it started with.
    re.compile(r"\b\d{1,2}[ .:]\d{2}\s*(?:am|pm)\b", re.I),
    re.compile(r"\bversion\s*#?\s*\d*", re.I),
    re.compile(r"\b(?:am|pm)\b", re.I),
    # A long bare run of digits on the end is an id, not a subject:
    # "Cjs nasa update 0418071". Five or more, so "Section 301" survives.
    re.compile(r"\s\d{5,}\s*$"),
    # A date on the end, which the letter's own date column already shows:
    # "Rural health march 30 2020", "Energy june 2020".
    re.compile(r"\b(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*"
               r"\s*\d{0,2}\s*,?\s*(?:19|20)\d{2}\s*$", re.I),
    re.compile(r"\s(?:19|20)\d{2}\s*$"),
)

# Two-letter state codes safe to drop from the front of a subject, because the
# office filed the letter under its own state and the reader is already on that
# member's page.
#
# NOT A LIST OF STATES. The leading two-letter token is usually meaningful:
# across 2,588 subjects that have one, the commonest are Ig (inspector
# general), Us, Fy, Ai, Un, Va, Ag, Co and No. VA is Veterans Affairs far more
# often than Virginia, MA and CA and IN and ME and OK and PA and LA and DE and
# OR read as words or agencies, and stripping any of them loses the subject.
# So this holds only the codes that are a state and nothing else.
STATE_PREFIX = {
    "ak", "al", "ar", "az", "ct", "fl", "ga", "ia", "id", "il", "ks", "ky",
    "md", "mi", "mn", "mo", "ms", "mt", "nc", "nd", "ne", "nh", "nj", "nm",
    "nv", "ny", "oh", "ri", "sc", "sd", "tn", "tx", "ut", "vt", "wa", "wi",
    "wv", "wy",
}


def tidy_subject(subject: str | None) -> str | None:
    if not subject:
        return None
    text = subject
    for pattern in SCRUB:
        text = pattern.sub(" ", text)

    words: list[str] = []
    for word in re.split(r"\s+", text):
        if not word:
            continue
        # "todojonmncivilrightsinvestigation" is seven words with the spaces
        # left out. Most long tokens are not — see split_run_together.
        words.extend(split_run_together(word) or [word])

    # Only from the front, and only when something is left to read.
    if len(words) > 1 and words[0].lower() in STATE_PREFIX:
        words = words[1:]

    kept = [w for w in words if w.lower() not in STOPWORDS and len(w) > 1]
    # A subject with no letters in it is a fragment of a file name: "7460",
    # "529 4350". Better to show nothing than to show that.
    if not kept or not re.search(r"[a-z]{2}", " ".join(kept), re.IGNORECASE):
        return None

    # Slugs are lower case throughout, so "kash patel jtf october" arrives
    # looking like a file name rather than a description of anything. Title
    # case with the agency abbreviations left as capitals reads as a caption:
    # "Kash Patel JTF October".
    out = []
    for index, word in enumerate(kept):
        lowered = word.lower()
        if index and lowered in MINOR and lowered.upper() not in ACRONYMS:
            out.append(lowered)
        else:
            out.append(recase(word))
    return " ".join(out)[:140]


def committee_caucus_labels() -> set[str]:
    """Every committee/caucus name a letter's "topics" column can carry
    (#2324, #1913): committees.py and caucuses.py's own label sets, read
    directly rather than through the vocabulary tree -- that tree comes from
    a later, separate build step (build_vocabulary.py) this one must not
    depend on."""
    return ({lab for _, lab in caucuses.CAUCUSES}
            | {lab for _, _, lab in committees.COMMITTEES})


def topic_lists(record: dict, subject: str | None, recipient: str | None, digest: str,
                 caucus_letters: dict, committee_letters: dict, hand_topics: dict,
                 companies: list[str], text_topics_for_digest: list[str]) -> tuple[str, str]:
    """The "topics" column's full, merged, comma-joined topic list for one
    letter, and the "text_topics" column (#1521): the subset of it that came
    specifically from searching the letter's own full text
    (``text_topics_for_digest``, from ``letter_text.by_digest()``), as
    opposed to caucus/committee attribution, rule-based tagging from the
    subject/recipient fields, hand review or recipient-implied topics -- the
    other sources merged into "topics" alongside it. The explorer UI
    (app.js's ``topicTags()``) uses "text_topics" to mark a chip "Mentioned
    in the letter"; "topics" itself is unchanged by this split.
    """
    topics = ",".join(dict.fromkeys(
        ([record["caucus"]] if record.get("caucus") else [])
        + (caucus_letters.get(digest or "") or [[]])[0]
        + committees.committee_for(
            committee_letters.get(digest or ""),
            record.get("host") or record.get("key", ""))
        + tag_topics(f"{subject or ''} {recipient or ''}")
        + text_topics_for_digest
        # topics a reader saw in the letter that no rule names
        # (vocabulary/letter-topics.csv, letter_text.py)
        + [filed_orgs.tag_of(t) for t in hand_topics.get(digest or "", [])]
        + recipient_topics().get((recipient or "").lower(), [])
        + [filed_orgs.tag_of(c) for c in companies]))
    text_topics_str = ",".join(dict.fromkeys(text_topics_for_digest))
    return topics, text_topics_str


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parsed", type=Path,
                        default=root / "data" / "letters-parsed.jsonl")
    parser.add_argument("--members", type=Path,
                        default=root / "data" / "members.json")
    # Members of the Congress who are no longer sitting, harvested separately
    # so that harvest.py, which rewrites members.json and letters-raw.jsonl
    # from the current roster, cannot drop them. Repeatable, one pair per
    # roster: data/congress119-departed.json and its parsed letters.
    parser.add_argument("--also-members", type=Path, action="append",
                        default=[], help="an additional roster")
    parser.add_argument("--also-parsed", type=Path, action="append",
                        default=[], help="additional parsed letters")
    # thumbs live under --payload; kept as a flag for odd layouts
    parser.add_argument("--thumbs", type=Path, default=None)
    # Each Congress is its own explorer in its own folder, one level below the
    # home page; the 119th is the one built so far. Thumbnails are shared by
    # every Congress and stay in thumbs/ at the root.
    parser.add_argument("--out", type=Path, default=root / "119th",
                        help="the Congress's folder, where index.json is written")
    # Default None, not a path: --payload follows --out unless it is given
    # explicitly (resolved just below). It used to default to the repo's own
    # 119th/payload whatever --out said, so building to a scratch directory
    # still overwrote the committed payload -- 514 member files rewritten and
    # a dozen deleted, which looks exactly like an intentional commit.
    parser.add_argument("--payload", type=Path, default=None,
                        help="per-member files and the search index "
                             "(default: <out>/payload)")
    parser.add_argument("--pdf-dates", type=Path,
                        default=root / "data" / "pdf-dates.jsonl")
    parser.add_argument("--force", action="store_true",
                        help="build even if the corpus shrank by more than a tenth")
    parser.add_argument("--item", default="",
                        help="archive.org item holding the payload; sets the "
                             "base URLs the published page fetches from")
    parser.add_argument("--thumb-base", default="",
                        help="override where the page fetches thumbnails, "
                             "independently of --item: the item will not take "
                             "them at the rate they are rendered, so they are "
                             "served from thumbs/ in the repository for now")
    args = parser.parse_args()
    if args.payload is None:
        args.payload = args.out / "payload"

    thumbs_dir = args.thumbs or (args.payload / "thumbs")
    if args.item:
        base = f"https://archive.org/download/{args.item}/"
        data_base, thumb_base = base + "member/", base + "thumbs/"
    else:
        data_base, thumb_base = "payload/member/", "payload/thumbs/"
    # The two halves of the payload are allowed to live in different places.
    # Per-member data has to come from the item, because it is tens of
    # megabytes and growing; the thumbnails cannot go there yet, because an
    # item rations queued tasks and each file is one. See publish_thumbs.py.
    if args.thumb_base:
        thumb_base = args.thumb_base
        # The page resolves thumb_base against its own folder, so the files
        # are found the same way: ../thumbs/ from 119th/ is the root thumbs/.
        thumbs_dir = args.thumbs or (args.out / thumb_base).resolve()

    # Dates the PDFs state about themselves, collected by the thumbnail pass.
    # Preferred over the Wayback capture and beaten only by a date the
    # filename states outright. Measured on 14 letters whose filename gave a
    # date: all 14 PDFs carried one, 13 agreed within three days, median
    # difference zero.
    committee_letters = committees.by_digest()
    caucus_letters = caucuses.by_digest()
    text_topics = letter_text.by_digest()
    hand_titles = letter_text.by_hand()
    hand_dates = letter_text.dates_by_hand()
    hand_topics = letter_text.topics_by_hand()
    # Like recipient-topics.csv: a label that is not a topic would publish
    # as a stray term, so stop here and name it (the PC's hourly batches).
    # A reviewed organization is also a topic a letter can be filed under
    # (a company named in its address block; Robin, 15 November 2026).
    # A sitting member named as the letter's own subject is a topic too
    # (Robin, 20 November 2026; letter_text.members_to_file_under), as
    # test_topics_are_topics already allows.
    org_labels = letter_text.organizations_to_file_under() | letter_text.members_to_file_under()
    for digest, labels in hand_topics.items():
        unknown = [t for t in labels if t not in SUBJECTS and t not in org_labels]
        if unknown:
            raise SystemExit(f"letter-topics.csv: {digest}: not a topic: {unknown}")
    if hand_dates:
        print(f"  {len(hand_dates):,} dates read from the letters",
              file=sys.stderr)
    pdf_dates: dict[str, str] = {}
    if args.pdf_dates.exists():
        with args.pdf_dates.open(encoding="utf-8") as handle:
            for line in handle:
                try:
                    row = json.loads(line)
                except Exception:  # noqa: BLE001
                    continue
                if row.get("digest") and row.get("date"):
                    pdf_dates[row["digest"]] = row["date"]
    if pdf_dates:
        print(f"  {len(pdf_dates):,} dates from PDF metadata", file=sys.stderr)

    member_rows = json.loads(args.members.read_text(encoding="utf-8"))
    for extra in args.also_members:
        member_rows += json.loads(extra.read_text(encoding="utf-8"))
    members = {m["bioguide"]: m for m in member_rows}

    by_member: dict[str, list] = defaultdict(list)
    # digest -> the first capture that placed it, for letters older than the
    # posting member's holding of the address (build_congress, #239, #1284).
    posted_later: dict[str, str] = {}
    recipients = Counter()
    years = Counter()
    kinds = Counter()
    precisions = Counter()
    roles = Counter()
    per_member_recipients: dict[str, Counter] = defaultdict(Counter)
    per_member_years: dict[str, Counter] = defaultdict(Counter)
    total = 0
    thumbed = 0

    def parsed_lines():
        for path in [args.parsed, *args.also_parsed]:
            with path.open(encoding="utf-8") as handle:
                yield from handle

    sibling_dates = dates_from_siblings(parsed_lines())
    # Letters that are not PDFs (data/letters-nonpdf.jsonl, #1330) carry a
    # "format"; their opening lines are shown in place of a thumbnail.
    excerpts = nonpdf_excerpts(nonpdf_format_digests(parsed_lines()),
                               root / "data" / "letter-ocr.jsonl")
    letterheads = letter_text.letterhead_by_digest()
    salutations = letter_text.salutation_by_digest()
    hand_recipients = letter_text.recipients_by_hand()
    directions = letter_text.directions()
    to_members = letter_text.member_recipients()
    # Held back (Robin, 1-2 December 2026): the resolver has a confirmed
    # given-name-check bypass -- a lone surviving candidate after chamber/date
    # filtering is returned without ever checking the signature's given name,
    # the same bug class #124 refused to publish over (Kamala Harris ->
    # Andy Harris). A fix is in progress (#124, #41); until it's validated
    # against a hand-checked sample, no cosigned cross-listing is built.
    authors = {}
    promoted = from_letterhead = needs_review = 0
    review_digests: set[str] = set()

    for line in parsed_lines():
        record = json.loads(line)
        bioguide = record.get("bioguide")
        if bioguide not in members:
            continue
        total += 1

        digest = record.get("digest") or ""
        kind = ("pdf" if record["mimetype"].startswith("application/pdf")
                else "page")
        # The file name's recipient, else the one the salutation names (#97).
        # A recipient read from the letter's address block wins (#357), then
        # the file name's, then the salutation's.
        recipient = pick_recipient(hand_recipients.get(digest), record.get("recipient_canonical"),
                                   salutations.get(digest), members[bioguide]["name"])
        # A title written by hand from the letter's text wins over the file
        # name's (vocabulary/letter-titles.csv, letter_text.py).
        # Written as a title, "On ..." (letter_text.title_form; Robin, 16 November 2026).
        subject = letter_text.title_form(hand_titles.get(digest) or "") or tidy_subject(record.get("subject"))
        # The letter's own date first, read from its text and written by
        # hand (vocabulary/letter-dates.csv); then the file name, then what
        # the PDF says about itself, then the capture.
        #
        # The file name is NOT the letter's own date, though it was called
        # that here and in METHODOLOGY.md until 14 November 2026: it records
        # when the file was posted or named. The PDF's own date is when the
        # file was made, which for a scan is when it was scanned.
        best = record.get("date")
        precision = record.get("date_precision")
        stated = hand_dates.get(digest or "")
        head = letterheads.get(digest or "")
        if stated:
            best, precision = stated
        elif (head and not _after(head, record.get("timestamp"))
              and not (record.get("earliest_capture") and head > record["earliest_capture"])
              and not record.get("letterhead_rejected")):
            # letterhead_rejected: build_congress.py found no one holding the
            # address on that date, and placed the letter by its other date.
            # Source 1: what the letter says about itself. Ahead of the file
            # name because a file name can be the date a draft was generated
            # or filed rather than the date of the letter -- Quill names are
            # wrong 54.2% of the time (#182) -- and the date a reader looks
            # for is the one printed on the letterhead.
            best, precision = head, "letterhead"
            from_letterhead += 1
        else:
            # The same PDF posted at another address may carry a better date
            # than this posting does. See dates_from_siblings() for the rule
            # and why it is as timid as it is.
            sibling = sibling_dates.get(digest or "")
            captured = record.get("earliest_capture") or (record.get("first_seen") or "")[:10]
            # Never later than this posting's own first capture: the file
            # existed by then (see build_congress.sort_letters).
            if sibling and (PRECISION_RANK.get(sibling[1], 4)
                            < PRECISION_RANK.get(precision, 4)) and (
                                not captured or sibling[0] <= captured):
                best, precision = sibling
                promoted += 1
        # date_rejected: build_congress.py found the letter's date impossible
        # for whoever held the address, so the PDF's own date is not used either.
        if not best:
            from_pdf = None if record.get("date_rejected") else pdf_dates.get(digest or "")
            if from_pdf:
                best, precision = from_pdf, "scanned"
                needs_review += 1
            else:
                best = record.get("date_best")
                needs_review += 1
            # Tiers 3 and 4 of the dating order (Robin, 15 November 2026): a
            # scan timestamp is when the paper went through the scanner and a
            # harvest date is when the crawler first saw the file. Neither is
            # the letter's date, and the harvest "should never be considered
            # alone". Both are kept, because a rough date beats none, and both
            # are counted here so the gap is reported rather than implied.
            if digest:
                review_digests.add(digest)
        year = int(best[:4]) if best else None

        # The capture digest is the content address of the letter, and
        # also the thumbnail's filename. Identical letters captured many
        # times share one digest, so they share one rendering.
        #
        # WRITTEN WHETHER OR NOT THE PICTURE EXISTS YET. It used to be
        # blanked when the file was missing, which made every member file
        # depend on how far the renderer had got — so each rebuild changed
        # all 514 of them and each one had to be pushed to the item again,
        # at the five files a minute the item will accept. The renderer
        # produces a few hundred an hour, so that loop could never keep up
        # with itself.
        #
        # The page asks for the picture and shows the placeholder if it is
        # not there. Thumbnails are lazy, so a letter nobody scrolls to
        # costs nothing, and a thumbnail published to the repository shows
        # up without the member data being touched at all.
        if bool(digest) and (thumbs_dir / f"{digest}{SUFFIX}").exists():
            thumbed += 1

        # A company, nonprofit or association is a topic, not a recipient:
        # the letter is filed under each one, and only government officials
        # are shown as recipients (filed_orgs.py; Robin, 15 November 2026).
        companies, only_companies = filed_orgs.companies_for(recipient, year)
        shown = None if only_companies else recipient

        if digest and record.get("posted_later"):
            posted_later[digest] = record["posted_later"]
        topics_str, text_topics_str = topic_lists(
            record, subject, recipient, digest, caucus_letters, committee_letters,
            hand_topics, companies, text_topics.get(digest or "", []))
        by_member[bioguide].append([
            record["key"], record["timestamp"], kind, best,
            precision, shown, subject,
            # A caucus letter carries its caucus as a topic: by its address
            # (build_congress.py) or by speaking as the caucus (caucuses.py);
            # a letter on a committee's stationery carries the committee
            # (committees.py reads the letterhead); a letter to a reviewed
            # recipient carries that recipient's topics
            # (vocabulary/recipient-topics.csv: a letter to Chevron is about
            # Oil and gas whatever its file name says).
            topics_str,
            ",".join(record.get("cosigners") or []),
            digest,
            link_url(record),
            directions.get(digest or "", ""),
            excerpts.get(digest, "") if record.get("format") else "",
            "",
            ",".join(sorted(authors.get(digest or "", {}).get("cosigner", set()))),
            text_topics_str,
        ])

        recipient = shown
        if recipient:
            recipients[recipient] += 1
            per_member_recipients[bioguide][recipient] += 1
        if year:
            years[year] += 1
            per_member_years[bioguide][year] += 1
        kinds[kind] += 1
        precisions[precision or "none"] += 1
        if record.get("role"):
            roles[record["role"]] += 1

    # A searchable index of every letter's description, so search works from
    # a cold page load. Without it search could only see members the visitor
    # had already opened, which is to say it did not work.
    #
    # Compact by construction: member ids and recipients are interned, and a
    # result points at (member, row) rather than carrying the letter's URL,
    # which is the longest field. 93,000 letters come to about 4 MB, fetched
    # once on the first search rather than on page load.
    search_rows: list = []
    search_members: list[str] = []
    search_recipients: list[str] = []
    member_slot: dict[str, int] = {}
    recipient_slot: dict[str, int] = {}

    topic_counts: Counter = Counter()
    with_topics = 0
    cc_labels = committee_caucus_labels()
    committee_caucus_counts: Counter = Counter()
    for member_rows_ in by_member.values():
        for row in member_rows_:
            tags = [t for t in (row[COLUMNS.index("topics")] or "").split(",") if t]
            if tags:
                with_topics += 1
            topic_counts.update(tags)
            committee_caucus_counts.update(t for t in tags if t in cc_labels)

    # Rewritten in place, and stale files removed at the end rather than the
    # directory emptied at the start. The uploader reads this directory and
    # takes hours over it — the item rations how fast it will accept files — so
    # a build that begins by deleting everything fails outright the moment the
    # two overlap:
    #
    #   PermissionError: [WinError 32] ... being used by another process:
    #   payload/member/A000370.json
    #
    # Nothing is gained by emptying it first. A member who loses every letter
    # is caught below by name, and until then their old file is still the file
    # the page would have fetched anyway.
    out_member = args.payload / "member"
    out_member.mkdir(parents=True, exist_ok=True)
    before = {path.name for path in out_member.glob("*.json")}
    written: set[str] = set()

    # A letter addressed to a member is also listed on that member's page,
    # "As recipient" (Robin, 15 and 17 November 2026, #352, #175): a copy of
    # the row marked "received". Not counted as theirs, and not added to the
    # search index twice.
    D, G = COLUMNS.index("direction"), COLUMNS.index("digest")
    held = {b: {r[G] for r in rows_} for b, rows_ in by_member.items()}
    received = 0
    for poster, rows_ in list(by_member.items()):
        for row in list(rows_):
            if row[D] == "received" or not row[G]:
                continue
            label = hand_recipients.get(row[G]) or row[COLUMNS.index("recipient")] or ""
            for mid in to_members.get(label, []):
                if mid == poster or mid not in members or row[G] in held.setdefault(mid, set()):
                    continue
                copy = list(row)
                copy[D] = "received"
                by_member[mid].append(copy)
                held[mid].add(row[G])
                received += 1
    print(f"  {received:,} letters also listed under a member they were addressed to (#352)")

    # A letter whose signature block names a member who did not post it is
    # also listed on their page, "cosigned" (#41): a copy of the posting
    # member's row, marked apart from a letter they posted themselves and
    # carrying who did post it. Not counted as theirs, and not added to the
    # search index twice (the loop below skips every "cosigned" row, same as
    # "received").
    P, S = COLUMNS.index("poster"), COLUMNS.index("signers")
    cosigned = 0
    for poster, rows_ in list(by_member.items()):
        for row in list(rows_):
            if row[D] != "" or not row[G]:
                continue
            co = authors.get(row[G], {}).get("cosigner", set())
            if not co:
                continue
            for mid in co:
                if mid == poster or mid not in members or row[G] in held.setdefault(mid, set()):
                    continue
                copy = list(row)
                copy[D] = "cosigned"
                copy[P] = poster
                copy[S] = ",".join(sorted(co - {mid}))
                by_member[mid].append(copy)
                held[mid].add(row[G])
                cosigned += 1
    print(f"  {cosigned:,} letters also listed under a resolved cosigner who did not post them (#41)")

    index_members = []
    for bioguide, member in members.items():
        letters = by_member.get(bioguide, [])
        # Chronological, so a member page and the timeline agree without the
        # browser sorting thousands of rows.
        letters.sort(key=lambda row: (row[3] or "9999", row[0]))
        # The committees/caucuses this member wrote letters as (#2324): their
        # own written letters only (direction ""), same scope as the
        # "letters" count below -- not letters merely received, posted with
        # no member at either end, or cosigned from someone else's site.
        member_committees = Counter(
            t for row in letters if not row[D]
            for t in (row[COLUMNS.index("topics")] or "").split(",")
            if t in cc_labels)
        if letters:
            m_idx = member_slot.setdefault(bioguide, len(search_members))
            if m_idx == len(search_members):
                search_members.append(bioguide)
            for row_idx, row in enumerate(letters):
                if row[D] in ("received", "cosigned"):
                    continue
                subject = row[COLUMNS.index("subject")]
                recipient = row[COLUMNS.index("recipient")]
                if not subject and not recipient:
                    continue
                r_idx = -1
                if recipient:
                    r_idx = recipient_slot.setdefault(recipient,
                                                      len(search_recipients))
                    if r_idx == len(search_recipients):
                        search_recipients.append(recipient)
                year = int(row[COLUMNS.index("date")][:4])                     if row[COLUMNS.index("date")] else 0
                # 1 when the year is the letter's own, 0 when it is only the
                # date the Wayback Machine first saw the file. Sorting mixes
                # the two, and a capture year looks exact unless it is marked.
                exact = 0 if row[COLUMNS.index("precision")] == "captured-by" else 1
                topics = row[COLUMNS.index("topics")]
                search_rows.append([m_idx, r_idx, year, row_idx, subject or "",
                                    exact, topics])
            (out_member / f"{bioguide}.json").write_text(
                json.dumps(letters, ensure_ascii=False, separators=(",", ":")),
                encoding="utf-8")
            written.add(f"{bioguide}.json")

        member_years = per_member_years.get(bioguide, Counter())
        index_members.append({
            "id": bioguide,
            "name": member["name"],
            "last": member["last"],
            "chamber": member["chamber"],
            "state": member["state"],
            "district": member.get("district"),
            "party": member["party"],
            "since": member.get("since"),
            # Set only for a member who left during the Congress: the date
            # their last term ended. Absent means still sitting.
            **({"left": member["left"]} if member.get("left") else {}),
            # The year service ended, for a closed Congress's explorer
            # (build_congress.py); a sitting member has none and shows "present".
            **({"until": member["until"]} if member.get("until") else {}),
            "host": member["host"],
            # Into an href on the page: only an http(s) address, never javascript: or the like.
            "site": member["url"] if re.match(r"https?://", member.get("url") or "") else None,
            # The Wayback Machine's captures of the site during this Congress
            # (build_congress.py's wayback_record), shown for a member with no
            # letters so the page says the site was looked at.
            **({"wayback": member["wayback"]} if member.get("wayback") else {}),
            # Wikidata Q-id (build_congress.py's member_wikidata(), #1615).
            # roster_members() already attaches this to `member`; it was
            # missing from this dict entirely, so it never reached index.json
            # or app.js's wikidataLine(), despite PR #1674 claiming the
            # feature was done -- confirmed live, still absent, 6 December 2026.
            **({"wikidata": member["wikidata"]} if member.get("wikidata") else {}),
            # Post-Congress status chip (build_congress.py's
            # member_post_status(), #1785/#1786). Learn from #1615's own
            # trap (PR #1674): roster_members() attaching a field to
            # `member` is not enough on its own -- it has to be listed here
            # too, or it never reaches index.json or app.js's chip.
            **({"postStatus": member["postStatus"]} if member.get("postStatus") else {}),
            **({"postDetail": member["postDetail"]} if member.get("postDetail") else {}),
            **({"postSource": member["postSource"]} if member.get("postSource") else {}),
            # Letters written; letters to Congress posted here, and copies of
            # letters addressed to this member, are counted apart (#175).
            "letters": sum(1 for r in letters if not r[D]),
            **({"received": n} if (n := sum(1 for r in letters if r[D] in ("to", "received"))) else {}),
            **({"posted": n} if (n := sum(1 for r in letters if r[D] == "neither")) else {}),
            # Letters this member's resolved, service-date-verified signature
            # is in, posted by someone else (#41).
            **({"cosigned": n} if (n := sum(1 for r in letters if r[D] == "cosigned")) else {}),
            "span": ([min(member_years), max(member_years)]
                     if member_years else None),
            "top": [name for name, _ in
                    per_member_recipients.get(bioguide, Counter()).most_common(3)],
            # Committees/caucuses this member wrote letters as (#2324), most
            # letters first; app.js links each straight to the matching
            # ?topic= filter, the same data already used for topic chips.
            **({"committees": member_committees.most_common()} if member_committees else {}),
        })
    index_members.sort(key=lambda m: -m["letters"])

    # Members who had letters last build and have none now. Four left when the
    # announcement pages went, having published nothing else.
    for name in sorted(before - written):
        try:
            (out_member / name).unlink()
        except OSError as exc:  # noqa: PERF203 — a file someone else has open
            print(f"  could not remove stale {name}: {exc}", file=sys.stderr)

    index = {
        "built": date_type.today().isoformat(),
        # A cache key for the files this build also rewrote. The per-member
        # files live on an archive.org item behind a CDN and the page fetched
        # them by bare name, so after a rebuild the browser went on being
        # handed the previous copy: Chuck Grassley's first four letters had
        # thumbnails in the file the item was serving and none in the file the
        # page received. Seconds, not days — several builds can land in an
        # afternoon, and two of them did.
        "stamp": datetime.now().strftime("%Y%m%d%H%M%S"),
        "columns": COLUMNS,
        "letters": total,
        "members_with_letters": sum(1 for m in index_members if m["letters"]),
        "members_total": len(index_members),
        "years": {str(y): n for y, n in sorted(years.items())},
        "span": [min(years), max(years)] if years else None,
        "kinds": dict(kinds),
        "precisions": dict(precisions),
        "with_topics": with_topics,
        "topics": topic_counts.most_common(120),
        # Committees/caucuses with at least one letter this Congress (#1913),
        # for a dedicated search criterion -- alphabetical, since a dropdown
        # isn't read by popularity the way the topic pills are.
        "committees_caucuses": sorted(committee_caucus_counts.items()),
        "roles": dict(roles),
        # The page shows the top 200 but must not report that as the total:
        # there are thousands, most of them named once.
        "recipients": recipients.most_common(200),
        "recipients_total": len(recipients),
        # Letters that name a recipient at all. The about page used to derive
        # this by summing the 200 recipients it is shown, which is most of them
        # but not all, and it reported 36% where the real figure is 46%.
        "with_recipient": sum(recipients.values()),
        # Letters a visitor would actually see a picture for. Counted against
        # the rendered files, not against the digest column, which is now
        # written whether the picture exists or not.
        "thumbs": thumbed,
        # Where the browser fetches the bulk data from. Relative paths serve
        # a local checkout; --item rewrites both to an archive.org download
        # URL for the published page.
        "thumb_base": thumb_base,
        "data_base": data_base,
        "search_url": (base + "search.json") if args.item else "payload/search.json",
        # Offered on the empty search page. Each one was checked against the
        # index and returns real results; a suggestion that finds nothing is
        # worse than none.
        "suggestions": ["covid", "opioid", "wildfire", "student loans",
                        "immigration", "veterans", "medicare", "climate",
                        "broadband", "tariff", "census", "social security"],
        "members": index_members,
        # Letters joined by hand (vocabulary/letter-related.csv): digest ->
        # [label, title, url] notes the page shows under the letter.
        "related": related_notes(by_member, letter_text.related() + letter_text.shared_pairs()),
        # Letters dated before the posting member held the address: digest ->
        # the first capture that placed the posting (#239, #1284).
        "posted_later": posted_later,
    }
    # REFUSE TO SHRINK WITHOUT BEING TOLD TO. A build is normally an
    # improvement on the last one; a build that drops a tenth of the corpus is
    # usually a broken harvest being baked into the site. That happened once
    # already here - a contaminated cache produced 78,100 letters against
    # 93,123, and the next build_site run overwrote the published index with
    # it before anyone noticed.
    previous_path = args.out / "index.json"
    if previous_path.exists() and not args.force:
        try:
            previous = json.loads(previous_path.read_text(encoding="utf-8"))
        except Exception:  # noqa: BLE001
            previous = {}
        was = previous.get("letters", 0)
        if was and total < was * 0.9:
            raise SystemExit(
                "refusing to shrink: this build has "
                f"{total:,} letters against {was:,} already published "
                f"({(total - was) / was * 100:+.0f}%). "
                "If the harvest is genuinely smaller, pass --force. "
                "If it is not, fix the harvest before rebuilding.")

    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "index.json").write_text(
        json.dumps(index, ensure_ascii=False, separators=(",", ":")),
        encoding="utf-8")

    search_path = args.payload / "search.json"
    search_path.write_text(json.dumps(
        {"members": search_members, "recipients": search_recipients,
         "rows": search_rows,
         # Did-you-mean and "filed under" suggestions on the search page (#1449).
         "vocab": search_vocabulary(search_rows),
         "aka": member_names(m["id"] for m in index_members),
         # What "ice" or "ai" stands for, so those letters come first (#1448).
         "acronyms": search_acronyms(search_rows, search_recipients)},
        ensure_ascii=False, separators=(",", ":")),
        encoding="utf-8")
    print(f"  search.json   {search_path.stat().st_size / 1024 / 1024:>8,.1f} MB "
          f"across {len(search_rows):,} letters   (payload)", file=sys.stderr)

    size = (args.out / "index.json").stat().st_size
    per_member_bytes = sum(p.stat().st_size for p in out_member.glob("*.json"))
    print(f"  index.json      {size / 1024:>8,.0f} KB   (in the repo)",
          file=sys.stderr)
    thumb_bytes = sum(p.stat().st_size for p in thumbs_dir.glob(f"*{SUFFIX}"))         if thumbs_dir.exists() else 0
    print(f"  member/*.json   {per_member_bytes / 1024:>8,.0f} KB "
          f"across {len(list(out_member.glob('*.json')))} files   (payload)",
          file=sys.stderr)
    print(f"  thumbs/*{SUFFIX}  {thumb_bytes / 1024:>8,.0f} KB   (payload)",
          file=sys.stderr)
    print(f"  page fetches payload from: {data_base}", file=sys.stderr)
    if letterheads:
        print(f"  {from_letterhead:,} letters dated from their own letterhead "
              f"({len(letterheads):,} read)", file=sys.stderr)
    if needs_review:
        print(f"  {needs_review:,} postings ({needs_review / total:.1%}) across "
              f"{len(review_digests):,} documents have no date better than a scan "
              f"timestamp or a harvest, and need a reader (#191)", file=sys.stderr)
    if promoted:
        print(f"  {promoted:,} postings took a better date from a byte-identical "
              f"sibling ({len(sibling_dates):,} letters offered one)", file=sys.stderr)
    print(f"\n{total:,} letters, "
          f"{index['members_with_letters']:,} of {index['members_total']:,} "
          f"members, {index['span'][0] if index['span'] else '?'}"
          f"-{index['span'][1] if index['span'] else '?'}", file=sys.stderr)
    print(f"  recipients: {len(recipients):,}   "
          f"thumbnails: {index['thumbs']:,}", file=sys.stderr)


if __name__ == "__main__":
    main()
