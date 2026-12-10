"""One-off fix script for the #23 committee-letters batches 1-4 full QA
re-verification (retroactive, 9 December 2026).

Independently re-read all 36 digests in committee-letters batches 1-4
against the full 6-step QA process (letter determination, date, authorship,
recipient, subjects, title). 35 of 36 were confirmed correct as filed. One
correction is needed:

5SFEQYCRMTNEQNOWXSRCLYLKDUHJYHOG ("On Drug-Interdiction Assets in the
Transit Zone -- to Director Walters, 5 January 2006", Senate Caucus on
International Narcotics Control / Grassley). The filed topics kept four of
build/topics.py's tag() hits -- "Transportation", "Public transportation",
"Oceans" and "Nominations" -- without checking them against the letter's own
substantive text, the same trap qa/QA-analysis-subject-analysis.md's
"tag() can fire on a letter's furniture, not its content" section warns
about, just from a different source than committee letterhead boilerplate:

- "Transportation" and "Public transportation" matched on the word "transit"
  -- which appears only in the letter's own term "the Transit Zone" (the
  six-million-square-mile maritime drug corridor the letter is about), never
  in any sense connected to transportation policy, transit systems, or
  Amtrak (topics.py's own match list for these two labels).
- "Oceans" matched on the phrase "pacific ocean" -- which appears only in
  "the eastern Pacific Ocean" as a geographic description of part of the
  Transit Zone, not as a mention of ocean policy, conservation, or any of
  the other match phrases topics.py lists for this label.
- "Nominations" matched on "confirmation" -- a single passing reference to
  a different official's (James O'Gara's) confirmation hearing, raised only
  as context for why the letter's own concerns went unaddressed. The letter
  is not about nominations in any sense; this is exactly "a passing mention
  is not a topic" (qa/QA-analysis-subject-analysis.md's own words).

Run once: python3 build/reverify_batch1_4.py
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOPICS = ROOT / "vocabulary" / "letter-topics.csv"

DIGEST = "5SFEQYCRMTNEQNOWXSRCLYLKDUHJYHOG"
CORRECTED_TOPICS = "Navy;Mexico;Government Accountability Office;Office of National Drug Control Policy;Senate Caucus on International Narcotics Control"
SOURCE = (
    "corrected on full re-verification (Claude, #23 retroactive QA pass, "
    "9 December 2026): the filed row kept tag()'s 'Transportation', "
    "'Public transportation', 'Oceans' and 'Nominations' hits without "
    "tracing them to the letter's own substantive text -- all four are "
    "keyword-collision false positives (the letter's own 'Transit Zone' "
    "term matching 'transit'; 'the eastern Pacific Ocean' as a passing "
    "geographic descriptor matching 'pacific ocean'; a single passing "
    "mention of a different official's confirmation hearing matching "
    "'confirmation') rather than genuine subjects of a letter that is "
    "about Navy/Coast Guard/Customs drug-interdiction asset levels in "
    "that zone, not transportation, ocean, or nominations policy. "
    "'GAO' and 'DOD' were already correctly handled in the original row "
    "(GAO refiled by its full name, DOD dropped); this row keeps that "
    "and additionally drops the four unexamined hits above. Navy and "
    "Mexico remain -- both are directly and substantively discussed "
    "(Navy P-3 interdiction asset levels; Mexico as the transit country "
    "for ~75% of cocaine bound for the US) -- leaving 5 subjects, 2 of "
    "them topics (Navy, Mexico), still comfortably over the 4/2 minimum."
)


def main():
    with TOPICS.open("a", encoding="utf-8", newline="") as fh:
        fh.write(f'{DIGEST},{CORRECTED_TOPICS},"{SOURCE}"\n')
    print(f"Appended corrected topics row for {DIGEST}")


if __name__ == "__main__":
    main()
