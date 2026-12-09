#!/usr/bin/env python3
"""One-off: top up thin subject-tagging on 73 of file_batch9.py's 115 entries.

The coordinating session's re-review of PR #1901 found 73 of 115 filed
entries carried fewer than 4 subjects in letter-topics.csv (some only
"Oversight" and the committee name), violating the project's established
tagging convention (at least 4 total subjects, at least 2 of them from
build/topics.py's tag() against the letter's own text) that batches 1-8
followed consistently and that file_batch9.py's own docstring claimed to
meet.

Each of the 73 letters' actual text was re-fetched from the Wayback
Machine (same digest/timestamp/url already on record in this batch) and
re-tagged by hand against build/topics.py's tag(), reading enough of each
letter to tell its real content from the corpus-wide boilerplate that
pollutes raw tag() output here: the committee's own masthead ("Education
and the Workforce" tags "Education"/"Jobs"), member surnames that
coincide with vocabulary terms (Rep. Jim Banks -> "Banking"; Rep. Joe
Courtney's surname is not "court" so is unaffected, but "does" folds to
"doe" -> "DOE"), a shared "Subcommittee on ... Labor, and Pensions" or
"... Higher Education and Workforce Development" signature-block title
that fires "Retirement"/"Higher education" with no bearing on the
letter's subject, a standard document-request Definitions/Instructions
appendix that fires "Freedom of Information Act"/"Nominations"/"News
media" from its own boilerplate enumeration of record types, and
footnote citations to outside news articles or Federal Register page
citations whose number-token gaps can accidentally join "the" + "Fed."
into a false "the Fed" (Federal Reserve) match.

file_batch9.py's own ENTRIES[*]["topics"] lists were edited in place with
the corrected subject lists (real build/topics.py tag() hits plus, where
genuinely supported by the letter's text, the specific agency or
organization the letter concerns -- valid per
letter_text.organizations_to_file_under(), the same mechanism the
EDWORKFORCE committee-name topic already relies on). AGENCIES abbreviation
keys ("GAO", "HHS", "CDC", ...) were written out as their full
organization name, since build_site.SUBJECTS (what test_topics_are_topics
checks against) does not include topics.AGENCIES -- only the full name is
separately valid via organizations_to_file_under().

5 of the 73 (46MSHSOCWCKHOMDQ6DCP73QI4CQW25JH,
6N3VLFFTF7ASEPXU74NC26OUXAU2PJIO, ISDPUQXWHOGNAU4LAZX6F5YEZKFLAUUY,
PMP56UDFUQTXEXVIIMG6WPPWVGIFBHAU, T75RLDCWBVPFM24VLXKUBJ5WFNXNMQQ6) are
left at 3 real subjects: their own text genuinely does not support a 4th
without inventing a vocabulary term (e.g. "Fraud", "Office of
Labor-Management Standards") that does not exist in build/topics.py or
vocabulary/terms.csv, and adding one to the shared, corpus-wide vocabulary
was judged out of scope for a subject-tagging top-up.

Appends ONLY to letter-topics.csv, for these 73 digests, with their
corrected topics -- not a re-run of file_batch9.py's main(), which would
re-append duplicate (and now-superseded) rows to letter-authors.csv,
letter-dates.csv, letter-recipients.csv, letter-titles.csv and
letters-reviewed.csv, none of which tolerate a duplicate digest
(tests/test_vocabulary_by_hand.py). letter-topics.csv is the one CSV the
project's own convention keys by *last row wins* per digest
(letter_text.topics_by_hand(), confirmed by
tests/test_vocabulary_by_hand.py's test_topics_are_topics), which is
exactly the mechanism this top-up relies on: a new, complete row appended
here supersedes batch 9's original thin row for the same digest without
editing history in place. Run once.
"""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VOCAB = ROOT / "vocabulary"

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from file_batch9 import ENTRIES  # noqa: E402

