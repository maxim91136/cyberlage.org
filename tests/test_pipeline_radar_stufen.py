"""Datenpipeline: Radar stufen (RadarStufenTests)."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "pipeline"))


class RadarStufenTests(unittest.TestCase):
    def setUp(self):
        import json
        self.cfg = json.loads((Path(__file__).resolve().parent.parent / "config" / "radar_stufen.json").read_text(encoding="utf-8"))

    def test_grenzen(self):
        import score
        namen = {w: score.radar_stufe(w, self.cfg)["name"] for w in (0, 34, 35, 49, 50, 63, 64, 79, 80, 100)}
        self.assertEqual(namen[0], "ruhig"); self.assertEqual(namen[34], "ruhig"); self.assertEqual(namen[35], "unauffällig")
        self.assertEqual(namen[49], "unauffällig"); self.assertEqual(namen[50], "angespannt"); self.assertEqual(namen[63], "angespannt")
        self.assertEqual(namen[64], "hoch"); self.assertEqual(namen[79], "hoch"); self.assertEqual(namen[80], "außergewöhnlich")
        self.assertEqual(namen[100], "außergewöhnlich")

    def test_fazit(self):
        import score
        f = score.fazit({"wert": 61}, "hoch", self.cfg)
        self.assertEqual(f["stufe"], "angespannt")
        self.assertIn("KEV-Menge liegt weit über dem Üblichen", f["text"])
        self.assertTrue(f["text"].startswith("Die Bausteine liegen im Schnitt über"))  # Stufe des Gesamtscores zuerst, dann die Bausteine
        self.assertEqual(f["status"], "fest")  # Stufengrenzen am 10.12.2026 nach zwei Wochen Live-Betrieb bestätigt
        self.assertIsNone(score.fazit(None, "hoch", self.cfg))
        self.assertIsNone(score.fazit({"wert": 61}, "unbekannt", self.cfg))

    def test_alle_stufen_haben_texte(self):
        for st in self.cfg["stufen"]:
            for k in ("name", "name_en", "satz", "satz_en"):
                self.assertTrue(st[k])
        for k in ("niedrig", "erhöht", "hoch"):
            for f in ("satz", "satz_en", "hinweis", "hinweis_en"):
                self.assertTrue(self.cfg["pegel"][k][f])
        self.assertEqual([st["bis"] for st in self.cfg["stufen"]], sorted(st["bis"] for st in self.cfg["stufen"]))


if __name__ == "__main__":
    unittest.main()
