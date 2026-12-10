"""Caucus-letters harvest: the dedicated-vs-path-only hostname rule, and
load_caucus_hosts()'s CSV parsing -- both against small fixtures, not the
live roster or network. See build/harvest_caucuses.py's module docstring for
the rule these tests check."""
import csv
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "build"))
from harvest_caucuses import is_dedicated_host, load_caucus_hosts  # noqa: E402


class IsDedicatedHost(unittest.TestCase):
    def test_slug_hyphen_member_pattern(self):
        # Real examples from the roster: <caucus-slug>-<member>.house.gov.
        for host in (
            "climatesolutionscaucus-garbarino.house.gov",
            "buildamericacaucus-harder.house.gov",
            "agriculturetradecaucus-adriansmith.house.gov",
            "bluedogs-gluesenkampperez.house.gov",
            # several hyphens is still the same pattern
            "transatlantic-trade-investment-partnership-caucus-neal.house.gov",
        ):
            self.assertTrue(is_dedicated_host(host), host)

    def test_subdomain_pattern(self):
        # <caucus-slug>.<member>.house.gov -- a second, deeper subdomain.
        for host in (
            "rsc.tomprice.house.gov",
            "mtc.paulsen.house.gov",
            "unmannedsystemscaucus.mckeon.house.gov",
        ):
            self.assertTrue(is_dedicated_host(host), host)

    def test_bare_acronym_no_member_name(self):
        # The caucus's own bare name/acronym, no member surname in it at all.
        for host in (
            "cbc.house.gov", "chc.house.gov", "capac.house.gov",
            "westerncaucus.house.gov", "progressives.house.gov",
        ):
            self.assertTrue(is_dedicated_host(host), host)

    def test_bare_member_surname_is_path_only(self):
        # A plain member site -- no caucus branding in the hostname itself.
        for host in (
            "adams.house.gov", "cantwell.senate.gov", "khanna.house.gov",
            # compound names are written as one word, never hyphenated --
            # still just the member's own site.
            "debbiedingell.house.gov", "scottpeters.house.gov",
            "robertgarcia.house.gov", "watsoncoleman.house.gov",
        ):
            self.assertFalse(is_dedicated_host(host), host)

    def test_bare_house_gov_is_not_a_site(self):
        self.assertFalse(is_dedicated_host("house.gov"))

    def test_external_allowlisted_own_sites(self):
        for host in (
            "freedomcaucus.org", "futurecaucus.org", "hazardscaucus.org",
            "netcaucus.org", "grad-caucus.github.io",
            "congressionalsportsmen.org", "ccainstitute.org",
        ):
            self.assertTrue(is_dedicated_host(host), host)

    def test_external_sponsor_orgs_excluded(self):
        # Real outside organizations that sponsor/partner with a caucus but
        # whose site is not the caucus's own.
        for host in (
            "heart.org", "michaeljfox.org", "uso.org", "nationalmssociety.org",
            "aasm.org", "eda.admin.ch",
        ):
            self.assertFalse(is_dedicated_host(host), host)

    def test_external_catchall_archive_hosts_excluded(self):
        # Used by the roster as a defunct-site placeholder for dozens of
        # unrelated caucuses -- never a single caucus's own dedicated site.
        for host in ("webharvest.gov", "webarchive.library.unt.edu"):
            self.assertFalse(is_dedicated_host(host), host)


FIELDS_107_118 = ["caucus", "url", "chamber_or_type", "last_spn_date", "notes"]
FIELDS_119 = ["caucus", "url", "chamber_or_type", "last_spn_date",
             "last_live_update", "notes"]


class LoadCaucusHosts(unittest.TestCase):
    def _write(self, directory: Path, name: str, fields: list[str],
              rows: list[dict]) -> None:
        with (directory / name).open("w", newline="", encoding="utf-8") as fh:
            writer = csv.DictWriter(fh, fieldnames=fields)
            writer.writeheader()
            for row in rows:
                writer.writerow(row)

    def test_scoped_to_dedicated_hosts_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            roster_dir = Path(tmp)
            self._write(roster_dir, "caucus-websites-107-118.csv",
                       FIELDS_107_118, [
                {"caucus": "Climate Solutions Caucus",
                 "url": "https://climatesolutionscaucus-garbarino.house.gov",
                 "chamber_or_type": "House", "last_spn_date": "", "notes": ""},
                {"caucus": "Example Member Caucus Page",
                 "url": "https://norcross.house.gov/bipartisan-building-trades-caucus",
                 "chamber_or_type": "House", "last_spn_date": "", "notes": ""},
                {"caucus": "No Website Found Caucus",
                 "url": "", "chamber_or_type": "House", "last_spn_date": "",
                 "notes": "searched: no dedicated website found"},
            ])
            self._write(roster_dir, "caucus-websites-119.csv", FIELDS_119, [
                {"caucus": "Climate Solutions Caucus",
                 "url": "https://climatesolutionscaucus-garbarino.house.gov",
                 "chamber_or_type": "House", "last_spn_date": "2026-01-01",
                 "last_live_update": "yes", "notes": ""},
            ])
            hosts = load_caucus_hosts(roster_dir)

            # Only the dedicated host made it in -- the path-only member
            # site and the no-url row did not.
            self.assertEqual(set(hosts), {"climatesolutionscaucus-garbarino.house.gov"})

            entry = hosts["climatesolutionscaucus-garbarino.house.gov"]
            self.assertEqual(set(entry["congresses"]), {"107-118", "119"})
            self.assertEqual(len(entry["caucuses"]), 2)
            eras = {c["era"] for c in entry["caucuses"]}
            self.assertEqual(eras, {"107-118", "119"})

    def test_missing_roster_file_is_silently_skipped(self):
        with tempfile.TemporaryDirectory() as tmp:
            roster_dir = Path(tmp)
            self._write(roster_dir, "caucus-websites-119.csv", FIELDS_119, [
                {"caucus": "House Freedom Caucus", "url": "https://freedomcaucus.org",
                 "chamber_or_type": "House", "last_spn_date": "",
                 "last_live_update": "", "notes": ""},
            ])
            # caucus-websites-107-118.csv deliberately absent.
            hosts = load_caucus_hosts(roster_dir)
            self.assertEqual(set(hosts), {"freedomcaucus.org"})


if __name__ == "__main__":
    unittest.main()
