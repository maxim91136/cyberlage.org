"""Datenpipeline: Patch stand (PatchStandTests)."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "pipeline"))
import fetch_patches  # noqa: E402


class PatchStandTests(unittest.TestCase):
    def test_patch_stand(self):
        self.assertEqual(fetch_patches.patch_stand({"Remediations": [{"Type": 2, "Description": {"Value": "5068861"}}]}), ("ja", ["5068861"]))
        self.assertEqual(fetch_patches.patch_stand({"Remediations": [{"Type": 1, "Description": {"Value": "Mitigation"}}]}), ("nein", []))
        self.assertEqual(fetch_patches.patch_stand({}), ("unbekannt", []))

    def test_ohne_patch_nicht_in_rangliste(self):
        from datetime import date
        ms = [{"erste_veroeffentlichung": "2026-11-11T08:00:00Z", "kandidaten": [
            {"cve": "CVE-1", "titel": "A", "schwere": "Critical", "ausgenutzt": True, "oeffentlich": False, "kev": True, "patch": "ja", "kb": ["5068861"], "familien": ["Windows"]},
            {"cve": "CVE-2", "titel": "B", "schwere": "Critical", "ausgenutzt": True, "oeffentlich": False, "kev": True, "patch": "nein", "kb": [], "familien": ["Windows"]}]}]
        r = fetch_patches.priorisiere(ms, {}, [], {}, date(2026, 11, 25))
        self.assertEqual([k["cves"][0] for k in r["liste"]], ["CVE-1"])
        self.assertIn("KB5068861", r["liste"][0]["patch_text"])
        self.assertEqual([k["cves"][0] for k in r["ohne_patch"]], ["CVE-2"])


if __name__ == "__main__":
    unittest.main()
