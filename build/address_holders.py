#!/usr/bin/env python3
"""Step 3: who held each address, and when.

    python3 build/address_holders.py        # writes data/address-holders.csv

An address identifies a member only for a span of time: ``murphy.house.gov``
was Tim Murphy's, then Stephanie Murphy's, then Greg Murphy's. This builds,
from the rosters (step 1) and the Wayback lookups (step 2) alone, one row per
address per member who held it, and ``attribute()`` -- the rule step 4 applies
to every letter -- reads that table. See METHODOLOGY.md, step 3.

No network. Stdlib only.
"""

from __future__ import annotations

import csv
import re
import sys
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import unquote, urlparse

ROOT = Path(__file__).resolve().parent.parent
ROSTERS = ROOT / "data" / "rosters"
WAYBACK = ROOT / "harvest" / "wayback"
OUT = ROOT / "data" / "address-holders.csv"
# Hosts a member used that their roster does not name: the roster gives
# www.house.gov/<name>, and the letters sit on <name>.house.gov. Hand-kept,
# each row with the capture that shows it, and only for the Congresses it covers.
ALIASES = ROOT / "data" / "website-aliases.csv"
# Who chaired the Republican Study Committee, by date, from the RSC's own
# archived chair-biography pages (#76). A caucus subdomain (rsc.jordan.house.gov)
# is not its chair's whole career -- the site keeps carrying old chairs' files
# forward -- so this is read separately from the ordinary address holdings and
# consulted only for the "rsc" subdomain label (``attribute()``).
RSC_CHAIRS = ROOT / "data" / "rsc-chairs.csv"
CONGRESSES = range(105, 120)
# congress-legislators, for service before the rosters begin (#533). Gitignored
# (fetched for build_vocabulary.py); without it, service starts at the 105th.
LEGISLATORS = ROOT / "data" / "legislators"
# The address holdings start with the 105th Congress since Robin chose option A
# (#1334, 19 November 2026), but career terms still fill in service up to the
# 106th, which convened 6 January 1999 (its terms began on the 3rd): 76 members
# of the 105th have no address in its roster (#1331), Bonior and Kucinich among
# them, and their 1997-98 letters need that service to reach the 105th.
# Kept at the 106th, the cut changes no placement in the 106th-119th.
ROSTERS_BEGIN = "1999-01-06"

# Hosts several members used at once: the member's own path is the address.
SHARED_HOSTS = {"house.gov", "wwwc.house.gov", "senate.gov"}

COLUMNS = ["address", "urls", "bioguide_id", "name", "state", "chamber", "district",
           "held_from", "held_to", "congresses", "first_capture", "last_capture",
           "holders", "before", "after"]


def address_key(url: str) -> str:
    """Rule 1. The host without ``www.``; on a shared host, the host plus the
    member's own path segment (``senate.gov/senators/<file>`` for the holding
    pages the Senate posted in January 2001).

    Works on a letter's URL as well as a site's, so step 4 keys letters the
    same way: ``https://www.house.gov/matsui/pr/letter.pdf`` -> ``house.gov/matsui``.
    """
    u = url.strip()
    if "://" not in u:
        u = "https://" + u
    p = urlparse(u)
    host = p.netloc.lower().split(":")[0]
    host = host[4:] if host.startswith("www.") else host
    if host not in SHARED_HOSTS:
        return host
    # decoded, so senate.gov/%7Eschumer is senate.gov/~schumer (#533)
    parts = [s for s in unquote(p.path).split("/") if s]
    if not parts:
        return host
    if parts[0].lower() == "senators" and len(parts) > 1:
        return f"{host}/senators/{parts[1].lower()}"
    seg = parts[0].lower()
    if "." in seg:                       # a page at the host's root, not a member's folder
        return host
    return f"{host}/{seg}"


@dataclass
class Holding:
    address: str
    bioguide_id: str
    name: str
    state: str
    chamber: str
    district: str
    held_from: str
    held_to: str
    congresses: list[int] = field(default_factory=list)
    urls: set[str] = field(default_factory=set)
    first_capture: str = ""
    last_capture: str = ""
    holders: int = 1
    before: str = ""
    after: str = ""

    def row(self) -> dict:
        return {"address": self.address, "urls": " | ".join(sorted(self.urls)),
                "bioguide_id": self.bioguide_id, "name": self.name, "state": self.state,
                "chamber": self.chamber, "district": self.district,
                "held_from": self.held_from, "held_to": self.held_to,
                "congresses": " ".join(str(n) for n in self.congresses),
                "first_capture": self.first_capture, "last_capture": self.last_capture,
                "holders": self.holders, "before": self.before, "after": self.after}


