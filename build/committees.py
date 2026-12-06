#!/usr/bin/env python3
"""Which letters were written on a committee's behalf, read from the letter.

Nothing in a letter's address says so: Henry Waxman's letters to the FDA's
Commissioner von Eschenbach are on waxman.house.gov whether he wrote them as
the member for Los Angeles or as Chairman of the Committee on Oversight and
Government Reform. The letterhead says which.

A committee's name in the text is not enough. A member's own letterhead
lists the committees they sit on ("COMMITTEES: FINANCE, BUDGET …"), and
the address block names the committee the letter is sent *to*. Measured
2026-11-13, about 6,900 letters name a committee above the address and
fewer than one in six of those is committee stationery. So a letter counts
only on positive evidence that a member's stationery does not carry, read
from the text above the letter's date:

  - the majority and minority telephone lines a House committee prints;
  - the committee's roster: five or more "NAME, STATE" pairs;
  - the page opening with the committee's own name, and nothing personal
    (a district, a "COMMITTEES:" list, a member's website) above the date;
  - a chairman and a ranking member named together, with nothing personal;

or, when the letterhead was an image the text does not include, the first
sentence after the salutation speaking as the committee ("The Committee on
Oversight and Government Reform ... will be conducting oversight", "As
Chairman of the Committee on ...").

Checked by hand 2026-11-13: 65 of 65 sampled letterhead matches, across
every rule, were committee stationery. What it misses is letters whose text
has no letterhead and does not open as the committee.

The chamber is the letterhead's own (a Senate office building, "House of
Representatives"), and only when that is silent the website's. Committees
that renamed (Government Reform; Oversight and Government Reform; Oversight
and Accountability) are one committee, under one name.

2026-12-05 (#153): recall, not just precision, measured for the first time --
a random sample of 120 letters this module rejects, read by hand, found 6
that are in fact committee business (5.0%, 95% CI 2.3%-10.5%), projecting to
roughly 30% recall (95% CI 17%-48%) over the whole corpus. See
``build/measure_committee_recall.py``. Three changes follow from what that
sample actually found:

  - **More than one committee.** ``classify()``/``by_digest()`` used to keep
    one committee per letter; a joint letter from two committees' leadership
    (#125's AI-companies letter, on both House Financial Services' and House
    Foreign Affairs' letterhead) lost one. ``classify_all()`` now returns
    every committee the "chair and ranking member" rule names, and every
    consumer (``committee_for()``, ``by_digest()``'s cache) carries a list.
  - **The signature block as a second source** (#41: signature blocks
    survive in 94% of letters with text). A chairman and ranking member (of
    one or more committees) signing together by title is committee business
    whatever the letterhead shows -- found in the sample (a bipartisan
    four-committee letter on contract-tower closures). Read with the same
    chair-and-ranking precision bar as the letterhead rule, over the text
    after the letter's closing (``CLOSING``). This rule needed three more
    exclusions, found only by sampling what it actually caught, before it
    was trustworthy: a word "Honorable" (an addressee, never how a letter's
    own signer is introduced), a second "Dear ...:" salutation (a second
    letter's boilerplate bled in, most often several earmark requests to
    the same Appropriations chair and ranking member concatenated in one
    text), and a "cc:"/"copy furnished" aside (everything after it is who
    was copied, not who signed) -- without these, the standard earmark
    letter's own addressee block, or a reply's distribution list, read as a
    joint committee signature. ``OFFICE_FOOTER`` (district office, phone,
    fax, a member's own ``.house.gov``) catches the same single-signer
    letterhead-footer shape the letterhead rule's own ``PERSONAL`` guard
    catches above the date, applied here instead to the text below it.
    Sampled after these fixes: 25 of 25 newly-credited letters read as
    genuine committee business. Known residual gaps, found while measuring
    and not fixed here: a signature block often names a committee in
    *informal* order ("Armed Services Committee"), which the ``COMMITTEES``
    patterns -- written for the formal "Committee on X" order letterheads
    use -- do not match; and a distribution list with no "cc:"/"Honorable"
    marker at all (a government reply naming several committees' chairs and
    ranking members back-to-back with no name between them) can still slip
    through. Left for a follow-up issue.
  - **OCR as a fallback source.** Measured directly: of 1,479 digests with
    both a text layer and OCR, 26 (1.8%) have no letterhead in the text but
    do in the OCR (almost always the "roster" rule) -- ``ocr_tesseract.py``
    reads the first six pages, and the letterhead is always on page one, so
    it is there to find. ``by_digest()`` now tries the OCR text when the
    text layer names no committee at all.

**`oversight-archive.waxman.house.gov`** (#76, #91, #153): a committee
archive on a member's subdomain, titled on its own captured pages "Committee
on Oversight and Government Reform :: Chairman Henry A. Waxman" -- not a
caucus and not Waxman's personal site. ``HOST_COMMITTEES`` credits its five
letters to House Oversight on the strength of the host alone, whatever their
own text says. This only fixes what committee a letter from that host
carries; *whether* it is published at all is a separate question
(``address_holders.py`` currently keeps these letters out of every explorer
as an unresolved caucus subdomain, #76) left to a follow-up.

Run directly for counts:  python build/committees.py
"""
from __future__ import annotations

