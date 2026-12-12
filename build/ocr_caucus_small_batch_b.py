#!/usr/bin/env python3
"""Render + OCR the small-batch-B candidates' no-text-layer PDFs (#1999/
#2000/#2001/#2002).

Re-fetches each flagged digest's PDF bytes from Wayback, renders every page
at 300dpi with pypdfium2 (the main checkout's venv), and OCRs each page
image with build/ocr (Apple Vision, compiled from build/ocr.swift). Writes
the OCR'd text over data/caucus-small-batch-b/texts/<digest>.txt and updates
the .json meta's method to "ocr".

Run with the main checkout's venv, which has pypdfium2:
    /Users/robinfay/ia/congressional-member-letters/.venv/bin/python build/ocr_caucus_small_batch_b.py data/caucus-small-batch-b/candidates.jsonl
"""
import json
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

import pypdfium2 as pdfium

ROOT = Path(__file__).resolve().parents[1]
UA = {"User-Agent": "congressional-member-letters-research/0.1 "
                     "(caucus-letters #1915; contact via github.com/Robin-IA)"}
CACHE = ROOT / "data" / "caucus-small-batch-b" / "texts"
OCR_BIN = ROOT / "build" / "ocr"


def wayback_url(url: str, timestamp: str) -> str:
    return f"https://web.archive.org/web/{timestamp}id_/{url}"


def fetch_bytes(url: str, timestamp: str, timeout: int = 60) -> bytes:
    req = urllib.request.Request(wayback_url(url, timestamp), headers=UA)
    last_exc = None
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return resp.read()
        except Exception as exc:  # noqa: BLE001
            last_exc = exc
            time.sleep(5 * (attempt + 1))
    raise last_exc


def ocr_pdf(data: bytes, tmpdir: Path) -> str:
    pdf = pdfium.PdfDocument(data)
    image_paths = []
    for i, page in enumerate(pdf):
        bitmap = page.render(scale=300 / 72)
        pil_image = bitmap.to_pil()
        path = tmpdir / f"page{i:03d}.png"
        pil_image.save(path)
        image_paths.append(str(path))
    if not image_paths:
        return ""
    result = subprocess.run([str(OCR_BIN), *image_paths], capture_output=True, text=True, check=True)
    texts = []
    for line in result.stdout.splitlines():
        line = line.strip()
        if not line:
            continue
        rec = json.loads(line)
        texts.append(rec.get("text", ""))
    return "\n\n--- page break ---\n\n".join(texts)


def main():
    src = Path(sys.argv[1])
    recs = {r["digest"]: r for r in (json.loads(l) for l in src.read_text().splitlines() if l.strip())}
    todo = []
    for meta_path in sorted(CACHE.glob("*.json")):
        meta = json.loads(meta_path.read_text())
        if meta.get("method", "").startswith("pdf-no-text-layer"):
            todo.append(meta_path.stem)
    print(f"{len(todo)} digests need OCR", file=sys.stderr)
    for i, digest in enumerate(todo, 1):
        rec = recs.get(digest)
        if not rec:
            print(f"  [{i}/{len(todo)}] {digest} NOT IN RECORD LIST, skipping", file=sys.stderr)
            continue
        out = CACHE / f"{digest}.txt"
        meta_out = CACHE / f"{digest}.json"
        try:
            with tempfile.TemporaryDirectory() as tmp:
                data = fetch_bytes(rec["url"], rec["timestamp"])
                text = ocr_pdf(data, Path(tmp))
            out.write_text(text, encoding="utf-8")
            meta = json.loads(meta_out.read_text())
            meta["method"] = "ocr"
            meta["chars"] = len(text)
            meta_out.write_text(json.dumps(meta, indent=2), encoding="utf-8")
            print(f"  [{i}/{len(todo)}] {digest} ocr'd ({len(text)} chars)",
                  file=sys.stderr, flush=True)
        except Exception as exc:  # noqa: BLE001
            print(f"  [{i}/{len(todo)}] {digest} ERROR: {exc}", file=sys.stderr, flush=True)
        time.sleep(4.5)


if __name__ == "__main__":
    main()
