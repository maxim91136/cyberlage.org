"""Seite: Der Sprung-Handler im Menü darf nur Anker abfangen; Telegram, Feed und Bild müssen sich öffnen lassen (AboMenueLinks)."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "pipeline"))


class AboMenueLinks(unittest.TestCase):
    """Der Sprung-Handler im Menü darf nur Anker abfangen; Telegram, Feed und Bild müssen sich öffnen lassen."""

    def test_nur_anker_werden_abgefangen(self):
        app = (Path(__file__).resolve().parent.parent / "site" / "app.js").read_text(encoding="utf-8")
        self.assertIn('if (!a.getAttribute("data-offen") && !/^#[\\w-]+$/.test(hr)) return;', app)
        self.assertIn('document.querySelectorAll(".guide-blatt a, #einbett-bild")', app)
        de = (Path(__file__).resolve().parent.parent / "site" / "index.html").read_text(encoding="utf-8")
        self.assertNotIn('href="/feed.xml"', de)  # keine nackte XML-Datei im Menü (Web-App ohne Zurück); Adresse per Knopf und im Kopf der Seite
        self.assertIn('type="application/rss+xml"', de)


if __name__ == "__main__":
    unittest.main()
