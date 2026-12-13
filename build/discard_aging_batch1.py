#!/usr/bin/env python3
"""One-off: record discards found while reading the aging.senate.gov batch
for #23 (file 1). Run once."""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ISSUE = "23"
DECIDED = "Claude, 12 December 2026"
POSTED_BY = "Senate Special Committee on Aging"

REPORT = ('test 1, not a letter: a report, research memorandum, or GAO/committee print '
          '(no addressee, no salutation, no signer writing to a recipient)')
TESTIMONY = ('test 1, not a letter: testimony or a statement submitted for a hearing '
             '(headed "Testimony of"/"Statement of"/"Written Testimony of ... Before the ...")')
BILL_TEXT = 'test 1, not a letter: bill or amendment legislative text'
FACT_SHEET = ('test 1, not a letter: an issue brief/fact sheet explaining a bill, no addressee '
              'or signer writing to a recipient')


def wb(ts, url):
    return f"https://web.archive.org/web/{ts}id_/{url}"


ROWS = [
    ("UTIHYTNQYT3KCQ2SPXWRV2K7I3DODUZG", "ABLE PA Constituent Support Letters (hearing-testimony bundle)",
     TESTIMONY + "; a bundle of written constituent testimony submitted for the 18 July 2018 Special Committee on Aging hearing on the economic health of people with disabilities",
     ISSUE, DECIDED, POSTED_BY, wb("20240710072304", "https://www.aging.senate.gov/imo/media/doc/6F36CCF0-5056-A066-60E0-F874584DC4DE/ABLE_PA_Constituent_Support_Letters_Web.pdf"), "", ""),
    ("CCCZWHCISFYBN276QV3V2MX7L4TU2GQ7", "Report of the Taskforce on the Aging of the American Workforce (February 2008)",
     REPORT, ISSUE, DECIDED, POSTED_BY, wb("20141206042318", "http://www.aging.senate.gov/imo/media/doc/letters/agingworkforcetaskforcereport.pdf"), "", ""),
    ("ASAHGLF5OD5UUDOKNIIMQ3LMC4MJ5F3A", "Building on Success: Federal Background Check Pilot Program (Majority Committee Print, July 2008)",
     REPORT, ISSUE, DECIDED, POSTED_BY, wb("20141206042320", "http://www.aging.senate.gov/imo/media/doc/letters/bcreport.pdf"), "", ""),
    ("OGH3WQJ53BFHRJ3Q34N3ZMSFL2WN3HSJ", "Building on Success: Federal Background Check Pilot Program (Majority Committee Print, July 2008)",
     "duplicate: ASAHGLF5OD5UUDOKNIIMQ3LMC4MJ5F3A -- same committee print, earlier capture at a different path",
     ISSUE, DECIDED, POSTED_BY, wb("20080828203234", "http://aging.senate.gov/letters/bcreport.pdf"), "", ""),
    ("CZYXX5AUKSSYQN5KVKCC2RQCGNVLRXMA", "Building on Success: Federal Background Check Pilot Program (Executive Summary)",
     REPORT, ISSUE, DECIDED, POSTED_BY, wb("20080828203228", "http://aging.senate.gov/letters/bcreportexecsummary.pdf"), "", ""),
    ("TINS3V3ZOKCUIS4GYNVQ7CEM2NEPH3U3", "GAO Report to the Chairman, Special Committee on Aging: Older Workers",
     REPORT, ISSUE, DECIDED, POSTED_BY, wb("20141206042423", "http://www.aging.senate.gov/imo/media/doc/letters/d11237.pdf"), "", ""),
    ("YK7YVPOFY63YCBIAUGRBDKXDFPL7GBFG", "GAO Report to the Chairman, Special Committee on Aging: Incapacitated Adults",
     REPORT, ISSUE, DECIDED, POSTED_BY, wb("20141206042431", "http://www.aging.senate.gov/imo/media/doc/letters/d11678.pdf"), "", ""),
    ("Y3DW5YVSKKHA6RZACQZUGIDIDCHWY6D7", "GAO Report to the Chairman, Special Committee on Aging: 401(k) Coverage",
     REPORT, ISSUE, DECIDED, POSTED_BY, wb("20141206042343", "http://www.aging.senate.gov/imo/media/doc/letters/gao401kcoverage.pdf"), "", ""),
    ("HTVLT3GOREDR6V2YLBVUODVTM4XK6FKL", "GAO Report to the Chairman, Special Committee on Aging: Continuing Care Retirement Communities",
     REPORT, ISSUE, DECIDED, POSTED_BY, wb("20141206042412", "http://www.aging.senate.gov/imo/media/doc/letters/gaoccrcreport.pdf"), "", ""),
    ("ALMCE2OXN7ZHMA5GW6AEFOTBAGJYR3UC", "GAO Report to Congressional Requesters: Digital Television Transition",
     REPORT, ISSUE, DECIDED, POSTED_BY, wb("20141206042323", "http://www.aging.senate.gov/imo/media/doc/letters/gaodtvconverterbox.pdf"), "", ""),
    ("PXUCOQCA6UP4MDRSUFYT2N266ZFNKPKD", "GAO Report to the Special Committee on Aging: Life Settlements",
     REPORT, ISSUE, DECIDED, POSTED_BY, wb("20141206042415", "http://www.aging.senate.gov/imo/media/doc/letters/gaolifesettlements.pdf"), "", ""),
    ("J3KMMDI7SNPY2GQV4VVNJNRMQHNFPQDB", "GAO Report to Congressional Requesters: Long-Term Care Insurance Oversight",
     REPORT, ISSUE, DECIDED, POSTED_BY, wb("20141206042325", "http://www.aging.senate.gov/imo/media/doc/letters/gaoltcireport.pdf"), "", ""),
    ("O2ZGIFLA6RFDCD6F2AFJILREXUXEXCSR", "GAO-10-37R: Nursing Homes and Use of Temporary Management",
     REPORT, ISSUE, DECIDED, POSTED_BY, wb("20141206042334", "http://www.aging.senate.gov/imo/media/doc/letters/gaonhtempmgmt.pdf"), "", ""),
    ("5SBQHEWLMCI33A2H66RQKUO736KZ3RQ3", "GAO Report to Congressional Requesters: Voters with Disabilities",
     REPORT, ISSUE, DECIDED, POSTED_BY, wb("20141206042350", "http://www.aging.senate.gov/imo/media/doc/letters/gaooldervoterstudy.pdf"), "", ""),
    ("ZETTTML3AUM2V4BSJJ6NA5SG5M4XJWAX", "GAO Report to Congressional Requesters: Voters with Disabilities (Additional Data)",
     REPORT, ISSUE, DECIDED, POSTED_BY, wb("20141206042353", "http://www.aging.senate.gov/imo/media/doc/letters/gaooldervoterstudy2.pdf"), "", ""),
    ("PWGF4J6T5YLKZTSBGQRO2R4OEYKB47Q3", "GAO Report to Congressional Requesters: Elderly Voters",
     REPORT, ISSUE, DECIDED, POSTED_BY, wb("20141206042356", "http://www.aging.senate.gov/imo/media/doc/letters/gaooldervoterstudy3.pdf"), "", ""),
    ("N5WM2P5QBA5RCRZ3CQYJNMP6CIVOY7ZD", "GAO-10-632R: Retirement Income (Temporarily Restricted)",
     REPORT, ISSUE, DECIDED, POSTED_BY, wb("20141206042410", "http://www.aging.senate.gov/imo/media/doc/letters/gaoretirementincome.pdf"), "", ""),
    ("DHMPSSCP56PZ6EFQFM7LMVZ6GR23TJDA", "GAO Report (Temporarily Restricted): Special Focus Facility Program",
     REPORT, ISSUE, DECIDED, POSTED_BY, wb("20141206042359", "http://www.aging.senate.gov/imo/media/doc/letters/gaosffreport.pdf"), "", ""),
    ("PIK34TYA2XYRUYRKELLBCUBKJJPC73GQ", "GAO Report (Temporarily Restricted): Nursing Home Survey Certification",
     REPORT, ISSUE, DECIDED, POSTED_BY, wb("20141206042341", "http://www.aging.senate.gov/imo/media/doc/letters/gaosurveycert.pdf"), "", ""),
    ("HNR4IYMGG4KKRGSZY6QTRMTJTAVHTYI7", "GAO Report (Temporarily Restricted): Special Focus Facility Program Improvement",
     REPORT, ISSUE, DECIDED, POSTED_BY, wb("20141206042418", "http://www.aging.senate.gov/imo/media/doc/letters/sffimprovementgao.pdf"), "", ""),
    ("BI74KDGGO6I5W7J4NR6E6EP6WOXAZ272", "Senate Report 111-... (2010, Government Printing Office)",
     REPORT, ISSUE, DECIDED, POSTED_BY, wb("20141206042403", "http://www.aging.senate.gov/imo/media/doc/letters/ssreport2010.pdf"), "", ""),
    ("ML3VNFLFRYGZM2ZUOKZVTJLTLVYETJD6", "Life Settlements: Risks to Seniors (Summary of Committee Investigation)",
     REPORT, ISSUE, DECIDED, POSTED_BY, wb("20141206042330", "http://www.aging.senate.gov/imo/media/doc/letters/lifesettlementfindings.pdf"), "", ""),
    ("DBSBCV3ROTS7OUNA2UEVNCDS7EDFUDEG", "GAO-12-699: Retirement Security -- Women Still Face Challenges",
     REPORT, ISSUE, DECIDED, POSTED_BY, wb("20120803020001", "http://aging.senate.gov:80/letters/womenretirementreport.pdf"), "", ""),
    ("OHMQ4E4W2O6L54FGJ6SP2X6MBSA76REZ", "Testimony of Daniel J. Carlat, M.D. (CME hearing, 29 July 2009)",
     TESTIMONY, ISSUE, DECIDED, POSTED_BY, wb("20090804230310", "http://aging.senate.gov/letters/carlatcme.pdf"), "", ""),
    ("CWVMDIOPXY4TUGUAD6CLGQNWNVM4VH6M", "Statement on Opportunities for Savings: Removing Obstacles for Small Business (hearing, 7 March 2012)",
     TESTIMONY, ISSUE, DECIDED, POSTED_BY, wb("20120915143605", "http://aging.senate.gov/letters/hr243bf.pdf"), "", ""),
    ("MCUZWFVZ6WFECF7ZRUU7VC5TUESQN6YX", "Statement of Charles A. Jeszeck, GAO (private pensions hearing)",
     TESTIMONY, ISSUE, DECIDED, POSTED_BY, wb("20120915143554", "http://aging.senate.gov/letters/hr243cj.pdf"), "", ""),
    ("NJIJGD76PUOYOTLL552IHSXN2G2VVC6K", "Written Testimony of John J. Kalamarides, Prudential Retirement",
     TESTIMONY, ISSUE, DECIDED, POSTED_BY, wb("20120915143610", "http://aging.senate.gov/letters/hr243jk.pdf"), "", ""),
    ("TXOFXSTNROYFCBTTICQY65SNJHFRKCTI", "Testimony of Phyllis C. Borzi, Assistant Secretary of Labor, EBSA",
     TESTIMONY, ISSUE, DECIDED, POSTED_BY, wb("20120617034736", "http://aging.senate.gov:80/letters/hr243pb.pdf"), "", ""),
    ("KFD4DUKIFY366YBTTV2VSSKOE6H3I6HQ", "Testimony of Dr. Richard Murray, Merck & Co. (CME hearing, 29 July 2009)",
     TESTIMONY, ISSUE, DECIDED, POSTED_BY, wb("20090804230235", "http://aging.senate.gov/letters/merckcme.pdf"), "", ""),
    ("2I5KH6I7C2WOVAKFWW7FW52334BVRYTO", "Prepared Statement of PhRMA (CME/medical research and education hearing)",
     TESTIMONY, ISSUE, DECIDED, POSTED_BY, wb("20090804230256", "http://aging.senate.gov/letters/phrmacme.pdf"), "", ""),
    ("BCB4TL74EKGZ4QQU7YWXTNFCYTXJR4ZB", "Statement of Dr. Robert Golden, University of Wisconsin (CME hearing, 28 July 2009)",
     TESTIMONY, ISSUE, DECIDED, POSTED_BY, wb("20090804230302", "http://aging.senate.gov/letters/uwcme.pdf"), "", ""),
    ("DEFQIJ5ZVEGCIBWOHGNOEIGJVHDYVFQP", "Draft bill text, 111th Congress (S. ___, CME transparency)",
     BILL_TEXT, ISSUE, DECIDED, POSTED_BY, wb("20090805042018", "http://aging.senate.gov/letters/ppsabill2009.pdf"), "", ""),
    ("7GS5O3YLOTOSBNUU5CTYBE2ZGVGGH62M", "Draft Senate floor amendment text (HHS standardized protocol)",
     BILL_TEXT, ISSUE, DECIDED, POSTED_BY, wb("20121119103144", "http://aging.senate.gov/letters/s3187a.pdf"), "", ""),
    ("DC3OMIG4OWWQPX5DQAX4MHS4TBH3NEWC", "Fact sheet: Medicaid HCBS Balanced Incentives and Spousal Protections (PPACA)",
     FACT_SHEET, ISSUE, DECIDED, POSTED_BY, wb("20091201235358", "http://aging.senate.gov/letters/medicaidhcbssenatebill.pdf"), "", ""),
]


def main():
    path = ROOT / "letters-discarded" / "letters.csv"
    with open(path, "a", newline="\n") as f:
        w = csv.writer(f, lineterminator="\n")
        for row in ROWS:
            w.writerow(row)
    print(f"discarded {len(ROWS)} postings")


if __name__ == "__main__":
    main()
