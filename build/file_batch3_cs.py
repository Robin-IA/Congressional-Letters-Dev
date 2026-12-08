#!/usr/bin/env python3
"""One-off: file the 16 chinaselectcommittee.house.gov committee letters
read and QA'd by hand for #23 batch 3 (2026-12-08), plus the one true
duplicate found among them. Appends rows to the vocabulary CSVs, same
mechanism batches 1/2 used. Run once.
"""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VOCAB = ROOT / "vocabulary"
SRC = "Claude, #23 committee-letters batch 3"

SELECT_CTTE = "House Select Committee on the Chinese Communist Party"
CECC = "Congressional-Executive Commission on China"
SMALL_BIZ = "House Committee on Small Business"
SCI_TECH = "House Committee on Science, Space, and Technology"

# ---------------------------------------------------------------- authors
AUTHORS = [
    # NVIDIA letter: joint committee letter, chair + ranking member
    ("6ML7GRVSN32F6DDAHTUNF4VDJXRKNUML", "M001194", "chair", "high",
     "signature block: Chairman, House Select Committee on the Chinese Communist Party"),
    ("6ML7GRVSN32F6DDAHTUNF4VDJXRKNUML", "K000391", "ranking_member", "high",
     "signature block: Ranking Member, House Select Committee on the Chinese Communist Party"),
    # UK Ambassador letter: two individual members, no official capacity invoked
    ("ZFRKIU42CPMBXHCEMLEH7BR3JKIALANN", "S000522", "cosigner", "high",
     "signature block: Christopher Smith, Member of Congress"),
    ("ZFRKIU42CPMBXHCEMLEH7BR3JKIALANN", "M001194", "cosigner", "high",
     "signature block: John Moolenaar, Member of Congress"),
    # Somaliland vs Somalia: CECC co-chair + Select Committee chair
    ("MAS3PD2F4DBB4UUA2YWC6A5XSBWICRHC", "S000522", "cosigner", "high",
     "signature block: Co-Chair, Congressional-Executive Commission on China"),
    ("MAS3PD2F4DBB4UUA2YWC6A5XSBWICRHC", "M001194", "chair", "high",
     "signature block: Chairman, Select Committee on China (House Select Committee on the Chinese Communist Party)"),
]
# University transparency series: Moolenaar alone, as committee chair
UNIV_DIGESTS = [
    "JZ75RAD4MYLZOXBIKPUOEEBSO3GBD7CU",  # Pines / Maryland
    "UXNIQFGDQGKVBDHCV5B4Y5NB223WJTYW",  # Killeen / UIUC (primary; 7SC4... is its duplicate)
    "DLYUOTJWSFTCUTYTPDVFG7QZGXRGDXDO",  # Folt / USC
    "RICYA6DIFGX36CBJBBNXIT5BQFPIYFDX",  # Chiang / Purdue
    "A44PGWBUNNZDNCRGECCB57ZYVRDFQCR5",  # Levin / Stanford
    "ZLMFVC5R4WOW5XDQFSJMXSDI4LNM4IWC",  # Jahanian / CMU
]
for d in UNIV_DIGESTS:
    AUTHORS.append((d, "M001194", "chair", "high",
                     "signature block: Chairman, House Select Committee on the CCP"))

# SBIR/STTR series: three committee chairs signing jointly
SBIR_DIGESTS = [
    "G7HKW5C4JD3ZWNHZAEYQZM5RGTZAX22N",  # Education
    "2B74CRXEXXHWS5ZBZCCZWLI6MBOZJIPA",  # Defense
    "ORMKCAHIIKY2YTCE4YYP6X6MQJGN2ROZ",  # Commerce
    "XDN3BWYSAACEK4GPXAGCAPAYGZSWGOD3",  # Agriculture
    "EJ7COEXRMCLCKUE6TU2XBEPRNZC772H4",  # Homeland Security
    "GMZHARBJWXUR5DUMM5CJUASTU3K363MX",  # EPA
    "ZLIVYSBBW42H4HOOMHFJSFG7HS67DOPO",  # Transportation
]
for d in SBIR_DIGESTS:
    AUTHORS.append((d, "W000816", "chair", "high",
                     "signature block: Chairman, Committee on Small Business"))
    AUTHORS.append((d, "B001291", "chair", "high",
                     "signature block: Chairman, Committee on Science, Space, and Technology"))
    AUTHORS.append((d, "M001194", "chair", "high",
                     "signature block: Chairman, Select Committee on the CCP"))

