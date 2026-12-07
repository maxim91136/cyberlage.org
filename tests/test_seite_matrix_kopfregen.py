"""Seite: Der Kopfregen sitzt im Logo-Kasten. Ohne position:relative dort zog es die kleine Leinwand über die ganze Seite (große, verschwommene Zeichen, seit 29.11.) (MatrixKopfregen)."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "pipeline"))


class MatrixKopfregen(unittest.TestCase):
    """Der Kopfregen sitzt im Logo-Kasten. Ohne position:relative dort zog es die kleine Leinwand über die ganze Seite (große, verschwommene Zeichen, seit 29.11.)."""

    def test_regen_bleibt_im_logo_kasten(self):
        site = Path(__file__).resolve().parent.parent / "site"
        css = (site / "matrix.css").read_text(encoding="utf-8")
        self.assertIn("html.matrix .kopfzeile .marke", css)
        self.assertIn("position:relative", css.split("html.matrix .kopfzeile .marke")[0][-200:] + css.split("html.matrix .kopfzeile .marke")[1][:120])
        js = (site / "matrix.js").read_text(encoding="utf-8")
        self.assertIn("header.kopfzeile .marke, .mz .marke", js)


if __name__ == "__main__":
    unittest.main()
