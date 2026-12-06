"""Salvage text from a cut (truncated) or malformed PDF, several ways.

#559 / #398 / #1643 / #1749. A file cut at 64,000 bytes, 1 MiB or 5 MiB cannot be
opened as a PDF, but the image streams that survive often can. salvage.py (16 Nov, not
committed; see #1749) handled text streams and JPEG (DCTDecode) only. Most of the scans
it left unreadable are mixed-raster: a small JPEG background plus a 1-bit text mask,
and the mask is where the words are. This module decodes the mask and scan formats it
missed, then OCRs each with build/ocr (Apple Vision):

  CCITTFaxDecode, K -1 (Group 4)  wrapped in a one-strip TIFF; ImageIO decodes a cut
                                  G4 stream down to the last whole row.
  JBIG2Decode                     wrapped with its JBIG2Globals in a one-page PDF and
                                  rendered by build/render_pdf (Quartz decodes JBIG2).
  JPXDecode (JPEG 2000)           codestream trimmed to its last whole tile-part and
                                  closed with EOC; OpenJPEG and ImageIO both refuse it
                                  otherwise ("Stream too short").
  DCTDecode (JPEG)                raw or FlateDecode-wrapped JPEG bytes, up to
                                  endstream or the cut; OCR'd whether or not the
                                  trailing EOI marker survived (engine dct-partial).
  any other /Subtype/Image        a raster this script does not otherwise recognise
                                  (an unfiltered or oddly-filtered bitmap, most often),
                                  tried as a last resort and OCR'd whatever it yields
                                  (engine image-ocr-partial) -- the catch-all raster
                                  path, for a scan none of the named formats above fit.

Images under 300 x 300 pixels (seals, signature strips) are skipped.

    python3 build/salvage_scan.py CUT.pdf [...]       # one JSON line per file

Build the renderer once per Mac:  swiftc -O build/render_pdf.swift -o build/render_pdf

The output is text for the OCR store (engine salvage:g4-ocr / jbig2-ocr / jpx-ocr /
dct-partial / image-ocr-partial). It does not judge whether the text is a usable
letter; that is the reader's job under QA.

Two further recovery paths live in this module but are **not** run by the per-file
loop above, because each needs something besides the file's own bytes:

  other_pdf(blob)           a PDF that is malformed rather than truncated -- its byte
                            stream is complete, but a broken xref/trailer stops a
                            normal reader from opening it at all (#1643 tactic 4,
                            pre-2002 house.gov/senate.gov captures mostly). Repaired
                            with qpdf (falling back to mutool), then read for its own
                            text layer, then rendered and OCR'd if it has none.
                            Engine: salvage:other-pdf.
  alt_capture(url, ...)     the digest's own capture is bad or empty, but Wayback holds
                            another capture of the same URL that might render --
                            touches the Wayback Machine, so it is paced (see PACE)
                            and never called from the CLI loop below. Engine:
                            salvage:altcapture-ocr.
"""
import io
import json
import os
import re
import struct
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
OCR = os.path.join(HERE, "ocr")
RENDER = os.path.join(HERE, "render_pdf")
IMAGE = re.compile(rb"<<((?:(?!<<).){0,600}?)/(CCITTFaxDecode|JBIG2Decode|JPXDecode|DCTDecode)"
                   rb"(.{0,400}?)stream\r?\n", re.S)
# Any image XObject at all, used only as the image-ocr-partial fallback once IMAGE
# above has found nothing -- it matches CCITT/JBIG2/JPX/DCT streams too, so the
# caller must only use it on objects IMAGE did not already claim.
ANY_IMAGE = re.compile(rb"<<((?:(?!<<).){0,600}?)/Subtype\s*/Image(.{0,400}?)stream\r?\n", re.S)
MIN_AREA = 300 * 300


def num(dic, key):
    m = re.search(rb"/" + key + rb"\s+(-?\d+)", dic)
    return int(m.group(1)) if m else None


