"""Tests für codeaudit/abdeckung.py: Abdeckung über allen eigenen Code, ungetestete Dateien zählen mit 0 %."""
import sys
import tempfile
import unittest
from pathlib import Path

WURZEL = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(WURZEL))

from codeaudit import abdeckung as ab  # noqa: E402

AUSSER = ("node_modules", ".git", "dist", "build", "vendor", "__pycache__")


class AbdeckungTests(unittest.TestCase):
    def test_quellen_ohne_tests_fremdcode_minifiziert_und_typdateien(self):
        ja = ["a.py", "lib/b.js", "site/tv.js", "src/c.ts", "src/d.tsx", "x.mjs", "functions/api/e.cjs"]
        nein = ["tests/test_a.py", "test_a.py", "conftest.py", "tests/a.test.mjs", "src/a.test.ts", "src/a.spec.js", "node_modules/x/i.js",
                "dist/app.js", "vendor/v.js", "site/jquery.min.js", "src/t.d.ts", ".github/s.js", "README.md", "__tests__/a.js"]
        for r in ja:
            self.assertTrue(ab.ist_quelle(r, AUSSER), r)
        for r in nein:
            self.assertFalse(ab.ist_quelle(r, AUSSER), r)

    def test_codezeilen_ohne_leerzeilen_und_kommentare(self):
        self.assertEqual(ab.codezeilen("# k\n\nx = 1\n  # k\ny = 2\n", True), 2)
        self.assertEqual(ab.codezeilen("// k\n/* a\n b */\nvar a;\n/* c */\nf();\n\n", False), 2)

    def test_lcov_relativ_zur_wurzel(self):
        with tempfile.TemporaryDirectory() as d:
            w = str(Path(d).resolve())
            text = "SF:%s/src/a.js\nLF:10\nLH:7\nend_of_record\nSF:file://%s/b.mjs\nLF:4\nLH:4\nend_of_record\n" % (w, w)
            self.assertEqual(ab.aus_lcov(text, d), {"src/a.js": (10, 7), "b.mjs": (4, 4)})
        self.assertEqual(ab.aus_lcov(""), {})

    def test_coverage_json(self):
        daten = {"files": {"scripts\\a.py": {"summary": {"num_statements": 20, "covered_lines": 15}}}}
        self.assertEqual(ab.aus_coverage_json(daten), {"scripts/a.py": (20, 15)})
        self.assertEqual(ab.aus_coverage_json(None), {})

    def test_ungetestete_dateien_zaehlen_mit_null(self):
        with tempfile.TemporaryDirectory() as d:
            w = Path(d)
            (w / "a.py").write_text("x = 1\ny = 2\n" * 5, encoding="utf-8")       # gemessen: 10 Anweisungen, 10 getroffen
            (w / "site").mkdir()
            (w / "site" / "tv.js").write_text("var a = 1;\n" * 10, encoding="utf-8")  # Browser-Skript ohne Test: 10 Zeilen, 0 getroffen
            q = ab.quelldateien(w, AUSSER)
            self.assertEqual(q, ["a.py", "site/tv.js"])
            prozent, summe = ab.gesamt(w, q, {"a.py": (10, 10)}, {})
            self.assertEqual(prozent, 50.0)
            self.assertEqual(summe, {"python": [10, 10], "javascript": [10, 0]})
            prozent, _ = ab.gesamt(w, q, {"a.py": (10, 10)}, {"site/tv.js": (10, 8)})
            self.assertEqual(prozent, 90.0)

    def test_getroffen_nie_mehr_als_zeilen_und_ohne_code_none(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(ab.gesamt(d, [], {}, {})[0], None)
            (Path(d) / "a.js").write_text("f();\n", encoding="utf-8")
            self.assertEqual(ab.gesamt(d, ["a.js"], {}, {"a.js": (1, 5)})[0], 100.0)


if __name__ == "__main__":
    unittest.main()
