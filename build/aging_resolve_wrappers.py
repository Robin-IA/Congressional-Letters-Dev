#!/usr/bin/env python3
"""Ad-hoc, scoped to the aging.senate.gov committee-letters batch (#23):
resolve a "/download/..." wrapper-stub page to the real file it redirects
to, via the Wayback-captured "?download=1" 302 and its Location header,
same trap shape documented for banking.senate.gov's own wrapper pages.
Not wired into the real build.
"""
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

UA = {"User-Agent": "ia-congressional-member-letters/0.1 (committee-letters adapter, #23)"}


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


_OPENER = urllib.request.build_opener(_NoRedirect)


def cdx_query(url, tries=4, pause=4.0):
    cdx_url = (
        "http://web.archive.org/cdx/search/cdx?url="
        + urllib.parse.quote(url, safe="")
        + "&output=json&limit=50&matchType=exact"
    )
    for _ in range(tries):
        try:
            req = urllib.request.Request(cdx_url, headers=UA)
            with urllib.request.urlopen(req, timeout=30) as resp:
                return json.loads(resp.read())
        except Exception:  # noqa: BLE001
            time.sleep(pause)
    return None


def fetch_location(wb_url, tries=4, pause=4.0):
    for _ in range(tries):
        try:
            req = urllib.request.Request(wb_url, headers=UA)
            _OPENER.open(req, timeout=30)
            return None  # didn't redirect -- unexpected
        except urllib.error.HTTPError as e:
            if e.code in (301, 302, 303, 307, 308):
                return e.headers.get("location")
            return None
        except Exception:  # noqa: BLE001
            time.sleep(pause)
    return "TIMEOUT"


def fetch_blob(wb_url, tries=4, pause=4.0):
    for _ in range(tries):
        try:
            req = urllib.request.Request(wb_url, headers=UA)
            with urllib.request.urlopen(req, timeout=60) as resp:
                return resp.read(), resp.headers.get("Content-Encoding", "")
        except Exception:  # noqa: BLE001
            time.sleep(pause)
    return None, None


def pdf_text(blob, pages=12):
    try:
        import io

        import pypdf

        reader = pypdf.PdfReader(io.BytesIO(blob))
        parts = []
        for page in reader.pages[:pages]:
            try:
                parts.append(page.extract_text() or "")
            except Exception:  # noqa: BLE001
                continue
        return re.sub(r"\s+", " ", "\n".join(parts)).strip()
    except Exception:  # noqa: BLE001
        return ""


def resolve_one(record):
    url = record["url"]
    cdx = cdx_query(url + "?download=1")
    if not cdx or len(cdx) < 2:
        return {**record, "resolve_error": "no ?download=1 capture", "text": "", "chars": 0}
    # rows[0] is the header; prefer the capture closest to our own timestamp
    rows = cdx[1:]
    best = min(rows, key=lambda r: abs(int(r[1]) - int(record["timestamp"])))
    wb_url = f"https://web.archive.org/web/{best[1]}id_/{best[2]}"
    loc = fetch_location(wb_url)
    if loc == "TIMEOUT" or not loc:
        return {**record, "resolve_error": f"no location header ({loc})", "text": "", "chars": 0}
    blob, enc = fetch_blob(loc)
    if blob is None:
        return {**record, "resolve_error": "fetch of resolved target timed out", "text": "", "chars": 0}
    if enc.lower() == "gzip":
        import gzip

        try:
            blob = gzip.decompress(blob)
        except Exception:  # noqa: BLE001
            pass
    text = pdf_text(blob) if loc.lower().endswith(".pdf") or b"%PDF" in blob[:8] else blob.decode("utf-8", "replace")
    return {**record, "resolved_url": loc, "bytes": len(blob), "text": text, "chars": len(text)}


def main():
    with open(sys.argv[1]) as f:
        records = [json.loads(line) for line in f]
    out = []
    for i, r in enumerate(records):
        res = resolve_one(r)
        out.append(res)
        print(f"{i+1}/{len(records)} {r['digest']} chars={res['chars']} err={res.get('resolve_error','')}", file=sys.stderr)
    for r in out:
        print(json.dumps(r))


if __name__ == "__main__":
    main()