def stream_at(b, start, dic):
    """The stream's bytes, up to endstream or to the cut."""
    end = b.find(b"endstream", start)
    data = b[start:end] if end > 0 else b[start:]
    if b"FlateDecode" in dic:
        try:
            data = zlib.decompressobj().decompress(data)
        except zlib.error:
            return b""
    return data


def g4_tiff(w, h, data, black_is_1):
    tags = [(256, 4, w), (257, 4, h), (258, 3, 1), (259, 3, 4), (262, 3, 1 if black_is_1 else 0),
            (273, 4, 0), (277, 3, 1), (278, 4, h), (279, 4, len(data)), (293, 4, 0)]
    head = 8 + 2 + len(tags) * 12 + 4
    out = b"II*\x00" + struct.pack("<IH", 8, len(tags))
    for tag, typ, val in tags:
        val = head if tag == 273 else val
        out += struct.pack("<HHI", tag, typ, 1) + (struct.pack("<HH", val, 0) if typ == 3 else struct.pack("<I", val))
    return out + struct.pack("<I", 0) + data


def jbig2_pdf(w, h, data, globals_, decode):
    dp = b"/DecodeParms<</JBIG2Globals 6 0 R>>" if globals_ is not None else b""
    content = b"q %d 0 0 %d 0 0 cm /Im0 Do Q" % (w, h)
    objs = [b"<</Type/Catalog/Pages 2 0 R>>",
            b"<</Type/Pages/Kids[3 0 R]/Count 1>>",
            b"<</Type/Page/Parent 2 0 R/MediaBox[0 0 %d %d]/Resources<</XObject<</Im0 5 0 R>>>>/Contents 4 0 R>>" % (w, h),
            b"<</Length %d>>stream\n%s\nendstream" % (len(content), content),
            b"<</Type/XObject/Subtype/Image/Width %d/Height %d/ImageMask true%s/Filter/JBIG2Decode%s/Length %d>>stream\n"
            % (w, h, decode, dp, len(data)) + data + b"\nendstream"]
    if globals_ is not None:
        objs.append(b"<</Length %d>>stream\n" % len(globals_) + globals_ + b"\nendstream")
    out, offs = b"%PDF-1.5\n", []
    for i, o in enumerate(objs, 1):
        offs.append(len(out))
        out += b"%d 0 obj\n" % i + o + b"\nendobj\n"
    xref = len(out)
    out += b"xref\n0 %d\n0000000000 65535 f \n" % (len(objs) + 1) + b"".join(b"%010d 00000 n \n" % o for o in offs)
    return out + b"trailer<</Size %d/Root 1 0 R>>\nstartxref\n%d\n%%%%EOF\n" % (len(objs) + 1, xref)


def jbig2_globals(b, ref):
    m = re.search(rb"(?<!\d)%d 0 obj\s*(<<.*?>>)\s*stream\r?\n" % ref, b, re.S)
    if not m:
        return None
    return b[m.end():m.end() + num(m.group(1), rb"Length")]


def jpx_trim(data):
    """Raw codestream cut back to its last whole tile-part, closed with EOC."""
    i = data.find(b"jp2c")
    cs = data[i + 4:] if i >= 0 else data
    p = cs.find(b"\xff\x90")
    last = p
    while p != -1 and p + 10 <= len(cs):
        psot = struct.unpack(">I", cs[p + 6:p + 10])[0]
        if psot == 0 or p + psot > len(cs):
            break
        p += psot
        last = p
        if cs[p:p + 2] != b"\xff\x90":
            break
    return cs[:last] + b"\xff\xd9" if last and last > 0 else None