import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEXTS = [ROOT / "data" / "letter-text.jsonl", ROOT / "data" / "letter-ocr.jsonl"]
CACHE = ROOT / "data" / "letter-committees.json"
RULES = "2026-12-05a"  # change when the rules change, so the cache is redone

# pattern, chamber ("any" = the letterhead's chamber), label ({C} = that chamber)
COMMITTEES = [
    (r"committee on agriculture, nutrition,? (?:and|&) forestry", "Senate", "Senate Committee on Agriculture, Nutrition, and Forestry"),
    (r"committee on agriculture\b(?!,)", "House", "House Committee on Agriculture"),
    (r"committee on appropriations", "any", "{C} Committee on Appropriations"),
    (r"committee on armed services", "any", "{C} Committee on Armed Services"),
    (r"committee on (?:the )?budget", "any", "{C} Committee on the Budget"),
    (r"committee on banking, housing,? (?:and|&) urban affairs", "Senate", "Senate Committee on Banking, Housing, and Urban Affairs"),
    (r"committee on (?:banking and )?financial services", "House", "House Committee on Financial Services"),
    (r"committee on commerce, science,? (?:and|&) transportation", "Senate", "Senate Committee on Commerce, Science, and Transportation"),
    (r"committee on energy (?:and|&) commerce", "House", "House Committee on Energy and Commerce"),
    (r"committee on energy (?:and|&) natural resources", "Senate", "Senate Committee on Energy and Natural Resources"),
    (r"committee on environment (?:and|&) public works", "Senate", "Senate Committee on Environment and Public Works"),
    (r"committee on finance\b", "Senate", "Senate Committee on Finance"),
    (r"committee on foreign relations", "Senate", "Senate Committee on Foreign Relations"),
    (r"committee on (?:foreign affairs|international relations)", "House", "House Committee on Foreign Affairs"),
    (r"committee on health, education, labor,? (?:and|&) pensions", "Senate", "Senate Committee on Health, Education, Labor, and Pensions"),
    (r"committee on homeland security (?:and|&) governmental affairs|committee on governmental affairs", "Senate", "Senate Committee on Homeland Security and Governmental Affairs"),
    (r"committee on homeland security\b(?! (?:and|&))", "House", "House Committee on Homeland Security"),
    (r"committee on indian affairs", "Senate", "Senate Committee on Indian Affairs"),
    (r"committee on (?:the )?judiciary", "any", "{C} Committee on the Judiciary"),
    (r"committee on rules (?:and|&) administration", "Senate", "Senate Committee on Rules and Administration"),
    (r"committee on rules\b(?! (?:and|&|of))", "House", "House Committee on Rules"),
    (r"committee on small business", "any", "{C} Committee on Small Business"),
    (r"committee on veterans'? ?affairs", "any", "{C} Committee on Veterans' Affairs"),
    (r"committee on ways (?:and|&) means", "House", "House Committee on Ways and Means"),
    (r"committee on (?:education (?:and|&) (?:the )?workforce|education (?:and|&) labor)", "House", "House Committee on Education and the Workforce"),
    (r"committee on (?:the )?(?:natural )?resources\b", "House", "House Committee on Natural Resources"),
    (r"committee on (?:oversight (?:and|&) (?:government )?reform|oversight (?:and|&) accountability|government reform)", "House", "House Committee on Oversight"),
    (r"committee on science(?:, space,? (?:and|&) technology| (?:and|&) technology)?\b", "House", "House Committee on Science, Space, and Technology"),
    (r"committee on transportation (?:and|&) infrastructure", "House", "House Committee on Transportation and Infrastructure"),
    (r"committee on house administration", "House", "Committee on House Administration"),
    (r"(?<!select )committee on (?:ethics|standards of official conduct)", "House", "House Committee on Ethics"),
    (r"select committee on ethics", "Senate", "Senate Select Committee on Ethics"),
    (r"(?<!permanent )select committee on intelligence", "Senate", "Senate Select Committee on Intelligence"),
    (r"permanent select committee on intelligence", "House", "House Permanent Select Committee on Intelligence"),
    (r"special committee on aging", "Senate", "Senate Special Committee on Aging"),
    (r"select committee on the climate crisis", "House", "House Select Committee on the Climate Crisis"),
    (r"select committee on (?:energy independence (?:and|&) )?global warming", "House", "House Select Committee on Energy Independence and Global Warming"),
    (r"select committee on the modernization of congress", "House", "House Select Committee on the Modernization of Congress"),
    (r"select subcommittee on the coronavirus", "House", "House Select Subcommittee on the Coronavirus Crisis"),
    (r"select committee on (?:the )?(?:strategic competition|chinese communist party|ccp)", "House", "House Select Committee on the Chinese Communist Party"),
    (r"joint economic committee", "Joint", "Joint Economic Committee"),
    (r"joint committee on taxation", "Joint", "Joint Committee on Taxation"),
]
PATTERNS = [(re.compile(p, re.I), ch, lab) for p, ch, lab in COMMITTEES]


