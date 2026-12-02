"""118th/119th rows of data/committee-rosters.csv from committee-roster-txt-raw.csv
(committee_txt_parse.py's read of the Congressional Directory's full text --
neither edition publishes the HTML `STANDING COMMITTEES OF THE HOUSE`/
`SENATECOMMITTEES` sections house_roster_build.py/senate_roster_build.py read).

Same join as those two scripts: bioguide_id and party from
data/rosters/congress<N>-roster.csv by surname and state, left blank when no
single match is found there rather than guessed. Committee-name spelling is
normalised the same way (an apostrophe style fix the full text needs that the
HTML sections didn't -- the 118th prints a curly apostrophe in "Veterans'
Affairs", the 119th a straight one; both are written straight here, matching
vocabulary/terms.csv) plus the same House/Senate LAB renames
house_roster_build.py/senate_roster_build.py already use, since the 118th and
119th use the same committee names the 117th's HTML section does.

No committee URL or roster "as of" date is read from the full text (neither
layout -- the 118th's run-on blob, the 119th's two-column lines -- makes
either easy to place against the right committee the way the HTML sections'
own markup does); every row's `asof` is the edition's own issue date instead,
and `url` is left blank.
"""
import csv, re, glob, os, unicodedata
HERE = os.path.dirname(os.path.abspath(__file__))
P = os.environ.get("LETTERS_ROOT") or os.path.dirname(os.path.dirname(HERE))

HOUSE_LAB = {"Oversight and Government Reform": "Oversight", "Oversight and Reform": "Oversight",
             "Oversight and Accountability": "Oversight", "Education and Workforce": "Education and the Workforce",
             "Education and the Workforce": "Education and the Workforce",
             "Budget": "the Budget", "Judiciary": "the Judiciary"}
SENATE_LAB = {"Agriculture, Nutrition and Forestry": "Agriculture, Nutrition, and Forestry",
              "Banking, Housing and Urban Affairs": "Banking, Housing, and Urban Affairs",
              "Commerce, Science and Transportation": "Commerce, Science, and Transportation",
              "Governmental Affairs": "Homeland Security and Governmental Affairs",
              "Small Business": "Small Business and Entrepreneurship",
              "Judiciary": "the Judiciary", "Budget": "the Budget"}
ST = {"Alabama":"AL","Alaska":"AK","Arizona":"AZ","Arkansas":"AR","California":"CA","Colorado":"CO","Connecticut":"CT","Delaware":"DE","Florida":"FL","Georgia":"GA","Hawaii":"HI","Idaho":"ID","Illinois":"IL","Indiana":"IN","Iowa":"IA","Kansas":"KS","Kentucky":"KY","Louisiana":"LA","Maine":"ME","Maryland":"MD","Massachusetts":"MA","Michigan":"MI","Minnesota":"MN","Mississippi":"MS","Missouri":"MO","Montana":"MT","Nebraska":"NE","Nevada":"NV","New Hampshire":"NH","New Jersey":"NJ","New Mexico":"NM","New York":"NY","North Carolina":"NC","North Dakota":"ND","Ohio":"OH","Oklahoma":"OK","Oregon":"OR","Pennsylvania":"PA","Rhode Island":"RI","South Carolina":"SC","South Dakota":"SD","Tennessee":"TN","Texas":"TX","Utah":"UT","Vermont":"VT","Virginia":"VA","Washington":"WA","West Virginia":"WV","Wisconsin":"WI","Wyoming":"WY"}
SUF = {"jr", "sr", "ii", "iii", "iv"}
EDITION_DATE = {"CDIR-2024-04-25": "2024-04-25", "CDIR-2026-02-20": "2026-02-20"}


def sn(n):
    n = unicodedata.normalize("NFKD", n).encode("ascii", "ignore").decode()
    w = [x for x in re.sub(r"[^\w\s'-]", " ", n.lower()).split() if x not in SUF]
    return w[-1] if w else ""


ros = {}  # (chamber, congress, surname, state_abbrev) -> [(bioguide, party), ...]
for f in glob.glob(P + "/data/rosters/congress*-roster.csv"):
    n = int(re.search(r"congress(\d+)", f).group(1))
    for r in csv.DictReader(open(f)):
        ros.setdefault((r["chamber"], n, sn(r["name"]), r["state"]), []).append((r["bioguide_id"], r["party"]))

vocab = {r["label"] for r in csv.DictReader(open(P + "/vocabulary/terms.csv"))}
out, miss, not_in_vocab = [], [], set()
for r in csv.DictReader(open(os.path.join(HERE, "committee-roster-txt-raw.csv"))):
    name = r["committee"].replace("’", "'")
    lab = HOUSE_LAB if r["chamber"] == "House" else SENATE_LAB
    name = lab.get(name, name)
    com = "Committee on House Administration" if name == "House Administration" \
        else f"{r['chamber']} Committee on {name}"
    if com not in vocab:
        not_in_vocab.add(com)
    n = int(r["congress"])
    cands = ros.get((r["chamber"], n, sn(r["name"]), r["state"]), [])
    bioguide, party = (cands[0] if len(cands) == 1 else ("", ""))
    if not bioguide:
        miss.append((r["chamber"], n, r["name"], r["state"]))
    out.append([r["chamber"], com, r["subcommittee"], r["role"], r["name"], bioguide, party, r["state"], n,
                "", EDITION_DATE.get(r["edition"], r["edition"]),
                f"Congressional Directory ({r['edition']}, full text): the roster as printed"])

print(len(out), "rows;", len(miss), "unmatched against data/rosters (name kept, bioguide/party left blank)")
print("labels not in vocabulary:", sorted(not_in_vocab))
path = os.path.join(P, "data", "committee-rosters.csv")
header = ["chamber", "committee", "subcommittee", "role", "name", "bioguide", "party", "state",
          "congress", "url", "asof", "source"]
other_rows = []
if os.path.exists(path):
    existing = list(csv.reader(open(path)))
    if existing and existing[0] == header:
        other_rows = [r for r in existing[1:] if r and not (r[8] in ("118", "119"))]
with open(path, "w", newline="") as fh:
    w = csv.writer(fh, lineterminator="\n")
    w.writerow(header)
    w.writerows(other_rows + out)
