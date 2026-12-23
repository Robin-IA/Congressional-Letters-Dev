# Mac-local caches, shared for the PC

Offloaded from the Mac on 23 December 2026 so the PC's reading sessions can
reuse already-fetched/OCR'd text instead of re-hitting Wayback. None of
these are the deliverable; they're resumable caches, same as everywhere
else in this project — kept out of the normal `.gitignore` exclusions
*for this one-time transfer* because re-fetching them costs real Wayback
calls, not just CPU.

- `data/ocr-committee-cache/*.jsonl` — OCR'd committee-letter text, one
  file per host, keyed by digest. Was at
  `~/ia/caches/congressional-member-letters/ocr-committee/` on the Mac
  (outside the repo entirely). Merge/copy into whichever local cache path
  `build/committee_letters_ocr.py` reads on the PC.
- `data/cdx-cache-committees-pc/` — raw per-host CDX answers for
  committee-site harvesting (same shape as the gitignored
  `data/cdx-cache-committees/`).
- `harvest/wayback/cache/` — raw CDX answers for the main member-site
  harvest (normally gitignored, rebuilt by `build/wayback_lookup.py`).
- `data/letter-ocr.jsonl.gz` — gzip of the Mac's `data/letter-ocr.jsonl`
  (225 MB uncompressed → 80 MB gzipped). `gunzip` to restore.
- `data/letter-text.jsonl.gz.part-aa` / `-ab` — the Mac's
  `data/letter-text.jsonl` (414 MB uncompressed → 145 MB gzipped, split
  into two parts to stay under GitHub's 100 MB per-file limit).
  Reassemble with:

  ```
  cat data/letter-text.jsonl.gz.part-aa data/letter-text.jsonl.gz.part-ab | gunzip > data/letter-text.jsonl
  ```