def labels() -> list[str]:
    """Every committee this can name, House and Senate both for a shared name."""
    out = []
    for _, ch, lab in COMMITTEES:
        for c in (("House", "Senate") if ch == "any" else (ch,)):
            out.append(lab.replace("{C}", c))
    return list(dict.fromkeys(out))


def chamber(label: str) -> str:
    """House, Senate or Joint, for placing a committee."""
    if label == "Committee on House Administration":
        return "House"
    return label.split()[0] if label.split()[0] in ("House", "Senate", "Joint") else ""


def informal(label: str) -> str:
    """'House Committee on Ways and Means' -> 'House Ways and Means Committee'."""
    m = re.fullmatch(r"(House|Senate) Committee on (?:the )?(.+)", label)
    return f"{m.group(1)} {m.group(2)} Committee" if m else ""


MONTH = r"(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?"
DATE = re.compile(rf"\b{MONTH}\s+\d{{1,2}}\s*,?\s*(?:19|20)\d\s?\d\b"
                  r"|\b\d{1,2}/\d{1,2}/(?:19|20)?\d\d\b", re.I)
STATES = ("alabama|alaska|arizona|arkansas|california|colorado|connecticut|delaware|"
          "florida|georgia|hawaii|idaho|illinois|indiana|iowa|kansas|kentucky|louisiana|"
          "maine|maryland|massachusetts|michigan|minnesota|mississippi|missouri|montana|"
          "nebraska|nevada|new hampshire|new jersey|new mexico|new york|north carolina|"
          "north dakota|ohio|oklahoma|oregon|pennsylvania|rhode island|south carolina|"
          "south dakota|tennessee|texas|utah|vermont|virginia|washington|west virginia|"
          "wisconsin|wyoming")
