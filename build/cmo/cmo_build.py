"""data/caucus-officers.csv from cmo-raw.csv (cmo_parse.py's read of the House
Committee on House Administration's CMO registry, #1513).

A deliberately separate file from data/committee-rosters.csv: a CMO
registration gives only its officers, never full membership, and conflating
that with the Congressional Directory's full committee rosters would
misrepresent what's actually known for each, per the issue's own methodology
discussion. Every row's `source` says which PDF it came from, every row's
`role` is `officer` (the registry doesn't reliably distinguish chair from
co-chair -- see cmo_parse.py's own docstring), and there is no `membership`
column at all: full caucus membership isn't published anywhere for most of
this period.

bioguide_id and party are joined from data/rosters/congress<N>-roster.csv by
surname alone within the officer's own chamber and Congress -- there is no
state printed anywhere in the registry to disambiguate a shared surname the
way the committee rosters' own state column does, so the match rate here is
necessarily a little lower for exactly that reason; left blank rather than
guessed when more than one candidate shares a surname.
"""
import csv, re, glob, os, unicodedata
HERE = os.path.dirname(os.path.abspath(__file__))
P = os.environ.get("LETTERS_ROOT") or os.path.dirname(os.path.dirname(HERE))
SUF = {"jr", "sr", "ii", "iii", "iv"}


def sn(n):
    n = unicodedata.normalize("NFKD", n).encode("ascii", "ignore").decode()
    w = [x for x in re.sub(r"[^\w\s'-]", " ", n.lower()).split() if x not in SUF]
    return w[-1] if w else ""


ros = {}  # (chamber, congress, surname) -> [(bioguide, party, state), ...]
for f in glob.glob(P + "/data/rosters/congress*-roster.csv"):
    n = int(re.search(r"congress(\d+)", f).group(1))
    for r in csv.DictReader(open(f)):
        ros.setdefault((r["chamber"], n, sn(r["name"])), []).append(
            (r["bioguide_id"], r["party"], r["state"]))

out, miss = [], []
for r in csv.DictReader(open(os.path.join(HERE, "cmo-raw.csv"))):
    n = int(r["congress"])
    cands = ros.get((r["chamber"], n, sn(r["name"])), [])
    bioguide, party, state = (cands[0] if len(cands) == 1 else ("", "", ""))
    if not bioguide:
        miss.append((r["chamber"], n, r["name"]))
    out.append([n, r["caucus"], r["chamber"], r["role"], r["name"], bioguide, party, state,
                f"House Committee on House Administration, Congressional Member Organizations "
                f"list ({r['source']}): officers as printed"])

print(len(out), "rows;", len(miss), "unmatched against data/rosters (name kept, bioguide/party left blank)")
path = os.path.join(P, "data", "caucus-officers.csv")
header = ["congress", "caucus", "chamber", "role", "name", "bioguide", "party", "state", "source"]
with open(path, "w", newline="") as fh:
    w = csv.writer(fh, lineterminator="\n")
    w.writerow(header)
    w.writerows(out)
