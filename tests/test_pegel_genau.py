"""Nachkommastelle des Pegels: nur Anzeige, die ganzen Zahlen bleiben (RULES.md, Nachtrag 22.12.2026)."""
import json
import sys
import unittest
from pathlib import Path

WURZEL = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(WURZEL / "pipeline"))


class Nachkommastelle(unittest.TestCase):
    def test_score_liefert_beides(self):
        import modell
        cfg = {"obergrenze": 2.0, "gruppen": [{"id": "g", "name": "G", "name_en": "G"}],
               "bausteine": [{"id": "a", "gruppe": "g", "status": "aktiv"}]}
        s = modell.score({"a": 1.475}, cfg)
        self.assertEqual((s["wert"], s["genau"]), (74, 73.8))

    def test_nachgetragene_tage_passen_zum_gespeicherten_pegel(self):
        reihe = json.loads((WURZEL / "data" / "radar" / "score.json").read_text(encoding="utf-8"))["reihe"]
        for r in reihe:
            if r.get("genau") is not None:
                self.assertLessEqual(abs(r["genau"] - r["wert"]), 0.5, r["stand"])

    def test_app_json_behaelt_ganze_zahlen(self):
        import app_daten
        t = app_daten.pegel_teil({"pegel": {"wert": 74, "genau": 74.5, "vortag": {"delta": 0, "delta_genau": 0.3},
                                           "reihe_k": {"live": {"2026-11-28": [66, 10], "2026-12-22": [74, 10]}, "genau": {"2026-12-22": 74.5}}}})
        self.assertEqual((t["wert"], t["delta"], t["verlauf"][-1]), (74, 0, ["2026-12-22", 74]))
        self.assertEqual((t["wert_genau"], t["delta_genau"]), (74.5, 0.3))
        self.assertEqual(t["verlauf_genau"], [["2026-11-28", 66], ["2026-12-22", 74.5]])


if __name__ == "__main__":
    unittest.main()
