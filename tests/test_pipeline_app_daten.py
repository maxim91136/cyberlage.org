import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "pipeline"))
import app_daten  # noqa: E402

LAGE = {
    "stand": "2026-12-14",
    "kev": {"neu_7_tage": 11},
    "pegel": {
        "wert": 71, "signale": 10, "von": 10,
        "stufe": {"name": "hoch", "name_en": "high", "ampel": "hoch", "satz": "s", "satz_en": "s_en"},
        "vortag": {"delta": -2},
        "reihe_k": {"live": {"2026-12-13": [73, 10], "2026-12-14": [71, 10], "2026-12-12": [70, 10]}},
    },
    "neu": [
        {"cve": "CVE-1", "hersteller": "Vite", "produkt": "Vite", "hinzugefuegt": "2026-12-11", "ransomware_bekannt": False, "link": "https://nvd.nist.gov/vuln/detail/CVE-1"},
        {"cve": "CVE-2", "hersteller": "Microsoft", "produkt": "Windows", "hinzugefuegt": "2026-12-10", "ransomware_bekannt": True, "link": "javascript:alert(1)"},
    ],
    "cert_bund": {"kritisch_7_tage": 3, "liste": [
        {"id": "WID-1", "schwere": "kritisch", "titel": "A: kritisch", "datum": "2026-12-14", "link": "https://wid.cert-bund.de/x"},
        {"id": "WID-2", "schwere": "hoch", "titel": "B", "datum": "2026-12-14", "link": "https://wid.cert-bund.de/y"},
    ]},
    "eu_kev": {"liste": [{"id": "EUVD-1", "cve": ["CVE-3"], "hersteller": ["Acme"], "ausgenutzt_seit": "2026-12-09", "link": "https://euvd.enisa.europa.eu/v"}]},
}
PRIO = {"liste": [{"stufe": i % 2 + 1, "quelle": "Q", "titel": f"T{i}", "cves": ["a", "b", "c", "d"], "patch": "ja", "link": "https://x.example/"} for i in range(8)]}


class AppDaten(unittest.TestCase):
    def setUp(self):
        self.d = app_daten.baue(LAGE, PRIO)

    def test_pegel_mit_verlauf_sortiert(self):
        p = self.d["pegel"]
        self.assertEqual((p["wert"], p["stufe"], p["name_en"], p["delta"]), (71, "hoch", "high", -2))
        self.assertEqual([t for t, _ in p["verlauf"]], ["2026-12-12", "2026-12-13", "2026-12-14"])

    def test_patches_alle_mit_hersteller(self):
        self.assertEqual(len(self.d["patches"]), min(8, app_daten.MAX_PATCHES))
        self.assertEqual(app_daten.hersteller_aus_quelle("Cisco Security Advisories"), "Cisco")
        self.assertEqual(app_daten.hersteller_aus_quelle("Rocky Linux Errata"), "Rocky Linux")
        self.assertEqual(app_daten.hersteller_aus_quelle("Microsoft"), "Microsoft")
        self.assertEqual(len(self.d["patches"][0]["cves"]), 3)

    def test_ereignisse_feste_ids_und_arten(self):
        arten = {e["id"]: e["art"] for e in self.d["ereignisse"]}
        self.assertEqual(arten, {"kev-CVE-1": "kev", "kev-CVE-2": "kev_ransomware", "cert-WID-1": "cert_kritisch", "euvd-EUVD-1": "eu_kev"})
        self.assertEqual(self.d["ereignisse"][0]["id"], "cert-WID-1")  # neuestes zuerst

    def test_titel_ohne_doppelung(self):
        titel = {e["id"]: e["titel"] for e in self.d["ereignisse"]}
        self.assertEqual(titel["kev-CVE-1"], "Vite")
        self.assertEqual(titel["kev-CVE-2"], "Microsoft Windows")

    def test_nur_https_links(self):
        links = {e["id"]: e["link"] for e in self.d["ereignisse"]}
        self.assertIsNone(links["kev-CVE-2"])
        self.assertTrue(links["kev-CVE-1"].startswith("https://"))

    def test_angreifer_nur_zahlen(self):
        lage = dict(LAGE, angreifersicht={"kennzahlen": {
            "vorsprung": {"jetzt": {"wert": 19.5}}, "massen": {"jetzt": {"wert": "x"}}, "einfallstor": {"jetzt": {"wert": 32.2}}}})
        self.assertEqual(app_daten.baue(lage, PRIO)["angreifer"], {"vorsprung": 19.5, "einfallstor": 32.2})
        self.assertEqual(app_daten.baue(LAGE, PRIO)["angreifer"], {})

    def test_leere_lage(self):
        d = app_daten.baue({}, {})
        self.assertEqual((d["patches"], d["ereignisse"], d["pegel"]["verlauf"]), ([], [], []))
        json.dumps(d)


if __name__ == "__main__":
    unittest.main()


class CertAusWarnungsdatei(unittest.TestCase):
    def test_kritische_der_letzten_30_tage_aus_voller_datei(self):
        bsi = {"eintraege": [
            {"id": "W-A", "schwere": "kritisch", "titel": "A", "datum": "2026-12-10", "link": "https://wid.cert-bund.de/a"},
            {"id": "W-B", "schwere": "kritisch", "titel": "B", "datum": "2026-11-01", "link": "https://wid.cert-bund.de/b"},
            {"id": "W-C", "schwere": "hoch", "titel": "C", "datum": "2026-12-13", "link": "https://wid.cert-bund.de/c"},
        ]}
        ids = [e["id"] for e in app_daten.baue(LAGE, PRIO, bsi)["ereignisse"] if e["art"] == "cert_kritisch"]
        self.assertEqual(ids, ["cert-W-A"])
