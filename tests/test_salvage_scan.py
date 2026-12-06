"""build/salvage_scan.py: the salvage engines #1749 found missing from any
committed script -- dct-partial, image-ocr-partial, other-pdf, altcapture-ocr
-- plus repair_pdf()/pdf_text_layer(), the building blocks other_pdf() and
alt_capture() share.

These exercise the real build/ocr (Apple Vision) and build/render_pdf
binaries and the real qpdf/mutool executables, same as salvage_scan.py does
in production: skipped (not faked) when any of those isn't present, since a
fake OCR/repair result would not actually prove the recovery works.
"""
import io
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "build"))
import salvage_scan as S  # noqa: E402

HAVE_OCR = Path(S.OCR).exists()
HAVE_RENDER = Path(S.RENDER).exists()
HAVE_QPDF = shutil.which("qpdf") is not None
try:
    import pypdf  # noqa: F401
    HAVE_PYPDF = True
except ImportError:
    HAVE_PYPDF = False


def _letter_image():
    """A real raster of printable letter-like prose, for Apple Vision to
    actually read -- not a blank or random image, so a passing OCR test
    means the recovered bytes were genuinely legible."""
    from PIL import Image, ImageDraw
    img = Image.new("L", (900, 300), color=255)
    d = ImageDraw.Draw(img)
    d.text((20, 20), "Dear Secretary Smith,", fill=0)
    d.text((20, 60), "We are writing to request your attention", fill=0)
    d.text((20, 100), "to this important matter for Iowa families.", fill=0)
    d.text((20, 140), "Sincerely, Senator Example", fill=0)
    return img


def _pdf_with_one_image(extra_dict: bytes, stream_data: bytes, w=900, h=300) -> bytes:
    """A minimal, deliberately incomplete PDF (no endstream/xref/trailer on
    the image object) wrapping one image XObject -- the same shape a
    crawl-truncated capture takes: everything up to and including the image
    stream's declared start is well-formed, and the stream itself may be cut
    or complete. Good enough for salvage_scan.salvage(), which never reads
    past the image object it is looking at."""
    content = b"q %d 0 0 %d 0 0 cm /Im0 Do Q" % (w, h)
    objs = [
        b"<</Type/Catalog/Pages 2 0 R>>",
        b"<</Type/Pages/Kids[3 0 R]/Count 1>>",
        b"<</Type/Page/Parent 2 0 R/MediaBox[0 0 %d %d]/Resources<</XObject<</Im0 5 0 R>>>>/Contents 4 0 R>>" % (w, h),
        b"<</Length %d>>stream\n%s\nendstream" % (len(content), content),
        (b"<</Type/XObject/Subtype/Image/Width %d/Height %d%s/Length %d>>stream\n"
         % (w, h, extra_dict, len(stream_data))) + stream_data,
    ]
    out = b"%PDF-1.4\n"
    for i, o in enumerate(objs, 1):
        out += b"%d 0 obj\n" % i + o
        if i < len(objs):
            out += b"\nendobj\n"
    return out


