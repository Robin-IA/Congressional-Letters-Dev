#!/usr/bin/env python3
"""Follow a CMS "blog" wrapper to the letter it links, when the URL already
ends in .pdf but the captured bytes are the page template, not the file.

What this wrapper is, and how it differs from resolve_wrappers.py
-------------------------------------------------------------------
resolve_wrappers.py handles the Senate pattern: ``/download/<slug>`` meta-
refreshing to the real file. This is a different, previously undocumented
pattern found working #1715 (159 digests blocked on OCR coverage): several
House members' Drupal sites ("congress_omega" theme — Bilirakis, and others)
serve an HTML page, with a ``text/html`` content-type, at a URL that itself
ends in ``.pdf`` (e.g. ``bilirakis.house.gov/media/bilirakis-blog/Caravan
Letter.pdf``). Visiting that URL does not download the file; it renders a
blog-style page *about* the letter, which embeds a link to the real file
elsewhere on the same host (typically
``/sites/<host>/files/wysiwyg_uploaded/<same name>.pdf``).

Measured on #1715's 146 URL-bearing zero/short-text digests (5 December
2026): 126 were this kind of capture (``mimetype: text/html`` for a URL
ending ``.pdf``), 106 of a single host's Drupal theme (Bilirakis, Waxman and
~45 others). Of 146 attempted, 26 were recovered this way — more than any
other single method tried for that batch (resolve_wrappers.py's own
``&download=1`` follow added 3 more; see #1715's issue comment).

Method
------
1. Fetch the capture at the recorded url+timestamp.
2. If it is not already a PDF, scan its HTML for an ``href`` ending in
   ``.pdf`` whose filename (normalised to letters+digits) matches the
   wrapper's own filename, but at a different path. This is the same
   name-matching idea resolve_wrappers.py's pass 1 uses, just read out of the
   page body instead of the host's whole CDX cache — these blog templates
   embed the real link directly, so no interstitial has to be followed.
3. Ask CDX for a capture of each candidate link, fetch it, and confirm it
   actually starts ``%PDF``.
4. Extract the text layer (pypdf); if under ``--min-chars``, OCR the first
   few pages with Apple Vision (``build/ocr``, same as build/ocr_letters.py).

This does NOT discover which digests need resolving on its own — pass it a
digest list via ``--digests`` (one per line), built from wherever the
no-text / no-title measurement is coming from (e.g. ``build/progress.py``,
or an issue's own digest list). It is not safe to run unfiltered against the
whole corpus without first checking which digests are already tracked by
other issues (#559's truncated-PDF salvage, #252's partial-text-layer
class) — a digest already covered there should not be duplicated here.

Output
------
Appends recovered rows to ``data/letter-ocr.jsonl`` in the same shape
``build/ocr_letters.py`` writes: {"digest", "source", "engine", "pages",
"chars", "confidence", "text"}, plus a ``note`` naming the recovery method
and source URL. Writes nothing for a digest it could not recover — rerun
with ``--report`` to see the outcome of every digest without re-fetching
ones already resolved.

Politeness: same budget as thumbs.py and resolve_wrappers.py — slow and
resumable, not urgent. A ``--pause`` between requests, a few retries with
backoff on a connection error, and no retry at all on a definite 404 (the
crawler never archived that URL in a form that renders).
"""
from __future__ import annotations

import argparse
import glob
import io
import json
import re
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
UA = {"User-Agent": "congressional-member-letters-research (archive.org staff tooling)"}
TIMEOUT = 60
MAX_BYTES = 40 * 1024 * 1024

HREF_RE = re.compile(r'href=["\']([^"\']+\.pdf[^"\']*)["\']', re.IGNORECASE)


def name_key(text: str) -> str:
    return re.sub(r"[^a-z0-9]", "", text.lower())


def load_records(digests: set[str]) -> dict[str, dict]:
    """digest -> {"url", "timestamp"} out of the parsed harvest, first match wins."""
    found: dict[str, dict] = {}
    remaining = set(digests)
    paths = [ROOT / "data" / "letters-parsed.jsonl"] + [
        Path(p) for p in glob.glob(str(ROOT / "harvest/letters/letters-parsed-*.jsonl"))
    ]
    for p in paths:
        if not remaining or not p.exists():
            continue
        with p.open() as f:
            for line in f:
                try:
                    rec = json.loads(line)
                except Exception:  # noqa: BLE001 — a half-written last line
                    continue
                d = rec.get("digest")
                if d in remaining and rec.get("url") and rec.get("timestamp"):
                    found[d] = rec
                    remaining.discard(d)
    return found