# ---------------------------------------------------------------- dates
DATES = [
    ("6ML7GRVSN32F6DDAHTUNF4VDJXRKNUML", "2025-04-16", "day", SRC),
    ("ZFRKIU42CPMBXHCEMLEH7BR3JKIALANN", "2025-02-26", "day", SRC),
    ("MAS3PD2F4DBB4UUA2YWC6A5XSBWICRHC", "2025-09-02", "day", SRC),
]
for d in UNIV_DIGESTS:
    DATES.append((d, "2025-03-19", "day", SRC))
for d in SBIR_DIGESTS:
    DATES.append((d, "2025-02-26", "day", SRC))

# ---------------------------------------------------------------- recipients
RECIPIENTS = [
    ("6ML7GRVSN32F6DDAHTUNF4VDJXRKNUML", "Nvidia", "address block: Mr. Jensen Huang, Chief Executive Officer, NVIDIA Corporation", ""),
    ("ZFRKIU42CPMBXHCEMLEH7BR3JKIALANN", "Embassy of the United Kingdom", "address block: His Excellency Lord (Peter) Mandelson, Ambassador of the United Kingdom", ""),
    ("MAS3PD2F4DBB4UUA2YWC6A5XSBWICRHC", "Department of State", "address block: The Honorable Marco Rubio, United States Secretary of State", ""),
    ("JZ75RAD4MYLZOXBIKPUOEEBSO3GBD7CU", "University of Maryland", "address block: Dr. Darryll J. Pines, President, University of Maryland", ""),
    ("UXNIQFGDQGKVBDHCV5B4Y5NB223WJTYW", "University of Illinois", "address block: Dr. Timothy K. Killeen, President, University of Illinois Urbana-Champaign", ""),
    ("DLYUOTJWSFTCUTYTPDVFG7QZGXRGDXDO", "University of Southern California", "address block: Dr. Carol Folt, President, University of Southern California", ""),
    ("RICYA6DIFGX36CBJBBNXIT5BQFPIYFDX", "Purdue University", "address block: Dr. Mung Chiang, President, Purdue University", ""),
    ("A44PGWBUNNZDNCRGECCB57ZYVRDFQCR5", "Stanford University", "address block: Dr. Jonathan Levin, President, Stanford University", ""),
    ("ZLMFVC5R4WOW5XDQFSJMXSDI4LNM4IWC", "Carnegie Mellon University", "address block: Farnam Jahanian, President, Carnegie Mellon University", ""),
    ("G7HKW5C4JD3ZWNHZAEYQZM5RGTZAX22N", "Department of Education", "address block: Denise L. Carter, Acting Secretary, U.S. Department of Education", ""),
    ("2B74CRXEXXHWS5ZBZCCZWLI6MBOZJIPA", "Department of Defense", "address block: The Honorable Pete B. Hegseth, Secretary, U.S. Department of Defense", ""),
    ("ORMKCAHIIKY2YTCE4YYP6X6MQJGN2ROZ", "Department of Commerce", "address block: The Honorable Howard W. Lutnick, Secretary, U.S. Department of Commerce", ""),
    ("XDN3BWYSAACEK4GPXAGCAPAYGZSWGOD3", "Department of Agriculture", "address block: The Honorable Brooke L. Rollins, Secretary, U.S. Department of Agriculture", ""),
    ("EJ7COEXRMCLCKUE6TU2XBEPRNZC772H4", "Department of Homeland Security", "address block: The Honorable Kristi L. Noem, Secretary, U.S. Department of Homeland Security", ""),
    ("GMZHARBJWXUR5DUMM5CJUASTU3K363MX", "Environmental Protection Agency", "address block: The Honorable Lee M. Zeldin, Administrator, U.S. Environmental Protection Agency", ""),
    ("ZLIVYSBBW42H4HOOMHFJSFG7HS67DOPO", "Department of Transportation", "address block: The Honorable Sean P. Duffy, Secretary, U.S. Department of Transportation", ""),
]

