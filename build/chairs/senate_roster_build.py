"""Senate rows of data/committee-rosters.csv from senate-roster-raw.csv (senate_roster_parse.py).

Parallel to house_roster_build.py. One row per (congress, committee,
subcommittee, role, member). ``LAB`` normalises committee-name spelling drift
seen across the 105th-117th editions (an added Oxford comma from the 107th
on, a plain rename, or one edition -- the 109th -- printing "Committee on
Indian Affairs" where every other heading omits "Committee on") to the
spelling already used in ``vocabulary/terms.csv``. bioguide_id and party are
joined from ``data/rosters/congress<N>-roster.csv`` by surname + state;
left blank when no single match is found there, same as the House build.
"""
import csv, re, glob, os, unicodedata
HERE = os.path.dirname(os.path.abspath(__file__))
P = os.environ.get("LETTERS_ROOT") or os.path.dirname(os.path.dirname(HERE))
LAB = {"Agriculture, Nutrition and Forestry": "Agriculture, Nutrition, and Forestry",
       "Banking, Housing and Urban Affairs": "Banking, Housing, and Urban Affairs",
       "Commerce, Science and Transportation": "Commerce, Science, and Transportation",
       "Committee on Indian Affairs": "Indian Affairs",
       "Health, Education, Labor and Pensions": "Health, Education, Labor, and Pensions",
       "Labor and Human Resources": "Health, Education, Labor, and Pensions",
       "Governmental Affairs": "Homeland Security and Governmental Affairs",
       "Small Business": "Small Business and Entrepreneurship",
       "Judiciary": "the Judiciary", "Budget": "the Budget"}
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
        if r["chamber"] == "Senate":
            ros.setdefault((n, sn(r["name"]), r["state"]), []).append((r["bioguide_id"], r["party"]))

vocab = {r["label"] for r in csv.DictReader(open(P + "/vocabulary/terms.csv"))}
out, miss, not_in_vocab = [], [], set()
for r in csv.DictReader(open(os.path.join(HERE, "senate-roster-raw.csv"))):
    name = LAB.get(r["committee"], r["committee"])
    com = "Senate Committee on " + name
    if com not in vocab:
        not_in_vocab.add(com)
    n = int(r["congress"])
    state = r["state"] if len(r["state"]) == 2 else ST.get(r["state"], "")
    cands = ros.get((n, sn(r["name"]), state), [])
    bioguide, party = (cands[0] if len(cands) == 1 else ("", ""))
    if not bioguide:
        miss.append((n, r["name"], state))
    out.append(["Senate", com, r["subcommittee"], r["role"], r["name"], bioguide, party, state, n,
                r["url"], r["asof"],
                f"Congressional Directory ({r['edition']}): the roster as printed"])

print(len(out), "rows;", len(miss), "unmatched against data/rosters (name kept, bioguide/party left blank)")
print("labels not in vocabulary:", sorted(not_in_vocab))
path = os.path.join(P, "data", "committee-rosters.csv")
header = ["chamber", "committee", "subcommittee", "role", "name", "bioguide", "party", "state",
          "congress", "url", "asof", "source"]
other_chamber_rows = []
if os.path.exists(path):
    existing = list(csv.reader(open(path)))
    if existing and existing[0] == header:
        other_chamber_rows = [r for r in existing[1:] if r and r[0] != "Senate"]
with open(path, "w", newline="") as fh:
    w = csv.writer(fh, lineterminator="\n")
    w.writerow(header)
    w.writerows(other_chamber_rows + out)
