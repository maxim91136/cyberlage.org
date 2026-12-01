"""Tests für Anzeige und Seitenbau, die nicht zur Datenpipeline gehören: Logo-Gag und 404-Seite, Vergleich mit gestern,
Pegel zum Einbetten, Link-Menü, Zeile zur Barrierefreiheit. Aus test_pipeline.py ausgelagert (Dateien bleiben unter 1500 Zeilen)."""
import json
import sys
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "pipeline"))



class LogoGagUnd404(unittest.TestCase):
    """Brief #40: [p] nur per CSS und nur Deutsch, 404-Seite vorhanden und nicht im Index."""
    SITE = Path(__file__).resolve().parent.parent / "site"

    def test_p_steht_nicht_im_text_der_startseiten(self):
        de = (self.SITE / "index.html").read_text(encoding="utf-8")
        en = (self.SITE / "en" / "index.html").read_text(encoding="utf-8")
        self.assertIn('aria-label="cyberlage.org, Startseite"', de)
        self.assertIn('cyber<span class="pl">lage</span>', de)
        self.assertNotIn("[p]", de.split('id="i-faq"')[0])  # vor der FAQ kommt es nirgends vor
        self.assertIn("Die Hauptadresse bleibt cyberlage.org.", de)
        self.assertIn("cyberplage.org", (self.SITE / "hinweise.html").read_text(encoding="utf-8"))
        self.assertNotIn("[p]", en)
        self.assertNotIn("nur-de", en)
        for kopf in (de.split("</head>")[0], en.split("</head>")[0]):
            self.assertNotIn("plage", kopf.lower())

    def test_404_seite(self):
        nf = (self.SITE / "404.html").read_text(encoding="utf-8")
        self.assertIn('<meta name="robots" content="noindex">', nf)
        self.assertIn('href="/"', nf)
        self.assertNotIn("404", (self.SITE / "sitemap.xml").read_text(encoding="utf-8"))
        wr = (self.SITE.parent / "wrangler.jsonc").read_text(encoding="utf-8")
        self.assertIn('"not_found_handling": "404-page"', wr)


class VortagUndEinbettPegel(unittest.TestCase):
    """Vergleich mit gestern (nur aus gespeicherten Tageswerten) und der Pegel zum Einbetten."""
    MCFG = {"obergrenze": 2, "bausteine": [{"id": "a", "name": "Alpha", "name_en": "Alpha", "status": "aktiv"}, {"id": "b", "name": "Beta", "name_en": "Beta", "status": "aktiv"},
                                           {"id": "c", "name": "Gamma", "name_en": "Gamma", "status": "beobachtung"}]}

    def _reihen(self, gestern="2026-11-28", modell_gestern="1.0"):
        sr = [{"stand": gestern, "wert": 65, "modell": modell_gestern}, {"stand": "2026-11-29", "wert": 64, "modell": "1.0"}]
        br = [{"stand": gestern, "modell": modell_gestern, "aktiv": {"a": 1.5, "b": 2.6, "c": 9}}, {"stand": "2026-11-29", "modell": "1.0", "aktiv": {"a": 1.2, "b": 2.3, "c": 1}}]
        return sr, br

    def test_vortag(self):
        import score
        sr, br = self._reihen()
        v = score.vortag(date(2026, 11, 29), sr, br, self.MCFG)
        self.assertEqual((v["stand"], v["wert"], v["delta"]), ("2026-11-28", 65, -1))
        # Beta liegt an beiden Tagen über der Obergrenze: Bewegung dort ändert den Pegel nicht und zählt nicht. Gamma wird nur beobachtet.
        self.assertEqual([(x["id"], x["delta"]) for x in v["bewegung"]], [("a", -0.3)])

    def test_vortag_fehlt_oder_anderes_modell(self):
        import score
        sr, br = self._reihen(gestern="2026-11-27")  # Lücke: der Kalendertag davor fehlt
        self.assertIsNone(score.vortag(date(2026, 11, 29), sr, br, self.MCFG))
        sr, br = self._reihen(modell_gestern="0.9")
        self.assertIsNone(score.vortag(date(2026, 11, 29), sr, br, self.MCFG))
        self.assertIsNone(score.vortag(date(2026, 11, 29), None, None, self.MCFG))

    def test_pegel_svg(self):
        import prerender
        lage = {"stand": "2026-11-29", "pegel": {"wert": 64, "stufe": {"name": "hoch", "name_en": "high", "ampel": "hoch"}}}
        de, en = prerender.pegel_svg(lage), prerender.pegel_svg(lage, en=True)
        self.assertIn("64 · hoch", de)
        self.assertIn("Stand 29.11.2026", de)
        self.assertIn("64 · high", en)
        self.assertIn("as of 29 Nov 2026", en)
        self.assertIn(prerender.PEGEL_FARBEN["hoch"], de)
        leer = prerender.pegel_svg({"stand": "2026-11-29", "pegel": {"wert": None}})
        self.assertIn("keine Bewertung", leer)
        self.assertNotIn("64", leer)
        boese = prerender.pegel_svg({"stand": "2026-11-29", "pegel": {"wert": 5, "stufe": {"name": "<script>", "name_en": "x", "ampel": "ruhig"}}})
        self.assertNotIn("<script>", boese)