def roster_rows(congresses=CONGRESSES, rosters: Path = ROSTERS):
    for n in congresses:
        f = rosters / f"congress{n}-roster.csv"
        if not f.exists():
            continue
        with open(f, newline="", encoding="utf-8") as h:
            for r in csv.DictReader(h):
                yield n, r


def url_chamber(url: str) -> str:
    host = urlparse(url if "://" in url else "https://" + url).netloc.lower()
    return "House" if host.endswith("house.gov") else "Senate" if host.endswith("senate.gov") else ""


def span(served: str) -> tuple[str, str]:
    a, b = served.split(" to ")
    return a.strip(), b.strip()


def aliases(path: Path = ALIASES) -> dict[tuple[int, str], list[str]]:
    """(congress, bioguide) -> extra website URLs, from data/website-aliases.csv."""
    out: dict[tuple[int, str], list[str]] = defaultdict(list)
    if path.exists():
        with open(path, newline="", encoding="utf-8") as h:
            for r in csv.DictReader(h):
                a, _, b = r["congresses"].partition("-")
                for n in range(int(a), int(b or a) + 1):
                    out[(n, r["bioguide_id"])].append(r["alias_url"].strip())
    return out


def alias_starts(path: Path = ALIASES) -> dict[tuple[int, str, str], str]:
    """(congress, bioguide, address) -> the date an alias begins, when its
    ``from`` column gives one: an address taken over mid-Congress, as
    murphy.house.gov was by Stephanie Murphy after Tim Murphy resigned
    (2017-10-21; her home page there by 2018-05-17; #1249)."""
    out: dict[tuple[int, str, str], str] = {}
    if path.exists():
        with open(path, newline="", encoding="utf-8") as h:
            for r in csv.DictReader(h):
                if (r.get("from") or "").strip():
                    a, _, b = r["congresses"].partition("-")
                    for n in range(int(a), int(b or a) + 1):
                        out[(n, r["bioguide_id"], address_key(r["alias_url"]))] = r["from"].strip()
    return out


def build(rows, lookups) -> list[Holding]:
    """Rule 2: a member holds an address during the Congresses whose roster
    gives it to them, and within those only during their service. A member who
    held it in Congresses that do not follow one another gets a row per run.

    ``rows`` yields (congress, roster row); ``lookups`` yields step 2 rows,
    each carrying a ``congress`` key.
    """
    # (address, bioguide) -> {congress: (from, to, row, urls)}
    terms: dict[tuple[str, str], dict[int, list]] = defaultdict(dict)
    extra = aliases()
    starts = alias_starts()
    for n, r in rows:
        urls = [u.strip() for u in r["website_at_the_time"].split("|") if u.strip()]
        urls += [u for u in extra.get((n, r["bioguide_id"]), []) if u not in urls]
        a, b = span(r["served_this_congress"])
        moved = re.search(r"switched chamber (\d{4}-\d{2}-\d{2})", r.get("service_notes", ""))
        for u in urls:
            key = (address_key(u), r["bioguide_id"])
            ua, ub, ur = a, b, r
            if (n, r["bioguide_id"], key[0]) in starts:
                ua = max(ua, starts[(n, r["bioguide_id"], key[0])])
            if moved:
                # one row covers both chambers; each address only its own part
                was = "House" if r["chamber"] == "Senate" else "Senate"
                if url_chamber(u) == was:
                    ub, ur = moved.group(1), {**r, "chamber": was}
                elif url_chamber(u) == r["chamber"]:
                    ua = moved.group(1)
            t = terms[key].get(n)
            if t is None:
                terms[key][n] = [ua, ub, ur, {u}]
            else:                       # two rows in one Congress (changed chamber): widen
                t[0], t[1] = min(t[0], ua), max(t[1], ub)
                t[3].add(u)

    caps: dict[tuple[str, str, int], list[str]] = defaultdict(list)
    for w in lookups:
        if w.get("lookup") != "found":
            continue
        k = (address_key(w["url"]), w["bioguide_id"], int(w["congress"]))
        caps[k] += [c for c in (w["first_capture"], w["last_capture"]) if c]

    out: list[Holding] = []
    for (addr, bid), by_n in terms.items():
        run: list[int] = []
        for n in sorted(by_n) + [None]:
            if run and (n is None or n != run[-1] + 1):
                first, last = by_n[run[0]], by_n[run[-1]]
                r = last[2]
                h = Holding(addr, bid, r["name"], r["state"], r["chamber"], r["district"],
                            min(by_n[m][0] for m in run), max(by_n[m][1] for m in run),
                            list(run), set().union(*(by_n[m][3] for m in run)))
                cs = sorted(c for m in run for c in caps.get((addr, bid, m), []))
                if cs:
                    h.first_capture, h.last_capture = cs[0], cs[-1]
                out.append(h)
                run = []
            if n is not None:
                run.append(n)

    by_addr: dict[str, list[Holding]] = defaultdict(list)
    for h in out:
        by_addr[h.address].append(h)
    for hs in by_addr.values():
        hs.sort(key=lambda h: (h.held_from, h.held_to))
        people = len({h.bioguide_id for h in hs})
        for i, h in enumerate(hs):
            h.holders = people
            prev = next((x.bioguide_id for x in reversed(hs[:i]) if x.bioguide_id != h.bioguide_id), "")
            nxt = next((x.bioguide_id for x in hs[i + 1:] if x.bioguide_id != h.bioguide_id), "")
            h.before, h.after = prev, nxt
    out.sort(key=lambda h: (h.address, h.held_from))
    return out


