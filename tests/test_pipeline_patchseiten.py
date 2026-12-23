"""Datenpipeline: Einstiegsseiten /patchen/ und /patch-day/ (PatchseitenTests)."""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "pipeline"))

LAGE = {"stand": "2026-12-10", "patches": {
    "prioritaet": {"stand": "2026-12-10", "regeln": "Stufe 1 im CISA-KEV.", "gesamt": 2, "liste": [
        {"rang": 1, "stufe": 1, "stufe_name": "im CISA-KEV", "stufe_name_en": "in the CISA KEV", "titel": "RHSA <x> & mehr", "cves": ["CVE-1-1"],
         "grund": "Grund de", "grund_en": "Reason en", "patch_text": "Update da", "patch_text_en": "Update there", "quelle": "Red Hat", "epss": 0.5,
         "cvss_max": 9.2, "datum": "2026-12-02", "link": "https://x/y?a=1&b=2"}]},
    "microsoft": {"meta": {"abgerufen_am": "2026-12-10T10:00:00+00:00"}, "monate": {
        "2026-Nov": {"erste_veroeffentlichung": "2026-11-10T08:00:00", "cves": 70, "schwere": {"Critical": 5}, "ausgenutzt": 1, "im_kev": 1,
                     "oeffentlich_bekannt": 0, "bewertung": {"dringlichkeit": "dringend"}},
        "2026-Dec": {"erste_veroeffentlichung": "2026-12-08T08:00:00", "cves": 10, "schwere": {}, "ausgenutzt": 0, "im_kev": 0, "vorab": True}}}}}


class PatchseitenTests(unittest.TestCase):
    def test_seiten(self):
        import patchseiten
        for sp in ("de", "en"):
            p = patchseiten.prio_seite(sp, LAGE)
            self.assertIn("CVE-1-1", p)
            self.assertIn("RHSA &lt;x&gt; &amp; mehr", p)  # maskiert
            self.assertIn("a=1&amp;b=2", p)
            self.assertIn("Grund de" if sp == "de" else "Reason en", p)
            d = patchseiten.patchday_seite(sp, LAGE)
            self.assertLess(d.index("08.12.2026" if sp == "de" else "8 Dec 2026"), d.index("10.11.2026" if sp == "de" else "10 Nov 2026"))  # neuester zuerst
        self.assertIn("hreflang=\"en\"", patchseiten.prio_seite("de", LAGE))

    def test_frist_nvd_und_wortlaut(self):
        import copy
        import patchseiten
        lage = copy.deepcopy(LAGE)
        x = lage["patches"]["prioritaet"]["liste"][0]
        x.update({"cves": ["CVE-2026-12345"], "frist": "2026-12-24", "patch_text": "Patch liegt vor", "patch_text_en": "Patch available"})
        de, en = patchseiten.prio_seite("de", lage), patchseiten.prio_seite("en", lage)
        self.assertIn('href="https://nvd.nist.gov/vuln/detail/CVE-2026-12345"', de)
        self.assertIn("Patch liegt vor. CISA-Frist: 24.12.2026", de)
        self.assertNotIn("Patch: Patch", de + en)
        self.assertIn("CISA deadline: 24 Dec 2026", en)
        self.assertIn("The rules: ", en)  # der Regelsatz steht auch auf Englisch da
        self.assertNotIn("US-Bundesbehörden", patchseiten.prio_seite("de", LAGE))  # ohne Frist auch keine Erklärung dazu

    def test_patchday_zahlen_und_dringlichkeit(self):
        import copy
        import patchseiten
        lage = copy.deepcopy(LAGE)
        lage["patches"]["microsoft"]["monate"]["2026-Nov"].update({"cves": 1329, "bewertung": {"dringlichkeit": "zeitnah"}})
        de, en = patchseiten.patchday_seite("de", lage), patchseiten.patchday_seite("en", lage)
        self.assertIn("1.329", de)
        self.assertIn("1,329", en)
        self.assertIn("prompt", en)
        self.assertNotIn("zeitnah", en)
        self.assertIn('style="width:100%"', de)

    def test_schreibe(self):
        import patchseiten
        with tempfile.TemporaryDirectory() as t:
            r = patchseiten.schreibe(t, LAGE)
            self.assertEqual(len(r), 2)
            for pfad in ("patchen", "patch-day", "en/patchen", "en/patch-day"):
                self.assertTrue((Path(t) / "site" / pfad / "index.html").is_file())

    def test_ohne_daten(self):
        import patchseiten
        lage = {"stand": "2026-12-10"}
        self.assertIn("Keine Patch-Day-Daten", patchseiten.patchday_seite("de", lage))
        patchseiten.prio_seite("en", lage)


if __name__ == "__main__":
    unittest.main()