class LinkMenue(unittest.TestCase):
    """Das Aufklappmenü an /links zeigt genau die verlinkten Quellen, die im Pegel stecken, plus den Weg zur ganzen Liste."""

    def test_menue_passt_zur_linkliste(self):
        import re
        wurzel = Path(__file__).resolve().parent.parent
        links = json.loads((wurzel / "data" / "links.json").read_text(encoding="utf-8"))["links"]
        im_pegel = {x["url"] for x in links if x.get("im_pegel")}
        for datei in ("index.html", "en/index.html"):
            seite = (wurzel / "site" / datei).read_text(encoding="utf-8")
            box = re.search(r'id="n-links">/links</a><span class="nm nm-mob">.*?<span class="nm-box">(.*?)</span></span>', seite, flags=re.S).group(1)
            ziele = re.findall(r'href="([^"]+)"', box)
            self.assertEqual(set(z for z in ziele if z.startswith("http")), im_pegel, datei)
            self.assertEqual(ziele[-1], "/en/links/" if datei.startswith("en") else "/links/")


class BarrierefreiheitZeile(unittest.TestCase):
    """Pilot: Zeile zur Barrierefreiheit auf der Audit-Seite, nur mit vollständigem Bericht."""

    def test_zeile(self):
        import auditseiten
        bf = {"stand": "2026-11-29", "werkzeug": "axe-core", "version": "4.14.1", "massstab": "WCAG 2.2", "massstab_en": "WCAG 2.2", "ansichten": 19, "beanstandungen": 0}
        de, en = auditseiten.barrierefreiheit("de", bf), auditseiten.barrierefreiheit("en", bf)
        self.assertIn("Stand 29.11.2026: keine Beanstandung in 19 geprüften Ansichten.", de)
        self.assertIn("zählt nicht in die beiden Siegel", de)
        self.assertIn("As of 2026-11-29: no issues in 19 views checked.", en)
        self.assertIn("3 Beanstandungen", auditseiten.barrierefreiheit("de", dict(bf, beanstandungen=3)))
        self.assertIn("1 Beanstandung in", auditseiten.barrierefreiheit("de", dict(bf, beanstandungen=1)))

    def test_ohne_bericht_keine_zeile(self):
        import auditseiten
        self.assertEqual(auditseiten.barrierefreiheit("de", None), "")
        self.assertEqual(auditseiten.barrierefreiheit("de", {"stand": "2026-11-29", "ansichten": 19}), "")
        self.assertEqual(auditseiten.barrierefreiheit("de", {"stand": "gestern", "ansichten": 19, "beanstandungen": 0}), "")


class KeinVorabBild(unittest.TestCase):
    """Die Startseite wird erst gezeigt, wenn sie fertig gezeichnet ist; ohne JavaScript und bei Fehlern bleibt sie sichtbar."""

    def test_laden_ohne_springen(self):
        site = Path(__file__).resolve().parent.parent / "site"
        modus = (site / "modus.js").read_text(encoding="utf-8")
        self.assertIn('R.classList.add("lade")', modus)
        self.assertIn("setTimeout(window.__bereit, 3000)", modus)  # Notausgang, falls die Daten nicht kommen
        self.assertIn("html.lade body{visibility:hidden}", (site / "style.css").read_text(encoding="utf-8"))
        app = (site / "app.js").read_text(encoding="utf-8")
        self.assertEqual(app.count("window.__bereit()"), 2)  # nach dem Zeichnen und im Fehlerfall
        for seite in ("audit/index.html", "links/index.html", "hinweise.html", "404.html"):
            self.assertNotIn("modus.js", (site / seite).read_text(encoding="utf-8"), seite)


