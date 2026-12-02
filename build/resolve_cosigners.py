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
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "build"))
import address_holders as ah  # noqa: E402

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
              "member", "house", "u", "s", "re"}
CREDENTIALS = {"m.d", "md", "ph.d", "phd", "d.d.s", "dds", "ed.d", "edd",
               "j.d", "jd", "d.o", "do", "esq", "d.p.m", "dpm", "d.v.m", "dvm",
               "pharm.d", "pharmd", "r.n", "rn", "c.p.a", "cpa"}
SUFFIXES = {"jr", "sr", "ii", "iii", "iv"}


def role_chamber(role_text: str) -> str | None:
    for pattern, chamber in ROLES:
        if re.fullmatch(pattern, role_text, re.I):
            return chamber
    return None


def surname_of(name: str) -> tuple[str, str] | None:
    """(first name, surname) a matched signature name resolves to, or None
    when the "name" is credentials, a role phrase caught twice, or too short
    to trust."""
    words = [w for w in re.split(r"\s+", name.strip()) if w]
    # Strip a trailing credential ("John Smith, M.D." -> "John Smith").
    while words and words[-1].strip(".,").lower() in CREDENTIALS:
        words.pop()
    while words and words[-1].strip(".,").lower() in SUFFIXES:
        words.pop()
    if len(words) < 2:
        return None
    surname = re.sub(r"[^A-Za-zÀ-ſ'-]", "", words[-1])
    first = re.sub(r"[^A-Za-zÀ-ſ'-]", "", words[0])
    if not surname or surname.lower() in ROLE_WORDS:
        return None
    return first, surname


def signers_in(text: str) -> list[tuple[str, str | None, str]]:
    """[(surname, chamber-or-None, first name)] read from the text's
    signature block, in the order they are signed. Only the block after the
    first closing is read, generously (4000 characters covers letters with a
    dozen signers)."""
    m = CLOSING.search(text or "")
    if not m:
        return []
    block = text[m.end():m.end() + 4000]
    out = []
    for sm in SIGNER.finditer(block):
        name, role = sm.group(1), sm.group(2)
        got = surname_of(name)
        if got:
            first, surname = got
            out.append((surname, role_chamber(role), first))
    return out


# ------------------------------------------------------------------ rosters

def roster_index():
    """(congress, chamber, surname) -> {bioguide}; (congress, bioguide) ->
    (served_from, served_to, chamber). Built straight from the rosters, the
    same files and the same ``served_this_congress`` span address_holders.py
    reads -- so a resolved cosigner is checked against actual service, not
    just "someone with that surname was once in Congress"."""
    surnames: dict[tuple[int, str, str], set[str]] = defaultdict(set)
    spans: dict[tuple[int, str], tuple[str, str, str]] = {}
    names: dict[str, str] = {}
    for n, r in ah.roster_rows():
        words = [w for w in re.sub(r"[^A-Za-zÀ-ſ'-]", " ", r["name"]).split()
                 if w.strip(".").lower() not in SUFFIXES]
        if not words:
            continue
        surname = words[-1]
        surnames[(n, r["chamber"], surname)].add(r["bioguide_id"])
        a, b = ah.span(r["served_this_congress"])
        spans[(n, r["bioguide_id"])] = (a, b, r["chamber"])
        names[r["bioguide_id"]] = r["name"]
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


def resolve(surname: str, chamber: str | None, date: str, idx, signer_first: str = "") -> tuple[str, str] | None:
    """(bioguide, evidence) for one signer, or None when it cannot be
    resolved without ambiguity. Tries the chamber the role phrase implies
    (both, for "Member of Congress"), then the letter's Congress and the
    span each candidate actually served."""
    surnames, spans, names = idx
    n = congress_of(date)
    if n is None:
        return None
    chambers = [chamber] if chamber else ["Senate", "House"]
    candidates: set[str] = set()
    for ch in chambers:
        candidates |= surnames.get((n, ch, surname), set())
    if not candidates:
        return None
    served = []
    for bid in candidates:
        span = spans.get((n, bid))
        if span and span[0] <= date <= span[1]:
            served.append(bid)
    if not served:
        return None
    if len(served) > 1 and signer_first:
        narrowed = [bid for bid in served if first_name_of(names.get(bid, "")) == signer_first]
        if len(narrowed) == 1:
            served = narrowed
    if len(served) != 1:
        return None
    bid = served[0]
    return bid, f"surname {surname!r}, {chamber or 'either chamber'}, served Congress {n} on {date}"


# --------------------------------------------------------------- the letters

def digest_info():
    """digest -> {"posters": {bioguide,...}, "date": the letter's best date}."""
    out: dict[str, dict] = {}
    seen_keys = set()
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
                date = rec.get("date_best") or rec.get("date")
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
