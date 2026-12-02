#!/usr/bin/env python3
"""Heuristic classification of the jessejacksonjr.org creadpr.cgi items (#13).

Not a hand-read of all 7,451 items. Applies, programmatically, the signals
Robin's 16 November 2026 comment on #13 and
qa/QA-analysis-letter-determination.md give for telling a genuine official
letter from a press release, a campaign letter, or an article:

- is_letter: an addressee (salutation / inside address) AND a signer.
- official vs campaign: "Member of Congress" / "Congressman" signature and
  policy/legislative language vs. solicitation language ("contribute",
  "volunteer", "paid for by", "Jackson for Congress", "Campaign 2000").

Every row is written to the classification CSV regardless of confidence, so
the judgment call is reviewable. Of the 20 "official_letter" rows this script
produced, each was then read by hand (#13's issue comment has the reasoning
for every one): 12 confirmed and filed (build/jackson_org_pdf.py), 7 held for
a further human read, 1 reclassified as campaign material once read in full.

RUNNING THIS AGAIN OVERWRITES THOSE BY-HAND DECISIONS. The committed
harvest/letters/jackson-org-classification.csv already carries them
(classification "official_letter"/confidence "confirmed", or
classification "held_for_review") over this script's raw output. Re-run it
only to re-classify from scratch, and reapply the by-hand overrides from the
issue comment afterward -- or extend CONFIRMED/HELD_FOR_REVIEW in
build/jackson_org_pdf.py and leave this file's own output alone.
"""
import json, re, csv, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# Outside the repository: the Mac's slow, resumable fetch of every
# query/creadpr.cgi item (see its own fetch.py docstring there).
SRC = Path("/Users/robinfay/explorer-checks/jackson-org/pages.jsonl")
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "harvest" / "letters" / "jackson-org-classification.csv"

SALUTATION_RE = re.compile(
    r"\bDear\s+(Mr|Mrs|Ms|Dr|Senator|Representative|Congressman|"
    r"Congresswoman|Secretary|Speaker|Chairman|Colleague|Editor|Friend|Sir|Madam)"
    r"[.:,\s]"
    r"|\bTo\s+the\s+Editor\b|\bDear\s+[A-Z][a-z]+\s*[,:]", re.I)

INSIDE_ADDRESS_RE = re.compile(
    r"\b(The Honorable|President|Secretary|Speaker|Chairman|U\.S\. House of "
    r"Representatives|United States Senate|The White House)\b")

SIGNER_OFFICIAL_RE = re.compile(
    r"(Member of Congress|U\.S\.\s*Congressman|United States Congressman|"
    r"Congressman Jesse Jackson|Congressman Jackson)", re.I)

SIGNOFF_RE = re.compile(r"\b(Sincerely|Respectfully)\b", re.I)

# NOTE: every page on the site ends "Paid for and maintained by Jesse
# Jackson, Jr. for Congress" (the issue's own finding) -- that boilerplate
# footer is deliberately EXCLUDED here, since it appears on official letters
# too and cannot discriminate. Only solicitation language actually inside the
# body counts as a campaign signal.
CAMPAIGN_RE = re.compile(
    r"(Campaign\s?2000\b|contribute\s+(today|now|\$)|make a (contribution|donation)|"
    r"volunteer for (my|the|our) campaign|vote for (me|Jesse)|re-?elect (me|jesse)|"
    r"your (contribution|support) (is needed|makes)|campaign headquarters|"
    r"send (your|a) (contribution|check)|donate (today|now|online)|"
    r"FEC\b|federal election commission)", re.I)

FOOTER_RE = re.compile(
    r"\s*Paid for and maintained by Jesse Jackson,?\s*Jr\.? for Congress.*$", re.I)

POLICY_RE = re.compile(
    r"\b(H\.?R\.?\s?\d|S\.\s?\d|legislation|bill\b|committee|hearing|"
    r"Congress(?:ional)?|appropriation|amendment|resolution|policy|"
    r"Department of|Secretary|Administration)\b", re.I)

NOT_LETTER_STRONG = re.compile(
    r"(For Immediate Release|Contact:\s|###|Washington,?\s*D\.?C\.?\s*[-—]\s*"
    r"(Congressman|Rep\.|Representative) Jesse)", re.I)


def classify(rec):
    text = FOOTER_RE.sub("", rec.get("text") or "")
    title = rec.get("title") or ""
    category = rec.get("category") or ""

    has_salutation = bool(SALUTATION_RE.search(text))
    has_inside_addr = bool(INSIDE_ADDRESS_RE.search(text[:1500]))
    has_signoff = bool(SIGNOFF_RE.search(text))
    has_official_signer = bool(SIGNER_OFFICIAL_RE.search(text))
    has_campaign = bool(CAMPAIGN_RE.search(text))
    has_policy = bool(POLICY_RE.search(text))

    is_letter = has_salutation and (has_signoff or has_official_signer)

    notes = []
    if category == "Civil War Article":
        return "not_letter", "high", "category: Civil War Article (recurring column, not correspondence)"
    if not is_letter:
        reason = "no salutation" if not has_salutation else "no signoff/signer found"
        conf = "high" if not has_salutation and not has_inside_addr else "medium"
        if NOT_LETTER_STRONG.search(text[:800]):
            conf = "high"
            reason += "; reads as a press release (dateline/For Immediate Release)"
        return "not_letter", conf, reason

    # It is letter-shaped. Decide official vs campaign.
    if has_campaign and not has_official_signer:
        conf = "high" if not has_policy else "medium"
        return "campaign_letter", conf, "solicitation/campaign language" + (
            "; also has policy language, check by hand" if has_policy else "")

    if has_official_signer and not has_campaign:
        conf = "high" if (has_inside_addr or category == "Press Release") else "medium"
        return "official_letter", conf, "signed 'Member of Congress'/'Congressman'" + (
            "; inside address present" if has_inside_addr else "") + (
            "; category=Press Release" if category == "Press Release" else "")

    if has_official_signer and has_campaign:
        return "official_letter", "low", "official signer AND campaign language both present; needs a human read"

    # Letter-shaped, no clear official signer, no campaign language.
    if has_inside_addr and has_policy and category == "Press Release":
        return "official_letter", "medium", "salutation + inside address + policy language, category=Press Release, but no explicit 'Member of Congress' signoff found"
    return "official_letter", "low", "letter-shaped (salutation+signoff) but signer/affiliation unclear; needs a human read"


def main():
    rows = []
    with SRC.open(encoding="utf-8") as fh:
        for line in fh:
            rec = json.loads(line)
            cls, conf, reason = classify(rec)
            rows.append({
                "id": rec["id"], "title": rec.get("title", ""),
                "date_raw": rec.get("date", ""), "category": rec.get("category", ""),
                "classification": cls, "confidence": conf, "reason": reason,
                "timestamp": rec.get("timestamp", ""), "url": rec.get("url", ""),
            })
    with OUT.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["id", "title", "date_raw", "category",
                                           "classification", "confidence", "reason",
                                           "timestamp", "url"])
        w.writeheader()
        w.writerows(rows)

    import collections
    c = collections.Counter((r["classification"], r["confidence"]) for r in rows)
    print(f"{len(rows)} total")
    for k, v in sorted(c.items()):
        print(k, v)

if __name__ == "__main__":
    main()