@unittest.skipUnless(HAVE_OCR, "build/ocr not compiled on this machine (swiftc -O build/ocr.swift -o build/ocr)")
class DctPartial(unittest.TestCase):
    """salvage:dct-partial -- a DCTDecode (JPEG) stream cut mid-way."""

    def test_truncated_jpeg_still_ocrs(self):
        buf = io.BytesIO()
        _letter_image().save(buf, format="JPEG", quality=85)
        jpeg = buf.getvalue()
        cut = jpeg[:int(len(jpeg) * 0.8)]  # drop the tail, including EOI
        pdf = _pdf_with_one_image(b"/ColorSpace/DeviceGray/BitsPerComponent 8/Filter/DCTDecode", cut)
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "cut.pdf"
            p.write_bytes(pdf)
            result = S.salvage(str(p))
        self.assertEqual(result["engine"], "salvage:dct-partial")
        self.assertGreaterEqual(len(result["text"]), 20)
        self.assertIn("sincere", result["text"].lower())

    def test_complete_jpeg_also_dct_partial(self):
        """A DCTDecode stream that happens to be complete is still read by
        the same path and labelled the same way -- this script does not
        try to tell a complete JPEG from a cut one; it only reports whether
        the recovered text cleared the usable-text bar."""
        buf = io.BytesIO()
        _letter_image().save(buf, format="JPEG", quality=85)
        jpeg = buf.getvalue()
        pdf = _pdf_with_one_image(b"/ColorSpace/DeviceGray/BitsPerComponent 8/Filter/DCTDecode", jpeg)
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "whole.pdf"
            p.write_bytes(pdf)
            result = S.salvage(str(p))
        self.assertEqual(result["engine"], "salvage:dct-partial")

    def test_flate_wrapped_dct_is_inflated_first(self):
        import zlib
        buf = io.BytesIO()
        _letter_image().save(buf, format="JPEG", quality=85)
        jpeg = buf.getvalue()
        flated = zlib.compress(jpeg)
        pdf = _pdf_with_one_image(
            b"/ColorSpace/DeviceGray/BitsPerComponent 8/Filter[/FlateDecode/DCTDecode]", flated)
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "flate.pdf"
            p.write_bytes(pdf)
            result = S.salvage(str(p))
        self.assertEqual(result["engine"], "salvage:dct-partial")
        self.assertGreaterEqual(len(result["text"]), 20)


@unittest.skipUnless(HAVE_OCR, "build/ocr not compiled on this machine")
class ImageOcrPartial(unittest.TestCase):
    """salvage:image-ocr-partial -- the catch-all for a raster this script
    has no filter-specific handling for (here: raw, unfiltered samples)."""

    def test_truncated_raw_raster_is_last_resort(self):
        img = _letter_image()
        raw = img.tobytes()  # 8-bit grayscale, DeviceGray, no filter at all
        rowbytes = img.size[0]  # 1 sample * 8 bits / 8 = 1 byte/px
        cut_rows = int(img.size[1] * 0.6)
        cut = raw[:cut_rows * rowbytes]
        pdf = _pdf_with_one_image(b"/ColorSpace/DeviceGray/BitsPerComponent 8", cut,
                                  w=img.size[0], h=img.size[1])
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "raw.pdf"
            p.write_bytes(pdf)
            result = S.salvage(str(p))
        self.assertEqual(result["engine"], "salvage:image-ocr-partial")
        self.assertGreaterEqual(len(result["text"]), 20)

    def test_no_recognisable_image_yields_no_engine(self):
        pdf = (b"%PDF-1.4\n1 0 obj\n<</Type/Catalog>>\nendobj\n")
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "empty.pdf"
            p.write_bytes(pdf)
            result = S.salvage(str(p))
        self.assertIsNone(result["engine"])
        self.assertEqual(result["text"], "")

    def test_image_below_min_area_is_skipped(self):
        """A seal or signature strip (under 300x300) never reaches OCR,
        named or catch-all -- same MIN_AREA gate as the other engines."""
        tiny = b"\x00" * (50 * 50)
        pdf = _pdf_with_one_image(b"/ColorSpace/DeviceGray/BitsPerComponent 8", tiny, w=50, h=50)
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "tiny.pdf"
            p.write_bytes(pdf)
            result = S.salvage(str(p))
        self.assertIsNone(result["engine"])