class EinstiegZumAnhoeren(unittest.TestCase):
    """Die Aufnahme im Guide: nur auf Deutsch, als KI-erzeugt gekennzeichnet, mit Text zum Mitlesen; die CSP erlaubt sie."""

    def test_aufnahme_im_guide(self):
        site = Path(__file__).resolve().parent.parent / "site"
        de = (site / "index.html").read_text(encoding="utf-8")
        self.assertIn('<audio controls preload="metadata" src="/guide.m4a"', de)
        self.assertIn("Mit KI erzeugt", de)
        self.assertIn("Text zum Mitlesen", de)
        self.assertTrue((site / "guide.m4a").stat().st_size > 100000)
        self.assertNotIn('src="/guide.m4a"', (site / "en" / "index.html").read_text(encoding="utf-8"))

    def test_englische_aufnahme(self):
        site = Path(__file__).resolve().parent.parent / "site"
        de = (site / "index.html").read_text(encoding="utf-8")
        en = (site / "en" / "index.html").read_text(encoding="utf-8")
        self.assertIn('<div class="guide-audio nur-en" hidden>', de)  # auf Deutsch verborgen
        self.assertIn('<audio controls preload="none" src="/guide-en.m4a"', de)  # und lädt dort nichts
        self.assertIn('<div class="guide-audio nur-en">', en)
        self.assertIn('<audio controls preload="metadata" src="/guide-en.m4a"', en)
        self.assertIn("Generated with AI", en)
        self.assertIn('src="/at-a-glance-small.webp"', en)
        self.assertIn("exploitation four, warnings two, attack activity two, external assessments two", en)
        self.assertNotIn("at-a-glance", en.split('class="guide-audio nur-en"')[0])
        for datei in ("at-a-glance.webp", "at-a-glance-small.webp"):
            self.assertTrue((site / datei).stat().st_size > 20000, datei)
        self.assertTrue((site / "guide-en.m4a").stat().st_size > 100000)
        css = (site / "style.css").read_text(encoding="utf-8")
        self.assertIn('.guide-audio[hidden],html[lang="de"] .nur-en{display:none!important}', css)
        self.assertIn("media-src 'self'", (site / "_headers").read_text(encoding="utf-8"))

    def test_schaubild_im_guide(self):
        site = Path(__file__).resolve().parent.parent / "site"
        de = (site / "index.html").read_text(encoding="utf-8")
        self.assertIn('src="/auf-einen-blick-klein.webp"', de)
        self.assertIn("Ausnutzung vier, Warnungen zwei, Angriffsaktivität zwei, externe Einschätzungen zwei", de)  # Beschreibung für Vorleseprogramme
        self.assertIn("zehn statt dreizehn Würfel", de)  # Korrektur von Hand ist offengelegt
        for datei in ("auf-einen-blick.webp", "auf-einen-blick-klein.webp"):
            self.assertTrue((site / datei).stat().st_size > 20000, datei)
        self.assertNotIn("auf-einen-blick", (site / "en" / "index.html").read_text(encoding="utf-8"))


class MatrixKopfregen(unittest.TestCase):
    """Der Kopfregen sitzt im Logo-Kasten. Ohne position:relative dort zog es die kleine Leinwand über die ganze Seite (große, verschwommene Zeichen, seit 29.11.)."""

    def test_regen_bleibt_im_logo_kasten(self):
        site = Path(__file__).resolve().parent.parent / "site"
        css = (site / "matrix.css").read_text(encoding="utf-8")
        self.assertIn("html.matrix .kopfzeile .marke", css)
        self.assertIn("position:relative", css.split("html.matrix .kopfzeile .marke")[0][-200:] + css.split("html.matrix .kopfzeile .marke")[1][:120])
        js = (site / "matrix.js").read_text(encoding="utf-8")
        self.assertIn("header.kopfzeile .marke, .mz .marke", js)


class AboMenueLinks(unittest.TestCase):
    """Der Sprung-Handler im Menü darf nur Anker abfangen; Telegram, Feed und Bild müssen sich öffnen lassen."""

    def test_nur_anker_werden_abgefangen(self):
        app = (Path(__file__).resolve().parent.parent / "site" / "app.js").read_text(encoding="utf-8")
        self.assertIn('if (!a.getAttribute("data-offen") && !/^#[\\w-]+$/.test(hr)) return;', app)
        self.assertIn('document.querySelectorAll(".guide-blatt a, #einbett-bild")', app)
        de = (Path(__file__).resolve().parent.parent / "site" / "index.html").read_text(encoding="utf-8")
        self.assertNotIn('href="/feed.xml"', de)  # keine nackte XML-Datei im Menü (Web-App ohne Zurück); Adresse per Knopf und im Kopf der Seite
        self.assertIn('type="application/rss+xml"', de)


if __name__ == "__main__":
    unittest.main()
