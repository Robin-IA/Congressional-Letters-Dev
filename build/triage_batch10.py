#!/usr/bin/env python3
"""Triage appropriations.senate.gov fetched text (batch 10, #23) against
classify_all() and letters-reviewed.csv, same discipline as prior batches.
Reads whatever has landed in /tmp/batch10-fetch/part1.jsonl so far (partial
runs are fine -- the fetch flushes each result as it goes).

Writes /tmp/batch10-fetch/candidates.jsonl: one line per true unfiled
in-scope match (best text per digest, classify_all() hits, url/key), for
manual QA. Also prints out-of-scope / already-reviewed counts for a
sanity check of scope.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "build"))
import committees  # noqa: E402

FETCHES = [Path("/tmp/batch10-fetch/part1.jsonl"), Path("/tmp/batch10-fetch/part2.jsonl")]
OUT = Path("/tmp/batch10-fetch/candidates.jsonl")

PRESS = re.compile(r"for immediate release|contact:\s*\n|press release", re.I)
DISCLOSURE_URL = re.compile(r"/disclosures/", re.I)

# A second formulaic, out-of-scope genre on this host, same category as the
# financial-disclosure certifications: every senator who requests
# congressionally directed spending ("earmarks") must certify, in a short
# boilerplate letter to their subcommittee's chair and ranking member, that
# they have no pecuniary interest in the items requested (Senate Rule
# XLIV para. 9). These are individual members' own routine compliance
# filings addressed TO committee/subcommittee leadership, not letters the
# committee authored -- out of scope under the same "letters Congress/
# committees send, not mail they receive" rule batch 9 applied (see
# build/file_batch9.py's HELD entry). Served from .../imo/media/doc/cdsletters/
# and all share this certification language, which is also how they are
# caught here (the URL path is the more robust signal; a PDF-extraction
# kerning artifact in several of these -- "S incerely," with a stray space --
# breaks committees.CLOSING's "sincerely" anchor, which would otherwise have
# let SIG_TITLE below false-match the addressee block's chair/ranking-member
# titles instead of finding no real signature title at all).
CDS_CERT = re.compile(r"pecuniary interest|congressionally directed spending", re.I)
CDS_CERT_URL = re.compile(r"/cdsletters/", re.I)

# Senate Appropriations-specific gap in committees.py's classify_all(): the
# Senate Committee on Appropriations titles its ranking minority member
# "Vice Chair"/"Vice Chairman", not "Ranking Member" (a committee-specific
# convention; e.g. Patrick Leahy and Patty Murray both signed as "Vice
# Chair[man], [Senate] Committee on Appropriations"). classify_all()'s
# signature-block rule requires a CHAIR word *and* a RANK word
# ("ranking ... member") together, so it never fires for an Appropriations
# letter signed solely by the Chair or solely by the Vice Chair (the common
# case on this host, including joint letters where a House co-signer is a
# genuine "Ranking Member" but the Senate co-signer is titled "Vice Chair").
# Rather than change the shared module (used across every batch, and not
# measurable within this batch's time budget), this is a narrow, host-scoped
# supplemental detector: the signer's title ("Chair"/"Chairman"/"Chairwoman"/
# "Vice Chair[man]"/"Ranking Member") immediately followed by "Committee on
# Appropriations" in the signature block (found via committees.CLOSING, the
# same "Sincerely,"/"Respectfully," anchor classify_all() itself uses) is
# strong positive evidence of outgoing committee authorship -- it is where
# a signer states their own title, not where an addressee or citation is
# named, so it does not also credit the many incoming replies addressed
# "Dear Chair Murray:"/"Dear Madam Chair:" that this host also serves.
SIG_TITLE = re.compile(
    r"\b(chair(?:man|woman)?|vice\s+chair(?:man)?|ranking\s+(?:minority\s+|republican\s+|democratic\s+)?member)\b"
    r"[^.\n]{0,100}?(?:senate\s+|house\s+)?committee\s+on\s+appropriations",
    re.I)


def sig_title_hit(text: str) -> str:
    """'' or the matched title phrase, searched only in the signature block
    (after the letter's closing valediction; the whole text if none is
    found -- a short letter's signature sometimes has no "Sincerely,")."""
    c = committees.CLOSING.search(text)
    block = text[c.end():] if c else text
    m = SIG_TITLE.search(block)
    return m.group(0) if m else ""


def reviewed_digests() -> set[str]:
    out = set()
    with open(ROOT / "vocabulary" / "letters-reviewed.csv", encoding="utf-8") as f:
        next(f)
        for line in f:
            d = line.split(",", 1)[0]
            if d:
                out.add(d)
    return out


def main():
    reviewed = reviewed_digests()
    by_digest = {}
    for fetch_path in FETCHES:
        if not fetch_path.exists():
            continue
        with open(fetch_path, encoding="utf-8") as f:
            for line in f:
                try:
                    r = json.loads(line)
                except ValueError:
                    continue
                d = r.get("digest")
                if not d:
                    continue
                t = r.get("text") or ""
                cur = by_digest.get(d)
                if cur is None or len(t) > len(cur.get("text") or ""):
                    by_digest[d] = r

    counts = {"total_fetched": len(by_digest), "already_reviewed": 0,
              "empty_or_short": 0, "disclosure_url": 0, "cds_cert": 0,
              "press_release": 0, "no_committee_match": 0, "candidate": 0}
    candidates = []
    for d, r in by_digest.items():
        if d in reviewed:
            counts["already_reviewed"] += 1
            continue
        url = r.get("url", "")
        text = r.get("text") or ""
        if DISCLOSURE_URL.search(url):
            counts["disclosure_url"] += 1
            continue
        if CDS_CERT_URL.search(url) or CDS_CERT.search(text[:800]):
            counts["cds_cert"] += 1
            continue
        if len(text) < 50:
            counts["empty_or_short"] += 1
            continue
        if PRESS.search(text[:400]):
            counts["press_release"] += 1
            continue
        hits = committees.classify_all(text, host="senate.gov")
        sig = sig_title_hit(text)
        if not hits and not sig:
            counts["no_committee_match"] += 1
            continue
        counts["candidate"] += 1
        candidates.append({
            "digest": d, "url": url, "key": r.get("key", ""),
            "chars": len(text), "hits": hits, "sig_title": sig,
            "text": text[:4000], "text_tail": text[-1500:],
        })

    with open(OUT, "w", encoding="utf-8") as f:
        for c in candidates:
            f.write(json.dumps(c) + "\n")

    print(json.dumps(counts, indent=2), file=sys.stderr)
    print(f"wrote {len(candidates)} candidates to {OUT}", file=sys.stderr)


if __name__ == "__main__":
    main()
