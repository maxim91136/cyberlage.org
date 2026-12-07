"""Speicherung des Dreier-Pegels: Ausfall eines Bausteins und endgültige Tageswerte (RULES.md, Nachtrag 07.12.2026)."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "pipeline"))

class AusfallUndEndgueltig(unittest.TestCase):
    """07.12.2026: Am 05.12. fehlte SANS kurz, der Pegel sprang für einen Lauf auf 73 statt 67. Und gespeicherte
    Tageswerte wurden bei jedem Lauf neu gerechnet, entgegen RULES.md."""

    def setUp(self):
        import modell
        self.modell = modell
        self.alt = {"reihe": [{"stand": "2026-12-03", "aktiv": {"sans": 0.4, "bsi": 1.42}},
                              {"stand": "2026-12-04", "aktiv": {"sans": 0.4, "bsi": 1.42}}]}

    def test_letzter_gueltiger_wert_gilt(self):
        w, u = self.modell.uebernimm_ausfall({"sans": None, "bsi": 1.42}, self.alt, "2026-12-05")
        self.assertEqual(w["sans"], 0.4)
        self.assertEqual(u, {"sans": "2026-12-04"})

    def test_hoechstens_drei_tage(self):
        w, u = self.modell.uebernimm_ausfall({"sans": None}, self.alt, "2026-12-08")
        self.assertIsNone(w["sans"])
        self.assertEqual(u, {})

    def test_vorhandener_wert_bleibt(self):
        w, u = self.modell.uebernimm_ausfall({"sans": 1.1}, self.alt, "2026-12-05")
        self.assertEqual((w["sans"], u), (1.1, {}))

    def test_abgelaufene_tage_endgueltig(self):
        import inspect
        import score
        quelle = inspect.getsource(score._live_reihe)
        self.assertNotIn("modell.score(", quelle, "frühere Live-Tage dürfen nicht neu gerechnet werden")
        self.assertIn('p["stand"] < stand.isoformat()', quelle)


if __name__ == "__main__":
    unittest.main()
