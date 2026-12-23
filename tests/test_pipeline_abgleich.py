"""Datenpipeline: Abgleich (/abgleich/) und Lagezettel (/lagezettel/)."""
import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path

WURZEL = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(WURZEL / "pipeline"))


def _kev(cve, tag, hersteller="Microsoft", produkt="Windows", ransomware=False):
    return {"cve": cve, "hinzugefuegt": tag, "hersteller": hersteller, "produkt": produkt, "ransomware_bekannt": ransomware, "frist": None}


class AbgleichTests(unittest.TestCase):
    LAGE = {"stand": "2026-12-22", "patches": {
        "prioritaet": {"liste": [{"rang": 1, "cves": ["CVE-9-9"]}, {"rang": 4, "cves": ["CVE-1-2", "CVE-1-1"]}, {"rang": 6, "cves": ["CVE-1-1"]}]},
        "lifecycle": {"produkte": {"ios": {"name": "Apple iOS", "zyklen": [{"zyklus": "26", "eol": ""}, {"zyklus": "17", "eol": "2025-11-01", "erweitert": ""}, {"zyklus": "18", "eol": False}]}}}}}
    KEV = {"eintraege": [_kev("CVE-1-1", "2026-12-01", ransomware=True), _kev("CVE-1-2", "2026-12-10"), _kev("CVE-1-3", "2026-11-22"), _kev("CVE-1-4", "2020-01-01"),
                         _kev("CVE-2-1", "2026-11-23", "Cisco", "IOS")]}

    def test_daten(self):
        import abgleich
        d = abgleich.daten(self.KEV, self.LAGE)
        self.assertEqual((d["stand"], d["gesamt"]), ("2026-12-22", 5))
        cisco, windows = d["produkte"]
        self.assertEqual((cisco["n"], cisco["neu"], "rang" in cisco), (1, 1, False))
        self.assertEqual((windows["n"], windows["neu"], windows["rw"], windows["rang"]), (4, 2, 1, [4, "CVE-1-1"]))
        self.assertEqual([c[0] for c in windows["cves"]], ["CVE-1-2", "CVE-1-1", "CVE-1-3"])  # die drei neuesten
        self.assertEqual(d["enden"], [{"id": "ios", "name": "Apple iOS", "z": [["17", "2025-11-01", ""]]}])  # ohne Datum keine Aussage

    def test_echte_daten_vollstaendig(self):
        import abgleich
        kev = json.loads((WURZEL / "data" / "kev" / "kev.json").read_text(encoding="utf-8"))
        lage = json.loads((WURZEL / "site" / "data" / "lage.json").read_text(encoding="utf-8"))
        d = abgleich.daten(kev, lage)
        self.assertEqual(sum(p["n"] for p in d["produkte"]), len(kev["eintraege"]))
        self.assertLess(len(json.dumps(d, ensure_ascii=False)), 250_000)  # bleibt klein genug fürs Handy

    def test_schreibe(self):
        import abgleich
        with tempfile.TemporaryDirectory() as t:
            w = Path(t)
            (w / "data" / "kev").mkdir(parents=True)
            (w / "site" / "data").mkdir(parents=True)
            (w / "data" / "kev" / "kev.json").write_text(json.dumps(self.KEV), encoding="utf-8")
            self.assertEqual(abgleich.schreibe(w, self.LAGE)[0][:2], ("/abgleich/", "/en/abgleich/"))
            self.assertEqual(json.loads((w / "site" / "data" / "abgleich.json").read_text(encoding="utf-8"))["gesamt"], 5)
            de, en = ((w / "site" / p / "index.html").read_text(encoding="utf-8") for p in ("abgleich", "en/abgleich"))
        self.assertIn("nicht gesendet", de)
        self.assertIn("not sent", en)
        self.assertIn('hreflang="de" href="https://cyberlage.org/abgleich/"', en)
        self.assertNotRegex(de, r"\b(wir|ich|unser)\b")


class SpeichernTests(unittest.TestCase):
    def test_datenlauf_speichert_die_neuen_seiten(self):
        zeile = next(z for z in (WURZEL / "pipeline" / "speichern.sh").read_text(encoding="utf-8").splitlines() if z.startswith("PFADE="))
        for pfad in ("site/lagezettel", "site/abgleich", "site/data", "site/en"):
            self.assertRegex(zeile, r'[" ]%s[" ]' % pfad)


class LagezettelTests(unittest.TestCase):
    def setUp(self):
        self.lage = json.loads((WURZEL / "site" / "data" / "lage.json").read_text(encoding="utf-8"))

    def test_beide_sprachen_mit_echten_daten(self):
        import lagezettel
        for sp in ("de", "en"):
            s = lagezettel.seite(sp, self.lage)
            self.assertNotRegex(s, r"\bNone\b|nan\b|undefined")
            self.assertIn(self.lage["patches"]["prioritaet"]["liste"][0]["cves"][0], s)
            self.assertEqual(s.count("<h1"), 1)

    def test_luecken_brechen_nichts_ab(self):
        import lagezettel
        lage = copy.deepcopy(self.lage)
        lage["patches"] = {}
        for sp in ("de", "en"):
            self.assertIn("lz", lagezettel.seite(sp, lage))

    def test_patch_day_ist_der_zweite_dienstag(self):
        import lagezettel
        self.assertEqual(str(lagezettel._n_ter_dienstag(2027, 1, 2)), "2027-01-12")

    def test_schreibe(self):
        import lagezettel
        with tempfile.TemporaryDirectory() as t:
            lagezettel.schreibe(Path(t), self.lage)
            self.assertTrue((Path(t) / "site" / "lagezettel" / "index.html").is_file())
            self.assertTrue((Path(t) / "site" / "en" / "lagezettel" / "index.html").is_file())


if __name__ == "__main__":
    unittest.main()