def raw_tiff(w, h, data, bits, photometric, samples_per_pixel=1):
    """A one-strip TIFF around whatever raw (uncompressed, or already
    Flate-unwrapped) sample bytes survived the cut, height reduced to
    however many whole rows that is -- the same trick g4_tiff() uses for a
    cut CCITT stream, generalised to an arbitrary sample depth/layout for
    image_ocr_partial(). Returns None if not even one whole row survived."""
    rowbytes = (w * bits * samples_per_pixel + 7) // 8
    rows = len(data) // rowbytes
    if rows < 1:
        return None
    h = rows
    data = data[:rows * rowbytes]
    tags = [(256, 4, w), (257, 4, h), (258, 3, bits), (259, 3, 1), (262, 3, photometric),
            (273, 4, 0), (277, 3, samples_per_pixel), (278, 4, h), (279, 4, len(data)), (293, 4, 0)]
    head = 8 + 2 + len(tags) * 12 + 4
    out = b"II*\x00" + struct.pack("<IH", 8, len(tags))
    for tag, typ, val in tags:
        val = head if tag == 273 else val
        out += struct.pack("<HHI", tag, typ, 1) + (struct.pack("<HH", val, 0) if typ == 3 else struct.pack("<I", val))
    return out + struct.pack("<I", 0) + data


def ocr(paths):
    out = subprocess.run([OCR, *paths], capture_output=True, text=True).stdout
    return [json.loads(l) for l in out.splitlines() if l.startswith("{")]


def salvage(path):
    b = open(path, "rb").read()
    found = []
    claimed = set()
    with tempfile.TemporaryDirectory() as td:
        for i, m in enumerate(IMAGE.finditer(b)):
            dic, kind = m.group(0), m.group(2).decode()
            claimed.add(m.start())
            w, h = num(dic, rb"Width") or num(dic, rb"Columns"), num(dic, rb"Height") or 0
            if not w or w * h < MIN_AREA:
                continue
            data = stream_at(b, m.end(), dic)
            if not data:
                continue
            f = os.path.join(td, "%d" % i)
            if kind == "CCITTFaxDecode":
                if num(dic, rb"K") != -1:
                    continue
                f += ".tif"
                open(f, "wb").write(g4_tiff(w, h, data, b"/BlackIs1 true" in dic))
            elif kind == "JBIG2Decode":
                ref = re.search(rb"/JBIG2Globals (\d+) 0 R", dic)
                dec = re.search(rb"/Decode\s*\[[^\]]*\]", dic)
                pdf = f + ".pdf"
                open(pdf, "wb").write(jbig2_pdf(w, h, data, jbig2_globals(b, int(ref.group(1))) if ref else None,
                                                dec.group(0) if dec else b""))
                f += ".png"
                if subprocess.run([RENDER, pdf, f, "1.5"], capture_output=True).returncode:
                    continue
            elif kind == "DCTDecode":
                if not data.startswith(b"\xff\xd8"):
                    continue
                f += ".jpg"
                open(f, "wb").write(data)
            else:
                cs = jpx_trim(data)
                if not cs:
                    continue
                f += ".j2k"
                open(f, "wb").write(cs)
            r = ocr([f])
            text = r[0].get("text", "") if r else ""
            found.append({"index": i, "kind": kind, "width": w, "height": h, "chars": len(text), "text": text})
        method = {"CCITTFaxDecode": "g4-ocr", "JBIG2Decode": "jbig2-ocr", "JPXDecode": "jpx-ocr",
                  "DCTDecode": "dct-partial"}
        used = [x for x in found if x["chars"] >= 20]
        if used:
            return {"file": path, "engine": "salvage:" + method[used[0]["kind"]],
                    "images": len(used), "text": "\n".join(x["text"] for x in used)}
        # Nothing named above found usable text (including nothing found at
        # all): a last-resort pass over every remaining /Subtype/Image
        # object, for a raster this script has no filter-specific handling
        # for -- most often raw or Flate-only samples with no compression
        # filter at all. Wrapped as an 8-bit grayscale TIFF, height reduced
        # to however many whole rows of samples survived the cut (RGB tried
        # too, if the dict says so), and OCR'd. Whatever it yields is logged
        # as image-ocr-partial -- a reader's job to judge, not this script's.
        partial = []
        for i, m in enumerate(ANY_IMAGE.finditer(b), start=len(found)):
            if m.start() in claimed:
                continue
            dic = m.group(0)
            w, h = num(dic, rb"Width"), num(dic, rb"Height") or 0
            if not w or w * h < MIN_AREA:
                continue
            data = stream_at(b, m.end(), dic)
            if not data:
                continue
            rgb = b"/DeviceRGB" in dic
            tif = raw_tiff(w, h, data, num(dic, rb"BitsPerComponent") or 8,
                           2 if rgb else 1, 3 if rgb else 1)
            if not tif:
                continue
            f = os.path.join(td, "partial%d.tif" % i)
            open(f, "wb").write(tif)
            r = ocr([f])
            text = r[0].get("text", "") if r else ""
            if text.strip():
                partial.append(text)
        if partial:
            return {"file": path, "engine": "salvage:image-ocr-partial",
                    "images": len(partial), "text": "\n".join(partial)}
    return {"file": path, "engine": None, "images": 0, "text": ""}


