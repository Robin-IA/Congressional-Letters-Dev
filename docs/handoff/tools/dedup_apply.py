"""#2869 batch 1: fold duplicate spellings into one preferred term each."""
import csv, io, json, sys
PLAN = json.load(open(sys.argv[1]))

def records(path):
    text = open(path, encoding="utf-8", newline="").read(); out = []; buf = []
    for line in text.split("\n"):
        buf.append(line); j = "\n".join(buf)
        if j.count('"') % 2 == 0: out.append(j); buf = []
    if out and out[-1] == "": out.pop()
    return [(t, next(csv.reader([t])) if t else []) for t in out]
def fmt(v):
    s = io.StringIO(); csv.writer(s, lineterminator="").writerow(v); return s.getvalue()
def edit(path, fn, extra=()):
    recs = records(path); head = recs[0][1]; out = [recs[0][0]]; n = 0
    for t, v in recs[1:]:
        r = fn(head, list(v))
        if r is None: out.append(t)
        elif r == []: n += 1
        else: out.append(fmt(r)); n += 1
    for v in extra: out.append(fmt(v)); n += 1
    open(path, "w", encoding="utf-8", newline="").write("\n".join(out) + "\n"); return n

def reviews(head, v):
    v += [""] * (len(head) - len(v)); r = dict(zip(head, v))
    if r.get("broader") in PLAN:
        r["broader"] = PLAN[r["broader"]]
        if not any(PLAN.get(p.partition("@")[0].rpartition(":")[2].strip()) for p in r["target"].split(";")):
            return [r[k] for k in head]
    parts = r["target"].split(";")
    def sub(p):
        core = p.partition("@")[0]; pre, _, lab = core.rpartition(":")
        lab2 = PLAN.get(lab.strip())
        return p.replace(lab.strip(), lab2) if lab2 else p
    new = ";".join(sub(p) for p in parts)
    if new == r["target"]: return None
    r["target"] = new; r["broader"] = ""
    r["reason"] = (r["reason"] + "; duplicate spelling folded in (#2869)").lstrip("; ")
    return [r[k] for k in head]
extra = [[var, "0", "merge", pref, "", "", "", "duplicate spelling of the same entity (#2869)", "accepted"]
         for var, pref in PLAN.items()]
print("reviews.csv:", edit("vocabulary/reviews.csv", reviews, extra))

def hier(head, v):
    if len(v) < 2: return None
    if v[0] in PLAN: return []
    if v[1] in PLAN: return [v[0], PLAN[v[1]]]
    return None
print("hierarchy.csv:", edit("vocabulary/hierarchy.csv", hier))

def col(name, multi):
    def fn(head, v):
        if name not in head: return None
        i = head.index(name)
        if len(v) <= i: return None
        if multi:
            parts = v[i].split(";"); new = ";".join(dict.fromkeys(PLAN.get(p.strip(), p) for p in parts))
        else:
            new = PLAN.get(v[i].strip(), v[i])
        if new == v[i]: return None
        v[i] = new; return v
    return fn
print("letter-recipients.csv:", edit("vocabulary/letter-recipients.csv", col("recipient", False)))
print("letter-topics.csv:", edit("vocabulary/letter-topics.csv", col("topics", True)))
print(len(PLAN), "variants folded into", len(set(PLAN.values())), "terms")
