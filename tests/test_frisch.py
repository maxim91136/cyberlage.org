"""Ziehen zum Aktualisieren (Pull-Geste): Standalone-Erkennung, Schwelle, Richtung, Einbindung, CSP unverändert.
Die Logik in site/frisch.js läuft unter Node; fehlt Node, wird dieser Teil übersprungen."""
import shutil
import subprocess
import unittest
from pathlib import Path

WURZEL = Path(__file__).resolve().parent.parent
SITE = WURZEL / "site"
SEITEN = ["index.html", "en/index.html", "hinweise.html", "impressum.html"]

JS = r"""
const f = require(process.argv[1]);
const t = (n, ok) => { if (!ok) { console.log("FEHLER " + n); process.exitCode = 1; } };
t("browser", f.istApp({ navigator: { standalone: false }, matchMedia: () => ({ matches: false }) }) === false);
t("ios", f.istApp({ navigator: { standalone: true } }) === true);
t("android", f.istApp({ navigator: {}, matchMedia: q => ({ matches: q.includes("standalone") }) }) === true);
t("leer", f.istApp(undefined) === false);
t("unter", f.bereit(f.strecke(2 * f.SCHWELLE - 2)) === false);
t("genau", f.bereit(f.strecke(2 * f.SCHWELLE)) === true);
t("nach oben", f.strecke(-50) === 0);
t("begrenzt", f.strecke(100000) <= 120);
t("senkrecht", f.senkrecht(5, 40) === true);
t("waagerecht", f.senkrecht(40, 10) === false);
t("hoch", f.senkrecht(0, -30) === false);
"""


class Frisch(unittest.TestCase):
    @unittest.skipUnless(shutil.which("node"), "Node fehlt")
    def test_logik(self):
        # node -e: argv[1] ist "x", der Pfad steht in argv[2]
        r = subprocess.run(["node", "-e", JS.replace("process.argv[1]", "process.argv[2]"), "x", str(SITE / "frisch.js")],
                           capture_output=True, text=True, check=False)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_eingebunden_und_csp_unveraendert(self):
        for s in SEITEN:
            html = (SITE / s).read_text(encoding="utf-8")
            self.assertEqual(html.count('<script src="/frisch.js" defer></script>'), 1, s)
        csp = (SITE / "_headers").read_text(encoding="utf-8")
        self.assertIn("script-src 'self';", csp)
        self.assertNotIn("script-src 'self' 'unsafe", csp)

    def test_nur_eigene_anfragen_kein_tracking_und_reduzierte_bewegung(self):
        js = (SITE / "frisch.js").read_text(encoding="utf-8")
        for verboten in ("http://", "https://", "sendBeacon", "localStorage", "document.cookie"):
            self.assertNotIn(verboten, js)
        self.assertIn("prefers-reduced-motion", js)
        self.assertIn("prefers-reduced-motion", (SITE / "frisch.css").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