# --------------------------------------------------------- other-pdf (#1643)

def repair_pdf(blob):
    """Rebuild a malformed-but-not-truncated PDF's xref with qpdf, falling
    back to mutool. Per #1643 tactic 4: some pre-2002 house.gov/senate.gov
    PDFs have a legitimately malformed xref table that stops a modern reader
    opening them even though the byte stream itself is complete -- unlike a
    crawl-truncated file, which neither tool can do anything about."""
    with tempfile.TemporaryDirectory() as tmp:
        src = os.path.join(tmp, "in.pdf")
        open(src, "wb").write(blob)
        for tool, out_name, args in (
                ("qpdf", "qdf.pdf", ["qpdf", "--qdf", "--no-warn"]),
                ("mutool", "mu.pdf", ["mutool", "clean"])):
            out = os.path.join(tmp, out_name)
            try:
                subprocess.run([*args, src, out], capture_output=True, timeout=60)
            except (OSError, subprocess.SubprocessError):
                continue
            if os.path.exists(out) and os.path.getsize(out) > 0:
                return open(out, "rb").read()
    return None


def pdf_text_layer(blob, pages=6):
    """Whatever text a (repaired) PDF's own layer gives up, no OCR needed."""
    try:
        import pypdf
        reader = pypdf.PdfReader(io.BytesIO(blob), strict=False)
        parts = []
        for page in reader.pages[:pages]:
            try:
                parts.append(page.extract_text() or "")
            except Exception:
                continue
        text = "\n\f\n".join(parts).strip()
    except Exception:
        return None
    return text or None


def render_and_ocr(blob, pages=6, dpi=300):
    """Render a (repaired) PDF's first few pages and OCR them."""
    import pypdfium2 as pdfium
    with tempfile.TemporaryDirectory() as tmp:
        try:
            doc = pdfium.PdfDocument(blob)
        except Exception:
            return None
        n = min(pages, len(doc))
        images = []
        for i in range(n):
            try:
                img = doc[i].render(scale=dpi / 72).to_pil()
            except Exception:
                break
            p = os.path.join(tmp, "p%02d.png" % i)
            img.save(p)
            images.append(p)
        doc.close()
        if not images:
            return None
        r = ocr(images)
    text = "\n\f\n".join(x.get("text", "") for x in r)
    return text or None


def other_pdf(blob):
    """A malformed PDF repaired well enough to extract at least some text
    (#1643 'other-pdf'): qpdf/mutool xref repair, then the repaired file's
    own text layer if it has one, else rendered and OCR'd. `blob` is the raw
    bytes of the file (not a path, unlike salvage() above, since this is
    usually called on bytes already in hand from a fetch or from disk)."""
    fixed = repair_pdf(blob) or blob
    text = pdf_text_layer(fixed)
    if text:
        return {"engine": "salvage:other-pdf", "chars": len(text), "text": text, "method": "text-layer"}
    text = render_and_ocr(fixed)
    if text:
        return {"engine": "salvage:other-pdf", "chars": len(text), "text": text, "method": "render-ocr"}
    return {"engine": None, "chars": 0, "text": ""}