def fetch(url: str, timestamp: str, pause: float, retries: int = 4) -> bytes:
    wb = f"https://web.archive.org/web/{timestamp}id_/{url}"
    for attempt in range(retries):
        if pause:
            time.sleep(pause)
        try:
            req = urllib.request.Request(wb, headers=UA)
            with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
                return resp.read(MAX_BYTES + 1)
        except urllib.error.HTTPError:
            return b""  # a definite answer from Wayback; no amount of retrying changes a 404/403
        except Exception:  # noqa: BLE001 — a fact about the network, not the letter
            time.sleep(min(30, 3 * (2 ** attempt)))
    return b""


def find_pdf_link(html_text: str, base_url: str, wrapper_filename: str) -> list[str]:
    wanted = name_key(wrapper_filename)
    candidates = []
    for m in HREF_RE.finditer(html_text):
        abs_url = urllib.parse.urljoin(base_url, m.group(1))
        if abs_url.split("?")[0] == base_url.split("?")[0]:
            continue
        fname = urllib.parse.unquote(abs_url.rsplit("/", 1)[-1].split("?")[0])
        if name_key(fname) == wanted:
            candidates.append(abs_url)
    return candidates


def cdx_rows(url: str, pause: float, retries: int = 4) -> list[list[str]]:
    q = urllib.parse.urlencode([
        ("url", url), ("output", "json"), ("filter", "statuscode:200"),
        ("fl", "timestamp,mimetype,digest,length"), ("limit", "5")])
    for attempt in range(retries):
        if pause:
            time.sleep(pause)
        try:
            req = urllib.request.Request(f"https://web.archive.org/cdx/search/cdx?{q}", headers=UA)
            with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
                rows = json.loads(resp.read().decode("utf-8", "replace") or "[]")
            return rows[1:] if rows else []
        except Exception:  # noqa: BLE001
            time.sleep(min(30, 3 * (2 ** attempt)))
    return []


def pdf_text(blob: bytes, pages: int = 6) -> str:
    try:
        import pypdf
        reader = pypdf.PdfReader(io.BytesIO(blob))
        parts = [page.extract_text() or "" for page in reader.pages[:pages]]
        return re.sub(r"\s+", " ", "\n".join(parts)).strip()
    except Exception:  # noqa: BLE001
        return ""


def ocr_pdf(blob: bytes, ocr_bin: Path, dpi: int = 300, pages: int = 6) -> tuple[str, float]:
    try:
        import pypdfium2 as pdfium
    except Exception:  # noqa: BLE001
        return "", 0.0
    if not ocr_bin.exists():
        return "", 0.0
    try:
        doc = pdfium.PdfDocument(io.BytesIO(blob))
    except Exception:  # noqa: BLE001
        return "", 0.0
    with tempfile.TemporaryDirectory() as td:
        tdp = Path(td)
        images = []
        for i in range(min(len(doc), pages)):
            try:
                image = doc[i].render(scale=dpi / 72).to_pil().convert("RGB")
                p = tdp / f"p{i:02d}.png"
                image.save(p, "PNG")
                images.append(p)
            except Exception:  # noqa: BLE001
                continue
        doc.close()
        if not images:
            return "", 0.0
        try:
            result = subprocess.run([str(ocr_bin)] + [str(p) for p in images],
                                    capture_output=True, timeout=120, text=True)
        except Exception:  # noqa: BLE001
            return "", 0.0
    texts, confs = [], []
    for line in result.stdout.splitlines():
        try:
            row = json.loads(line)
        except Exception:  # noqa: BLE001
            continue
        if "error" in row:
            continue
        texts.append(row.get("text") or "")
        if row.get("lines"):
            confs.append(row.get("confidence") or 0.0)
    text = "\n\f\n".join(texts).strip()
    conf = round(sum(confs) / len(confs), 3) if confs else 0.0
    return text, conf