ROSTER = re.compile(rf"[A-Z][A-Za-z.'\- ]{{3,40}}[,.]\s+(?:{STATES})\b", re.I)
PHONES = re.compile(r"(?:majority|minority)\s*[:\-]?\s*\(?202", re.I)
PERSONAL = re.compile(
    r"committees?\s*:|comm\w*ees\b|district|at-large|subcommittee|u\.s\. senator|"
    r"united states senator|member of congress|\.(?:house|senate)\.gov|website|office\s*:", re.I)
CHAIR = re.compile(r"\bchair(?:man|woman)?\b", re.I)
RANK = re.compile(r"\branking (?:minority |republican |democratic )?member\b", re.I)
OPENS = re.compile(r"\W{0,3}(?:u\.s\. |united states )?(?:house |senate )?"
                   r"(?:permanent |special |select )?(?:joint )?committee", re.I)
# OCR's spellings of the word: "COMMllTEE", "COMMITIEE", "C0MMITTEE".
OCRFIX = re.compile(r"\bc[o0]m{1,2}[il1!|t]{1,4}e{1,2}(s?)\b", re.I)
SALUTE = re.compile(r"\bdear\b[^:,\n]{0,60}[:,;]", re.I)
# A letter's closing, before its signature block -- the same pattern
# resolve_cosigners.py's ``CLOSING`` uses to find where signers are named;
# kept as its own copy here so this module does not import that one (#153).
CLOSING = re.compile(
    r"\b(?:very\s+truly\s+yours|respectfully\s+submitted|respectfully\s+yours|"
    r"sincerely\s+yours|yours\s+sincerely|yours\s+truly|sincerely|respectfully)\b[,:.]?",
    re.I)
# "The Honorable", or a second "Dear ...:" salutation, mark an addressee
# block (often a second letter's boilerplate, concatenated) rather than a
# real continuation of the signature block -- see classify_all()'s
# signature-block rule. A "cc:" naming a committee officer who did not
# otherwise sign is excluded per match, not here (CC_NEARBY). A personal
# office footer (district office address, phone/fax, a member's own
# ``.house.gov``/``.senate.gov``) bleeding into the span, whatever else is
# there, means this is one member's own letterhead boilerplate, not a
# multi-signer committee signature block -- measured while sampling for
# #153: it is what let Grijalva's own "NATURAL RESOURCES COMMITTEE RANKING
# MEMBER COMMITTEE ON EDUCATION AND THE WORKFORCE" (ranking member of the
# first, plain member of the second) falsely credit the second committee,
# since a block-wide "a chair word and a rank word are both somewhere in
# here" check cannot tell which committee a title actually belongs to.
ADDRESSEE = re.compile(r"\bhonorable\b", re.I)
CC_NEARBY = re.compile(r"\bcc\b\s*[:.\-]?|\bcop(?:y|ies)\s+(?:furnished|to)\b", re.I)
OFFICE_FOOTER = re.compile(
    r"\bdistrict\b|\.(?:house|senate)\.gov\b|\bfax\b|\bsuite\b|\btelephone\b|"
    r"\(\d{3}\)\s*\d{3}[- ]?\d{4}", re.I)
BODY = re.compile(
    r"^\W*(?:the|our) (?:(?:house|senate) )?(?:permanent |special |select )?committee on "
    r"[^.]{0,120}?\b(?:is|are|will|has (?!(?:exclusive )?jurisdiction)\w+|have \w+|"
    r"requests?|writes?|seeks?)\b"
    r"|^\W*(?:as|in my capacity as) (?:the )?(?:chair(?:man|woman)?|ranking (?:minority )?member|"
    r"vice chair(?:man)?) of the (?:(?:house|senate) )?(?:permanent |special |select )?committee on",
    re.I)


