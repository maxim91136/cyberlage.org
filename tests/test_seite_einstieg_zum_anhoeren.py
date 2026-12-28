"""Seite: Die Aufnahme im Guide: nur auf Deutsch, als KI-erzeugt gekennzeichnet, mit Text zum Mitlesen; die CSP erlaubt sie (EinstiegZumAnhoeren)."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "pipeline"))


class EinstiegZumAnhoeren(unittest.TestCase):
    """Die Aufnahme im Guide: nur auf Deutsch, als KI-erzeugt gekennzeichnet, mit Text zum Mitlesen; die CSP erlaubt sie."""

    def test_aufnahme_im_guide(self):
        site = Path(__file__).resolve().parent.parent / "site"
        de = (site / "index.html").read_text(encoding="utf-8")
        self.assertIn('<audio controls preload="metadata" src="/guide.m4a"', de)
        self.assertIn("Mit KI erzeugt", de)
        self.assertIn("Text zum Mitlesen", de)
        self.assertTrue((site / "guide.m4a").stat().st_size > 100000)
        self.assertNotIn('src="/guide.m4a"', (site / "en" / "index.html").read_text(encoding="utf-8"))

    def test_englische_aufnahme(self):
        site = Path(__file__).resolve().parent.parent / "site"
        de = (site / "index.html").read_text(encoding="utf-8")
        en = (site / "en" / "index.html").read_text(encoding="utf-8")
        self.assertIn('<div class="guide-audio nur-en" lang="en" hidden>', de)  # auf Deutsch verborgen
        self.assertIn('<audio controls preload="none" src="/guide-en.m4a"', de)  # und lädt dort nichts
        self.assertIn('<div class="guide-audio nur-en" lang="en">', en)
        self.assertIn('<audio controls preload="metadata" src="/guide-en.m4a"', en)
        self.assertIn("Generated with AI", en)
        self.assertIn('src="/at-a-glance-small.webp"', en)
        self.assertIn("exploitation four, warnings two, attack activity two, external assessments two", en)
        self.assertNotIn("at-a-glance", en.split('class="guide-audio nur-en"')[0])
        for datei in ("at-a-glance.webp", "at-a-glance-small.webp"):
            self.assertTrue((site / datei).stat().st_size > 20000, datei)
        self.assertTrue((site / "guide-en.m4a").stat().st_size > 100000)
        css = (site / "style.css").read_text(encoding="utf-8")
        self.assertIn('.guide-audio[hidden],html[lang="de"] .nur-en{display:none!important}', css)
        self.assertIn("media-src 'self'", (site / "_headers").read_text(encoding="utf-8"))

    def test_schaubild_im_guide(self):
        site = Path(__file__).resolve().parent.parent / "site"
        de = (site / "index.html").read_text(encoding="utf-8")
        self.assertIn('src="/auf-einen-blick-klein.webp"', de)
        self.assertIn("Ausnutzung vier, Warnungen zwei, Angriffsaktivität zwei, externe Einschätzungen zwei", de)  # Beschreibung für Vorleseprogramme
        self.assertIn("zehn statt dreizehn Würfel", de)  # Korrektur von Hand ist offengelegt
        for datei in ("auf-einen-blick.webp", "auf-einen-blick-klein.webp"):
            self.assertTrue((site / datei).stat().st_size > 20000, datei)
        self.assertNotIn("auf-einen-blick", (site / "en" / "index.html").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
