"""data/committee-rosters.csv (House) from house-roster-raw.csv (house_roster_parse.py).

One row per (congress, committee, subcommittee, role, member). Committee names
are normalised the same way as data/committee-chairs.csv (LAB below, copied
from house_build.py so the two files agree on what to call a committee across
the Congresses it was renamed in). bioguide_id and party are joined from
data/rosters/congress<N>-roster.csv by surname + state; left blank when no
single match is found there (a common surname on a large committee, or a
member the roster-join can't place) rather than guessed.
"""
import csv, re, glob, os, unicodedata
HERE = os.path.dirname(os.path.abspath(__file__))
P = os.environ.get("LETTERS_ROOT") or os.path.dirname(os.path.dirname(HERE))
LAB = {"Banking and Financial Services": "Financial Services", "Commerce": "Energy and Commerce",
       "Education and Labor": "Education and the Workforce", "Government Reform": "Oversight",
       "Oversight and Government Reform": "Oversight", "Oversight and Reform": "Oversight",
       "International Relations": "Foreign Affairs", "Resources": "Natural Resources",
       "Science": "Science, Space, and Technology", "Science and Technology": "Science, Space, and Technology",
       "Standards of Official Conduct": "Ethics", "Education and Workforce": "Education and the Workforce",
       "Oversight and Accountability": "Oversight", "Budget": "the Budget", "Judiciary": "the Judiciary",
       "Government Reform and Oversight": "Oversight", "House Oversight": "House Administration",
       "National Security": "Armed Services"}
ST = {"Alabama":"AL","Alaska":"AK","Arizona":"AZ","Arkansas":"AR","California":"CA","Colorado":"CO","Connecticut":"CT","Delaware":"DE","Florida":"FL","Georgia":"GA","Hawaii":"HI","Idaho":"ID","Illinois":"IL","Indiana":"IN","Iowa":"IA","Kansas":"KS","Kentucky":"KY","Louisiana":"LA","Maine":"ME","Maryland":"MD","Massachusetts":"MA","Michigan":"MI","Minnesota":"MN","Mississippi":"MS","Missouri":"MO","Montana":"MT","Nebraska":"NE","Nevada":"NV","New Hampshire":"NH","New Jersey":"NJ","New Mexico":"NM","New York":"NY","North Carolina":"NC","North Dakota":"ND","Ohio":"OH","Oklahoma":"OK","Oregon":"OR","Pennsylvania":"PA","Rhode Island":"RI","South Carolina":"SC","South Dakota":"SD","Tennessee":"TN","Texas":"TX","Utah":"UT","Vermont":"VT","Virginia":"VA","Washington":"WA","West Virginia":"WV","Wisconsin":"WI","Wyoming":"WY"}
SUF = {"jr", "sr", "ii", "iii", "iv"}


def sn(n):
    n = unicodedata.normalize("NFKD", n).encode("ascii", "ignore").decode()
    w = [x for x in re.sub(r"[^\w\s'-]", " ", n.lower()).split() if x not in SUF]
    return w[-1] if w else ""


ros = {}  # (congress, surname, state_abbrev) -> [(bioguide, party), ...]
for f in glob.glob(P + "/data/rosters/congress*-roster.csv"):
    n = int(re.search(r"congress(\d+)", f).group(1))
    for r in csv.DictReader(open(f)):
        if r["chamber"] == "House":
            ros.setdefault((n, sn(r["name"]), r["state"]), []).append((r["bioguide_id"], r["party"]))

out, miss = [], []
for r in csv.DictReader(open(os.path.join(HERE, "house-roster-raw.csv"))):
    name = LAB.get(r["committee"], r["committee"])
    com = "Committee on House Administration" if name == "House Administration" else "House Committee on " + name
    n = int(r["congress"])
    state = r["state"] if len(r["state"]) == 2 else ST.get(r["state"], "")
    cands = ros.get((n, sn(r["name"]), state), [])
    bioguide, party = (cands[0] if len(cands) == 1 else ("", ""))
    if not bioguide:
        miss.append((n, r["name"], state))
    out.append(["House", com, r["subcommittee"], r["role"], r["name"], bioguide, party, state, n,
                r["url"], r["asof"],
                f"Congressional Directory ({r['edition']}): the roster as printed"])

print(len(out), "rows;", len(miss), "unmatched against data/rosters (name kept, bioguide/party left blank)")
path = os.path.join(P, "data", "committee-rosters.csv")
header = ["chamber", "committee", "subcommittee", "role", "name", "bioguide", "party", "state",
          "congress", "url", "asof", "source"]
# other chambers' rows (a future senate_roster_build.py) are preserved the same way
# house_build.py preserves Senate rows in data/committee-chairs.csv: by chamber tag.
other_chamber_rows = []
if os.path.exists(path):
    existing = list(csv.reader(open(path)))
    if existing and existing[0] == header:
        other_chamber_rows = [r for r in existing[1:] if r and r[0] != "House"]
with open(path, "w", newline="") as fh:
    w = csv.writer(fh, lineterminator="\n")
    w.writerow(header)
    w.writerows(other_chamber_rows + out)
