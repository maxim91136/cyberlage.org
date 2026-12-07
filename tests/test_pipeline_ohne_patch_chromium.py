"""Datenpipeline: Ohne patch chromium (OhnePatchChromiumTests)."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "pipeline"))
import fetch_patches  # noqa: E402


class OhnePatchChromiumTests(unittest.TestCase):
    def test_chromium_getrennt_mit_version(self):
        doc = {"DocumentTracking": {"Identification": {"ID": {"Value": "2026-Nov"}}, "InitialReleaseDate": "2026-11-10T08:00:00"}, "ProductTree": {}, "Vulnerability": [
            {"CVE": "CVE-C1", "Title": {"Value": "Use after free in XML in Google Chrome prior to 157.0.8103.50 allowed x"}, "Threats": [{"Type": 1, "Description": {"Value": "Exploited:Yes"}}],
             "Remediations": [{"Type": 2, "FixedBuild": "157.0.3300.20", "Description": {"Value": "Release Notes"}}]},
            {"CVE": "CVE-C2", "Title": {"Value": "Chromium: CVE-x Heap overflow"}, "Remediations": [{"Type": 2, "FixedBuild": "156.0.3200.1"}]}]}
        r = fetch_patches.verdichte_dokument(doc, [])
        self.assertEqual(r["cves"], 0)
        self.assertEqual(r["chromium"]["anzahl"], 2)
        self.assertEqual(r["chromium"]["edge"], "157.0.3300.20")
        self.assertEqual(r["chromium"]["chrome"], "157.0.8103.50")
        self.assertEqual([x["cve"] for x in r["chromium"]["kev"]], ["CVE-C1"])


if __name__ == "__main__":
    unittest.main()
