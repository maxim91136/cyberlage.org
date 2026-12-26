"""Sprachwahl am Eingang: der Worker in rand/ läuft nur für "/" und hat eigene Node-Tests."""
import json
import re
import shutil
import subprocess
import unittest
from pathlib import Path

WURZEL = Path(__file__).resolve().parent.parent


class Sprachwahl(unittest.TestCase):
    def test_worker_nur_fuer_die_startseite(self):
        roh = (WURZEL / "wrangler.jsonc").read_text(encoding="utf-8")
        cfg = json.loads(re.sub(r"^\s*//.*$", "", roh, flags=re.M))
        self.assertEqual(cfg["main"], "./rand/eingang.mjs")
        self.assertEqual(cfg["assets"]["run_worker_first"], ["/"])
        self.assertEqual(cfg["assets"]["binding"], "ASSETS")

    def test_schalter_zurueck_nach_deutsch_mit_lang(self):
        # Ohne ?lang=de leitet die Weiche auf "/" manche Browser gleich wieder nach /en/.
        js = (WURZEL / "site" / "i18n.js").read_text(encoding="utf-8")
        self.assertIn('q.set("lang", "de")', js)

    def test_kein_cookie_kein_speicher(self):
        for datei in (WURZEL / "rand").glob("*.mjs"):
            if datei.name.endswith(".test.mjs"):
                continue
            text = datei.read_text(encoding="utf-8")
            self.assertNotIn("Set-Cookie", text)
            self.assertNotIn("localStorage", text)

    @unittest.skipUnless(shutil.which("node"), "node fehlt")
    def test_node(self):
        lauf = subprocess.run(["node", "--test", "rand/sprachwahl.test.mjs", "rand/eingang.test.mjs"], cwd=WURZEL, capture_output=True, text=True)
        self.assertEqual(lauf.returncode, 0, lauf.stdout + lauf.stderr)


if __name__ == "__main__":
    unittest.main()
