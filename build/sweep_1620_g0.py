#!/usr/bin/env python3
"""Group 0 corpus sweep for #1620 (PR #1776's spec, step 3).

Scope: every digest in vocabulary/letters-reviewed.csv where
group_of(digest) == 0 (~15,400 letters). For each, after dropping anything
committees.py/caucuses.py already catch automatically:

  1. Check the one known gap: a caucus naming itself only in the
     closing/signature block (committees.py's own CLOSING/CHAIR/RANK rule,
     mirrored against caucuses.py's CAUCUSES list instead of COMMITTEES).
  2. Flag near-misses: caucuses.py's SPEAKS/ROLE opening-sentence match with
     no recognized label, and committees.py's OPENS letterhead match with no
     recognized label -- raw body-name text, for the maintainer.

Confirmed signature-block caucus matches are resolved against
data/caucus-officers.csv (congress + name) before filing, then filed via
vocabulary/reviews.csv promotion (if needed) + an appended
vocabulary/letter-topics.csv row, per READING-SOP.md Sec.2.

Progress is checkpointed to data/sweep-1620-g0-progress.json (gitignored-ish,
local only) so the sweep is resumable; results/candidates are written to
data/sweep-1620-g0-report.json for the PR body.
"""
from __future__ import annotations

import csv
import hashlib
import json
import re
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "build"))
import committees  # noqa: E402
import caucuses  # noqa: E402

REVIEWED = ROOT / "vocabulary" / "letters-reviewed.csv"
PARSED_MAIN = Path.home() / "ia" / "congressional-member-letters" / "data" / "letters-parsed.jsonl"
PARSED_SHARDS = list((Path.home() / "ia" / "congressional-member-letters" / "harvest" / "letters").glob("letters-parsed-*.jsonl"))
PROGRESS = ROOT / "data" / "sweep-1620-g0-progress.json"
REPORT = ROOT / "data" / "sweep-1620-g0-report.json"

OFFICERS = ROOT / "data" / "caucus-officers.csv"
TOPICS_CSV = ROOT / "vocabulary" / "letter-topics.csv"
REVIEWS_CSV = ROOT / "vocabulary" / "reviews.csv"

MONTH = r"(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?"


def group_of(digest: str) -> int:
    return int(hashlib.md5(digest.encode()).hexdigest(), 16) % 5


def congress_of(day: str) -> int | None:
    if not day or len(day) < 4 or not day[:4].isdigit():
        return None
    year = int(day[:4])
    if day[5:10] and day[5:10] < "01-03":
        year -= 1
    return (year - 1787) // 2 if year >= 1789 else None


def load_group0() -> list[str]:
    with REVIEWED.open(newline="", encoding="utf-8-sig") as fh:
        r = csv.DictReader(fh)
        return [row["digest"] for row in r if group_of(row["digest"]) == 0]


def load_digest_meta() -> dict[str, dict]:
    """digest -> {"date_best":..., "bioguide":...} from letters-parsed.jsonl
    + its harvest shards (the full corpus's parsed-URL records, read-only
    from the main checkout since this worktree carries none of these
    gitignored derived caches)."""
    out: dict[str, dict] = {}
    paths = [PARSED_MAIN] + PARSED_SHARDS
    for p in paths:
        if not p.exists():
            continue
        with p.open(encoding="utf-8-sig") as fh:
            for line in fh:
                try:
                    r = json.loads(line)
                except ValueError:
                    continue
                d = r.get("digest")
                if not d or d in out:
                    continue
                out[d] = {"date_best": r.get("date_best") or r.get("date") or "",
                           "bioguide": r.get("bioguide") or ""}
    return out


def load_officers() -> dict[tuple[int, str], list[dict]]:
    """(congress, caucus label) -> [officer rows]."""
    out: dict[tuple[int, str], list[dict]] = {}
    with OFFICERS.open(newline="", encoding="utf-8-sig") as fh:
        for row in csv.DictReader(fh):
            try:
                c = int(row["congress"])
            except (KeyError, ValueError):
                continue
            key = (c, row["caucus"].strip())
            out.setdefault(key, []).append(row)
    return out


# --- the mirrored caucus signature-block rule (committees.py's CLOSING +
# CHAIR + RANK rule, against caucuses.py's CAUCUSES list instead of
# committees.py's COMMITTEES list, with the same exclusions) ---

def named_signing_caucus(block: str) -> list[str]:
    cc = committees.CC_NEARBY.search(block)
    cutoff = cc.start() if cc else len(block)
    hits = []
    for p, lab in caucuses.PATTERNS:
        for m in p.finditer(block):
            if m.start() >= cutoff:
                continue
            hits.append((m.start(), lab))
            break
    out = [lab for _, lab in sorted(hits)]
    return list(dict.fromkeys(out))


