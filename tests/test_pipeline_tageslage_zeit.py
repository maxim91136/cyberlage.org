"""Datenpipeline: Tageslage zeit (TageslageZeitTests)."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "pipeline"))
import notify  # noqa: E402
from basis_pipeline import kev_klein  # noqa: E402


class TageslageZeitTests(unittest.TestCase):
    def test_ab_sechs_uhr_deutscher_zeit(self):
        from datetime import datetime, timezone
        kev = {"meta": {}, "eintraege": []}
        lage = {"stufe": "hoch", "stufe_begruendung": "x", "kev": {"neu_7_tage": 1, "neu_30_tage": 2}}
        _, z = notify.ermittle(kev, None, None, lage, None, datetime(2026, 11, 23, 12, 0, tzinfo=timezone.utc))
        kev = {"meta": {}, "eintraege": [kev_klein("CVE-9", "Cisco", "X", "2026-11-24")]}  # etwas Neues, sonst kommt keine Tageslage
        fruh = datetime(2026, 11, 24, 4, 50, tzinfo=timezone.utc)   # 05:50 Winterzeit: noch nicht
        spaet = datetime(2026, 11, 24, 5, 20, tzinfo=timezone.utc)  # 06:20 Winterzeit: jetzt
        self.assertEqual(notify.ermittle(kev, None, None, lage, z, fruh)[0], [])
        self.assertEqual(len(notify.ermittle(kev, None, None, lage, z, spaet)[0]), 1)
        sommer = datetime(2026, 7, 1, 4, 50, tzinfo=timezone.utc)   # 06:50 Sommerzeit
        _, zs = notify.ermittle({"meta": {}, "eintraege": []}, None, None, lage, None, datetime(2026, 6, 30, 12, 0, tzinfo=timezone.utc))
        self.assertEqual(len(notify.ermittle(kev, None, None, lage, zs, sommer)[0]), 1)


if __name__ == "__main__":
    unittest.main()