def overlaps(holdings: list[Holding]) -> list[tuple[Holding, Holding]]:
    """Two different members holding one address on the same day (beyond the
    shared 3 January a Congress changes hands on)."""
    by_addr: dict[str, list[Holding]] = defaultdict(list)
    for h in holdings:
        by_addr[h.address].append(h)
    bad = []
    for hs in by_addr.values():
        for i, a in enumerate(hs):
            for b in hs[i + 1:]:
                if a.bioguide_id != b.bioguide_id and a.held_from < b.held_to and b.held_from < a.held_to:
                    bad.append((a, b))
    return bad


@dataclass
class Attribution:
    bioguide_id: str          # "" when attribution is none
    attribution: str          # "holder", "after_service", "after_move", "earlier_office",
                              # "posted_later", "caucus", "rsc_chair" (#76) or "none"
    by_capture: bool = False  # dated by capture on an address with more than one holder


class Index(dict):
    """address -> its holdings in order, plus each member's service spans
    across every address, so a gap can tell "left office" from "the roster gave
    this member another address that Congress"."""
    service: dict[str, list[tuple[str, str, str]]]


def career_terms(path: Path = LEGISLATORS) -> dict[str, list[tuple[str, str, str]]]:
    """bioguide -> (start, end, chamber) for each term served before the rosters
    begin, from congress-legislators; {} when the files are absent.

    The holdings reach back to the 105th, but its roster lacks an address for
    76 members, so without these a member's 1997-98 letter reposted on their
    1999 site (Bonior, Waxman, Bennett) found no service and went to ``none``
    (#533). Terms are cut at ROSTERS_BEGIN so that nothing from the 106th on
    changes: there, service still comes only from the address holdings.
    """
    import json
    out: dict[str, list[tuple[str, str, str]]] = defaultdict(list)
    for name in ("legislators-current.json", "legislators-historical.json"):
        f = path / name
        if not f.exists():
            continue
        try:
            people = json.loads(f.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        for p in people:
            bid = p.get("id", {}).get("bioguide")
            terms = sorted((t.get("start", ""), t.get("end", ""),
                            "Senate" if t.get("type") == "sen" else "House")
                           for t in (p.get("terms", []) if bid else []))
            terms = [t for t in terms if t[0] and t[1]]
            for i, (a, b, ch) in enumerate(terms):
                # Re-elected members serve without a break, but the data dates
                # some terms from the day Congress convened: the 105th ends
                # 1999-01-03 and the 106th starts 1999-01-06. Close such gaps
                # (a week at most) so 4-5 January 1999 is still in office.
                nxt = terms[i + 1][0] if i + 1 < len(terms) else ""
                if nxt > b and _days(b, nxt) <= 7:
                    b = nxt
                if a < ROSTERS_BEGIN:
                    out[bid].append((a, min(b, ROSTERS_BEGIN), ch))
    return out


def _days(a: str, b: str) -> int:
    from datetime import date
    return (date.fromisoformat(b) - date.fromisoformat(a)).days


def index(holdings: list[Holding], careers: dict | None = None) -> Index:
    """``careers`` defaults to career_terms(); pass {} for the holdings alone."""
    idx = Index()
    idx.service = defaultdict(list)
    for h in holdings:
        idx.setdefault(h.address, []).append(h)
        idx.service[h.bioguide_id].append((h.held_from, h.held_to, h.chamber))
    for bid, terms in (career_terms() if careers is None else careers).items():
        idx.service[bid].extend(terms)
    for hs in idx.values():
        hs.sort(key=lambda h: (h.held_from, h.held_to))
    idx.names = {h.bioguide_id: h.name for h in holdings}
    return idx


def later_holder(idx: Index, url: str, date: str, first_capture: str,
                 current: "Attribution") -> str:
    """The later holder who may have re-posted this letter, or "" (#1249).

    The letter's date gives it to one holder, but its file was first captured
    while a later holder held the address, and that later member was already
    in Congress on the letter's date: Stephanie Murphy's 2017 letters, first
    captured on murphy.house.gov in September 2018 after she took it over from
    Tim Murphy. Whether it is theirs is settled by the letter's text
    (reposted_by()), not here. Extends the gap rule of 12 November 2026
    (attribute(), "earlier_office") to a date inside the earlier holder's span.
    """
    if current.attribution not in ("holder", "after_service") or not date or not first_capture:
        return ""
    b = attribute(idx, url, "", first_capture)
    if not b.bioguide_id or b.bioguide_id == current.bioguide_id or b.attribution != "holder":
        return ""
    d = _iso(date)
    if not any(x <= d <= y for x, y, _ in getattr(idx, "service", {}).get(b.bioguide_id, [])):
        return ""
    return b.bioguide_id


def short_name(name: str) -> str:
    """First and last name, lower case: "Stephanie N. Murphy" -> "stephanie murphy"."""
    parts = [w for w in re.sub(r"[^A-Za-z .'-]", "", name or "").split() if len(w.strip(".")) > 1]
    return f"{parts[0]} {parts[-1]}".lower() if len(parts) >= 2 else (name or "").lower()


def _names_in(text: str, name: str) -> bool:
    """The member's first and last name in the text, allowing a middle initial
    or name between them ("Stephanie N. Murphy", "Stephanie Murphy")."""
    first, _, last = short_name(name).partition(" ")
    if not first or not last:
        return False
    # OCR runs the two together: "Stephanie/Murphy", "StephanielMurphy".
    return re.search(rf"\b{re.escape(first)}(?:[\s/|.,l]{{1,3}}[a-z]+\.?)?[\s/|.,l]{{0,3}}{re.escape(last)}\b",
                     text) is not None


def left_before(idx: Index, url: str, bioguide: str, first_capture: str) -> bool:
    """True when ``bioguide`` no longer held the address on the file's first
    capture: the file appeared on the site after they had gone."""
    cap = _iso(first_capture)
    spans = [h for h in idx.get(address_key(url), []) if h.bioguide_id == bioguide]
    return bool(cap and spans) and all(h.held_to < cap for h in spans)


def reposted_by(idx: Index, text: str, later: str, current: str, left: bool = False) -> bool:
    """True when the letter is the later holder's (#1249).

    It names the later holder and not the one its date gives; or it names
    neither (a garbled signature block) and the earlier holder had already
    left the address before the file was first captured (``left``), so could
    not have posted it: 14 of Stephanie Murphy's 2017 letters, first captured
    on murphy.house.gov eleven months after Tim Murphy resigned.
    """
    t = re.sub(r"\s+", " ", (text or "").lower())
    names = getattr(idx, "names", {})
    later_named = _names_in(t, names.get(later, ""))
    current_named = _names_in(t, names.get(current, ""))
    if current_named:
        return False
    return later_named or left


def attribute(idx: Index, url: str, date: str = "",
              first_capture: str = "") -> Attribution:
    """Rule 3: the letter goes to whoever held its address on its date.

    ``url`` is the URL the letter was captured at -- never where it redirects
    (rule 4). ``date`` is the date read from the letter (YYYY-MM-DD, or
    YYYYMMDD...), and failing that ``first_capture``, the earliest capture of
    the letter's own URL, which bounds the posting date from above.

    In a span: that holder. Between two holders: the earlier, flagged
    ``after_service`` (decided 2026-11-09) unless that member was still in
    office then, in the same chamber, at another address; or, when the letter
    was first captured in the later holder's span and that member was already
    in Congress on its date, the later one, flagged ``earlier_office``
    (decided 2026-11-12). Before the first
    holder: that holder, flagged ``earlier_office`` (decided 2026-11-09), if
    they were in Congress then in any chamber; otherwise ``none``. After the
    last: that holder, flagged ``after_move`` (decided 2026-11-14), if still
    in office then in the same chamber; otherwise ``none``. On the day a seat changes hands both spans include it; the
    incoming holder wins, since a new term begins at noon.
    """
    key = address_key(url)
    hs = idx.get(key, [])
    by_capture = not date
    d = _iso(date or first_capture)
    if not hs and d:
        if key.split(".", 1)[0] == "rsc":
            # The Republican Study Committee's subdomain is not its chair's
            # own address: the chairmanship moved host every one to two
            # Congresses (rsc.hensarling -> rsc.price -> rsc.jordan ->
            # rsc.scalise -> rsc.woodall -> rsc.flores), and each new host
            # carried the earlier chairs' files forward with it, so "whoever
            # the host belongs to" is often years off (#76). Within a
            # confirmed chair range (``data/rsc-chairs.csv``, read from the
            # RSC's own chair-biography captures), credit that chair,
            # published (``rsc_chair``). Outside every confirmed range --
            # before Hensarling, the year-long Hensarling-to-Price gap, a
            # handover window, or after Flores's last confirmed capture --
            # who chaired it is not established, so it falls through to the
            # ordinary caucus-subdomain handling below: kept in the data,
            # not published.
            bid = rsc_chair_on(d)
            if bid:
                return Attribution(bid, "rsc_chair", by_capture)
        parent = caucus_parent(idx, key)
        if parent:
            # A caucus site on a member's subdomain (cpc.grijalva.house.gov,
            # rsc.jordan.house.gov): whoever the parent address gives, flagged
            # ``caucus``. Kept in the data, not published (decided 2026-11-09):
            # about half the RSC's are letters *to* the caucus from outside
            # groups, and the RSC site carries earlier chairs' files with it.
            a = attribute(idx, "https://" + parent + "/", date, first_capture)
            return Attribution(a.bioguide_id, "caucus" if a.bioguide_id else "none", a.by_capture)
    if not hs or not d:
        return Attribution("", "none")
    flag = by_capture and len({h.bioguide_id for h in hs}) > 1
    inside = [h for h in hs if h.held_from <= d <= h.held_to]
    if inside:
        return Attribution(max(inside, key=lambda h: h.held_from).bioguide_id, "holder", flag)
    earlier = [h for h in hs if h.held_to < d]
    later = [h for h in hs if h.held_from > d]
    if earlier and later:
        last = max(earlier, key=lambda h: h.held_to)
        # Still in the same chamber, at an address the roster recorded instead
        # for those Congresses (Ed Pastor, Jim Matheson): theirs outright. A
        # House site left up after its member went to the Senate (Menendez)
        # is after service.
        serving = any(a <= d <= b and ch == last.chamber
                      for a, b, ch in getattr(idx, "service", {}).get(last.bioguide_id, []))
        if serving:
            return Attribution(last.bioguide_id, "holder", flag)
        # The earlier holder had left. If the letter was first captured while
        # the next holder held the address, and that member was already in
        # Congress on its date, it is theirs, reposted from an earlier office:
        # Mike Levin's 2019-22 letters, written at mikelevin.house.gov and
        # captured at levin.house.gov after he took it in 2023, were going to
        # Sander Levin, who left in 2019 (decided 2026-11-12).
        nxt = min(later, key=lambda h: h.held_from)
        cap = _iso(first_capture) if first_capture else ""
        if (cap and cap >= nxt.held_from and
                any(a <= d <= b for a, b, _ in getattr(idx, "service", {}).get(nxt.bioguide_id, []))):
            return Attribution(nxt.bioguide_id, "earlier_office", flag)
        return Attribution(last.bioguide_id, "after_service", flag)
    if later and not earlier:
        # Before the address's first holder, but written by that member in an
        # earlier office and reposted here: Baldwin's and Sanders's House
        # letters on their Senate sites, Cole's cole.house.gov while the roster
        # records www.house.gov/cole. Theirs, flagged (decided 2026-11-09).
        first = min(later, key=lambda h: h.held_from)
        if any(a <= d <= b for a, b, _ in getattr(idx, "service", {}).get(first.bioguide_id, [])):
            return Attribution(first.bioguide_id, "earlier_office", flag)
    if earlier and not later:
        # After the address's last holder, while that member was still in
        # office in the same chamber at another address: a letter left on the
        # old path after they moved to their own host. Theirs, flagged
        # (decided 2026-11-14): senate.gov/~schumer captured 2003-05,
        # house.gov/waxman 2007-08, senate.gov/~levin, ~wyden, ~craig.
        last = max(earlier, key=lambda h: h.held_to)
        if any(a <= d <= b and ch == last.chamber
               for a, b, ch in getattr(idx, "service", {}).get(last.bioguide_id, [])):
            return Attribution(last.bioguide_id, "after_move", flag)
    return Attribution("", "none", flag)


def place(idx: Index, url: str, date: str, first_capture: str) -> Attribution:
    """attribute(), with the posted-later fallback for a letter's own date.

    A letter read from its text can be older than anyone's holding of the
    address it was found at: Carter's site carried the 2014 Royce-McCaul-Duncan
    letter to Kerry, Bonior's carried Waxman's 1998 letters, Hensarling's RSC
    pages carried 2002 RSC letters (#239, #1284). Its date is still its date.
    When that date finds no holder, the posting goes to whoever held the
    address when the file was first captured, flagged ``posted_later``: the
    letter keeps its own date, and is placed by its capture (Robin,
    17 November 2026).
    """
    a = attribute(idx, url, date, first_capture)
    if a.attribution != "none" or not date or not first_capture:
        return a
    b = attribute(idx, url, "", first_capture)
    if b.attribution in ("none", "caucus"):
        return a
    return Attribution(b.bioguide_id, "posted_later", b.by_capture)


# Attributions kept in the data but left out of every published explorer.
# ``rsc_chair`` is not here: within a confirmed chair range it is published,
# credited to that chair (#76).
UNPUBLISHED = {"caucus"}

# Caucus sites published, by the subdomain's first label: credited to the
# member whose site hosts them (the chair) and tagged with the caucus. Each
# name as the caucus's own site or letters give it (checked 2026-11-12).
# Not here, so still unpublished: oversight-archive (a committee archive, not
# a caucus: #23).
#
# rwpc, health and vrc were named from their own archived pages 14 November
# 2026 (#76): rwpc.ellmers "Republican Women's Policy Committee" (its title
# and meta description), health.burgess "Congressional Health Care Caucus"
# (its title exactly), vrc.poe "Victims' Rights Caucus" (its title exactly).
#
# rsc is also here, but its letters are *not* simply credited to whoever
# hosts the subdomain -- see ``RSC_CHAIRS``/``rsc_chair_on()`` and the "rsc"
# branch in ``attribute()``. Only a posting whose date falls in a confirmed
# chair range reaches ``caucus_name()`` as a publishable ("rsc_chair")
# attribution; the rest stay the ordinary, unpublished ``caucus`` case.
CAUCUSES = {
    "cpc": "Congressional Progressive Caucus",        # its letters
    "cbc": "Congressional Black Caucus",              # its site's title
    "bluedog": "Blue Dog Coalition",                  # its letters
    "seecblog": "Sustainable Energy & Environment Coalition",  # its letters
    "doctorscaucus": "GOP Doctors Caucus",            # its letters
    "diabetes": "Diabetes Caucus",                    # its letters' filenames
    "westerncaucus": "Congressional Western Caucus",  # its letters
    "ndc": "New Democrat Coalition",                  # its letters
    "esaworkinggroup": "Endangered Species Act Congressional Working Group",  # its site's title
    "irc": "Immigration Reform Caucus",               # its site's title
    "rwpc": "Republican Women's Policy Committee",    # its own page's title/meta
    "health": "Congressional Health Care Caucus",     # its site's title
    "vrc": "Victims' Rights Caucus",                  # its site's title
    "rsc": "Republican Study Committee",               # its own pages' title (#76)
}


def caucus_name(url: str) -> str:
    """The caucus a letter's caucus subdomain belongs to, if it is published."""
    return CAUCUSES.get(address_key(url).split(".", 1)[0], "")


_rsc_chairs_cache: list[tuple[str, str, str]] | None = None


def rsc_chairs(path: Path = RSC_CHAIRS) -> list[tuple[str, str, str]]:
    """(bioguide, start, end) for each confirmed Republican Study Committee
    chair, from ``data/rsc-chairs.csv`` (#76): confirmed-observed ranges, read
    from the RSC's own chair-biography captures, not terms of office -- a
    chair held the post before the first capture found and after the last."""
    if not path.exists():
        return []
    with open(path, newline="", encoding="utf-8") as h:
        return [(r["bioguide"], r["start"], r["end"]) for r in csv.DictReader(h)]


def rsc_chair_on(date: str) -> str:
    """The bioguide of the RSC chair confirmed to hold the post on ``date``
    (YYYY-MM-DD), or "" when no confirmed range covers it."""
    global _rsc_chairs_cache
    if _rsc_chairs_cache is None:
        _rsc_chairs_cache = rsc_chairs()
    d = _iso(date)
    if not d:
        return ""
    for bioguide, start, end in _rsc_chairs_cache:
        if start <= d <= end:
            return bioguide
    return ""


def caucus_parent(idx: Index, key: str) -> str:
    """The member address a caucus subdomain sits on, or "" if it is not one.

    ``cpc.grijalva.house.gov`` -> ``grijalva.house.gov``, only when the
    subdomain is not itself an address in the table and its parent is.
    """
    if "/" in key or key in idx:
        return ""
    parent = key.split(".", 1)[1] if key.count(".") > 2 else ""
    return parent if parent in idx else ""


def _iso(s: str) -> str:
    s = (s or "").strip()
    m = re.match(r"(\d{4})-?(\d{2})-?(\d{2})", s)
    return f"{m.group(1)}-{m.group(2)}-{m.group(3)}" if m else ""


def lookup_rows(congresses=CONGRESSES, wayback: Path = WAYBACK):
    for n in congresses:
        f = wayback / f"congress{n}-wayback.csv"
        if not f.exists():
            continue
        with open(f, newline="", encoding="utf-8") as h:
            for r in csv.DictReader(h):
                r["congress"] = n
                r["first_capture"] = _iso(r["first_capture"])
                r["last_capture"] = _iso(r["last_capture"])
                yield r


def load(path: Path = OUT) -> list[Holding]:
    """Read data/address-holders.csv back, for step 4."""
    out = []
    with open(path, newline="", encoding="utf-8") as h:
        for r in csv.DictReader(h):
            out.append(Holding(r["address"], r["bioguide_id"], r["name"], r["state"],
                               r["chamber"], r["district"], r["held_from"], r["held_to"],
                               [int(n) for n in r["congresses"].split()],
                               set(r["urls"].split(" | ")), r["first_capture"],
                               r["last_capture"], int(r["holders"]), r["before"], r["after"]))
    return out


def main() -> None:
    holdings = build(roster_rows(), lookup_rows())
    bad = overlaps(holdings)
    for a, b in bad:
        print(f"OVERLAP {a.address}: {a.name} {a.held_from}–{a.held_to} / "
              f"{b.name} {b.held_from}–{b.held_to}", file=sys.stderr)
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS, lineterminator="\n")
        w.writeheader()
        for h in holdings:
            w.writerow(h.row())
    addrs = index(holdings)
    shared = {a: hs for a, hs in addrs.items() if len({h.bioguide_id for h in hs}) > 1}
    print(f"{len(addrs):,} addresses, {len(shared)} held by more than one member, "
          f"{sum(len(hs) for hs in shared.values())} holder rows between them; "
          f"{len(bad)} overlaps -> {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
