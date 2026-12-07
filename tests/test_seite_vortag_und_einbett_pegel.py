"""Seite: Vergleich mit gestern (nur aus gespeicherten Tageswerten) und der Pegel zum Einbetten (VortagUndEinbettPegel)."""
import sys
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "pipeline"))


class VortagUndEinbettPegel(unittest.TestCase):
    """Vergleich mit gestern (nur aus gespeicherten Tageswerten) und der Pegel zum Einbetten."""
    MCFG = {"obergrenze": 2, "bausteine": [{"id": "a", "name": "Alpha", "name_en": "Alpha", "status": "aktiv"}, {"id": "b", "name": "Beta", "name_en": "Beta", "status": "aktiv"},
                                           {"id": "c", "name": "Gamma", "name_en": "Gamma", "status": "beobachtung"}]}

    def _reihen(self, gestern="2026-11-28", modell_gestern="1.0"):
        sr = [{"stand": gestern, "wert": 65, "modell": modell_gestern}, {"stand": "2026-11-29", "wert": 64, "modell": "1.0"}]
        br = [{"stand": gestern, "modell": modell_gestern, "aktiv": {"a": 1.5, "b": 2.6, "c": 9}}, {"stand": "2026-11-29", "modell": "1.0", "aktiv": {"a": 1.2, "b": 2.3, "c": 1}}]
        return sr, br

    def test_vortag(self):
        import score
        sr, br = self._reihen()
        v = score.vortag(date(2026, 11, 29), sr, br, self.MCFG)
        self.assertEqual((v["stand"], v["wert"], v["delta"]), ("2026-11-28", 65, -1))
        # Beta liegt an beiden Tagen über der Obergrenze: Bewegung dort ändert den Pegel nicht und zählt nicht. Gamma wird nur beobachtet.
        self.assertEqual([(x["id"], x["delta"]) for x in v["bewegung"]], [("a", -0.3)])

    def test_vortag_fehlt_oder_anderes_modell(self):
        import score
        sr, br = self._reihen(gestern="2026-11-27")  # Lücke: der Kalendertag davor fehlt
        self.assertIsNone(score.vortag(date(2026, 11, 29), sr, br, self.MCFG))
        sr, br = self._reihen(modell_gestern="0.9")
        self.assertIsNone(score.vortag(date(2026, 11, 29), sr, br, self.MCFG))
        self.assertIsNone(score.vortag(date(2026, 11, 29), None, None, self.MCFG))

    def test_pegel_svg(self):
        import prerender
        lage = {"stand": "2026-11-29", "pegel": {"wert": 64, "stufe": {"name": "hoch", "name_en": "high", "ampel": "hoch"}}}
        de, en = prerender.pegel_svg(lage), prerender.pegel_svg(lage, en=True)
        self.assertIn("64 · hoch", de)
        self.assertIn("Stand 29.11.2026", de)
        self.assertIn("64 · high", en)
        self.assertIn("as of 29 Nov 2026", en)
        self.assertIn(prerender.PEGEL_FARBEN["hoch"], de)
        leer = prerender.pegel_svg({"stand": "2026-11-29", "pegel": {"wert": None}})
        self.assertIn("keine Bewertung", leer)
        self.assertNotIn("64", leer)
        boese = prerender.pegel_svg({"stand": "2026-11-29", "pegel": {"wert": 5, "stufe": {"name": "<script>", "name_en": "x", "ampel": "ruhig"}}})
        self.assertNotIn("<script>", boese)


if __name__ == "__main__":
    unittest.main()
