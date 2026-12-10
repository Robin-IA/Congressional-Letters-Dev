#!/usr/bin/env python3
"""Synthesize a real PDF for each HTML-only committee letter (#23 follow-up).

    python3 build/committee_html_to_pdf.py
    python3 build/committee_html_to_pdf.py --dry-run

build/committee_letters_to_corpus.py (#1903) wired the filed, QA'd committee
letters (issue #23) into the explorer corpus. Of those, 36 have
"format": "html" -- a genuine HTML-only committee letter with no PDF behind
the capture at all (confirmed via qa/QA-analysis-html-letters.md's
"committee-site version" section). build/thumbs.py only rasterizes
application/pdf captures, so an HTML-only letter can never get a real
thumbnail from a Wayback fetch -- it shows as an excerpt card instead
(correct current behaviour, just not as nice).

This script closes that gap the way build/jackson_org_pdf.py already did for
a different one-off (#13) and #1330's 105th Congress HTML letters: fetch the
letter's own text, lay it out as a plain-text PDF with
jackson_org_pdf.wrap_pdf(), and write it to a local, generated directory --
NOT the corpus shard, NOT git (these PDFs are derived artifacts, same as
every other generated cache this project keeps outside git; see .gitignore).

The output is named by the ORIGINAL HTML capture's own digest (the CDX
digest already carried on the corpus record), not a hash of the synthesized
PDF bytes -- deliberately, so build/thumbs.py can find it by the same digest
every other lookup in this project already uses (vocabulary joins, dedup,
the explorer's own card), with no second digest namespace to keep in sync.
See thumbs.py's --synthetic-pdfs option and the "locally synthesized PDF"
branch of its one() function, added alongside this script.

Where the 36 records come from
-------------------------------
Reads harvest/letters/letters-parsed-committee.jsonl (the shard
committee_letters_to_corpus.py produces) when it exists. That file is a
local, untracked, generated cache -- a fresh worktree has none of the usual
corpus files it needs to decide what's already filed elsewhere, so in a
worktree this falls back to calling that module's own functions directly
(load_raw / filed_digests / authors_by_digest / existing_corpus_digests /
build_records) to get the same records in memory, without writing the
shard. This is exactly the fallback the module's own docstring describes as
safe: it only reads data/ and vocabulary/ files tracked in git.

Fetching
--------
Each HTML-format record's text is fetched live from the Wayback Machine
(https://web.archive.org/web/{timestamp}id_/{url}), the same pattern and
pacing (0.8-1.5s between requests) as build/committee_letters_fetch_adhoc.py,
including that script's gzip-Content-Encoding handling and its html_text()
tag-stripper (imported, not re-implemented).

Title and byline
-----------------
The title is read from vocabulary/letter-titles.csv's already-filed row for
that digest -- reused, never invented. A digest with no title row is skipped
and reported (it should not happen for an already-reviewed letter, but this
script does not file letters, so it does not guess one). The byline follows
jackson_org_pdf.py's convention (signer/entity -- host (archived by the
Wayback Machine, captured DATE). Source: URL), naming the committee host in
place of a signer's name, since a committee letter's PDF rendering here is
about provenance, not authorship -- authorship is already recorded in
vocabulary/letter-authors.csv and unaffected by this script.

Idempotent: a digest already in the output directory is skipped without
re-fetching or re-generating. Safe to re-run as the filed set grows.

Does NOT touch any vocabulary CSV, the corpus shard, or any published site.
Does NOT run automatically against the real 36 letters here -- see the PR
this script shipped in for what the coordinating session runs next.
"""
from __future__ import annotations

import argparse
import csv
import gzip
import json
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from committee_letters_fetch_adhoc import html_text  # noqa: E402
import committee_letters_to_corpus as corpus_adapter  # noqa: E402
from jackson_org_pdf import wrap_pdf  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]

CORPUS_SHARD = ROOT / "harvest" / "letters" / "letters-parsed-committee.jsonl"
TITLES_CSV = ROOT / "vocabulary" / "letter-titles.csv"
OUTPUT_DIR = ROOT / "harvest" / "letters" / "committee-html-pdfs"

UA = {"User-Agent": "ia-congressional-member-letters/0.1 "
                    "(committee HTML->PDF synthesis, #23)"}
GENERATOR = "build/committee_html_to_pdf.py (reportlab), #23"


