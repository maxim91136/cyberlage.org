"""Archivabruf (fetch_historie): Quellen test (QuellenTestTest)."""
import io
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock
WURZEL = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(WURZEL / "pipeline"))
sys.path.insert(0, str(WURZEL))
import quellen_test  # noqa: E402


class QuellenTestTest(unittest.TestCase):
    def test_main(self):
        items = [{"datum": "2026-11-20", "titel": "Titel"}]
        z = {"neu_30": 1, "neu_7": 1, "schwere_bekannt": 0, "cves_30": 0}
        with mock.patch.object(quellen_test.fp, "hole_quelle", return_value=items), mock.patch.object(quellen_test.fp, "verdichte_quelle", return_value=z), redirect_stdout(io.StringIO()) as aus:
            self.assertEqual(quellen_test.main(["x"]), 0)
        self.assertIn("OK   x", aus.getvalue())
        with mock.patch.object(quellen_test.fp, "hole_quelle", return_value=[]), mock.patch.object(quellen_test.fp, "verdichte_quelle", return_value=z), redirect_stdout(io.StringIO()):
            self.assertEqual(quellen_test.main(["x"]), 1)
        with mock.patch.object(quellen_test.fp, "hole_quelle", side_effect=ValueError("boom")), redirect_stdout(io.StringIO()) as aus:
            self.assertEqual(quellen_test.main(["x"]), 1)
        self.assertIn("FEHL x", aus.getvalue())


if __name__ == "__main__":
    unittest.main()