def resolve_one(digest: str, rec: dict, pause: float, min_chars: int, ocr_bin: Path) -> dict:
    url, ts = rec["url"], rec["timestamp"]
    blob = fetch(url, ts, pause)
    if not blob:
        return {"digest": digest, "outcome": "fetch-failed"}

    if blob.startswith(b"%PDF"):
        pdf_blob, source_url = blob, url
    else:
        try:
            html_text = blob.decode("utf-8", "replace")
        except Exception:  # noqa: BLE001
            html_text = ""
        wrapper_filename = urllib.parse.unquote(url.rsplit("/", 1)[-1].split("?")[0])
        candidates = find_pdf_link(html_text, url, wrapper_filename)
        if not candidates:
            return {"digest": digest, "outcome": "unrecoverable",
                    "note": "html, no embedded pdf link found"}
        pdf_blob, source_url = b"", None
        for cand in candidates:
            rows = cdx_rows(cand, pause)
            if not rows:
                continue
            pdf_rows = [r for r in rows if r[1] == "application/pdf"]
            row = pdf_rows[0] if pdf_rows else rows[0]
            cblob = fetch(cand, row[0], pause)
            if cblob.startswith(b"%PDF"):
                pdf_blob, source_url = cblob, cand
                break
        if not pdf_blob:
            return {"digest": digest, "outcome": "unrecoverable",
                    "note": "wrapper link(s) found, no CDX capture renders as pdf"}

    text = pdf_text(pdf_blob)
    method = "text-layer" if url == source_url else "wrapper-link+text-layer"
    conf = None
    if len(text) < min_chars:
        ocr_text, conf = ocr_pdf(pdf_blob, ocr_bin)
        if len(ocr_text) > len(text):
            text, method = ocr_text, method.replace("text-layer", "apple-vision-ocr")
    if len(text) >= min_chars:
        return {"digest": digest, "outcome": "recovered", "method": method,
                "chars": len(text), "text": text, "confidence": conf, "source_url": source_url}
    return {"digest": digest, "outcome": "unrecoverable",
            "note": "pdf found but text+ocr still short", "chars": len(text)}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--digests", type=Path, required=True,
                    help="one digest per line; not auto-discovered, see module docstring")
    ap.add_argument("--out", type=Path, default=ROOT / "data" / "letter-ocr.jsonl")
    ap.add_argument("--report", type=Path, default=None,
                    help="write every outcome (not just recovered) here as jsonl")
    ap.add_argument("--ocr", type=Path, default=ROOT / "build" / "ocr")
    ap.add_argument("--min-chars", type=int, default=100)
    ap.add_argument("--pause", type=float, default=0.75)
    args = ap.parse_args()

    digests = [l.strip() for l in args.digests.read_text().splitlines() if l.strip()]
    records = load_records(set(digests))

    existing_ocr = set()
    if args.out.exists():
        with args.out.open() as f:
            for line in f:
                try:
                    existing_ocr.add(json.loads(line).get("digest"))
                except Exception:  # noqa: BLE001
                    continue

    report_sink = args.report.open("a") if args.report else None
    recovered = 0
    with args.out.open("a") as sink:
        for i, digest in enumerate(digests):
            rec = records.get(digest)
            if rec is None:
                result = {"digest": digest, "outcome": "no-url",
                          "note": "no URL/timestamp in any local record"}
            else:
                result = resolve_one(digest, rec, args.pause, args.min_chars, args.ocr)
            print(f"[{i + 1}/{len(digests)}] {digest} -> {result['outcome']} "
                  f"{result.get('chars', '')}", file=sys.stderr)
            if report_sink:
                report_sink.write(json.dumps(result) + "\n")
                report_sink.flush()
            if result["outcome"] == "recovered" and digest not in existing_ocr:
                engine = "apple-vision" if "ocr" in result["method"] else "text-layer"
                row = {"digest": digest,
                       "source": "ocr" if engine == "apple-vision" else "salvage-text",
                       "engine": engine, "pages": None, "chars": result["chars"],
                       "confidence": result.get("confidence"), "text": result["text"],
                       "note": f"recovered via {result['method']}; source {result.get('source_url')}"}
                sink.write(json.dumps(row) + "\n")
                recovered += 1
    if report_sink:
        report_sink.close()
    print(f"recovered {recovered} of {len(digests)}", file=sys.stderr)


if __name__ == "__main__":
    main()