# ---------------------------------------------------------------- titles
# Role phrase added for every signer filed with an institutional role
# (chair/ranking_member/acting_chair/acting_ranking_member/vice_chairman) --
# matching batches 1/2's "...as Chairman and Ranking Member of the
# [Committee], D Month YYYY" style. The UK Ambassador letter is the one
# exception: its signers are filed as plain cosigners (no institutional
# role invoked in the signature block), so it correctly carries no role
# phrase. No exact precedent existed yet for three chairs from three
# different committees signing one letter together (the SBIR/STTR series):
# this batch establishes "as Chairmen of the [Committee], the [Committee],
# and the [Committee]" for that case (Robin, 2026-12-08 review on PR #1889).
TITLES = {
    "6ML7GRVSN32F6DDAHTUNF4VDJXRKNUML": "On NVIDIA Chip Exports to DeepSeek-Linked Entities — to NVIDIA, as Chairman and Ranking Member of the House Select Committee on the Chinese Communist Party, 16 April 2025",
    "ZFRKIU42CPMBXHCEMLEH7BR3JKIALANN": "On the Proposed Chinese Embassy in London and Jimmy Lai's Detention — to the Embassy of the United Kingdom, 26 February 2025",
    "MAS3PD2F4DBB4UUA2YWC6A5XSBWICRHC": "On Distinguishing Somaliland From Somalia in State Department Travel Advisories — to Secretary Rubio, as Co-Chair of the Congressional-Executive Commission on China and Chairman of the House Select Committee on the Chinese Communist Party, 2 September 2025",
    "JZ75RAD4MYLZOXBIKPUOEEBSO3GBD7CU": "On Transparency From Universities on National Security Risks Posed by Chinese Nationals in STEM Programs — to University of Maryland, as Chairman of the House Select Committee on the Chinese Communist Party, 19 March 2025",
    "UXNIQFGDQGKVBDHCV5B4Y5NB223WJTYW": "On Transparency From Universities on National Security Risks Posed by Chinese Nationals in STEM Programs — to University of Illinois, as Chairman of the House Select Committee on the Chinese Communist Party, 19 March 2025",
    "DLYUOTJWSFTCUTYTPDVFG7QZGXRGDXDO": "On Transparency From Universities on National Security Risks Posed by Chinese Nationals in STEM Programs — to University of Southern California, as Chairman of the House Select Committee on the Chinese Communist Party, 19 March 2025",
    "RICYA6DIFGX36CBJBBNXIT5BQFPIYFDX": "On Transparency From Universities on National Security Risks Posed by Chinese Nationals in STEM Programs — to Purdue University, as Chairman of the House Select Committee on the Chinese Communist Party, 19 March 2025",
    "A44PGWBUNNZDNCRGECCB57ZYVRDFQCR5": "On Transparency From Universities on National Security Risks Posed by Chinese Nationals in STEM Programs — to Stanford University, as Chairman of the House Select Committee on the Chinese Communist Party, 19 March 2025",
    "ZLMFVC5R4WOW5XDQFSJMXSDI4LNM4IWC": "On Transparency From Universities on National Security Risks Posed by Chinese Nationals in STEM Programs — to Carnegie Mellon University, as Chairman of the House Select Committee on the Chinese Communist Party, 19 March 2025",
    "G7HKW5C4JD3ZWNHZAEYQZM5RGTZAX22N": "On Foreign Exploitation of SBIR and STTR Programs — to Department of Education, as Chairmen of the House Committee on Small Business, the House Committee on Science, Space, and Technology, and the House Select Committee on the Chinese Communist Party, 26 February 2025",
    "2B74CRXEXXHWS5ZBZCCZWLI6MBOZJIPA": "On Foreign Exploitation of SBIR and STTR Programs — to Department of Defense, as Chairmen of the House Committee on Small Business, the House Committee on Science, Space, and Technology, and the House Select Committee on the Chinese Communist Party, 26 February 2025",
    "ORMKCAHIIKY2YTCE4YYP6X6MQJGN2ROZ": "On Foreign Exploitation of SBIR and STTR Programs — to Department of Commerce, as Chairmen of the House Committee on Small Business, the House Committee on Science, Space, and Technology, and the House Select Committee on the Chinese Communist Party, 26 February 2025",
    "XDN3BWYSAACEK4GPXAGCAPAYGZSWGOD3": "On Foreign Exploitation of SBIR and STTR Programs — to Department of Agriculture, as Chairmen of the House Committee on Small Business, the House Committee on Science, Space, and Technology, and the House Select Committee on the Chinese Communist Party, 26 February 2025",
    "EJ7COEXRMCLCKUE6TU2XBEPRNZC772H4": "On Foreign Exploitation of SBIR and STTR Programs — to Department of Homeland Security, as Chairmen of the House Committee on Small Business, the House Committee on Science, Space, and Technology, and the House Select Committee on the Chinese Communist Party, 26 February 2025",
    "GMZHARBJWXUR5DUMM5CJUASTU3K363MX": "On Foreign Exploitation of SBIR and STTR Programs — to Environmental Protection Agency, as Chairmen of the House Committee on Small Business, the House Committee on Science, Space, and Technology, and the House Select Committee on the Chinese Communist Party, 26 February 2025",
    "ZLIVYSBBW42H4HOOMHFJSFG7HS67DOPO": "On Foreign Exploitation of SBIR and STTR Programs — to Department of Transportation, as Chairmen of the House Committee on Small Business, the House Committee on Science, Space, and Technology, and the House Select Committee on the Chinese Communist Party, 26 February 2025",
}

