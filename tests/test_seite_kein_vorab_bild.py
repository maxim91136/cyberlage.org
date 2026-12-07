"""Seite: Die Startseite wird erst gezeigt, wenn sie fertig gezeichnet ist; ohne JavaScript und bei Fehlern bleibt sie sichtbar (KeinVorabBild)."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "pipeline"))


class KeinVorabBild(unittest.TestCase):
    """Die Startseite wird erst gezeigt, wenn sie fertig gezeichnet ist; ohne JavaScript und bei Fehlern bleibt sie sichtbar."""

    def test_laden_ohne_springen(self):
        site = Path(__file__).resolve().parent.parent / "site"
        modus = (site / "modus.js").read_text(encoding="utf-8")
        self.assertIn('R.classList.add("lade")', modus)
        self.assertIn("setTimeout(window.__bereit, 3000)", modus)  # Notausgang, falls die Daten nicht kommen
        self.assertIn("html.lade body{visibility:hidden}", (site / "style.css").read_text(encoding="utf-8"))
        app = (site / "app.js").read_text(encoding="utf-8")
        self.assertEqual(app.count("window.__bereit()"), 2)  # nach dem Zeichnen und im Fehlerfall
        for seite in ("links/index.html", "hinweise.html", "404.html"):
            self.assertNotIn("modus.js", (site / seite).read_text(encoding="utf-8"), seite)


if __name__ == "__main__":
    unittest.main()
