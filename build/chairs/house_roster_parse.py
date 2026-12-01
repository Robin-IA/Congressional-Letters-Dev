"""House standing-committee full rosters + URL + as-of date from CDIR HTML (#1513).

Reads the same cached `cdir/*.htm` editions as house_parse.py (the full
STANDING COMMITTEES OF THE HOUSE section, not the stripped chair-only read),
and writes one row per (committee, subcommittee, role, member) to
house-roster-raw.csv.

Two roster formats are handled, both seen across the 105th-117th editions:
- "Name, of State." -- 106th-117th, and the 105th's full-committee rosters.
- The 105th's SUBCOMMITTEE rosters only: terser "Mr./Ms./Mrs. Surname", no
  state. Resolved by matching the surname against the enclosing full
  committee's own (already-parsed, full "of State") roster; left unresolved
  (name kept, state blank) when the surname is missing or ambiguous there.
"""
import re, glob, os, csv, html

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, "cdir")

HEADING_NEXT = re.compile(r"House Office Building|phone \d|, The Capitol|\bH-\d")
CHAIR_RE = re.compile(r"^\s*(.+?), of ([A-Za-z .]+?),\s*(Chair(?:man|woman)?)\s*\.?\s*$")
VICE_RE = re.compile(r"^\s*(.+?), of ([A-Za-z .]+?),\s*Vice Chair(?:man|woman)?\s*\.?\s*$")
TERSE_CHAIR_RE = re.compile(r"^\s*(?:Mr\.|Ms\.|Mrs\.|Miss)\s+([A-Za-z'.-]+),?\s*Chairman\.?\s*$")
TERSE_VICE_RE = re.compile(r"^\s*(?:Mr\.|Ms\.|Mrs\.|Miss)\s+([A-Za-z'.-]+),?\s*Vice Chairman\.?\s*$")
ASOF_RE = re.compile(r"[Cc]ommit+ee assignments as of ([A-Za-z]+ \d{1,2}, \d{4})")
URL_RE = re.compile(r'<a href="(https?://[^"]+)">')
NAME_RE = re.compile(r"((?:\[[^\]]+\]|[A-Z][^,\[]*?)), of ([A-Za-z .]+?)\.")
TERSE_NAME_RE = re.compile(r"(?:Mr\.|Ms\.|Mrs\.|Miss)\s+([A-Za-z'.-]+)")


def _surname(full_name):
    w = re.sub(r"[^\w\s'.-]", " ", full_name).split()
    w = [x for x in w if x.lower().rstrip(".") not in ("jr", "sr", "ii", "iii", "iv")]
    return w[-1].lower() if w else ""


def _resolve_full_format(c):
    left_text = " ".join(c.get("_left", []))
    right_text = " ".join(c.get("_right", []))
    members = []
    for col in (left_text, right_text):
        for nm in NAME_RE.findall(col):
            name = re.sub(r"\s+", " ", nm[0]).strip()
            state = re.sub(r"\s+", " ", nm[1]).strip()
            members.append((name, state))
    return members