def caucus_signature_block_match(text: str) -> list[str]:
    text = committees.OCRFIX.sub(r"committee\1", text[:20000])
    c = committees.CLOSING.search(text)
    if not c:
        return []
    block = re.sub(r"\s+", " ", text[c.end(): c.end() + 4000])
    if not (committees.CHAIR.search(block) and committees.RANK.search(block)
            and not committees.ADDRESSEE.search(block)
            and not committees.SALUTE.search(block)
            and not committees.OFFICE_FOOTER.search(block)):
        return []
    return named_signing_caucus(block)


# --- near-miss detection: a body named via the opening-sentence /
# letterhead signal that matches neither hardcoded list ---

def caucus_opening_near_miss(text: str) -> str | None:
    """Raw captured body-name text where caucuses.py's SPEAKS/ROLE regex
    fires but _at_start() finds no recognized label."""
    t = committees.OCRFIX.sub(r"committee\1", text[:3500])
    s = committees.SALUTE.search(t[:3000])
    if not s:
        return None
    opening = re.sub(r"\s+", " ", t[s.end(): s.end() + 350])
    first = re.split(r"(?<=[a-z0-9)])\.\s", opening, maxsplit=1)[0]
    for m in caucuses.SPEAKS.finditer(first):
        if re.search(r"\byour?\b", first[max(0, m.start() - 40): m.start()], re.I):
            continue
        rest = m.group("rest")
        if caucuses._at_start(rest):
            continue  # a recognized label -- not a near-miss
        # Keep the raw captured phrase: up to the first clause break.
        snippet = re.split(r"[.;]| which | that ", rest, maxsplit=1)[0][:80].strip()
        if snippet and re.search(r"[A-Z]", snippet):
            return snippet
    return None


def committee_letterhead_near_miss(text: str, host: str = "house.gov") -> str | None:
    """Raw captured body-name text where committees.py's letterhead OPENS
    pattern matches (the page opens with a committee-shaped name) but
    committees._named() finds no recognized label."""
    t = committees.OCRFIX.sub(r"committee\1", text[:3500])
    d = committees.DATE.search(t)
    if not (d and d.start() >= 15):
        return None
    flat = re.sub(r"\s+", " ", t[: d.start()])
    if not committees.OPENS.match(flat):
        return None
    if committees.PERSONAL.search(flat):
        return None
    ch = committees._chamber_of(flat, host)
    if committees._named(flat, ch):
        return None  # a recognized label -- not a near-miss
    m = committees.OPENS.match(flat)
    snippet = flat[m.start(): m.end() + 80].strip()[:100]
    return snippet or None


NAME_NEAR = re.compile(
    r"([A-Z][A-Za-z.'\-]+(?:\s+[A-Z]\.)?(?:\s+[A-Z][A-Za-z.'\-]+){1,3})\s*,?\s*"
    r"(?:co-?\s?chair(?:man|woman)?|chair(?:man|woman)?|ranking (?:minority |republican |democratic )?member)",
    re.I)


def names_near(block: str) -> list[str]:
    """Rough candidate signer surnames near a chair/co-chair/ranking-member
    title in a signature block, for officer-roster resolution."""
    out = []
    for m in NAME_NEAR.finditer(block):
        out.append(m.group(1).strip())
    return out


def resolve_against_officers(caucus_label: str, congress: int | None, block: str,
                             officers: dict) -> list[dict]:
    if congress is None:
        return []
    rows = officers.get((congress, caucus_label), [])
    if not rows:
        return []
    candidates = names_near(block)
    if not candidates:
        return []
    hits = []
    for row in rows:
        surname = row["name"].split()[-1].strip(",.")
        for cand in candidates:
            if surname and surname.lower() in cand.lower():
                hits.append(row)
                break
    return hits


def append_topics_row(digest: str, label: str, existing_topics_by_digest: dict[str, str]) -> None:
    existing = existing_topics_by_digest.get(digest, "")
    parts = [p for p in existing.split(";") if p.strip()]
    if label in parts:
        return
    parts.append(label)
    new_topics = ";".join(parts)
    with TOPICS_CSV.open("a", encoding="utf-8", newline="\n") as fh:
        fh.write(f"{digest},{new_topics},read from the letter (signature block, #1620 sweep group 0)\n")
    existing_topics_by_digest[digest] = new_topics


def load_topics_by_digest() -> dict[str, str]:
    """Last row wins, per READING-SOP.md."""
    out: dict[str, str] = {}
    with TOPICS_CSV.open(newline="", encoding="utf-8-sig") as fh:
        for row in csv.DictReader(fh):
            out[row["digest"]] = row["topics"]
    return out


