import csv
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from validate import validate  # noqa: E402

SECTORS = [["name", "color"], ["Auto", "#c9a227"], ["Metals", "#7b8088"]]
COMPANIES = [
    ["id", "name", "kind", "sector", "country", "nse_symbol"],
    ["A", "Alpha Steel", "company", "Metals", "India", ""],
    ["B", "Beta Motors", "company", "Auto", "India", ""],
    ["C", "Gamma Ore", "group", "Metals", "Australia", ""],
]
LINKS = [
    ["from", "to", "strength", "reason", "source_url", "source_date", "confidence", "status"],
    ["A", "B", "2", "Steel", "", "", "low", "unverified"],
    ["C", "A", "3", "Ore", "https://example.com/ar.pdf", "2025-03-31", "high", "verified"],
]


def write(path, rows):
    with open(path, "w", newline="") as f:
        csv.writer(f).writerows(rows)


def make(tmp, sectors=SECTORS, companies=COMPANIES, links=LINKS):
    d = Path(tmp)
    write(d / "sectors.csv", sectors)
    write(d / "companies.csv", companies)
    write(d / "links.csv", links)
    return d


class ValidateTests(unittest.TestCase):
    def errors(self, **kw):
        with tempfile.TemporaryDirectory() as tmp:
            return validate(make(tmp, **kw))[0]

    def test_clean_data_passes(self):
        self.assertEqual(self.errors(), [])

    def test_real_dataset_passes(self):
        errors = validate(ROOT / "data")[0]
        self.assertEqual(errors, [], errors)

    def test_unknown_company(self):
        links = LINKS + [["A", "ZZZ", "1", "x", "", "", "low", "unverified"]]
        self.assertTrue(any("unknown company id 'ZZZ'" in e for e in self.errors(links=links)))

    def test_duplicate_link(self):
        links = LINKS + [["A", "B", "1", "again", "", "", "low", "unverified"]]
        self.assertTrue(any("duplicate link" in e for e in self.errors(links=links)))

    def test_bad_strength(self):
        links = [LINKS[0], ["A", "B", "4", "x", "", "", "low", "unverified"]]
        self.assertTrue(any("strength" in e for e in self.errors(links=links)))

    def test_verified_needs_source(self):
        links = [LINKS[0], ["A", "B", "2", "x", "", "", "high", "verified"]]
        errs = self.errors(links=links)
        self.assertTrue(any("need a source_url" in e for e in errs))
        self.assertTrue(any("need a source_date" in e for e in errs))

    def test_self_dependency(self):
        links = [LINKS[0], ["A", "A", "1", "x", "", "", "low", "unverified"]]
        self.assertTrue(any("itself" in e for e in self.errors(links=links)))

    def test_unknown_sector_and_duplicate_id(self):
        companies = COMPANIES + [["A", "Dup", "company", "Nope", "India", ""]]
        errs = self.errors(companies=companies)
        self.assertTrue(any("unknown sector" in e for e in errs))
        self.assertTrue(any("duplicate id" in e for e in errs))

    def test_bad_url_and_date(self):
        links = [LINKS[0], ["A", "B", "2", "x", "ftp://x", "31-03-2025", "low", "unverified"]]
        errs = self.errors(links=links)
        self.assertTrue(any("source_url" in e for e in errs))
        self.assertTrue(any("source_date" in e for e in errs))


if __name__ == "__main__":
    unittest.main()