# ------------------------------------------------------ altcapture-ocr (#1643)

CDX = "https://web.archive.org/cdx/search/cdx"
UA = {"User-Agent": "ia-congressional-member-letters/0.1 (Internet Archive; collections research)"}
PACE = 4.5  # seconds between Wayback requests -- single worker by default; see alt_capture()


def _sleep_pace(seconds=PACE):
    time.sleep(seconds)


def cdx_captures(url, timeout=60):
    """Every capture of this exact url via https (never http -- http CDX has
    returned a flat "Temporarily Offline" 503 in this project before),
    newest first."""
    query = urllib.parse.urlencode([
        ("url", url), ("output", "json"),
        ("fl", "timestamp,original,statuscode,mimetype,digest,length"),
    ])
    req = urllib.request.Request(f"{CDX}?{query}", headers=UA)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            rows = json.loads(resp.read().decode("utf-8", "replace") or "[]")
    except (urllib.error.URLError, ValueError, OSError):
        return []
    if not rows:
        return []
    header, body = rows[0], rows[1:]
    out = [dict(zip(header, row)) for row in body]
    out.sort(key=lambda r: r["timestamp"], reverse=True)
    return out


def _fetch_raw(url, timestamp, timeout=120):
    """Raw bytes of one capture (id_ modifier: no toolbar, no rewriting)."""
    wb_url = f"https://web.archive.org/web/{timestamp}id_/{url}"
    req = urllib.request.Request(urllib.parse.quote(wb_url, safe="%:/?#[]@!$&'()*+,;=~"), headers=UA)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.read(60 * 1024 * 1024)
    except (urllib.error.URLError, OSError):
        return None


def alt_capture(url, orig_timestamp=None, max_candidates=10, workers=2, pace=PACE, fetch=_fetch_raw, cdx=cdx_captures):
    """When a digest's own capture is bad or empty, check Wayback for an
    alternate capture of the same URL that might render (#1643
    'altcapture-ocr'). Candidates are every other capture CDX returns,
    newest first, capped at `max_candidates`; the recorded-bad timestamp
    itself is skipped. `fetch`/`cdx` are swappable for testing without
    touching the network.

    Pacing: Robin's rule for this project is a modest worker count and a
    several-second gap between Wayback requests (`workers` defaults to 2,
    `pace` to PACE seconds) -- this function makes at most `workers`
    requests in flight at a time and sleeps `pace` seconds between the
    starts of requests on each worker, stopping at the first candidate that
    yields usable text.
    """
    import concurrent.futures

    candidates = [c for c in cdx(url) if c.get("timestamp") and c["timestamp"] != orig_timestamp]
    candidates = candidates[:max_candidates]
    if not candidates:
        return {"engine": None, "chars": 0, "text": ""}

    def try_one(cap):
        _sleep_pace(pace)
        blob = fetch(url, cap["timestamp"])
        if not blob or not blob.startswith(b"%PDF"):
            return None
        text = pdf_text_layer(blob)
        if not text:
            text = render_and_ocr(blob)
        if not text:
            res = other_pdf(blob)
            text = res["text"] or None
        if not text:
            return None
        return {"engine": "salvage:altcapture-ocr", "chars": len(text), "text": text,
                "salvaged_capture": cap["timestamp"]}

    with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, workers)) as pool:
        for result in pool.map(try_one, candidates):
            if result:
                return result
    return {"engine": None, "chars": 0, "text": ""}


if __name__ == "__main__":
    for p in sys.argv[1:]:
        print(json.dumps(salvage(p)), flush=True)
