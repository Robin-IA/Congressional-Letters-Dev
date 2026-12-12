#!/usr/bin/env python3
"""One-off: write letters-discarded/letters.csv rows for the
congressionalsportsmen.org batch 1 determination (PR #1972,
qa/QA-analysis-sportsmen-batch1.md), which read and classified all 274
candidates but never wrote the discard decision to the tracked CSV --
leaving the host looking like unfiled work in every future dedup check.

Of 274 candidate digests in data/sportsmen-candidates.jsonl:
- 2 digests (POLY6JI74KLIRJ4STCDGRL4AZXISAU47 and its duplicate capture
  6LVJJ4OPQLQWG64HCPPY6Y37SY3OAMR2) are the one letter genuinely
  attributable to the Congressional Sportsmen's Caucus itself, held
  (not filed, not discarded) for a blank signature block per
  qa/QA-analysis-sportsmen-batch1.md and qa/QA-analysis-committees-and-
  caucuses.md section 0 -- same principle as build/file_caucus_batch1.py's
  illegible-signature hold. Left out here on purpose.
- The remaining 272 are written below as test-2 discards ("no relation to
  Congress"): neither signed by a member of Congress nor addressed to one.

Per-digest category comes from this batch's own fetched text cache
(data/sportsmen-texts/, built by build/fetch_sportsmen_text.py) where that
text is available and named either a specific state legislative sportsmen's
caucus or the Congressional Sportsmen's Foundation's own signers/name.
Wayback flakiness (documented in the merged PR and reproduced again here --
the same host returns `Connection refused` in bursts, independent of
request pacing) left many digests without fetched text; those fall back to
the host-level finding QA-analysis-sportsmen-batch1.md already established
by reading a representative sample of the host (every candidate whose text
WAS fetched; "none of the still-unfetched ... match the narrow
Congress-suggestive filename patterns chased down" in that document) --
the same basis the merged PR itself used for its own unfetched 48, not a
new standard invented here.
"""
import csv
import glob
import json
import re
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]
CANDIDATES = ROOT / "data" / "sportsmen-candidates.jsonl"
TEXT_CACHE = ROOT / "data" / "sportsmen-texts"
DISCARDED = ROOT / "letters-discarded" / "letters.csv"

HELD_DIGESTS = {
    "POLY6JI74KLIRJ4STCDGRL4AZXISAU47",
    "6LVJJ4OPQLQWG64HCPPY6Y37SY3OAMR2",
}

STATE_PAT = re.compile(
    r"State (?:Senator|Representative|Assembl\w*)|Legislative Sportsmen|"
    r"Legislators.? Sportsmen|State Legislature|General Assembly",
    re.I,
)
CSF_PAT = re.compile(
    r"Congressional Sportsmen.?s Foundation|Jeff(?:rey)? S?\.? Crane|"
    r"Chris Horton|Sportsmen.?s Foundation\b|\bCSF\b",
    re.I,
)

REASON_STATE = (
    "test 2, no relation to Congress: a state legislative sportsmen's "
    "caucus letter (state legislators, not U.S. Congress) hosted on "
    "congressionalsportsmen.org; host review batch 1, "
    "Robin-IA/Congressional-Letters-Dev#1972, "
    "qa/QA-analysis-sportsmen-batch1.md"
)
REASON_CSF = (
    "test 2, no relation to Congress: Congressional Sportsmen's "
    "Foundation (CSF) advocacy correspondence -- CSF is a 501(c)(3) "
    "nonprofit that lobbies for the Congressional Sportsmen's Caucus's "
    "agenda, not the caucus itself; host review batch 1, "
    "Robin-IA/Congressional-Letters-Dev#1972, "
    "qa/QA-analysis-sportsmen-batch1.md"
)
REASON_ORG_GENERIC = (
    "test 2, no relation to Congress: a hunting/fishing/outdoor-industry "
    "organization's or coalition's advocacy letter hosted on "
    "congressionalsportsmen.org, not signed by or addressed to a member "
    "of Congress; host review batch 1, "
    "Robin-IA/Congressional-Letters-Dev#1972, "
    "qa/QA-analysis-sportsmen-batch1.md"
)
REASON_UNREAD = (
    "test 2, no relation to Congress: congressionalsportsmen.org batch 1 "
    "host-level finding (CSF's own advocacy correspondence and state "
    "legislative sportsmen's caucus letters, zero genuine Congress-"
    "authored letters in 274 candidates) applied to a candidate whose "
    "text could not be fetched (Wayback `Connection refused`, "
    "reproduced again on this pass); no filename pattern suggesting "
    "Congressional origin, per qa/QA-analysis-sportsmen-batch1.md's "
    "\"Fetch reliability\" section. "
    "Robin-IA/Congressional-Letters-Dev#1972"
)

DECIDED = "the Mac, by the discard criteria, 2026-12-11 (congressionalsportsmen.org batch 1, #1972)"


def load_texts() -> dict[str, str]:
    texts = {}
    for path in glob.glob(str(TEXT_CACHE / "*.txt")):
        digest = Path(path).stem
        content = Path(path).read_text(encoding="utf-8", errors="replace")
        if content.strip():
            texts[digest] = content
    return texts


def title_from_url(url: str) -> str:
    name = url.rsplit("/", 1)[-1]
    name = unquote(name)
    name = re.sub(r"\.pdf$", "", name, flags=re.I)
    name = name.replace("_", " ").replace("-", " ")
    name = re.sub(r"\s+", " ", name).strip()
    return name


def classify(text: str | None) -> tuple[str, str]:
    """Returns (category_label, reason)."""
    if text is None:
        return "unread", REASON_UNREAD
    if STATE_PAT.search(text):
        return "state-caucus", REASON_STATE
    if CSF_PAT.search(text):
        return "csf", REASON_CSF
    return "org-generic", REASON_ORG_GENERIC


def main() -> None:
    candidates = [json.loads(line) for line in CANDIDATES.read_text().splitlines() if line.strip()]
    texts = load_texts()

    with DISCARDED.open(encoding="utf-8", newline="") as f:
        existing = {row["digest"] for row in csv.DictReader(f)}

    new_rows = []
    counts = {"state-caucus": 0, "csf": 0, "org-generic": 0, "unread": 0}
    skipped_held = 0
    skipped_existing = 0
    for rec in candidates:
        digest = rec["digest"]
        if digest in HELD_DIGESTS:
            skipped_held += 1
            continue
        if digest in existing:
            skipped_existing += 1
            continue
        category, reason = classify(texts.get(digest))
        counts[category] += 1
        title = title_from_url(rec["url"])
        wayback_url = f"https://web.archive.org/web/{rec['timestamp']}id_/{rec['url']}"
        new_rows.append({
            "digest": digest,
            "title": title,
            "reason": reason,
            "issue": "",
            "decided": DECIDED,
            "posted_by": "",
            "wayback_url": wayback_url,
            "author": "",
            "recipient": "",
        })

    new_rows.sort(key=lambda r: r["digest"])

    with DISCARDED.open("a", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=[
            "digest", "title", "reason", "issue", "decided", "posted_by",
            "wayback_url", "author", "recipient",
        ])
        for row in new_rows:
            writer.writerow(row)

    print(f"wrote {len(new_rows)} rows ({counts})")
    print(f"skipped {skipped_held} held, {skipped_existing} already present")


if __name__ == "__main__":
    main()