def _chamber_of(flat: str, host: str) -> str:
    s = len(re.findall(r"united states senate|dirksen|russell|hart senate|\bsenate\b", flat, re.I))
    h = len(re.findall(r"house of representatives|rayburn|longworth|cannon|ford house", flat, re.I))
    if s != h:
        return "Senate" if s > h else "House"
    return "Senate" if "senate" in host else "House" if "house" in host else ""


def _named(flat: str, ch: str) -> list[str]:
    """The committees named, in the order they appear."""
    hits = sorted((m.start(), lab) for p, c, lab in PATTERNS
                  if c in ("any", ch, "Joint") and (m := p.search(flat)))
    out = [lab.replace("{C}", ch) for _, lab in hits]
    return [lab for lab in dict.fromkeys(out) if not lab.startswith(" ") and "{C}" not in lab]


def _named_signing(block: str, ch: str) -> list[str]:
    """Like ``_named()``, for the signature block (#153): a "cc:" marks the
    end of the real signers, so a committee named only after it -- someone
    copied, not someone who signed -- is not credited on that mention
    alone."""
    cc = CC_NEARBY.search(block)
    cutoff = cc.start() if cc else len(block)
    hits = []
    for p, c, lab in PATTERNS:
        if c not in ("any", ch, "Joint"):
            continue
        for m in p.finditer(block):
            if m.start() >= cutoff:
                continue
            hits.append((m.start(), lab.replace("{C}", ch)))
            break  # the first mention of this committee before any "cc:" is enough
    out = [lab for _, lab in sorted(hits)]
    return [lab for lab in dict.fromkeys(out) if not lab.startswith(" ") and "{C}" not in lab]


def classify_all(text: str, host: str = "") -> list[tuple[str, str]]:
    """[(committee label, rule)] -- every committee this letter gives
    positive evidence of being written on behalf of. Ordinarily zero or one;
    two when committee leadership from two committees signed together
    (#125, #153). Checked in order: the letterhead/body evidence above the
    date, the opening sentence, then the signature block (#153)."""
    text = OCRFIX.sub(r"committee\1", text[:3500])
    found: list[tuple[str, str]] = []
    seen: set[str] = set()

    def add(label: str, rule: str) -> None:
        if label not in seen:
            seen.add(label)
            found.append((label, rule))

    m = DATE.search(text)
    if m and m.start() >= 15:
        flat = re.sub(r"\s+", " ", text[: m.start()])
        labs = _named(flat, _chamber_of(flat, host))
        if labs:
            roster = len(ROSTER.findall(flat))
            personal = PERSONAL.search(flat)
            why = ("majority/minority phones" if PHONES.search(flat)
                   else "roster" if roster >= 5
                   else "opens with committee name" if OPENS.match(flat) and not personal
                   else "chair and ranking member" if CHAIR.search(flat) and RANK.search(flat)
                   and not personal and roster >= 2
                   else "")
            if why == "chair and ranking member":
                # This is the rule a joint letter trips (#125): every
                # committee it found evidence for, not just the first.
                for lab in labs:
                    add(lab, why)
            elif why and not (len(labs) > 1 and why == "opens with committee name"):
                add(labs[0], why)

    s = SALUTE.search(text[:3000])
    if s:
        opening = re.sub(r"\s+", " ", text[s.end(): s.end() + 400])
        if BODY.search(opening):
            for lab in _named(opening[:200], _chamber_of(opening, host)):
                add(lab, "opening sentence")

    # The signature block (#153): a chairman and ranking member -- of one
    # committee, or of two signing jointly -- naming their committee by
    # title under their names is committee business whatever the letterhead
    # shows. Same precision bar as the letterhead rule above (both a CHAIR
    # and a RANK word must appear), read over the text after the closing.
    # Only the formal "Committee on X" order is matched here, same as
    # elsewhere in this module -- the informal order common in signature
    # blocks ("Armed Services Committee") is a known miss (see the module
    # docstring). Two false-positive sources found while measuring, both
    # excluded: "The Honorable", or a second "Dear ...:" salutation, mark an
    # *addressee* block -- the standard earmark-request letter's own
    # addressee (chair and ranking member of Appropriations) sometimes lands
    # after the one ordinary requesting member's "Sincerely," in an
    # extracted PDF's text order, and a batch of several such letters
    # concatenated repeats its "Dear Chair X and Ranking Member Y:" each
    # time -- neither is the letter's own signer. ``_named_signing()``
    # separately drops a committee named only in a "cc:" aside.
    c = CLOSING.search(text)
    if c:
        block = re.sub(r"\s+", " ", text[c.end(): c.end() + 4000])
        if (CHAIR.search(block) and RANK.search(block)
                and not ADDRESSEE.search(block) and not SALUTE.search(block)
                and not OFFICE_FOOTER.search(block)):
            for lab in _named_signing(block, _chamber_of(block, host)):
                add(lab, "signature block")

    return found


