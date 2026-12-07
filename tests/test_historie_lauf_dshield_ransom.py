"""Archivabruf (fetch_historie): Dshield ransom (DshieldRansomTest)."""
import io
import json
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock
WURZEL = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(WURZEL / "pipeline"))
sys.path.insert(0, str(WURZEL))
import fetch_historie as fh  # noqa: E402
from basis_historie_lauf import HistorieBasis, JETZT  # noqa: E402


class DshieldRansomTest(HistorieBasis):
    def test_parse_dshield(self):
        d = [{"date": "2026-11-20", "records": "5", "targets": 2, "sources": 3}, {"date": "x", "records": 1, "targets": 1, "sources": 1}, {"date": "2026-11-21", "records": "a", "targets": 1, "sources": 1}, "kaputt"]
        self.assertEqual(fh.parse_dshield(d), {"2026-11-20": [5, 2, 3]})
        self.assertEqual(fh.parse_dshield({"x": d}), {"2026-11-20": [5, 2, 3]})
        self.assertEqual(fh.parse_dshield(None), {})

    def test_hole_dshield(self):
        antwort = json.dumps([{"date": "2026-11-20", "records": 5, "targets": 2, "sources": 3}]).encode()
        with mock.patch.object(fh.time, "sleep"):
            self.assertIn("1 Tage", fh.hole_dshield(JETZT, lade=lambda u: antwort, pause=0))
            self.assertIn("2026-11-20", fh.lese("dshield.json")["tage"])
            with self.assertRaises(ValueError):
                self.setUp()
                fh.hole_dshield(JETZT, lade=lambda u: b"[]", pause=0)

    def test_parse_ransom(self):
        d = {"a": [{"discovered": "2026-11-20 10:00", "name": "x"}, {"discovered": "2026-11-20", "x": {"discovered": "2026-11-19"}}], "b": {"discovered": "kaputt"}}
        self.assertEqual(fh.parse_ransom(d), {"2026-11-20": 2, "2026-11-19": 1})

    def test_hole_ransom(self):
        antwort = json.dumps([{"discovered": "2026-11-19"}, {"discovered": "2026-11-20"}, {"discovered": "2026-11-20"}]).encode()
        self.assertIn("2 Tage", fh.hole_ransom(JETZT, lade=lambda u, timeout=0: antwort))
        t = fh.lese("ransomware.json")["tage"]
        self.assertEqual(t["2026-11-20"], 2)
        with self.assertRaises(ValueError):
            fh.hole_ransom(JETZT, lade=lambda u, timeout=0: b"[]")

    def test_main_meldet_fehler_je_quelle(self):
        def kaputt(jetzt):
            raise ValueError("nein")
        with mock.patch.object(fh, "hole_ncsc", kaputt), mock.patch.object(fh, "hole_cert", lambda j: "ok"):
            ein = io.StringIO()
            with redirect_stdout(ein):
                rc = fh.main(["ncsc", "cert"])
            self.assertEqual(rc, 1)
            self.assertIn("FEHLER ncsc: nein", ein.getvalue())
            self.assertIn("OK: ok", ein.getvalue())


if __name__ == "__main__":
    unittest.main()