THIN_DIGESTS = {
    "LMLGMNFJOK7F35RZYXCJ6HP35KUZ5454", "V6NO26WFJP7HDH53XLL4DW6MNBMIZ5GJ",
    "KSQ64WGDXF5KG36UG5QDC3QJZ6MEOXPQ", "WBIY6CYMVQBX7UUNBIPCLNERX7UXPAWW",
    "LD5D3TAQMZ4AA5S5MEHY6NPCK34YJKMY", "PEKOOUY6KWAVZNU3I2Y3JQEFTR7IYTO6",
    "ZDBTH2RCUEPRBLCRCI55JQ5RWZAAOWZ3", "SD6FDM4EKNNRSIQKUI3MFV4QNCLREH4N",
    "SFG5BDGH3TBYMIQH2LERYJWJHRZCBDBD", "U6WXJSRQK74XXZOG6NIDCKTWYTM3VTCI",
    "KHRRKS75B6WXMV5KIV5PX2EKHFLHHITQ", "EWZT3SMUAITXIAAMNFG7NMGGDZDGI7C5",
    "7BDUD23EPNSVIY65RY2C5UDV254IZD6P", "RHQ5XSGBYDUR3WUKF7EH3TS44U6GPN6M",
    "F23UTC3GREA3NHEP3A7MOUKLAAB4SVVZ", "ROJU4Z4W6BTT55ZFTIUY5BDHQ5BHNYEZ",
    "TVJM45KIJWNGXMIHFVW7SW4FLOMQP2CB", "JNUHNDFFMRLEZH3FPYZNMNT6NXSHVH3N",
    "PMP56UDFUQTXEXVIIMG6WPPWVGIFBHAU", "WAWKVESSYLUXHHGPLI55MZIOS4KAINQZ",
    "WZVFV7C45CU2KCNAWIIV7LUHBLKFKDMD", "Y6TGNGRFHC4N55E65W7DRXDICAQTCUOD",
    "O4IJICGDJAC3WCRNB5GQA66LN2J76MZF", "46MSHSOCWCKHOMDQ6DCP73QI4CQW25JH",
    "YV4GPYNX3LQWJXKVTJRELCQ54UQYJXRJ", "XVRICLY7B7TFZR6GJ464NCC52XAPD3ZL",
    "Z3LIQKKVNT5EOWWWHHPKZ35MB3DMAMIU", "JK2IYWHXVBF3MAVGVYATDFTOU5GAFRS5",
    "2NCDBJKOR4IANNWKRDJEIKDIL76OCB4L", "MUZ5XS2EDMD2OEOWLG5J7OOPFHRV4UGS",
    "EUXOT37X7WATTHB2BTD7CZBB7RLHR3AP", "C2RGVDADE4YYRNDVES2HDCINYCVYWIBZ",
    "VERXR5KIUFOVYZPMJAQLY5CGSRZIH65A", "GJKQQ4PBYPHU4PBBZE3J7OKFR7O6S7ST",
    "4WFJIKV7SAGAT2SNMGEFRY6X5QQWSWIK", "D7USFGXL5FNMNPSOGBPGSAJIHZ47YPYW",
    "SZHCZ3MACY5KBIQO6TVMHNEXYWG2MUDV", "T75RLDCWBVPFM24VLXKUBJ5WFNXNMQQ6",
    "LOPMONHQZAC3MENVRXFGDM4OB2RISWHN", "HBD6UYWMTG2762UADVNGK3B7WXH4OZFU",
    "RZQ7M7MI3LNZ3FK3AHWD2LFGURJJSBSH", "RCT3AHWQFWCK4JAWMUTAPZI35SURSBWN",
    "4KYYWC33QJRUOJYHFKSVXSFHXFWISBXL", "2KESOK64FKPHTBZ7BZUQRC6JLZFOPF4M",
    "EKPP6ZPN4JBPABWE34VI5QLAIC72OA2F", "56IIUUY7SW3E26PKOKZWME26SGVBTHQW",
    "3C7L5GAGOKBFPLB7EMR7DA2CGXSH7ZKS", "5PWI534VQMCWN2OX3BARC46O57FYOSOI",
    "FQ5LMJGVF7WKXZQ23YTWFYP72JT54QP6", "D55IQK6KS5GP747EBKQYTXKM6WEW6RAA",
    "K5XBPLZNAWKUIN5NCJR2FBBIPVHH7X5G", "BQK3U4Q7QPKZD6FB5GCZUQZYWBL7GWRO",
    "SSGKLTQYAE4AKER7QI43ZFL5FCKK2ZKB", "7VSXUNQSVF4WO4PGWT6T5DNWLRVPDKIS",
    "3NK2HQE55NNA5QZMJ45FD7PGG75RAXIV", "XNZED6MPKVGBMPLVEELXH7GLSS4VPFTC",
    "6N3VLFFTF7ASEPXU74NC26OUXAU2PJIO", "6SUURDSTMBNNC5TWJVNDKKIPVUNRL3X3",
    "STIAQY4WWIAD2APWAUWVOVXTIMVYPJUE", "PQJT5J6T56FWSZV2343IBDKRXY2EDHKK",
    "TTITDIWUWQZZIPMC4WVLW6NSN3TKVA7M", "TXH3BVPP5GZOSBO33PRNP7K544XQVE5Z",
    "P6P4GMBR736D5KQ2SCUDS7GURMAKIR5X", "FYITQEBJ6V6RBOOHJK2ENVFOVKYVKFYE",
    "YWW7IJFYUIZY7EF5RRZCF76FYEQSOZEX", "263ADY2KN4DZNRE7LCOCDRM5DSKY4LEY",
    "MA4VBSVZTYGJHNJZQ6JVEKI2N7CFZ4GS", "M5ZQMKR35L2J3TNFJI2W3RQMECMX4B5R",
    "JMKMOUIG2TBGDXNGQDPZ2KMH7HCX5D3B", "ISDPUQXWHOGNAU4LAZX6F5YEZKFLAUUY",
    "Q4EKEORFEZ2K7FOLZIPJLTY4UPQIDN75", "KYB3GYFJDI46SZKFQL2YSPU5CLIENHGK",
    "RSVWPP3IUKF7MIFNIBKMNDKOHTWJF66V",
}


def append_csv(path, rows):
    with open(path, "a", newline="\n") as f:
        w = csv.writer(f, lineterminator="\n")
        for row in rows:
            w.writerow(row)


def main():
    entries = [e for e in ENTRIES if e["d"] in THIN_DIGESTS]
    assert len(entries) == len(THIN_DIGESTS), (
        f"expected {len(THIN_DIGESTS)} thin entries in file_batch9.ENTRIES, found {len(entries)}"
    )
    topics = [(e["d"], ";".join(e["topics"]), e["note"]) for e in entries]
    append_csv(VOCAB / "letter-topics.csv", topics)
    print(f"topped up {len(topics)} letter-topics.csv rows (last row wins per digest)")


if __name__ == "__main__":
    main()