def parse_file(path):
    raw = open(path, encoding="utf-8", errors="replace").read()
    url_by_line = {}
    for i, l in enumerate(raw.split("\n")):
        m = URL_RE.search(l)
        if m:
            url_by_line[i] = m.group(1)
    text = html.unescape(re.sub(r"<[^>]*>", "", raw))
    lines = text.split("\n")

    if "STANDING COMMITTEES OF THE HOUSE" not in text:
        return None
    m = re.search(r"Congressional Directory for the (\d+)", text)
    congress = int(m.group(1)) if m else None
    am = ASOF_RE.search(text)
    # the 105th edition prints no "assignments as of" line at all; fall back to the
    # edition's own issue date (the CDIR-YYYY-MM-DD filename), which is at least as
    # exact as "a change between editions is not dated" already is for chairs.
    edition_date = os.path.basename(path)[len("CDIR-"):-4]
    asof = am.group(1) if am else edition_date

    committees = []
    cur = None
    parent_members = []
    i, n = 0, len(lines)
    in_sub = False
    while i < n:
        l = lines[i]
        s = l.strip()
        if s and l.startswith(" " * 4) and len(s) < 70 and not CHAIR_RE.match(l) \
                and not VICE_RE.match(l) and not s.endswith(".") \
                and not s.startswith(("[", "http")) and "SUBCOMMITTEE" not in s.upper():
            nxt3 = " ".join(x.strip() for x in lines[i + 1:i + 4])
            is_committee_head = bool(HEADING_NEXT.search(nxt3))
            j = i + 1
            while j < n and not lines[j].strip():
                j += 1
            is_sub_head = in_sub and j < n and (CHAIR_RE.match(lines[j]) or TERSE_CHAIR_RE.match(lines[j]))
            if is_committee_head or is_sub_head:
                base = {"congress": congress, "edition": os.path.basename(path)[:-4], "asof": asof,
                        "url": None, "chair": None, "chair_state": None,
                        "vice_chair": None, "vice_chair_state": None, "members": []}
                if is_committee_head:
                    cur = {**base, "committee": s, "subcommittee": None}
                    committees.append(cur)
                    in_sub = False
                else:
                    cur = {**base, "committee": committees[-1]["committee"], "subcommittee": s,
                           "_parent_members": parent_members}
                    committees.append(cur)
                i += 1
                continue
        if re.match(r"^\s*SUBCOMMITTEES?\s*$", l, re.I):
            in_sub = True
            if committees and committees[-1]["subcommittee"] is None:
                parent_members = _resolve_full_format(committees[-1])
            i += 1
            continue
        if cur is not None:
            if cur["url"] is None and i in url_by_line:
                cur["url"] = url_by_line[i]
            cm, vm = CHAIR_RE.match(l), VICE_RE.match(l)
            tcm, tvm = TERSE_CHAIR_RE.match(l), TERSE_VICE_RE.match(l)
            if vm:
                cur["vice_chair"], cur["vice_chair_state"] = vm.group(1).strip(), vm.group(2).strip()
            elif cm and cur["chair"] is None:
                cur["chair"], cur["chair_state"] = cm.group(1).strip(), cm.group(2).strip()
            elif tvm and cur["vice_chair"] is None:
                cur["vice_chair"] = tvm.group(1).strip()
            elif tcm and cur["chair"] is None:
                cur["chair"] = tcm.group(1).strip()
            elif s and not s.startswith(("[[Page", "*Commit")) and cur["chair"] is not None \
                    and "ex officio" not in s.lower() and not re.match(r"^\s*SUBCOMMITTEES?\s*$", l, re.I):
                gap = re.search(r"\S(\s{4,})\S", l)
                split_at = gap.start(1) if gap else len(l)
                cur.setdefault("_left", []).append(l[:split_at])
                cur.setdefault("_right", []).append(l[split_at:])
        i += 1

    for c in committees:
        members = _resolve_full_format(c)
        left_text = " ".join(c.pop("_left", []))
        right_text = " ".join(c.pop("_right", []))
        if not members and (left_text.strip() or right_text.strip()):
            by_surname = {}
            for nm, st in c.pop("_parent_members", []):
                by_surname.setdefault(_surname(nm), []).append((nm, st))
            for col in (left_text, right_text):
                for surname in TERSE_NAME_RE.findall(col):
                    cands = by_surname.get(surname.lower().rstrip("."), [])
                    members.append(cands[0] if len(cands) == 1 else (surname, ""))
        c.pop("_parent_members", None)
        c["members"] = members
    # exclude false-positive "headings" picked up from staff-listing text between committees
    committees = [c for c in committees if c["chair"] or c["members"]]
    return congress, committees


if __name__ == "__main__":
    out = []
    for path in sorted(glob.glob(D + "/CDIR-*.htm")):
        res = parse_file(path)
        if res is None:
            continue
        congress, committees = res
        edition = os.path.basename(path)[:-4]
        for c in committees:
            if c["chair"]:
                out.append([congress, c["committee"], c["subcommittee"] or "", "chair",
                            c["chair"], c["chair_state"] or "", c["url"] or "", c["asof"] or "", edition])
            if c["vice_chair"]:
                out.append([congress, c["committee"], c["subcommittee"] or "", "vice chair",
                            c["vice_chair"], c["vice_chair_state"] or "", c["url"] or "", c["asof"] or "", edition])
            for name, state in c["members"]:
                out.append([congress, c["committee"], c["subcommittee"] or "", "member",
                            name, state, c["url"] or "", c["asof"] or "", edition])
    path = os.path.join(HERE, "house-roster-raw.csv")
    with open(path, "w", newline="") as fh:
        csv.writer(fh, lineterminator="\n").writerows(
            [["congress", "committee", "subcommittee", "role", "name", "state", "url", "asof", "edition"]] + out)
    print(len(out), "rows ->", path)
