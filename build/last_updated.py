"""The "Last updated" line at the foot of every explorer and the home page.

The pages are rebuilt every time new letters, text or thumbnails arrive
(build/auto_publish.sh), so a reader needs to know how fresh the numbers
are (asked for by Robin on 14 November 2026). The line is written into the
HTML at build time, not by script, so it shows even if the page's script
fails, and it gives the time with its zone: builds run on the Mac, whose
local time is what the zone names.

A rebuild can be triggered by nothing more than new OCR or thumbnails, so
"Last updated" alone can make a page look fresher than its letters are
(#1519). ``last_harvest`` is the harvest date -- build_site.py's
"first_seen", when the crawler first saw the file -- of whichever letter on
the page was captured most recently, so it answers the separate question
"when were letters last added here". Day precision only: first_seen carries
no time of day.

Each page template carries one ``<!-- last-updated -->`` marker in its
footer; ``stamp()`` replaces it.
"""
from __future__ import annotations

from datetime import date, datetime

MARKER = "<!-- last-updated -->"


def _human_date(iso: str) -> str:
    y, m, d = (int(p) for p in iso.split("-")[:3])
    when = date(y, m, d)
    return f"{when:%B} {when.day}, {when.year}"


def line(when: datetime | None = None, last_harvest: str | None = None) -> str:
    """<p class="updated">Last updated: <time …>November 14, 2026, 11:17 AM PST</time>.
    Last letter harvest: <time …>November 12, 2026</time>.</p>"""
    when = (when or datetime.now()).astimezone()
    hour = when.strftime("%I").lstrip("0")
    shown = f"{when:%B} {when.day}, {when.year}, {hour}:{when:%M %p %Z}"
    out = (f'<p class="updated">Last updated: '
           f'<time datetime="{when.isoformat(timespec="minutes")}">{shown}</time>.')
    if last_harvest:
        out += (f' Last letter harvest: '
                f'<time datetime="{last_harvest}">{_human_date(last_harvest)}</time>.')
    return out + '</p>'


def stamp(html: str, when: datetime | None = None, label: str = "page",
          last_harvest: str | None = None) -> str:
    """The page with its marker replaced; exits if the template lost it."""
    if html.count(MARKER) != 1:
        raise SystemExit(f"{label}: expected one {MARKER}, found {html.count(MARKER)}")
    return html.replace(MARKER, line(when, last_harvest))