@unittest.skipUnless(HAVE_QPDF and HAVE_PYPDF, "qpdf or pypdf not available on this machine")
class OtherPdf(unittest.TestCase):
    """salvage:other-pdf -- a malformed (not truncated) PDF, repaired."""

    @classmethod
    def setUpClass(cls):
        from reportlab.pdfgen import canvas
        buf = io.BytesIO()
        c = canvas.Canvas(buf, pagesize=(400, 300))
        c.drawString(20, 250, "Dear Secretary Smith,")
        c.drawString(20, 220, "We request your attention to this matter.")
        c.drawString(20, 190, "Sincerely, Senator Example")
        c.save()
        cls.good = buf.getvalue()

    def _with_scrambled_xref(self, blob: bytes, replacement: bytes) -> bytes:
        import re
        m = re.search(rb"\nxref\n(.*?)\ntrailer", blob, re.S)
        assert m, "fixture PDF has no plain xref table to scramble"
        scrambled = re.sub(rb"\d{10}(?= \d{5} [nf] ?\r?\n)", replacement, m.group(1))
        return blob[:m.start(1)] + scrambled + blob[m.end(1):]

    def test_repair_pdf_fixes_a_bad_xref_qpdf_can_read(self):
        bad = self._with_scrambled_xref(self.good, b"9999999999")
        fixed = S.repair_pdf(bad)
        self.assertIsNotNone(fixed)
        reader = pypdf.PdfReader(io.BytesIO(fixed), strict=True)  # raises if still broken
        self.assertIn("Secretary Smith", reader.pages[0].extract_text())

    def test_other_pdf_recovers_text_from_bad_xref(self):
        bad = self._with_scrambled_xref(self.good, b"9999999999")
        result = S.other_pdf(bad)
        self.assertEqual(result["engine"], "salvage:other-pdf")
        self.assertIn("Secretary Smith", result["text"])

    def test_other_pdf_on_a_healthy_pdf_still_works(self):
        result = S.other_pdf(self.good)
        self.assertEqual(result["engine"], "salvage:other-pdf")
        self.assertIn("Sincerely", result["text"])

    def test_other_pdf_gives_up_on_non_pdf_bytes(self):
        result = S.other_pdf(b"this is not a pdf at all, just noise bytes")
        self.assertIsNone(result["engine"])
        self.assertEqual(result["text"], "")


class AltCaptureOcr(unittest.TestCase):
    """salvage:altcapture-ocr -- check Wayback for an alternate capture of
    the same URL. Fully mocked: no network, cdx()/fetch() are swappable."""

    def test_skips_the_original_bad_timestamp(self):
        seen = []

        def cdx(url):
            return [{"timestamp": "20200101000000"}, {"timestamp": "20190101000000"}]

        def fetch(url, ts):
            seen.append(ts)
            return None

        S.alt_capture("https://example.gov/l.pdf", orig_timestamp="20200101000000",
                      pace=0, fetch=fetch, cdx=cdx)
        self.assertNotIn("20200101000000", seen)
        self.assertIn("20190101000000", seen)

    def test_finds_text_at_an_alternate_capture(self):
        def cdx(url):
            return [{"timestamp": "20200101000000"}, {"timestamp": "20190101000000"},
                    {"timestamp": "20180101000000"}]

        def fetch(url, ts):
            if ts == "20190101000000":
                return b"%PDF-1.4\nstub"  # sniffed as a PDF below; text layer mocked out
            return b"junk"

        import salvage_scan as mod
        orig_text_layer = mod.pdf_text_layer
        mod.pdf_text_layer = lambda blob, pages=6: (
            "Dear Secretary Smith, recovered from an alternate capture." if blob.startswith(b"%PDF") else None)
        try:
            result = S.alt_capture("https://example.gov/l.pdf", orig_timestamp="20200101000000",
                                   pace=0, fetch=fetch, cdx=cdx)
        finally:
            mod.pdf_text_layer = orig_text_layer
        self.assertEqual(result["engine"], "salvage:altcapture-ocr")
        self.assertEqual(result["salvaged_capture"], "20190101000000")
        self.assertIn("recovered", result["text"])

    def test_no_candidates_at_all(self):
        result = S.alt_capture("https://example.gov/l.pdf", orig_timestamp="20200101000000",
                               pace=0, fetch=lambda u, t: None, cdx=lambda u: [])
        self.assertIsNone(result["engine"])

    def test_every_candidate_fails(self):
        def cdx(url):
            return [{"timestamp": "20190101000000"}, {"timestamp": "20180101000000"}]
        result = S.alt_capture("https://example.gov/l.pdf", orig_timestamp="20200101000000",
                               pace=0, fetch=lambda u, t: None, cdx=cdx)
        self.assertIsNone(result["engine"])


if __name__ == "__main__":
    unittest.main()
