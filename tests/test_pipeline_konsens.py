"""Datenpipeline: Konsens (KonsensTests)."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "pipeline"))
import fetch_radar  # noqa: E402


class KonsensTests(unittest.TestCase):
    ZEIT = {"jetzt": {"n_frisch": 20, "median_frisch": 5}, "vor_12_monaten": {"n_frisch": 20, "median_frisch": 11}}
    BSI = [{"wert": "170", "basis": "100"}]

    def test_zaehlt_unabhaengige_signale(self):
        k = fetch_radar.konsens("hoch", self.ZEIT, self.BSI, {"status": "green"})
        self.assertEqual((k["erhoeht"], k["bewertet"]), (1, 2))  # nur externe zählen: BSI ja, SANS nein
        namen = {s["name"]: s["erhoeht"] for s in k["signale"]}
        self.assertTrue(namen["KEV-Menge"] and namen["Tempo bis KEV"] and namen["BSI Cyber Index"])
        self.assertFalse(namen["SANS Infocon"])


if __name__ == "__main__":
    unittest.main()
