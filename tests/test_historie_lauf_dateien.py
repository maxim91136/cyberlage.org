"""Archivabruf (fetch_historie): Dateien (DateienTest)."""
import sys
import unittest
from pathlib import Path
WURZEL = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(WURZEL / "pipeline"))
sys.path.insert(0, str(WURZEL))
import fetch_historie as fh  # noqa: E402
from basis_historie_lauf import HistorieBasis  # noqa: E402


class DateienTest(HistorieBasis):
    def test_schreiben_und_lesen(self):
        fh.schreibe("x.json", {"b": 1, "a": [1, 2]})
        self.assertEqual(fh.lese("x.json"), {"a": [1, 2], "b": 1})
        self.assertEqual(fh.lese("fehlt.json"), {})
        (Path(self.tmp.name) / "kaputt.json").write_text("{", encoding="utf-8")
        self.assertEqual(fh.lese("kaputt.json"), {})

    def test_lade_lehnt_http_ab(self):
        with self.assertRaises(ValueError):
            fh.lade("http://example.org/x")


if __name__ == "__main__":
    unittest.main()
