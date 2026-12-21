"""Datenpipeline: Patch melde (PatchMeldeTests)."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "pipeline"))
import notify  # noqa: E402
from basis_pipeline import kev_klein  # noqa: E402


class PatchMeldeTests(unittest.TestCase):
    def setUp(self):
        from datetime import datetime, timezone
        self.jetzt = datetime(2026, 11, 25, 9, 0, tzinfo=timezone.utc)  # Mittwoch
        self.kev = {"meta": {}, "eintraege": [kev_klein("CVE-1", "Cisco", "X", "2026-11-20")]}
        monat = {"id": "2026-Nov", "erste_veroeffentlichung": "2026-11-10T08:00:00Z", "aktuell": "2026-11-10T08:00:00Z", "cves": 120, "schwere": {"Critical": 9},
                 "ausgenutzt": 2, "oeffentlich_bekannt": 1, "im_kev": 2, "ausgenutzt_cves": ["CVE-2026-0001"], "nachtraege": [],
                 "bewertung": {"groesse": "größer als üblich", "dringlichkeit": "dringend", "empfehlung": "Ausgenutzte zuerst."}}
        self.lage = {"stufe": "hoch", "stufe_begruendung": "39 neu.", "kev": {"neu_7_tage": 9, "neu_30_tage": 39},
                     "patches": {"microsoft": {"monate": {"2026-Nov": monat}}, "prioritaet": {"liste": [
                         {"rang": 1, "quelle": "Microsoft", "link": "https://m/1", "cves": ["CVE-2026-0001"], "titel": "t", "grund": "Steht im CISA-KEV."}]}},
                     "fazit": {"ampel": "angespannt", "kev_stufe": "hoch", "tempo_stufe": "erhoeht", "status": "vorlaeufig", "text": "Der Dreier-Pegel steht auf hoch.", "hinweis": "Täglich abgleichen."}}

    def test_ohne_vorstand_nur_merken(self):
        n, _ = notify.patch_nachrichten(self.lage, None, self.jetzt)
        self.assertEqual(n, [])
        n, z = notify.patch_nachrichten(self.lage, {"ms": {"2026-Nov": {"aktuell": "x", "nachtraege": 0}}}, self.jetzt)
        self.assertEqual(n, [])  # bekannter Monat ohne Nachtrag

    def test_neuer_patchday_und_nachtrag(self):
        self.lage["patches"]["microsoft"]["monate"]["2026-Nov"]["erste_veroeffentlichung"] = "2026-11-18T08:00:00Z"  # innerhalb der 10 Tage
        n, z = notify.patch_nachrichten(self.lage, {"ms": {}}, self.jetzt)
        self.assertEqual(len(n), 1)
        self.assertIn("Patch Day 2026-Nov", n[0])
        self.assertIn("120 CVEs", n[0])
        self.assertIn("Dringlichkeit: <b>dringend</b>", n[0])
        self.lage["patches"]["microsoft"]["monate"]["2026-Nov"]["nachtraege"] = [{"am": "2026-11-18", "neue_cves": 3, "ausgenutzt_neu": 1}]
        n2, _ = notify.patch_nachrichten(self.lage, z, self.jetzt)
        self.assertEqual(len(n2), 1)
        self.assertIn("Nov", notify.monatsname("2026-Nov") or "Nov")
        self.assertIn("November 2026: nachträglich ergänzt", n2[0])
        self.assertIn("3 Lücken", n2[0])
        self.assertIn("ausgenutzt gekennzeichnet: <b>1</b>", n2[0])
        self.assertNotIn("Out-of-Band</b>", n2[0])
        self.assertIn("kein außerplanmäßiger Notfall-Patch", n2[0])

    def test_nachtrag_nennt_die_neue_cve(self):
        m = self.lage["patches"]["microsoft"]["monate"]["2026-Nov"]
        m["cve_liste"] = ["CVE-2026-0001", "CVE-2026-0002"]
        _, z = notify.patch_nachrichten(self.lage, {"ms": {}}, self.jetzt)
        self.assertEqual(z["ms"]["2026-Nov"]["cves"], "CVE-2026-0001 CVE-2026-0002")
        m["cve_liste"] = ["CVE-2026-0001", "CVE-2026-0002", "CVE-2026-0003"]
        m["nachtraege"] = [{"am": "2026-11-18", "neue_cves": 1, "ausgenutzt_neu": 0}]
        n, _ = notify.patch_nachrichten(self.lage, z, self.jetzt)
        self.assertEqual(len(n), 1)
        self.assertIn("CVE-2026-0003", n[0])
        self.assertNotIn("CVE-2026-0001", n[0])
        self.assertIn("keine.", n[0])
        self.assertIn("1 Lücke:", n[0])

    def test_nachtrag_ohne_ausgenutztes_ist_nur_eine_zeile_in_der_tageslage(self):
        m = self.lage["patches"]["microsoft"]["monate"]["2026-Nov"]
        m["cve_liste"] = ["CVE-2026-0001"]
        _, z = notify.patch_nachrichten(self.lage, {"ms": {}}, self.jetzt, [])
        m["cve_liste"] = ["CVE-2026-0001", "CVE-2026-0002"]
        m["nachtraege"] = [{"am": "2026-11-18", "neue_cves": 1, "ausgenutzt_neu": 0}]
        leise = []
        n, _ = notify.patch_nachrichten(self.lage, z, self.jetzt, leise)
        self.assertEqual(n, [])
        self.assertEqual(len(leise), 1)
        self.assertIn("CVE-2026-0002", leise[0])
        self.assertIn("keine als ausgenutzt", leise[0])
        z["ms"]["2026-Nov"]["nachtraege"] = 0
        m["nachtraege"][0]["ausgenutzt_neu"] = 1
        leise = []
        n, _ = notify.patch_nachrichten(self.lage, z, self.jetzt, leise)
        self.assertEqual((len(n), leise), (1, []))  # ausgenutzt: sofort

    def test_cve_listen_kommen_aus_den_vollen_patchdaten(self):
        lage = {"patches": {"microsoft": {"monate": {"2026-Mar": {"cves": 2}, "2026-Apr": {"cves": 1}}}}}
        notify.cve_listen_ergaenzen(lage, {"monate": {"2026-Mar": {"cve_liste": ["CVE-1", "CVE-2"]}, "2025-Jan": {"cve_liste": ["X"]}}})
        self.assertEqual(lage["patches"]["microsoft"]["monate"]["2026-Mar"]["cve_liste"], ["CVE-1", "CVE-2"])
        self.assertNotIn("cve_liste", lage["patches"]["microsoft"]["monate"]["2026-Apr"])
        notify.cve_listen_ergaenzen(None, None)  # ohne Daten kein Absturz

    def test_monatsname(self):
        self.assertEqual(notify.monatsname("2026-Mar"), "März 2026")
        self.assertEqual(notify.monatsname("2026-Dec"), "Dezember 2026")
        self.assertEqual(notify.monatsname("seltsam"), "seltsam")

    def test_alter_monat_nicht_nachtraeglich_melden(self):
        self.lage["patches"]["microsoft"]["monate"]["2026-Nov"]["erste_veroeffentlichung"] = "2026-09-10T08:00:00Z"
        n, _ = notify.patch_nachrichten(self.lage, {"ms": {}}, self.jetzt)
        self.assertEqual(n, [])

    def test_tageslage_nur_bei_aenderung(self):
        from datetime import datetime, timezone
        lage = self.lage
        lage["patches"]["prioritaet"] = {"liste": [{"rang": 1, "quelle": "Cisco", "link": "https://x/1", "cves": ["CVE-A"], "titel": "t", "grund": "KEV", "patch_text": "Patch da"}]}
        zustand = {"gesehen": {"kev": ["CVE-1"], "bsi": [], "eu": []}, "stufe": "hoch", "zusammenfassung": "2026-11-23", "offen": {"kev": [], "bsi": [], "eu": [], "ms": []},
                   "patches": {"ms": {"2026-Nov": {"aktuell": "2026-11-10T08:00:00Z", "nachtraege": 0}}}, "fazit_gesendet": None, "zuerst_gesendet": []}
        n, z = notify.ermittle(self.kev, None, None, lage, zustand, self.jetzt)
        tages = [x for x in n if "neu seit der letzten Meldung" in x][0]
        self.assertIn("Fazit neu", tages)
        self.assertIn("Neu bei „zuerst patchen“", tages)
        self.assertEqual(z["fazit_gesendet"], "angespannt|hoch|erhoeht")
        # gleicher Stand an den Folgetagen, auch montags: keine Nachricht
        for tag in (24, 30):
            z["zusammenfassung"] = "2026-11-%d" % (tag - 1)
            n2, z = notify.ermittle(self.kev, None, None, lage, z, datetime(2026, 11, tag, 9, 0, tzinfo=timezone.utc))
            self.assertEqual(n2, [])
        # neuer Eintrag bei „zuerst patchen“: nur der neue, nicht der alte
        lage["patches"]["prioritaet"]["liste"].append({"rang": 2, "quelle": "Microsoft", "link": "https://x/2", "cves": ["CVE-B"], "titel": "u", "grund": "KEV", "patch_text": "Patch da"})
        z["zusammenfassung"] = "2026-11-30"
        n3, z = notify.ermittle(self.kev, None, None, lage, z, datetime(2026, 12, 1, 9, 0, tzinfo=timezone.utc))
        self.assertEqual(len(n3), 1)
        self.assertIn("CVE-B", n3[0]); self.assertNotIn("CVE-A", n3[0]); self.assertNotIn("Fazit", n3[0])
        # Fazit ändert sich: nur das Fazit
        lage["fazit"] = dict(lage["fazit"], ampel="ruhig")
        z["zusammenfassung"] = "2026-12-01"
        n4, _ = notify.ermittle(self.kev, None, None, lage, z, datetime(2026, 12, 2, 9, 0, tzinfo=timezone.utc))
        self.assertEqual(len(n4), 1); self.assertIn("Fazit neu", n4[0])

    def test_erster_lauf_nach_umstellung_wiederholt_nichts(self):
        lage = self.lage
        lage["patches"]["prioritaet"] = {"liste": [{"rang": 1, "quelle": "Cisco", "link": "https://x/1", "cves": ["CVE-A"], "titel": "t", "grund": "KEV", "patch_text": "Patch da"}]}
        zustand = {"gesehen": {"kev": ["CVE-1"], "bsi": [], "eu": []}, "stufe": "hoch", "zusammenfassung": "2026-11-22", "offen": {"kev": [], "bsi": [], "eu": [], "ms": []},
                   "patches": {"ms": {"2026-Nov": {"aktuell": "2026-11-10T08:00:00Z", "nachtraege": 0}}}, "fazit_gesendet": "angespannt|hoch|erhoeht"}
        n, z = notify.ermittle(self.kev, None, None, lage, zustand, self.jetzt)
        self.assertEqual(n, [])
        self.assertEqual(z["zuerst_gesendet"], ["CVE-A"])


if __name__ == "__main__":
    unittest.main()
