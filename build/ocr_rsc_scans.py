#!/usr/bin/env python3
"""Download, render and OCR (Apple Vision) the rsc-batch candidates whose
PDF text layer was empty (caucus-letters #1915).

    python3 build/ocr_rsc_scans.py data/rsc-candidates.jsonl

Writes data/rsc-pdfs/<digest>.pdf (raw bytes), data/rsc-pdfs/<digest>-p<N>.png
(rendered pages) and data/rsc-texts/<digest>.txt / .json (OCR'd text,
overwriting the empty text-layer result), same shape as fetch_rsc_text.py's
own cache so the reading pass reads one place.
"""
import json
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
UA = {"User-Agent": "congressional-member-letters-research/0.1 "
                     "(caucus-letters #1915; contact via github.com/Robin-IA)"}
PDF_DIR = ROOT / "data" / "rsc-pdfs"
TEXT_CACHE = ROOT / "data" / "rsc-texts"
PDF_DIR.mkdir(parents=True, exist_ok=True)
RENDER = ROOT / "build" / "render_pdf"
OCR = ROOT / "build" / "ocr"


def wayback_url(url: str, timestamp: str) -> str:
    return f"https://web.archive.org/web/{timestamp}id_/{url}"


def needs_ocr(digest: str) -> bool:
    meta = TEXT_CACHE / f"{digest}.json"
    if not meta.exists():
        return False
    m = json.loads(meta.read_text())
    return m.get("method", "").startswith("pdf-no-text-layer")


def page_count(method: str) -> int:
    # "pdf-no-text-layer (N pages)"
    return int(method.split("(")[1].split()[0])


def main():
    batch_path = Path(sys.argv[1])
    recs = [json.loads(line) for line in batch_path.read_text().splitlines() if line.strip()]
    for rec in recs:
        digest = rec["digest"]
        if not needs_ocr(digest):
            continue
        meta = json.loads((TEXT_CACHE / f"{digest}.json").read_text())
        n_pages = page_count(meta["method"])
        pdf_path = PDF_DIR / f"{digest}.pdf"
        if not pdf_path.exists():
            wb = wayback_url(rec["url"], rec["timestamp"])
            req = urllib.request.Request(wb, headers=UA)
            try:
                with urllib.request.urlopen(req, timeout=30) as resp:
                    pdf_path.write_bytes(resp.read())
            except Exception as exc:  # noqa: BLE001 - transient Wayback refusal
                print(f"{digest}: fetch failed, skipping this pass: {exc}")
                continue
            time.sleep(4.5)
        page_texts = []
        for p in range(1, n_pages + 1):
            png_path = PDF_DIR / f"{digest}-p{p}.png"
            if not png_path.exists():
                subprocess.run([str(RENDER), str(pdf_path), str(png_path), "3", str(p)],
                                check=True, capture_output=True)
            out = subprocess.run([str(OCR), str(png_path)], check=True, capture_output=True, text=True)
            obj = json.loads(out.stdout.strip())
            page_texts.append(obj.get("text", ""))
            print(f"{digest} page {p}/{n_pages}: {len(obj.get('text',''))} chars, "
                  f"confidence {obj.get('confidence', 0):.2f}")
        text = "\n\n".join(page_texts)
        (TEXT_CACHE / f"{digest}.txt").write_text(text, encoding="utf-8")
        (TEXT_CACHE / f"{digest}.json").write_text(json.dumps({
            "digest": digest, "url": rec["url"],
            "method": f"ocr-apple-vision ({n_pages} pages)", "chars": len(text),
        }, indent=2))


if __name__ == "__main__":
    main()
