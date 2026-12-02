#!/usr/bin/env python3
"""Resolve a letter's cosigners from its signature block to bioguide IDs (#41).

A letter signed by several members is today credited only to whichever
member's website posted it. This reads the signature block that follows the
closing ("Sincerely," "Respectfully,") -- a repeating "Name / role title"
pattern, e.g. "Gary C. Peters United States Senator Maria Cantwell United
States Senator" -- and resolves each signer's surname to a bioguide ID,
checking that member actually served in that chamber on the letter's date
(the same ``served_this_congress`` span ``address_holders.py`` already reads
from the rosters), not just that some member once had that surname.

    python3 build/resolve_cosigners.py              # counts, no write
    python3 build/resolve_cosigners.py --write       # write vocabulary/letter-authors.csv

Text comes from data/letter-text.jsonl first, then data/letter-ocr.jsonl for
whatever digest the text layer has no (or an unresolved) signature in --
recovering some of the accented-surname corruption of #122, since the OCR of
the same material is clean.

Known limits (see the issue and the PR/report, not repeated as code
comments throughout): OCR reads only the first 6 pages
(``ocr_letters.py --pages 6``), so a signature block on a long,
many-cosigner letter can fall outside what was captured; this script does
not change that, it only counts how many letters look affected.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
import unicodedata
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "build"))
import address_holders as ah  # noqa: E402
import letter_text  # noqa: E402

OUT = ROOT / "vocabulary" / "letter-authors.csv"
PARSED = [ROOT / "data" / "letters-parsed.jsonl",
          ROOT / "data" / "letters-119-departed-parsed.jsonl"]
PARSED_GLOB = "harvest/letters/letters-parsed-*.jsonl"
TEXT_SOURCES = [("text", ROOT / "data" / "letter-text.jsonl"),
                ("ocr", ROOT / "data" / "letter-ocr.jsonl")]

COLUMNS = ["digest", "bioguide", "role", "confidence", "evidence"]

# ------------------------------------------------------------- the signature

CLOSING = re.compile(
    r"\b(?:very\s+truly\s+yours|respectfully\s+submitted|respectfully\s+yours|"
    r"sincerely\s+yours|yours\s+sincerely|yours\s+truly|sincerely|respectfully)\b[,:.]?",
    re.I)

# A name: 2-4 capitalized words, allowing a middle initial ("Gary C. Peters").
_TOKEN = r"[A-Z][a-zA-ZÀ-ſ'’.-]*"
NAME = rf"(?:{_TOKEN}\s+){{1,3}}{_TOKEN}"

# Role phrases that close a signature line, and the chamber each implies.
# "Member of Congress" is used by both chambers in practice, so it is left
# ambiguous rather than assigned to the House.
ROLES: list[tuple[str, str | None]] = [
    (r"United\s+States\s+Senator", "Senate"),
    (r"U\.?\s*S\.?\s*Senator", "Senate"),
    (r"United\s+States\s+Representative", "House"),
    (r"U\.?\s*S\.?\s*Representative", "House"),
    (r"Representative\s+in\s+Congress", "House"),
    (r"Member\s+of\s+the\s+U\.?\s*S\.?\s*House\s+of\s+Representatives", "House"),
    (r"United\s+States\s+Congressman", "House"),
    (r"United\s+States\s+Congresswoman", "House"),
    (r"Member\s+of\s+Congress", None),
]
ROLE_PATTERN = re.compile("|".join(f"(?:{p})" for p, _ in ROLES), re.I)
SIGNER = re.compile(rf"({NAME})\s+({ROLE_PATTERN.pattern})", re.I)

# A name that is really the previous role phrase, caught again because role
# lines repeat with no signer between them ("... United States Senator Member
# of Congress ..." never happens, but "... United States Senator United
# States Senator" can when a name was missed) -- and words that are never a
# surname: role words themselves, and the credentials that follow a name
# ("John Smith, M.D.") rather than naming anyone.
ROLE_WORDS = {"united", "states", "senator", "senators", "representative",
              "representatives", "congress", "congressman", "congresswoman",
              "member", "house", "u", "s", "re", "of"}
CREDENTIALS = {"m.d", "md", "ph.d", "phd", "d.d.s", "dds", "ed.d", "edd",
               "j.d", "jd", "d.o", "do", "esq", "d.p.m", "dpm", "d.v.m", "dvm",
               "pharm.d", "pharmd", "r.n", "rn", "c.p.a", "cpa"}
SUFFIXES = {"jr", "sr", "ii", "iii", "iv"}
# A leading honorific read where a given name belongs (#41 hand-check: "Senator
# Bernard Sanders United States Senator" named its signer "Senator", not
# "Bernard"). Stripped from the front of a captured name before anything else
# is read from it.
HONORIFICS = {"senator", "sen", "representative", "rep", "congressman",
              "congresswoman", "dr", "mr", "mrs", "ms", "miss",
              "hon", "honorable", "the"}


def role_chamber(role_text: str) -> str | None:
    for pattern, chamber in ROLES:
        if re.fullmatch(pattern, role_text, re.I):
            return chamber
    return None


def fold(s: str) -> str:
    """An unaccented ASCII fold ("Sánchez" -> "Sanchez"), so a signature that
    lost its accents (OCR, or a hand-typed "sanchez") still meets a roster
    name that kept them (#124, #122)."""
    return "".join(c for c in unicodedata.normalize("NFKD", s)
                   if not unicodedata.combining(c))


def _compound_forms(rest: list[str]) -> list[str]:
    """Candidate surname strings from the words after a name's given name,
    longest (most specific) first: the full compound surname down to its
    last word alone -- so "Bonnie Watson Coleman" is matchable as "Watson
    Coleman" and as "Coleman" (#124: taking only the last word turned her
    into plain "Coleman" and Michelle Lujan Grisham into plain "Grisham").
    A candidate made only of role words ("United States Senator" with no
    name left) is dropped."""
    out = []
    for i in range(len(rest)):
        words = rest[i:]
        if all(w.lower() in ROLE_WORDS for w in words):
            continue
        out.append(" ".join(words))
    return out


def surname_forms(name: str) -> tuple[str, list[str]] | None:
    """(first name, candidate surnames longest-first) a matched signature
    name resolves to, or None when the "name" is credentials, a role phrase
    caught twice, or too short to trust. A leading honorific ("Senator
    Bernard Sanders") is stripped before the first remaining word is read as
    the given name."""
    words = [w for w in re.split(r"\s+", name.strip()) if w]
    while words and re.sub(r"[.,]", "", words[0]).lower() in HONORIFICS:
        words.pop(0)
    # Strip a trailing credential ("John Smith, M.D." -> "John Smith").
    while words and words[-1].strip(".,").lower() in CREDENTIALS:
        words.pop()
    while words and words[-1].strip(".,").lower() in SUFFIXES:
        words.pop()
    if len(words) < 2:
        return None
    first = re.sub(r"[^A-Za-zÀ-ſ'-]", "", words[0])
    rest = [re.sub(r"[^A-Za-zÀ-ſ'-]", "", w) for w in words[1:]]
    rest = [w for w in rest if w]
    if not first or not rest:
        return None
    forms = _compound_forms(rest)
    if not forms:
        return None
    return first, forms


def surname_of(name: str) -> tuple[str, str] | None:
    """(first name, surname) -- the single, last-word form of surname_forms(),
    kept for callers (and tests) that only want the plain surname."""
    got = surname_forms(name)
    if not got:
        return None
    first, forms = got
    return first, forms[-1]


def signers_in(text: str) -> list[tuple[list[str], str | None, str]]:
    """[(candidate surnames longest-first, chamber-or-None, first name)] read
    from the text's signature block, in the order they are signed. Only the
    block after the first closing is read, generously (4000 characters
    covers letters with a dozen signers)."""
    m = CLOSING.search(text or "")
    if not m:
        return []
    block = text[m.end():m.end() + 4000]
    out = []
    for sm in SIGNER.finditer(block):
        name, role = sm.group(1), sm.group(2)
        got = surname_forms(name)
        if got:
            first, forms = got
            out.append((forms, role_chamber(role), first))
    return out


# ------------------------------------------------------------------ rosters

def roster_index():
    """(congress, chamber, surname) -> {bioguide}; (congress, bioguide) ->
    (served_from, served_to, chamber). Built straight from the rosters, the
    same files and the same ``served_this_congress`` span address_holders.py
    reads -- so a resolved cosigner is checked against actual service, not
    just "someone with that surname was once in Congress".

    Indexed by every surname form a signature might use (#124): the full
    compound surname, each shorter suffix of it down to the last word alone,
    and an unaccented ASCII fold of each form -- so "Bonnie Watson Coleman"
    is found as "Watson Coleman" or "Coleman", and "Sánchez" is found as
    "sanchez" too."""
    surnames: dict[tuple[int, str, str], set[str]] = defaultdict(set)
    spans: dict[tuple[int, str], tuple[str, str, str]] = {}
    names: dict[str, str] = {}
    for n, r in ah.roster_rows():
        words = [w for w in re.sub(r"[^A-Za-zÀ-ſ'-]", " ", r["name"]).split()
                 if w.strip(".").lower() not in SUFFIXES]
        if len(words) < 2:
            continue
        a, b = ah.span(r["served_this_congress"])
        spans[(n, r["bioguide_id"])] = (a, b, r["chamber"])
        names[r["bioguide_id"]] = r["name"]
        for form in _compound_forms(words[1:]):
            surnames[(n, r["chamber"], form)].add(r["bioguide_id"])
            folded = fold(form)
            if folded != form:
                surnames[(n, r["chamber"], folded)].add(r["bioguide_id"])
    return surnames, spans, names


def congress_of(date: str) -> int | None:
    if not date or len(date) < 4 or not date[:4].isdigit():
        return None
    year = int(date[:4])
    if date[5:10] and date[5:10] < "01-03":
        year -= 1
    return (year - 1787) // 2 if year >= 1789 else None


def first_name_of(name: str) -> str:
    words = [w for w in re.sub(r"[^A-Za-z'-]", " ", name).split()]
    return words[0].lower() if words else ""


def given_name_matches(signer_first: str, full_name: str) -> bool:
    """Whether a signature's given name is consistent with a candidate's
    actual given name -- allowing for a dropped OCR leading character or two
    (#124: "amala" -> "Kamala"). True when no given name was read at all,
    since then there is nothing to check it against."""
    if not signer_first:
        return True
    actual = first_name_of(full_name)
    if not actual:
        return True
    if actual == signer_first:
        return True
    if len(signer_first) >= 3 and actual.endswith(signer_first) and len(actual) - len(signer_first) <= 2:
        return True
    return False


def resolve(surname, chamber: str | None, date: str, idx, signer_first: str = "") -> tuple[str, str] | None:
    """(bioguide, evidence) for one signer, or None when it cannot be
    resolved without ambiguity. ``surname`` is either a single surname string
    or a list of candidate forms, longest (most specific) first -- see
    ``surname_forms()``. Tries the chamber the role phrase implies (both,
    for "Member of Congress"), then the letter's Congress and the span each
    candidate actually served.

    The given-name check (when a given name was read at all) is applied
    unconditionally, however many candidates service and chamber narrowed
    things to -- including exactly one. Skipping it for a lone survivor was
    the #124/#41 bug: a lone "down to one candidate" is not evidence the
    given name matches, and must not be treated as if it were."""
    surnames, spans, names = idx
    n = congress_of(date)
    if n is None:
        return None
    chambers = [chamber] if chamber else ["Senate", "House"]
    forms = surname if isinstance(surname, list) else [surname]
    for form in forms:
        candidates: set[str] = set()
        for ch in chambers:
            candidates |= surnames.get((n, ch, form), set())
        if not candidates:
            continue  # this surname form isn't in the index at all; try a shorter one
        served = [bid for bid in candidates
                  if (span := spans.get((n, bid))) and span[0] <= date <= span[1]]
        if not served:
            continue
        if signer_first:
            matching = [bid for bid in served if given_name_matches(signer_first, names.get(bid, ""))]
            if not matching:
                # The given name rules out every candidate for this surname
                # form. Do not fall back to a shorter, less specific form
                # and guess from its surname pool instead (#124).
                return None
            served = matching
        if len(served) != 1:
            return None
        bid = served[0]
        return bid, f"surname {form!r}, {chamber or 'either chamber'}, served Congress {n} on {date}"
    return None


# --------------------------------------------------------------- the letters

def digest_info():
    """digest -> {"posters": {bioguide,...}, "date": the letter's best date}.

    The date used to bound chamber/service-span matching is the same,
    letterhead-promoted date build_site.py prefers (#126), not the raw
    ``date_best``/``date`` the parsed record carries. ``date_best`` was six
    years wrong on the letter that produced #124's Kamala Harris -> Andy
    Harris misattribution -- a date read straight from the file, pushing the
    true signer outside her term and a same-surname House member inside his.
    Order: a date written by hand (vocabulary/letter-dates.csv, the most
    certain), else the letterhead's own date (unless it postdates the file's
    first capture, which build_site.py also guards against), else the
    record's own date_best/date as before."""
    out: dict[str, dict] = {}
    seen_keys = set()
    hand_dates = letter_text.dates_by_hand()
    letterheads = letter_text.letterhead_by_digest()
    paths = [*PARSED, *sorted(ROOT.glob(PARSED_GLOB))]
    for path in paths:
        if not path.exists():
            continue
        with path.open(encoding="utf-8") as fh:
            for line in fh:
                try:
                    rec = json.loads(line)
                except ValueError:
                    continue
                if rec.get("key") in seen_keys:
                    continue
                seen_keys.add(rec.get("key"))
                d = rec.get("digest")
                if not d or not rec.get("bioguide"):
                    continue
                info = out.setdefault(d, {"posters": set(), "date": None})
                info["posters"].add(rec["bioguide"])
                raw_date = rec.get("date_best") or rec.get("date")
                hand = hand_dates.get(d)
                head = letterheads.get(d)
                captured = rec.get("first_seen") or ""
                if hand:
                    date = hand[0]
                elif head and (not captured or head <= captured):
                    date = head
                else:
                    date = raw_date
                if date and (info["date"] is None or date < info["date"]):
                    info["date"] = date
    return out


def texts_by_source():
    """source label -> {digest: text}, for TEXT_SOURCES in priority order."""
    out: dict[str, dict[str, str]] = {}
    for label, path in TEXT_SOURCES:
        by_digest: dict[str, str] = {}
        if path.exists():
            with path.open(encoding="utf-8-sig") as fh:
                for line in fh:
                    try:
                        r = json.loads(line)
                    except ValueError:
                        continue
                    d, t = r.get("digest"), r.get("text") or ""
                    if d and len(t) > len(by_digest.get(d, "")):
                        by_digest[d] = t
        out[label] = by_digest
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--write", action="store_true", help="write vocabulary/letter-authors.csv")
    ap.add_argument("--sample", type=int, default=15)
    args = ap.parse_args()

    idx = roster_index()
    info = digest_info()
    sources = texts_by_source()

    rows: list[list] = []
    digests_with_signature = 0
    digests_with_signer = 0
    ambiguous = 0
    ocr_rescues = 0
    possibly_page_limited = 0

    for digest, meta in info.items():
        posters = meta["posters"]
        date = meta["date"]
        if not date:
            for bid in posters:
                rows.append([digest, bid, "posted", "", "no date to check cosigners against"])
            continue

        signers: list[tuple[str, str | None]] = []
        used_source = ""
        for label in ("text", "ocr"):
            signers = signers_in(sources[label].get(digest, ""))
            if signers:
                used_source = label
                if label == "ocr":
                    ocr_rescues += 1
                break
        if signers:
            digests_with_signature += 1

        resolved: dict[str, str] = {}
        saw_unresolved = False
        for surname, chamber, first in signers:
            got = resolve(surname, chamber, date, idx, first.lower())
            if got:
                bid, evidence = got
                if bid not in posters:
                    resolved[bid] = f"[{used_source}] {evidence}"
            else:
                saw_unresolved = True

        if resolved:
            digests_with_signer += 1
        if saw_unresolved and not resolved:
            ambiguous += 1
        # No text layer, and the OCR (which only reads the first 6 pages,
        # ocr_letters.py --pages 6) reaches a closing but names no signer
        # after it -- on a long, many-cosigner letter, consistent with the
        # signature block falling past page 6 rather than with there being
        # no cosigners at all.
        ocr_text = sources["ocr"].get(digest, "")
        text_text = sources["text"].get(digest, "")
        if not signers and not text_text and ocr_text and CLOSING.search(ocr_text):
            possibly_page_limited += 1

        for bid in posters:
            rows.append([digest, bid, "posted", "", ""])
        for bid, evidence in resolved.items():
            rows.append([digest, bid, "cosigner", "high", evidence])

    print(f"{len(info):,} digests with a posting; "
          f"{digests_with_signature:,} with a parsed signature block; "
          f"{digests_with_signer:,} with at least one cosigner resolved beyond the poster(s); "
          f"{ambiguous:,} where a signer's surname matched but could not be narrowed to one member; "
          f"{ocr_rescues:,} resolved only from OCR after the text layer gave nothing; "
          f"{possibly_page_limited:,} OCR'd letters with a closing but no resolvable signer, "
          f"possibly because --pages 6 cut the signature block")
    cosigner_rows = [r for r in rows if r[2] == "cosigner"]
    print(f"{len(cosigner_rows):,} cosigner rows across {len({r[0] for r in cosigner_rows}):,} letters")
    import random
    random.seed(41)
    for r in random.sample(cosigner_rows, min(args.sample, len(cosigner_rows))):
        print(f"  {r[0]} -> {r[1]} ({r[4]})")

    if args.write:
        OUT.parent.mkdir(parents=True, exist_ok=True)
        with OUT.open("w", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh, lineterminator="\n")
            w.writerow(COLUMNS)
            w.writerows(rows)
        print(f"wrote {len(rows):,} rows to {OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
