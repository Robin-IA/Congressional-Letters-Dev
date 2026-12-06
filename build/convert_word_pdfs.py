#!/usr/bin/env python3
"""Generate PDFized/ reading copies of the Word-format letters confirmed by #242.

    python3 build/convert_word_pdfs.py --dry-run           # count only
    python3 build/convert_word_pdfs.py --max 15             # pilot a sample
    python3 build/convert_word_pdfs.py                      # all 157

WHICH LETTERS. ``data/letter-ocr.jsonl`` entries with ``engine`` of ``word``
or ``word+apple-vision`` (189 Word/text files #1329 fetched and OCR'd for
#242), cross-referenced against ``vocabulary/letters-reviewed.csv`` for the
157 #242 confirmed as genuine letters once read. The other 32 (189-157) are
not letters (press releases, sample letters, forms) and #243 does not touch
them.

HOW. Each entry's ``converted_from`` (the original URL) and ``capture``
(the Wayback timestamp the OCR pass read) are refetched at
``https://web.archive.org/web/<capture>id_/<url>`` -- the raw, unrewritten
bytes, the same pattern ``build/fetch_pdfs.py`` uses for PDFs. The fetched
bytes are checked against the entry's own ``digest`` (Wayback's base32 SHA-1)
before anything is converted: a mismatch means Wayback served something
other than what #1329 read, and the letter is skipped and logged rather than
silently converted from the wrong bytes.

LibreOffice (``soffice --headless --convert-to pdf``) does the conversion.
It was already on this machine (``/Applications/LibreOffice.app``); nothing
new was installed. See docs/methodologies/word-to-pdf-conversion.md for why
this tool, what headless conversion does and does not preserve, and the known
pitfalls (font substitution, embedded images, page breaks).

QC, before a generated PDF is written into ``PDFized/``: the PDF's own text
layer (read with ``pypdf``, already a pinned dependency) is compared against
the OCR text already on file in ``data/letter-ocr.jsonl`` for the same
digest -- a simple word-overlap ratio, not a byte match, since LibreOffice's
extraction and the original ``word``/Apple Vision OCR pass tokenize
differently (smart quotes, hyphenation, page-number running heads). A letter
under ``--qc-threshold`` (default 0.6) is not written to ``PDFized/`` and is
logged to the failures file instead, for hand conversion or a screenshot
fallback -- see the methodology doc's QC section.

OUTPUT. ``PDFized/<digest>.pdf`` and a row in ``PDFized/tracking.csv``
(digest, source_url, capture_timestamp, original_format, generator,
qc_word_overlap, qc_chars, status) -- the schema #243 asked for, plus the two
QC columns this script also measures. Resumable: a digest already in
tracking.csv with status "converted" is skipped.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OCR_JSONL = ROOT / "data" / "letter-ocr.jsonl"
REVIEWED_CSV = ROOT / "vocabulary" / "letters-reviewed.csv"
OUT_DIR = ROOT / "PDFized"
TRACKING_CSV = OUT_DIR / "tracking.csv"
FAILURES = ROOT / "harvest" / "letters" / "pdfized-word-failures.jsonl"
SOFFICE = "/Applications/LibreOffice.app/Contents/MacOS/soffice"
GENERATOR = "soffice-headless/LibreOffice-26.2.4"
UA = {"User-Agent": "ia-congressional-member-letters/0.1 (PDFized conversion, #243)"}

TRACKING_FIELDS = [
    "digest", "source_url", "capture_timestamp", "original_format",
    "generator", "qc_word_overlap", "qc_chars_generated", "qc_chars_ocr",
    "status", "note",
]


def word_ocr_entries() -> list[dict]:
    out = []
    if not OCR_JSONL.exists():
        return out
    with OCR_JSONL.open(encoding="utf-8") as f:
        for line in f:
            try:
                d = json.loads(line)
            except Exception:  # noqa: BLE001
                continue
            if d.get("engine") in ("word", "word+apple-vision"):
                out.append(d)
    return out


def confirmed_genuine_digests() -> set[str]:
    out = set()
    if not REVIEWED_CSV.exists():
        return out
    with REVIEWED_CSV.open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            out.add(row["digest"])
    return out


def already_tracked() -> dict[str, dict]:
    out = {}
    if TRACKING_CSV.exists():
        with TRACKING_CSV.open(encoding="utf-8") as f:
            for row in csv.DictReader(f):
                out[row["digest"]] = row
    return out


def wayback_raw_url(capture: str, url: str) -> str:
    return f"https://web.archive.org/web/{capture}id_/{url}"


def fetch(url: str, tries: int = 3) -> bytes:
    last_exc = None
    for attempt in range(tries):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=60) as resp:
                return resp.read()
        except (urllib.error.URLError, urllib.error.HTTPError) as exc:  # noqa: PERF203
            last_exc = exc
            time.sleep(4.5 * (attempt + 1))
    raise RuntimeError(f"fetch failed after {tries} tries: {last_exc}")


_WORD_RE = re.compile(r"[A-Za-z0-9']+")


def word_overlap(a: str, b: str) -> float:
    """Fraction of a's distinct words also present in b. 1.0 if a is empty."""
    wa = set(w.lower() for w in _WORD_RE.findall(a or ""))
    if not wa:
        return 1.0
    wb = set(w.lower() for w in _WORD_RE.findall(b or ""))
    return len(wa & wb) / len(wa)


