"""Seite: Menü /skins: Klar, Papier, Kontrast, Alarm (2 Stufen), Matrix (2 Stufen), Drive und fünf weitere; eigene Schalter für Alarm und Matrix gibt es nicht mehr (SkinsMenue)."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "pipeline"))


class SkinsMenue(unittest.TestCase):
    """Menü /skins: Klar, Papier, Kontrast, Alarm (2 Stufen), Matrix (2 Stufen), Drive und fünf weitere; eigene Schalter für Alarm und Matrix gibt es nicht mehr."""

    def test_menue_und_dateien(self):
        site = Path(__file__).resolve().parent.parent / "site"
        de = (site / "index.html").read_text(encoding="utf-8")
        for k in ("klar", "alarm1", "alarm2", "matrix1", "matrix2", "drive", "papier", "kontrast", "seismograph", "bernstein", "bauplan", "lagezentrum", "8bit"):
            self.assertIn('data-skin="%s"' % k, de)
        self.assertNotIn('id="alarm-grp"', de)
        self.assertIn('<link rel="stylesheet" href="/skins.css"><script src="/skins.js" defer></script>', de)
        self.assertNotIn("matrix-knopf", (site / "matrix.js").read_text(encoding="utf-8"))
        self.assertIn("window.__skin", (site / "modus.js").read_text(encoding="utf-8"))
        drive = (site / "skins.css").read_text(encoding="utf-8")
        self.assertIn("html.skin-drive main{overflow-x:clip}", drive)  # breiter Gitterboden darf keinen waagerechten Bildlauf erzeugen
        self.assertNotIn("dv-sonne", drive)  # Entscheidung Steve: ohne Sonne


if __name__ == "__main__":
    unittest.main()
