"""Wegweiser unter den Seiten zum Handeln und Titel, die nie mitten in einer CVE-Nummer enden."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "pipeline"))
import berichtseiten as bs  # noqa: E402
import patchseiten  # noqa: E402


class Wegweiser(unittest.TestCase):
    def test_alle_schwesterseiten_ausser_der_eigenen(self):
        for sp, vor in (("de", "/"), ("en", "/en/")):
            for eigene in [w[0] for w in bs.WEGE]:
                html = bs.wegweiser(sp, eigene)
                for pfad, *_ in bs.WEGE:
                    self.assertEqual('href="%s%s/">' % (vor, pfad) in html, pfad != eigene, (sp, eigene, pfad))
                self.assertIn('href="%s%s/" hreflang=' % ("/en/" if sp == "de" else "/", eigene), html)

    def test_titel_endet_nie_mitten_in_einer_cve(self):
        self.assertEqual(patchseiten._kurz("Luecke in PHP (CVE-2026-109618, CVE-2026-109619)", 45), "Luecke in PHP (CVE-2026-109618 …")
        self.assertEqual(patchseiten._kurz("kurz"), "kurz")

    def test_abgelaufene_frist_ist_gekennzeichnet(self):
        karte = {"rang": 1, "stufe": 1, "frist": "2026-12-01", "titel": "X", "cves": []}
        self.assertIn("01.12.2026 (abgelaufen)", patchseiten._prio_karte("de", patchseiten.T["de"], karte, "2026-12-02"))
        self.assertNotIn("abgelaufen", patchseiten._prio_karte("de", patchseiten.T["de"], karte, "2026-12-01"))


if __name__ == "__main__":
    unittest.main()
