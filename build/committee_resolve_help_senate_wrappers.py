#!/usr/bin/env python3
"""Resolve help.senate.gov's Drupal "Download File" wrapper captures (html
mimetype, no letter content -- just a landing page linking to the real PDF
via "<same-url>?download=1") to their real PDF content.

Confirmed directly (#23, 12 December 2026): these wrapper URLs' slugs never
overlap with the host's genuine application/pdf captures in
data/committee-letters-raw.jsonl -- the real PDF was never captured by
Wayback under a separate URL. The live site (help.senate.gov is still the
active HELP Committee site) still serves the real PDF at a 302 redirect from
"<wrapper-url>?download=1" to "https://www.help.senate.gov/imo/media/doc/
<slug>.pdf", so this fetches the real PDF from the LIVE site, not a new
Wayback harvest -- resolving an already-known candidate's content, not
discovering a new one.

Usage: python3 build/committee_resolve_help_senate_wrappers.py <in.jsonl> <out.jsonl>
<in.jsonl> is the full candidate set; only text/html records are resolved.
"""
import json
import sys
import time
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from committee_letters_fetch_part1 import pdf_text  # noqa: E402

UA = {"User-Agent": "ia-congressional-member-letters/0.1 (committee-letters wrapper resolver, #23)"}


def resolve(record, pause=1.0, timeout=20):
    wrapper_url = record["url"] + ("&download=1" if "?" in record["url"] else "?download=1")
    try:
        req = urllib.request.Request(wrapper_url, headers=UA)
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            final_url = resp.geturl()
            blob = resp.read()
    except Exception as exc:
        return {**record, "resolve_error": str(exc), "text": "", "chars": 0}
    finally:
        time.sleep(pause)
    if final_url.lower().endswith(".pdf") or blob[:4] == b"%PDF":
        text = pdf_text(blob)
    else:
        text = ""
    return {**record, "resolved_url": final_url, "bytes": len(blob), "text": text, "chars": len(text)}


def main():
    in_path, out_path = sys.argv[1], sys.argv[2]
    rows = [json.loads(l) for l in open(in_path)]
    html_rows = [r for r in rows if r.get("mimetype") == "text/html"]
    done = set()
    if Path(out_path).exists():
        with open(out_path) as f:
            for line in f:
                try:
                    done.add(json.loads(line)["digest"])
                except Exception:
                    continue
    todo = [r for r in html_rows if r["digest"] not in done]
    print(f"{len(html_rows)} html wrappers, {len(done)} already resolved, {len(todo)} to go",
          file=sys.stderr)
    consecutive_errors = 0
    with open(out_path, "a") as out:
        for i, r in enumerate(todo):
            res = resolve(r)
            out.write(json.dumps(res) + "\n")
            out.flush()
            if res.get("resolve_error"):
                consecutive_errors += 1
            else:
                consecutive_errors = 0
            print(f"{i+1}/{len(todo)} chars={res.get('chars',0)} err={res.get('resolve_error','')} {r['digest']}",
                  file=sys.stderr)
            if consecutive_errors >= 20:
                print("20 consecutive failures -- stopping", file=sys.stderr)
                break


if __name__ == "__main__":
    main()
