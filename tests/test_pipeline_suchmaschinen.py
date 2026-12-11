"""Datenpipeline: Suchmaschinen (SuchmaschinenTests)."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "pipeline"))


class SuchmaschinenTests(unittest.TestCase):
    LAGE = {"stand": "2026-11-25", "stufe": "hoch", "pegel": {"wert": 65, "signale": 10, "von": 10}, "kev": {"neu_7_tage": 19, "neu_30_tage": 47},
            "radar_skala": {"stufen": [{"ampel": "hoch", "name": "hoch", "name_en": "high"}]}}
    KOPF = ('<html lang="de"><title>x</title><meta name="description" content="a"><meta property="og:description" content="a"><meta property="og:title" content="a">'
            '<meta property="og:url" content="https://cyberlage.org/"><link rel="canonical" href="https://cyberlage.org/"><!--ld-start--><!--ld-end-->'
            '<div class="stufe mono" id="stufe-wert">hoch</div><!--ssr-start-->de<!--ssr-end-->')

    def test_titel_mit_tagesstand_vorn(self):
        import prerender
        self.assertEqual(prerender.titel(self.LAGE), "Cyberlage: Cyber-Bedrohungslage heute")
        self.assertEqual(prerender.titel(self.LAGE, en=True), "Cyberlage: cyber threat level today")
        self.assertEqual(prerender.titel({"stand": "2026-11-25"}), "Cyberlage: Cyber-Bedrohungslage heute")

    def test_englische_seite_hat_eigene_adresse(self):
        import prerender
        en = prerender.englisch(self.KOPF, self.LAGE)
        self.assertIn('<html lang="en">', en)
        self.assertIn('<link rel="canonical" href="https://cyberlage.org/en/">', en)
        self.assertIn("<title>Cyberlage: cyber threat level today</title>", en)
        self.assertIn("Dreier Gauge on 2026-11-25: high, 65 out of 100", en)
        self.assertIn('"@type": "Dataset"', en)
        self.assertNotIn("<!--ssr-start-->de<", en)

    def test_dataset_creator_ist_person(self):
        import json, re, prerender
        for en in (False, True):
            ld = json.loads(re.search(r">(.*)</script>", prerender.strukturierte_daten(self.LAGE, en), re.S).group(1))
            ds = [n for n in ld if n["@type"] == "Dataset"][0]
            self.assertEqual(ds["creator"]["@type"], "Person")
            self.assertNotIn("isPartOf", ds)

    def test_sitemap_nennt_beide_sprachen_ohne_html_endung(self):
        import prerender
        sm = prerender.sitemap(self.LAGE)
        self.assertEqual(sm.count("<loc>"), 4)
        self.assertIn("<loc>https://cyberlage.org/en/</loc><lastmod>2026-11-25</lastmod>", sm)
        self.assertNotIn(".html", sm)


if __name__ == "__main__":
    unittest.main()
