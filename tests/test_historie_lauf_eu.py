"""Archivabruf (fetch_historie): Eu (EuTest)."""
import sys
import unittest
from pathlib import Path
from unittest import mock
WURZEL = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(WURZEL / "pipeline"))
sys.path.insert(0, str(WURZEL))
import fetch_historie as fh  # noqa: E402
from basis_historie_lauf import HistorieBasis, JETZT  # noqa: E402


class EuTest(HistorieBasis):
    def test_holen(self):
        import fetch_extra
        with mock.patch.object(fetch_extra, "parse_eu", return_value={"EUVD-1": {"ausgenutzt_seit": "2026-11-01"}}):
            self.assertIn("1 Einträge", fh.hole_eu(JETZT, lade=lambda u: b"{}", pause=0))
        self.assertEqual(fh.lese("eu_kev.json")["eintraege"], {"EUVD-1": "2026-11-01"})

    def test_quellfehler_beendet_ohne_absturz(self):
        import fetch_extra
        fh.schreibe("eu_kev.json", {"eintraege": {"EUVD-0": "2026-01-01"}})
        with mock.patch.object(fetch_extra, "parse_eu", side_effect=fetch_extra.QuellFehler("x")):
            self.assertIn("1 Einträge", fh.hole_eu(JETZT, lade=lambda u: b"{}", pause=0))


if __name__ == "__main__":
    unittest.main()
