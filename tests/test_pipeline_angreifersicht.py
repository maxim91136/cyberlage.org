"""Angreifersicht: Kennzahlen, SSVC-Abruf und Seiten (AngreifersichtTests)."""
import json
import sys
import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path

WURZEL = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(WURZEL / "pipeline"))

import angreifersicht as aw  # noqa: E402
import angreiferseiten  # noqa: E402
import fetch_ssvc  # noqa: E402

CFG = json.loads((WURZEL / "config" / "angreifersicht.json").read_text(encoding="utf-8"))
BER = json.loads((WURZEL / "config" / "bereiche.json").read_text(encoding="utf-8"))
STAND = date(2026, 12, 10)


def eintrag(i, tag, hersteller="Cisco", produkt="IOS XE", cwes=("CWE-287",), ransom=False):
    return {"cve": "CVE-2026-%d" % (1000 + i), "hersteller": hersteller, "produkt": produkt, "hinzugefuegt": tag.isoformat(),
            "frist": None, "ransomware_bekannt": ransom, "cwes": list(cwes)}


def daten(n=60):
    """n Einträge im aktuellen Fenster: Abstand Veröffentlichung -> Aufnahme i Tage."""
    kev, veroeff, ssvc = [], {}, {}
    for i in range(n):
        tag = STAND - timedelta(days=i)
        e = eintrag(i, tag, cwes=("CWE-787",) if i % 2 else ("CWE-20", "CWE-78"), ransom=i < 6)
        kev.append(e)
        veroeff[e["cve"]] = (tag - timedelta(days=i * 20)).isoformat()
        ssvc[e["cve"]] = {"automatable": "yes" if i % 4 == 0 else "no", "impact": "total"}
    return kev, veroeff, ssvc


class AngreifersichtTests(unittest.TestCase):
    def test_kennzahlen(self):
        kev, veroeff, ssvc = daten()
        a = aw.berechne({"eintraege": kev}, veroeff, ssvc, CFG, BER, STAND)
        k = a["kennzahlen"]
        self.assertEqual(a["eintraege"]["jetzt"], 60)
        v = k["vorsprung"]["jetzt"]
        self.assertEqual((v["n"], v["tag0"], v["bis1"], v["bis30"]), (60, 1, 1, 2))  # Abstände 0, 20, 40, ...
        self.assertEqual(k["massen"]["jetzt"]["auto"], 15)
        self.assertEqual(k["massen"]["jetzt"]["wert"], 25.0)
        self.assertEqual(k["einfallstor"]["jetzt"]["liste"][0]["id"], "netzwerk")
        s = k["schwaeche"]["jetzt"]
        self.assertEqual({b["id"]: b["anzahl"] for b in s["liste"]}, {"speicher": 30, "befehle": 30})  # CWE-20 passt nicht, CWE-78 danach schon
        self.assertEqual(k["altlasten"]["jetzt"]["aelter"], sum(i * 20 > 730 for i in range(60)))
        self.assertEqual(k["wiederkehr"]["jetzt"]["produkt"], 59)  # alle außer dem ältesten
        self.assertEqual(k["ransomware"]["jetzt"]["anzahl"], 6)
        # Vorjahr: keine Einträge, keine Aussage
        self.assertIsNone(k["vorsprung"]["vorjahr"]["wert"])

    def test_mindestzahl(self):
        kev, veroeff, ssvc = daten(49)
        k = aw.berechne(kev, veroeff, ssvc, CFG, BER, STAND)["kennzahlen"]
        for key in ("vorsprung", "massen", "einfallstor", "schwaeche", "altlasten", "wiederkehr"):
            self.assertIsNone(k[key]["jetzt"]["wert"], key)

    def test_fehlende_angaben_zaehlen_nicht(self):
        kev, veroeff, ssvc = daten()
        for e in kev[:5]:
            veroeff.pop(e["cve"])
            ssvc.pop(e["cve"])
            e["cwes"] = []
        k = aw.berechne(kev, veroeff, ssvc, CFG, BER, STAND)["kennzahlen"]
        self.assertEqual(k["vorsprung"]["jetzt"]["n"], 55)
        self.assertEqual(k["massen"]["jetzt"]["n"], 55)
        self.assertEqual(k["schwaeche"]["jetzt"]["ohne"], 5)

    def test_klassen_eindeutig(self):
        gesehen = {}
        for kl in CFG["klassen"]:
            for c in kl["cwes"]:
                self.assertNotIn(c, gesehen, "CWE-%d in zwei Klassen" % c)
                gesehen[c] = kl["id"]
            self.assertTrue(kl["tun"] and kl["tun_en"])

    def test_ssvc_auslesen(self):
        self.assertEqual(fetch_ssvc.pfad("CVE-2026-0342"), "2026/0xxx/CVE-2026-0342.json")
        self.assertEqual(fetch_ssvc.pfad("CVE-2025-38352"), "2025/38xxx/CVE-2025-38352.json")
        with self.assertRaises(ValueError):
            fetch_ssvc.pfad("../../etc")
        doc = {"containers": {"adp": [{"metrics": [{"other": {"type": "kev"}}, {"other": {"type": "ssvc", "content": {
            "timestamp": "2026-12-10T16:05:45Z", "options": [{"Exploitation": "active"}, {"Automatable": "no"}, {"Technical Impact": "partial"}]}}}]}]}}
        self.assertEqual(fetch_ssvc.auslesen(doc), {"automatable": "no", "impact": "partial", "zeit": "2026-12-10"})
        self.assertIsNone(fetch_ssvc.auslesen({"containers": {"adp": []}}))
        kaputt = json.loads(json.dumps(doc))
        kaputt["containers"]["adp"][0]["metrics"][1]["other"]["content"]["options"][1] = {"Automatable": "vielleicht"}
        self.assertIsNone(fetch_ssvc.auslesen(kaputt))

    def test_ssvc_ueberschreibt_nicht(self):
        kev = [eintrag(1, STAND), eintrag(2, STAND - timedelta(days=900))]
        self.assertEqual(fetch_ssvc.offene(kev, {"CVE-2026-1001": {}}, STAND), [])
        self.assertEqual(fetch_ssvc.offene(kev, {}, STAND), ["CVE-2026-1001"])

    def test_seiten(self):
        kev, veroeff, ssvc = daten()
        lage = {"stand": STAND.isoformat(), "angreifersicht": aw.berechne(kev, veroeff, ssvc, CFG, BER, STAND)}
        de, en = angreiferseiten.seite("de", lage), angreiferseiten.seite("en", lage)
        self.assertIn(">1,7 %<", de)
        self.assertIn(">1.7 %<", en)
        self.assertIn("So denkt der Gegner:", de)
        self.assertIn('hreflang="en" href="https://cyberlage.org/en/attacker-view/"', de)
        for s in (de, en):
            self.assertNotIn("<script>", s)
            self.assertNotIn("exploit-db", s.lower())
        self.assertIn('<h2 class="aw-h1">', angreiferseiten.block(lage, "de"))
        self.assertEqual(angreiferseiten.block({}, "de"), "")
        with tempfile.TemporaryDirectory() as t:
            self.assertEqual(len(angreiferseiten.schreibe(t, lage)), 1)
            self.assertTrue((Path(t) / "site" / "en" / "attacker-view" / "index.html").is_file())
        leer = {"stand": STAND.isoformat(), "angreifersicht": aw.berechne(kev[:10], veroeff, ssvc, CFG, BER, STAND)}
        self.assertIn("noch keine Aussage", angreiferseiten.seite("de", leer))


if __name__ == "__main__":
    unittest.main()
