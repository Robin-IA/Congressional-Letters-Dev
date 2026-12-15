#!/usr/bin/env python3
"""Round-trip check for a wayback_url before it goes into an issue, PR,
report, or chat reply -- #2048.

A hand-retyped URL can selectively decode one escaped character (a literal
``#`` starts a fragment; a literal ``?`` starts a query string) while
leaving others alone, and the result still looks like a normal URL. Run
every URL through this before presenting it anywhere outside the corpus's
own CSV files.

    python3 qa/check_url_encoding.py 'https://.../quill-letter-%23l23669...'
    python3 qa/check_url_encoding.py --stdin < urls.txt

Exits non-zero if any URL fails to round-trip.
"""

import sys
import urllib.parse


def round_trips(url: str) -> bool:
    return urllib.parse.quote(urllib.parse.unquote(url), safe=":/") == url


def main(argv: list[str]) -> int:
    if argv and argv[0] == "--stdin":
        urls = [line.strip() for line in sys.stdin if line.strip()]
    else:
        urls = argv
    if not urls:
        print(__doc__)
        return 2
    failed = 0
    for url in urls:
        if round_trips(url):
            print(f"ok    {url}")
        else:
            failed += 1
            print(f"BROKEN {url}")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