def classify(text: str, host: str = "") -> tuple[str | None, str]:
    """(committee label or None, the rule that decided) -- the first
    committee ``classify_all()`` finds, for callers that want only one."""
    found = classify_all(text, host)
    return found[0] if found else (None, "")


def _stamp() -> list:
    return [RULES] + [[str(p), p.stat().st_size, int(p.stat().st_mtime)] for p in TEXTS if p.exists()]


def _best_per_file(path: Path, min_chars: int = 0) -> dict[str, str]:
    """Within one append-only jsonl log, the longest text recorded for each
    digest -- never just the first line on file.

    #1749: both ``data/letter-text.jsonl`` and ``data/letter-ocr.jsonl`` are
    append-only, so a failed attempt and a later, successful salvage
    recovery can both be appended as separate lines for the same digest.
    Picking an arbitrary one of them -- the first seen, say -- is exactly
    the bug class #1749 found evidence of: a row can carry a chars count
    with an empty text field, and grabbing that one instead of the real
    recovery loses the letter. Comparing ``len(t)`` (the text actually on
    the line) rather than trusting a stored ``chars`` field means a row like
    that can never win just because its own chars field says it did.
    """
    by_d: dict[str, str] = {}
    if not path.exists():
        return by_d
    with path.open(encoding="utf-8-sig") as fh:
        for line in fh:
            try:
                r = json.loads(line)
            except ValueError:
                continue
            d, t = r.get("digest"), r.get("text") or ""
            if not d or len(t) < min_chars:
                continue
            if d not in by_d or len(t) > len(by_d[d]):
                by_d[d] = t
    return by_d


def _texts_by_digest() -> dict[str, dict[str, str]]:
    """{"text": {digest: text}, "ocr": {digest: text}} -- each restricted to
    the >=50-char usable population, and each already reduced to the longest
    text recorded for a digest within that file (see _best_per_file;
    unchanged in every other respect from before #153)."""
    return {"text": _best_per_file(TEXTS[0], min_chars=50),
            "ocr": _best_per_file(TEXTS[1], min_chars=50)}


def best_text_by_digest(min_chars: int = 0) -> dict[str, dict]:
    """digest -> {"text", "chars", "source"}: the most characters any
    reading gave that digest, across both data/letter-text.jsonl and
    data/letter-ocr.jsonl, each already de-duplicated by _best_per_file.

    This is the canonical lookup recommended by #1749: the one place in the
    project that picks a digest's text out of the two append-only logs.
    Re-reading those files inline and keeping the first (or any arbitrary)
    line per digest risks the same bug #1749 found evidence of. Callers
    that need "the text layer if there is one, else OCR" regardless of
    which is longer (committees.by_digest's own precedence, kept for
    classification quality) should use _texts_by_digest() instead; this
    function is for callers that just want the best available reading.
    """
    out: dict[str, dict] = {}
    for label, path in (("text", TEXTS[0]), ("ocr", TEXTS[1])):
        for d, t in _best_per_file(path, min_chars=min_chars).items():
            cur = out.get(d)
            if cur is None or len(t) > cur["chars"]:
                out[d] = {"text": t, "chars": len(t), "source": label}
    return out