# ---------------------------------------------------------------- topics
# The committee's/commission's own label is appended to each committee
# letter's topics here -- classify_all() misses every one of these (checked
# by hand: returns [] for all of them), since this host's template keeps the
# committee name in the body, not within classify_all()'s letterhead/
# signature-block search windows, so this is the manual cross-file
# READING-SOP s2 calls for when the automatic detector misses it. The UK
# Ambassador letter is NOT cross-filed: its signers invoke no committee
# capacity ("Member of Congress" only), so it is an individual-cosigner
# letter, not committee business, per the same section's own distinction.
TOPICS = {
    "6ML7GRVSN32F6DDAHTUNF4VDJXRKNUML": "China;Trade;Technology;Artificial intelligence;Nvidia;House Select Committee on the Chinese Communist Party",
    "ZFRKIU42CPMBXHCEMLEH7BR3JKIALANN": "China;Trade;Tibet;Taiwan;Hong Kong;Uyghurs;Human rights;Embassy of the United Kingdom",
    "MAS3PD2F4DBB4UUA2YWC6A5XSBWICRHC": "China;National Defense Authorization Act;Taiwan;Somalia;Somaliland;Department of State;Congressional-Executive Commission on China;House Select Committee on the Chinese Communist Party",
}
for d, uni in zip(UNIV_DIGESTS,
                   ["University of Maryland", "University of Illinois", "University of Southern California",
                    "Purdue University", "Stanford University", "Carnegie Mellon University"]):
    TOPICS[d] = f"Education;China;Oversight;{uni};Department of Justice;House Select Committee on the Chinese Communist Party"
for d, agency in zip(SBIR_DIGESTS,
                      ["Department of Education", "Department of Defense", "Department of Commerce",
                       "Department of Agriculture", "Department of Homeland Security",
                       "Environmental Protection Agency", "Department of Transportation"]):
    names = f"{agency};Department of Defense" if agency != "Department of Defense" else agency
    TOPICS[d] = (f"China;Small business;Oversight;{names};"
                 "House Committee on Small Business;House Committee on Science, Space, and Technology;"
                 "House Select Committee on the Chinese Communist Party")

TOPIC_NOTE = f"read from the text of the letter ({SRC}); tag() also returned several bare agency abbreviations (DOJ/DOD/USDA/DHS/EPA/DOT) and nav-boilerplate matches (Cybersecurity, Investigation/Oversight from site navigation text, 'Jobs'/'Student loans'/'labor' from substring collisions such as 'laboratories'/'Forced Labor') -- abbreviations refiled by full agency name where genuinely mentioned in the body, nav/substring matches dropped as unsupported; 'Taiwan'/'Hong Kong'/'Uyghurs'/'Human rights' added by hand since topics.py's SUBJECTS carries no match patterns for them at all. Committee/commission label(s) appended by hand per READING-SOP s2: classify_all() returns no match at all for any letter on this host (checked directly) -- its letterhead/signature-block windows don't cover where this site's template places the committee name -- flagged as a gap for committees.py in the batch's vocabulary issue, not fixed here."