def committee_corpus_records() -> list[dict]:
    """The committee-letters corpus shard's records, from the file if it
    exists (the normal case in the main checkout) or computed in memory from
    the same inputs otherwise (the normal case in a fresh worktree -- see
    the module docstring). Either way, these are the records
    committee_letters_to_corpus.py decided are filed and new."""
    if CORPUS_SHARD.exists():
        out = []
        with CORPUS_SHARD.open(encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if line:
                    out.append(json.loads(line))
        return out
    raw = corpus_adapter.load_raw()
    reviewed = corpus_adapter.filed_digests()
    authors = corpus_adapter.authors_by_digest()
    already = corpus_adapter.existing_corpus_digests()
    records, _stats = corpus_adapter.build_records(raw, reviewed, authors, already)
    return records


def titles_by_digest(path: Path = TITLES_CSV) -> dict[str, str]:
    out: dict[str, str] = {}
    if not path.exists():
        return out
    with path.open(encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            if row.get("digest") and row.get("title"):
                out[row["digest"]] = row["title"]
    return out


def html_only_records(records: list[dict]) -> list[dict]:
    return [r for r in records if r.get("format") == "html"]


def fetch_text(url: str, timestamp: str, pause: float = 1.2, timeout: int = 60) -> str:
    """The letter's extracted text, from its own Wayback capture.

    Same pattern as build/committee_letters_fetch_adhoc.py's fetch(): id_
    mode replays the capture's original bytes untouched, headers included,
    so a gzip-encoded capture needs decompressing by hand rather than relying
    on urllib (no Accept-Encoding was sent, so the server still gzips).
    """
    wb_url = f"https://web.archive.org/web/{timestamp}id_/{url}"
    req = urllib.request.Request(wb_url, headers=UA)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            blob = resp.read()
            if (resp.headers.get("Content-Encoding", "") or "").lower() == "gzip":
                try:
                    blob = gzip.decompress(blob)
                except Exception:  # noqa: BLE001
                    pass
    finally:
        if pause:
            time.sleep(pause)
    return html_text(blob)


def build_byline(host: str, timestamp: str, url: str) -> str:
    captured = (f"{timestamp[:4]}-{timestamp[4:6]}-{timestamp[6:8]}"
                if len(timestamp) >= 8 else timestamp)
    return (f"{host} (committee website, archived by the Wayback Machine, "
            f"captured {captured}). Source: {url}")


def plan_work(records: list[dict], titles: dict[str, str],
              out_dir: Path) -> tuple[list[tuple[dict, str]], list[str], int]:
    """Split the HTML-format records into: what to generate (record, title)
    pairs, which digests are filed but have no title row yet, and how many
    are already done. Factored out of main() so it can be exercised directly
    (no argparse, no filesystem writes) -- see tests/test_committee_html_to_pdf.py.
    """
    to_do: list[tuple[dict, str]] = []
    no_title: list[str] = []
    already_done = 0
    for rec in records:
        digest = rec.get("digest")
        if not digest:
            continue
        if (out_dir / f"{digest}.pdf").exists():
            already_done += 1
            continue
        title = titles.get(digest)
        if not title:
            no_title.append(digest)
            continue
        to_do.append((rec, title))
    return to_do, no_title, already_done


def generate_one(record: dict, title: str, out_dir: Path, pause: float) -> Path:
    digest = record["digest"]
    out_path = out_dir / f"{digest}.pdf"
    text = fetch_text(record["url"], record["timestamp"], pause=pause)
    byline = build_byline(record.get("host") or "", record["timestamp"], record["url"])
    out_dir.mkdir(parents=True, exist_ok=True)
    wrap_pdf(out_path, title, byline, text)
    return out_path


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out-dir", type=Path, default=OUTPUT_DIR,
                        help="where to write <digest>.pdf (default: "
                             f"{OUTPUT_DIR.relative_to(ROOT)})")
    parser.add_argument("--pause", type=float, default=1.2,
                        help="seconds to wait between Wayback fetches "
                             "(0.8-1.5s, matching the existing fetch scripts)")
    parser.add_argument("--dry-run", action="store_true",
                        help="report what would be generated; fetch nothing")
    args = parser.parse_args()

    records = html_only_records(committee_corpus_records())
    titles = titles_by_digest()

    print(f"{len(records):,} HTML-format committee letters in the corpus shard",
          file=sys.stderr)

    to_do, no_title, already_done = plan_work(records, titles, args.out_dir)

    print(f"  {already_done:,} already generated, skipping", file=sys.stderr)
    if no_title:
        print(f"  {len(no_title):,} filed HTML letter(s) with no "
              "vocabulary/letter-titles.csv row yet, skipping: "
              + ", ".join(no_title), file=sys.stderr)
    print(f"  {len(to_do):,} to generate", file=sys.stderr)

    if args.dry_run:
        print("--dry-run: not fetching or writing anything", file=sys.stderr)
        return

    made = 0
    for rec, title in to_do:
        digest = rec["digest"]
        try:
            out_path = generate_one(rec, title, args.out_dir, args.pause)
        except (urllib.error.URLError, OSError) as exc:
            print(f"  {digest}: FAILED ({exc})", file=sys.stderr)
            continue
        made += 1
        print(f"  {digest} -> {out_path.relative_to(ROOT)}", file=sys.stderr)

    print(f"\n{made:,} PDF(s) generated, {len(to_do) - made:,} failed",
          file=sys.stderr)


if __name__ == "__main__":
    main()
