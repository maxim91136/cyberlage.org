"""Datenpipeline: Ausschlag (AusschlagTests)."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "pipeline"))


class AusschlagTests(unittest.TestCase):
    def test_ausschlag_und_englische_stufe(self):
        import fetch_radar
        k = fetch_radar.konsens("hoch", {}, [{"wert": "170", "basis": "100"}], {"status": "yellow"}, 36, 25)
        d = {x["name_en"]: x for x in k["signale"]}
        self.assertEqual(d["KEV count"]["ausschlag"], 1.44)
        self.assertEqual(d["KEV count"]["grund_en"], "level high")
        self.assertEqual(d["BSI Cyber Index"]["ausschlag"], 1.42)
        self.assertEqual(d["SANS Infocon"]["ausschlag"], 1.1)


if __name__ == "__main__":
    unittest.main()