# ---------------------------------------------------------------- reviewed notes
REVIEWED_NOTES = {
    "6ML7GRVSN32F6DDAHTUNF4VDJXRKNUML":
        "Chairman Moolenaar and Ranking Member Krishnamoorthi of the House Select Committee on the CCP, to NVIDIA CEO Jensen Huang, 16 April 2025, requesting customer/export records re potential DeepSeek access to export-controlled NVIDIA chips. Committee letterhead/signature block; cross-filed as author (committee speaks for itself, chair+RM signing jointly).",
    "ZFRKIU42CPMBXHCEMLEH7BR3JKIALANN":
        "Reps. Christopher H. Smith and John Moolenaar, individually (signed 'Member of Congress', no committee capacity invoked, so not cross-filed as a committee letter), to the UK Ambassador Lord Mandelson, 26 February 2025, urging the UK not to approve an expanded Chinese embassy in London and raising Jimmy Lai's detention. NOTE: the page's own title/URL (\"...about Concerns Regarding Foreign Exploitation of SBIR and STTR Programs...\") is a CMS mislabeling that does not match this letter's actual body text at all (it reuses the SBIR/STTR campaign's title template) -- title here is drawn from the letter's own text per the title guard, not the page's stated title.",
    "MAS3PD2F4DBB4UUA2YWC6A5XSBWICRHC":
        "Rep. Chris Smith as Co-Chair of the Congressional-Executive Commission on China, and Chairman Moolenaar of the House Select Committee on the CCP, to Secretary of State Marco Rubio, 2 September 2025, requesting the State Department's travel advisory distinguish Somaliland from Somalia. Both bodies speak for themselves in the signature block; cross-filed as authors (CECC and the Select Committee).",
}
for d, uni in zip(UNIV_DIGESTS,
                   ["University of Maryland (Dr. Darryll J. Pines)", "University of Illinois Urbana-Champaign (Dr. Timothy K. Killeen)",
                    "University of Southern California (Dr. Carol Folt)", "Purdue University (Dr. Mung Chiang)",
                    "Stanford University (Dr. Jonathan Levin)", "Carnegie Mellon University (Farnam Jahanian)"]):
    REVIEWED_NOTES[d] = (
        f"Chairman Moolenaar of the House Select Committee on the CCP, mail-merge letter to {uni}, "
        "19 March 2025, requesting university policies on Chinese-national STEM enrollment and federally "
        "funded research access. Six near-identical recipients in this series (university presidents, filed "
        "under their universities per READING-SOP s3); committee letterhead/signature; cross-filed as author."
        + (" UXNIQFGD... is the primary copy of a letter the committee re-posted under a second URL after a "
           "site redesign (7SC4DLK5... is its exact-text duplicate, recorded in letter-duplicates.csv)."
           if d == "UXNIQFGDQGKVBDHCV5B4Y5NB223WJTYW" else "")
    )
for d, agency in zip(SBIR_DIGESTS,
                      ["Dept. of Education (Acting Sec. Carter)", "Dept. of Defense (Sec. Hegseth)",
                       "Dept. of Commerce (Sec. Lutnick)", "Dept. of Agriculture (Sec. Rollins)",
                       "Dept. of Homeland Security (Sec. Noem)", "EPA (Administrator Zeldin)",
                       "Dept. of Transportation (Sec. Duffy)"]):
    REVIEWED_NOTES[d] = (
        f"Joint letter from the chairs of three House committees (Small Business: Roger Williams; Science, "
        f"Space, and Technology: Brian Babin; Select Committee on the CCP: John Moolenaar) to {agency}, "
        "26 February 2025, re foreign (Chinese) exploitation of the SBIR/STTR small-business research "
        "programs. Seven near-identical recipients in this series (six federal agencies plus a mislabeled "
        "UK Ambassador letter filed separately under its own actual subject, see ZFRKIU42...); each signer's "
        "committee cross-filed as author per the signature block. cc's the ranking member of each of the "
        "three committees (Velázquez, Lofgren, Krishnamoorthi) -- not recorded as separate recipient rows "
        "for this batch, noted here instead."
    )

# ---------------------------------------------------------------- duplicate
DUPLICATE = ("7SC4DLK5WJLFC3WYKCX47577OOLGUFXZ", "UXNIQFGDQGKVBDHCV5B4Y5NB223WJTYW", 3, 0.98,
             "same committee website re-posted the identical letter (body text byte-identical apart from site-nav chrome) under a second URL slug after an apparent site redesign",
             "8 December 2026 (#23 batch 3)")


def append_csv(path, rows):
    with open(path, "a", newline="\n") as f:
        w = csv.writer(f, lineterminator="\n")
        for row in rows:
            w.writerow(row)


def main():
    append_csv(VOCAB / "letter-authors.csv", AUTHORS)
    append_csv(VOCAB / "letter-dates.csv", DATES)
    append_csv(VOCAB / "letter-recipients.csv", RECIPIENTS)
    append_csv(VOCAB / "letter-titles.csv",
               [(d, TITLES[d], SRC) for d in TITLES])
    append_csv(VOCAB / "letter-topics.csv",
               [(d, TOPICS[d], TOPIC_NOTE) for d in TOPICS])
    append_csv(VOCAB / "letters-reviewed.csv",
               [(d, "2026-12-08", "yes", "yes", "yes", "yes", REVIEWED_NOTES[d], "")
                for d in REVIEWED_NOTES])
    append_csv(VOCAB / "letter-duplicates.csv", [DUPLICATE])
    print(f"filed {len(TITLES)} letters, {len(AUTHORS)} author rows, 1 duplicate")


if __name__ == "__main__":
    main()
