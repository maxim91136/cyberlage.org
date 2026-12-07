"""Seite: Brief #40: [p] nur per CSS und nur Deutsch, 404-Seite vorhanden und nicht im Index (LogoGagUnd404)."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "pipeline"))


class LogoGagUnd404(unittest.TestCase):
    """Brief #40: [p] nur per CSS und nur Deutsch, 404-Seite vorhanden und nicht im Index."""
    SITE = Path(__file__).resolve().parent.parent / "site"

    def test_p_steht_nicht_im_text_der_startseiten(self):
        de = (self.SITE / "index.html").read_text(encoding="utf-8")
        en = (self.SITE / "en" / "index.html").read_text(encoding="utf-8")
        self.assertIn('aria-label="cyberlage.org, Startseite"', de)
        self.assertIn('cyber<span class="pl">lage</span>', de)
        self.assertNotIn("[p]", de.split('id="i-faq"')[0])  # vor der FAQ kommt es nirgends vor
        self.assertIn("Die Hauptadresse bleibt cyberlage.org.", de)
        self.assertIn("cyberplage.org", (self.SITE / "hinweise.html").read_text(encoding="utf-8"))
        self.assertNotIn("[p]", en)
        self.assertNotIn("nur-de", en)
        for kopf in (de.split("</head>")[0], en.split("</head>")[0]):
            self.assertNotIn("plage", kopf.lower())

    def test_404_seite(self):
        nf = (self.SITE / "404.html").read_text(encoding="utf-8")
        self.assertIn('<meta name="robots" content="noindex">', nf)
        self.assertIn('href="/"', nf)
        self.assertNotIn("404", (self.SITE / "sitemap.xml").read_text(encoding="utf-8"))
        wr = (self.SITE.parent / "wrangler.jsonc").read_text(encoding="utf-8")
        self.assertIn('"not_found_handling": "404-page"', wr)


if __name__ == "__main__":
    unittest.main()