def by_digest() -> dict[str, list]:
    """digest -> [[house labels], [senate labels], why] for every committee
    letter, cached in data/.

    A letter on more than one site is classified once, by its text alone
    where the letterhead names its chamber; the website's chamber decides
    only the rest, so the cache keeps both answers for those. When the text
    layer names no committee at all, the OCR of the same digest is tried as
    a fallback (#153: 26 of 1,479 digests with both have a letterhead only
    OCR catches) -- the usual case when the digest has no text layer at all
    continues to work exactly as before, OCR simply being the only source.
    """
    if CACHE.exists():
        try:
            cached = json.loads(CACHE.read_text(encoding="utf-8"))
            if cached.get("stamp") == _stamp():
                return cached["letters"]
        except (ValueError, KeyError):
            pass
    texts = _texts_by_digest()
    digests = dict.fromkeys(texts["text"])
    digests.update(dict.fromkeys(texts["ocr"]))

    found: dict[str, list] = {}
    for d in digests:
        from_text = d in texts["text"]
        t = texts["text"][d] if from_text else texts["ocr"][d]
        house = classify_all(t, "house.gov")
        senate = classify_all(t, "senate.gov")
        from_ocr_fallback = False
        if not house and not senate and from_text and d in texts["ocr"]:
            ot = texts["ocr"][d]
            house = classify_all(ot, "house.gov")
            senate = classify_all(ot, "senate.gov")
            from_ocr_fallback = bool(house or senate)
        if house or senate:
            rules = sorted({r for _, r in house} | {r for _, r in senate})
            why = "+".join(rules) + (" (OCR fallback)" if from_ocr_fallback else "")
            found[d] = [[lab for lab, _ in house], [lab for lab, _ in senate], why]
    tmp = CACHE.with_suffix(".tmp")
    tmp.write_text(json.dumps({"stamp": _stamp(), "letters": found}), encoding="utf-8")
    tmp.replace(CACHE)
    return found


# A letter hosted here is committee business on the strength of the host
# alone, whatever its own text says -- the archive's own captured pages are
# titled "Committee on Oversight and Government Reform :: Chairman Henry A.
# Waxman" (#76, #91, decided here for #153). Publication is a separate
# question, left to #76/#23 (see the module docstring): this only makes
# sure that whenever these letters are published, they carry the right
# committee.
HOST_COMMITTEES = {
    "oversight-archive.waxman.house.gov": "House Committee on Oversight",
}


def committee_for(entry: list | None, host: str) -> list[str]:
    """Every committee a letter at ``host`` gives evidence of: whatever
    ``HOST_COMMITTEES`` settles outright for that host, plus every committee
    ``entry`` (from ``by_digest()``) names for ``host``'s chamber."""
    out: list[str] = [lab for h, lab in HOST_COMMITTEES.items() if h in (host or "")]
    if entry:
        house, senate, _ = entry
        chosen = (senate if "senate" in (host or "") else house) or house or senate or []
        for lab in chosen:
            if lab not in out:
                out.append(lab)
    return out


if __name__ == "__main__":
    letters = by_digest()
    print(f"{len(letters)} letters written on a committee's behalf", file=sys.stderr)
    all_labels = Counter(lab for house, senate, _ in letters.values()
                          for lab in (house or senate or []))
    for (lab, n) in all_labels.most_common():
        print(f"{n:6}  {lab}")
    multi = sum(1 for house, senate, _ in letters.values()
                if len(house or senate or []) > 1)
    print(f"{multi} letters credited to more than one committee", file=sys.stderr)
    print(Counter(e[2] for e in letters.values()), file=sys.stderr)
