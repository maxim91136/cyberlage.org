"""Datenpipeline: Modell (ModellTests)."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "pipeline"))


class ModellTests(unittest.TestCase):
    CFG = {"obergrenze": 2.0, "gruppen": [{"id": "a", "name": "A", "name_en": "A"}, {"id": "b", "name": "B", "name_en": "B"}],
           "bausteine": [{"id": "x", "gruppe": "a", "status": "aktiv"}, {"id": "y", "gruppe": "a", "status": "aktiv"},
                         {"id": "z", "gruppe": "b", "status": "aktiv"}, {"id": "w", "gruppe": "b", "status": "beobachtung"}]}

    def test_score_mittelt_je_gruppe_und_ignoriert_beobachtung(self):
        import modell
        s = modell.score({"x": 1.0, "y": 3.0, "z": 0.5, "w": 2.0}, self.CFG)  # x,y -> (1+2)/2=1,5 ; z 0,5 ; Mittel 1,0 -> 50
        self.assertEqual(s["wert"], 50)
        self.assertEqual((s["signale"], s["von"]), (3, 3))

    def test_gruppe_ohne_messwert_zaehlt_nicht(self):
        import modell
        s = modell.score({"x": 1.0}, self.CFG)
        self.assertEqual(s["wert"], 50)
        self.assertEqual(len(s["gruppen"]), 1)
        self.assertIsNone(modell.score({}, self.CFG))

    def test_ausnutzung_reihe_nur_ausnutzungsgruppe(self):
        import modell
        cfg = {"obergrenze": 2.0, "gruppen": [{"id": "ausnutzung", "name": "A", "name_en": "A"}, {"id": "extern", "name": "E", "name_en": "E"}],
               "bausteine": [{"id": "kev_menge", "gruppe": "ausnutzung", "status": "aktiv"}, {"id": "tempo", "gruppe": "ausnutzung", "status": "aktiv"},
                             {"id": "bsi", "gruppe": "extern", "status": "aktiv"}]}
        r = modell.ausnutzung_reihe([{"stand": "2026-01-01", "wert": 25}, {"stand": "2026-01-02", "wert": 50}], 25, [{"stand": "2026-01-01", "wert": 5.0}], 5, cfg)
        self.assertEqual((r[0]["ausnutzung"], r[0]["n"]), (50, 2))
        self.assertEqual((r[1]["ausnutzung"], r[1]["n"]), (100, 1))


if __name__ == "__main__":
    unittest.main()