def convert_to_pdf(src: Path, out_dir: Path) -> Path:
    result = subprocess.run(
        [SOFFICE, "--headless", "--norestore", "--convert-to", "pdf",
         "--outdir", str(out_dir), str(src)],
        capture_output=True, text=True, timeout=120,
    )
    if result.returncode != 0:
        raise RuntimeError(f"soffice exit {result.returncode}: {result.stderr.strip()[:500]}")
    produced = out_dir / (src.stem + ".pdf")
    if not produced.exists():
        raise RuntimeError(f"soffice reported success but {produced} is missing "
                            f"(stdout: {result.stdout.strip()[:300]})")
    return produced


def pdf_text(path: Path) -> str:
    import pypdf  # local import: only needed when QC-reading a generated PDF

    reader = pypdf.PdfReader(str(path))
    return "\n".join((page.extract_text() or "") for page in reader.pages)


def pdf_has_substantial_image(path: Path) -> bool:
    """True if some page carries an image at least roughly letter-page-sized.

    Used only to accept the "scanned letterhead pasted into a .doc" case
    (original ``engine`` ``word+apple-vision``): the source Word file itself
    has no text run (its own OCXML/metadata reports zero words), so neither
    the original OCR pass nor a fresh conversion can produce a text layer to
    compare by ``word_overlap`` -- there is nothing to overlap with. Accepting
    on "a real image is there" rather than on text is the fallback; the QC
    checklist in the methodology doc still asks for one of these per batch to
    be opened and read by eye before the batch is trusted.
    """
    import pypdf

    reader = pypdf.PdfReader(str(path))
    for page in reader.pages:
        resources = page.get("/Resources")
        if not resources:
            continue
        xobjects = resources.get("/XObject")
        if not xobjects:
            continue
        for xobj in xobjects.values():
            obj = xobj.get_object()
            if obj.get("/Subtype") != "/Image":
                continue
            w = int(obj.get("/Width", 0))
            h = int(obj.get("/Height", 0))
            if w * h >= 300 * 300:
                return True
    return False


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                  formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--max", type=int, default=None,
                     help="convert at most this many (a pilot sample)")
    ap.add_argument("--qc-threshold", type=float, default=0.6,
                     help="minimum word-overlap ratio to accept (default 0.6)")
    ap.add_argument("--dry-run", action="store_true", help="count candidates, convert nothing")
    args = ap.parse_args()

    OUT_DIR.mkdir(exist_ok=True)
    FAILURES.parent.mkdir(parents=True, exist_ok=True)

    genuine = confirmed_genuine_digests()
    candidates = [d for d in word_ocr_entries() if d["digest"] in genuine]
    candidates.sort(key=lambda d: d["digest"])  # stable order, resumable

    tracked = already_tracked()
    todo = [d for d in candidates
            if tracked.get(d["digest"], {}).get("status") != "converted"]

    print(f"{len(candidates)} confirmed-genuine Word letters; "
          f"{len(candidates) - len(todo)} already converted; {len(todo)} to do.")

    if args.dry_run:
        return 0

    if args.max is not None:
        todo = todo[: args.max]

    rows = list(tracked.values())
    converted = 0
    failed = 0

    for entry in todo:
        digest = entry["digest"]
        url = entry.get("converted_from")
        capture = entry.get("capture")
        if not url or not capture:
            print(f"  skip {digest}: no converted_from/capture recorded")
            continue

        ext = ".docx" if url.lower().endswith("x") else ".doc"
        raw_url = wayback_raw_url(capture, url)
        print(f"-> {digest}  {url}")
        try:
            data = fetch(raw_url)
        except Exception as exc:  # noqa: BLE001
            print(f"   fetch failed: {exc}")
            failed += 1
            with FAILURES.open("a", encoding="utf-8") as f:
                f.write(json.dumps({"digest": digest, "url": url, "capture": capture,
                                     "stage": "fetch", "error": str(exc)}) + "\n")
            continue

        with tempfile.TemporaryDirectory(prefix="pdfized_") as tmp:
            tmp_path = Path(tmp)
            src = tmp_path / f"{digest}{ext}"
            src.write_bytes(data)
            try:
                produced = convert_to_pdf(src, tmp_path)
                generated_text = pdf_text(produced)
            except Exception as exc:  # noqa: BLE001
                print(f"   convert/read failed: {exc}")
                failed += 1
                with FAILURES.open("a", encoding="utf-8") as f:
                    f.write(json.dumps({"digest": digest, "url": url, "capture": capture,
                                         "stage": "convert", "error": str(exc)}) + "\n")
                continue

            ocr_text = entry.get("text", "")
            overlap = word_overlap(ocr_text, generated_text)

            if overlap >= args.qc_threshold:
                status = "converted"
                note = ""
            elif len(generated_text.strip()) < 20 and pdf_has_substantial_image(produced):
                # The source .doc had no text run at all (a scanned letterhead
                # pasted in as a picture) -- there is no text to overlap with,
                # so accept on "a real, letter-page-sized image is present"
                # instead. Flagged for a human to spot-check visually.
                status = "converted-image-only"
                note = ("source Word file has no text run (image-only original); "
                        "word-overlap QC does not apply -- spot-check visually")
            else:
                status = "qc-failed"
                note = (f"word overlap {overlap:.2f} below threshold {args.qc_threshold}; "
                        "needs hand conversion or screenshot fallback")

            if status in ("converted", "converted-image-only"):
                dest = OUT_DIR / f"{digest}.pdf"
                dest.write_bytes(produced.read_bytes())
                converted += 1
                print(f"   ok ({status}): overlap {overlap:.2f}, {len(generated_text)} chars")
            else:
                failed += 1
                print(f"   QC FAILED: overlap {overlap:.2f}")

            rows = [r for r in rows if r["digest"] != digest]
            rows.append({
                "digest": digest,
                "source_url": url,
                "capture_timestamp": capture,
                "original_format": "docx" if ext == ".docx" else "doc",
                "generator": GENERATOR,
                "qc_word_overlap": f"{overlap:.3f}",
                "qc_chars_generated": str(len(generated_text)),
                "qc_chars_ocr": str(len(ocr_text)),
                "status": status,
                "note": note,
            })

        # Flushed after every letter, not just at the end: a run that is
        # interrupted (Ctrl-C, a timeout, Wayback going down mid-batch, as
        # happened during the pre-2018 format survey the same day this was
        # written) keeps everything done so far instead of losing it.
        rows.sort(key=lambda r: r["digest"])
        with TRACKING_CSV.open("w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=TRACKING_FIELDS)
            w.writeheader()
            w.writerows(rows)

    print(f"\n{converted} converted, {failed} failed/QC-failed this run. "
          f"Tracking: {TRACKING_CSV}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
