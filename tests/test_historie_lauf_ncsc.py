"""Archivabruf (fetch_historie): Ncsc (NcscTest)."""
import sys
import unittest
from pathlib import Path
WURZEL = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(WURZEL / "pipeline"))
sys.path.insert(0, str(WURZEL))
import fetch_historie as fh  # noqa: E402
from basis_historie_lauf import HistorieBasis, JETZT  # noqa: E402


class NcscTest(HistorieBasis):
    def test_parse_und_holen(self):
        text = "2026/ncsc-2026-0001.json,2026-11-20T10:00:00Z\n2026/ncsc-2026-0002.json,2026-11-21\nkurz\nx.json,2026-01-01\n"
        self.assertEqual(fh.parse_ncsc(text), {"NCSC-2026-0001": "2026-11-20", "NCSC-2026-0002": "2026-11-21"})
        self.assertIn("2 Advisories", fh.hole_ncsc(JETZT, lade=lambda u: text.encode()))
        with self.assertRaises(ValueError):
            fh.hole_ncsc(JETZT, lade=lambda u: b"nichts")


if __name__ == "__main__":
    unittest.main()
