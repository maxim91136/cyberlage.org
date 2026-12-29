"""Datenpipeline: Sap (SapTests)."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "pipeline"))


class SapTests(unittest.TestCase):
    def test_parse_sap(self):
        import hersteller_parser as fp  # der Parser bleibt; abgerufen wird nichts mehr, SAP wird nur verlinkt
        h = ("<p>On 10th of March 2026, SAP security patch day saw the release of 2 new security notes.</p>"
             "<td>[CVE-2026-0001] Missing authorization in SAP S/4HANA</td><td>Product - SAP S/4HANA</td><td>High</td><td>7.5</td><td>3698553</td>"
             "<td>[CVE-2026-0002] Hot thing in SAP Commerce</td><td>Product - X</td><td>Critical</td><td>9.1</td>"
             "<p>1 previously released security notes were updated.</p><td>[CVE-2025-1] alt</td>")
        r = fp.parse_sap(h, "u")
        self.assertEqual(len(r), 2)
        self.assertEqual(r[0]["datum"].isoformat(), "2026-03-10")
        self.assertEqual(r[0]["schwere"], "hoch")
        self.assertEqual(r[1]["schwere"], "kritisch")
        self.assertEqual(r[1]["cves"], ["CVE-2026-0002"])


if __name__ == "__main__":
    unittest.main()