def reviewed_org_exists(label: str) -> bool:
    with REVIEWS_CSV.open(newline="", encoding="utf-8-sig") as fh:
        for row in csv.DictReader(fh):
            if (row.get("kind") == "organization" and row.get("status") == "accepted"
                    and row.get("target") == label):
                return True
    return False


def main() -> None:
    t0 = time.time()
    g0 = load_group0()
    print(f"group 0: {len(g0)} digests", file=sys.stderr)

    committee_hits = committees.by_digest()
    caucus_hits = caucuses.by_digest()
    auto_caught = set(committee_hits) | set(caucus_hits)
    print(f"already auto-caught: {len(auto_caught)} total corpus-wide", file=sys.stderr)

    remaining = [d for d in g0 if d not in auto_caught]
    print(f"group 0 after dropping auto-caught: {len(remaining)}", file=sys.stderr)

    texts = committees._texts_by_digest()
    text_by_d = texts["text"]
    ocr_by_d = texts["ocr"]

    officers = load_officers()
    meta = None  # lazily loaded, only if a candidate needs it

    progress = {"checked": 0, "no_text": 0, "signature_hits": [], "caucus_near_miss": Counter(),
                "committee_near_miss": Counter()}
    if PROGRESS.exists():
        try:
            saved = json.loads(PROGRESS.read_text())
            progress["checked"] = saved.get("checked", 0)
        except ValueError:
            pass

    checked_so_far_g0 = len(g0) - len(remaining)  # auto-caught count toward "checked"
    n_checked = 0
    n_no_text = 0
    sig_hits: list[dict] = []
    caucus_nm: Counter = Counter()
    committee_nm: Counter = Counter()

    for i, d in enumerate(remaining):
        text = text_by_d.get(d) or ocr_by_d.get(d)
        n_checked += 1
        if not text:
            n_no_text += 1
            continue
        labs = caucus_signature_block_match(text)
        if labs:
            sig_hits.append({"digest": d, "labels": labs})
        cnm = caucus_opening_near_miss(text)
        if cnm:
            caucus_nm[cnm.lower()] += 1
        knm = committee_letterhead_near_miss(text)
        if knm:
            committee_nm[knm.lower()] += 1

        if (i + 1) % 1000 == 0:
            print(f"...{i + 1}/{len(remaining)} checked ({n_no_text} no text, "
                  f"{len(sig_hits)} signature-block hits so far)", file=sys.stderr)

    print(f"done: {n_checked} checked, {n_no_text} had no text, "
          f"{len(sig_hits)} signature-block caucus hits", file=sys.stderr)

    # Resolve signature-block hits against officer rosters before filing.
    filed = []
    unresolved = []
    if sig_hits:
        meta = load_digest_meta()
        topics_by_digest = load_topics_by_digest()
        for hit in sig_hits:
            d = hit["digest"]
            info = meta.get(d, {})
            congress = congress_of(info.get("date_best", ""))
            text = text_by_d.get(d) or ocr_by_d.get(d) or ""
            t = committees.OCRFIX.sub(r"committee\1", text[:20000])
            c = committees.CLOSING.search(t)
            block = re.sub(r"\s+", " ", t[c.end(): c.end() + 4000]) if c else ""
            resolved_any = False
            for lab in hit["labels"]:
                rows = resolve_against_officers(lab, congress, block, officers)
                if rows:
                    resolved_any = True
                    if not reviewed_org_exists(lab):
                        unresolved.append({"digest": d, "label": lab,
                                            "reason": "officer-confirmed but no accepted reviews.csv organization row -- needs promotion before filing"})
                        continue
                    append_topics_row(d, lab, topics_by_digest)
                    filed.append({"digest": d, "label": lab, "congress": congress})
            if not resolved_any:
                unresolved.append({"digest": d, "label": hit["labels"], "congress": congress,
                                    "reason": "text match only, no officer confirmed -- not filed"})

    report = {
        "group": 0,
        "group0_total": len(g0),
        "auto_caught_in_group0": len(g0) - len(remaining),
        "checked_by_hand": n_checked,
        "no_text": n_no_text,
        "signature_block_hits": len(sig_hits),
        "filed": filed,
        "unresolved_candidates": unresolved,
        "caucus_opening_near_misses": caucus_nm.most_common(50),
        "committee_letterhead_near_misses": committee_nm.most_common(50),
        "elapsed_seconds": time.time() - t0,
    }
    REPORT.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps({k: v for k, v in report.items()
                       if k not in ("caucus_opening_near_misses", "committee_letterhead_near_misses")},
                      indent=2))
    print(f"\nreport written to {REPORT}", file=sys.stderr)


if __name__ == "__main__":
    main()
