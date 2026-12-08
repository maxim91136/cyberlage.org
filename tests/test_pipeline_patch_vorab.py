"""Datenpipeline: Microsoft-Vorabinfo vor dem Patch Day, 08.12.2026 (PatchVorabInfoTests)."""
import sys
import unittest
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "pipeline"))
import notify  # noqa: E402
import fetch_patches  # noqa: E402
from basis_pipeline import _ms_dok  # noqa: E402


def utc(*a):
    return datetime(*a, tzinfo=timezone.utc)


class PatchVorabInfoTests(unittest.TestCase):
    """Microsoft nennt schon vor dem Patch Day einzelne Lücken. Die Meldung vom 08.12.2026 empfahl da, „Patches einzuspielen“, die es noch nicht gab."""

    def test_patch_day_ist_zweiter_dienstag_zehn_uhr_pazifik(self):
        self.assertEqual(fetch_patches.patch_day_zeit("2026-Dec"), utc(2026, 12, 8, 18, 0))  # Winter: 10 Uhr PST = 18 Uhr UTC
        self.assertEqual(fetch_patches.patch_day_zeit("2026-Nov"), utc(2026, 11, 10, 18, 0))
        self.assertEqual(fetch_patches.patch_day_zeit("2026-Sep"), utc(2026, 9, 8, 17, 0))  # Sommer: 10 Uhr PDT = 17 Uhr UTC
        self.assertEqual(fetch_patches.patch_day_zeit("2027-Jan"), utc(2027, 1, 12, 18, 0))
        self.assertIsNone(fetch_patches.patch_day_zeit("kein Monat"))

    def test_vorab_bis_die_veroeffentlichung_voll_ist(self):
        self.assertTrue(fetch_patches.ist_vorab("2026-Dec", utc(2026, 12, 8, 11, 0), 4))
        self.assertTrue(fetch_patches.ist_vorab("2026-Dec", utc(2026, 12, 8, 17, 59), 1329))  # vor 10 Uhr Pazifik nie
        # nach der Veröffentlichung endet die Vorabinfo, sobald das Dokument voll ist
        self.assertFalse(fetch_patches.ist_vorab("2026-Dec", utc(2026, 12, 8, 18, 5), 1329))
        # ist es nach der Veröffentlichung noch klein (Microsoft noch nicht fertig), bleibt es bis 30 Minuten danach Vorabinfo
        self.assertTrue(fetch_patches.ist_vorab("2026-Dec", utc(2026, 12, 8, 18, 5), 4))
        self.assertTrue(fetch_patches.ist_vorab("2026-Dec", utc(2026, 12, 8, 18, 29), 4))
        self.assertFalse(fetch_patches.ist_vorab("2026-Dec", utc(2026, 12, 8, 18, 30), 4))
        self.assertFalse(fetch_patches.ist_vorab("2026-Nov", utc(2026, 12, 8, 11, 0), 4))

    def test_bewertung_vorab_empfiehlt_nichts_einzuspielen(self):
        monat = {"id": "2026-Dec", "vorab": True, "cves": 4, "ausgenutzt": 2, "schwere": {"Critical": 4},
                 "kandidaten": [{"cve": "CVE-1", "titel": "t", "ausgenutzt": True, "familien": ["Exchange"]}]}
        b = fetch_patches.bewerte(monat, [{"cves": 60}] * 6)
        self.assertEqual(b["dringlichkeit"], "vorab")
        self.assertTrue(b["vorab"])
        self.assertTrue(b["empfehlung"].startswith("Noch keine Patches zum Einspielen"))
        self.assertIn("08.12.2026", b["empfehlung"])
        self.assertNotIn("Zuerst", b["empfehlung"])
        self.assertTrue(b["empfehlung_en"].startswith("No patches to apply yet"))
        self.assertIn("unvollständig", b["groesse"])  # kein Vergleich „kleiner als üblich“ mit einem unvollständigen Monat
        self.assertIsNone(b["verhaeltnis_median"])

    def _lauf(self, jetzt, aktuell, mehr, alt=None):
        liste = {"value": [{"ID": "2026-Dec", "CurrentReleaseDate": aktuell, "CvrfUrl": "u"}]}
        d = _ms_dok(aktuell=aktuell)
        if mehr:
            d["Vulnerability"] = d["Vulnerability"] + [{"CVE": "CVE-2026-1%d" % i, "Title": {"Value": "Windows Remote Code Execution Vulnerability"},
                                                          "Threats": [{"Type": 3, "Description": {"Value": "Important"}}],
                                                          "ProductStatuses": [{"Type": 3, "ProductID": ["1"]}]} for i in range(mehr)]
        return fetch_patches.aktualisiere(alt, liste, lambda u: d, [], jetzt)

    def test_patch_day_ist_kein_nachtrag(self):
        a = self._lauf(utc(2026, 12, 8, 11), "2026-12-08T08:00:00Z", 0)
        self.assertTrue(a["monate"]["2026-Dec"]["vorab"])
        b = self._lauf(utc(2026, 12, 8, 19), "2026-12-08T19:00:00Z", 5, alt=a)
        m = b["monate"]["2026-Dec"]
        self.assertFalse(m["vorab"])
        self.assertGreater(m["cves"], a["monate"]["2026-Dec"]["cves"])
        self.assertEqual(m["nachtraege"], [])  # die Lücken des Patch Days sind kein „nachträglich ergänzt“
        self.assertNotEqual(m["bewertung"]["dringlichkeit"], "vorab")
        # ein späterer Zusatz nach dem Patch Day bleibt ein Nachtrag
        c = self._lauf(utc(2026, 12, 15), "2026-12-14T08:00:00Z", 6, alt=b)
        self.assertEqual(len(c["monate"]["2026-Dec"]["nachtraege"]), 1)

    def _lage(self, vorab):
        m = {"id": "2026-Dec", "erste_veroeffentlichung": "2026-12-03T08:00:00", "aktuell": "2026-12-08T08:00:00", "cves": 4, "schwere": {"Critical": 4},
             "ausgenutzt": 2, "oeffentlich_bekannt": 0, "im_kev": 2, "ausgenutzt_cves": ["CVE-2026-1"], "nachtraege": [], "vorab": vorab,
             "bewertung": fetch_patches.bewerte({"id": "2026-Dec", "vorab": vorab, "cves": 4, "ausgenutzt": 2, "schwere": {"Critical": 4}, "kandidaten": []}, [{"cves": 60}] * 6)}
        return {"patches": {"microsoft": {"monate": {"2026-Dec": m}}}}

    def test_telegram_vorab_und_danach_patch_day(self):
        jetzt = utc(2026, 12, 8, 11)
        n, z = notify.patch_nachrichten(self._lage(True), {"ms": {}}, jetzt)
        self.assertEqual(len(n), 1)
        self.assertIn("Vorabinfo, noch keine Patches", n[0])
        self.assertIn("Noch keine Patches zum Einspielen", n[0])
        self.assertNotIn("Zuerst", n[0])
        self.assertNotIn("Dringlichkeit", n[0])
        self.assertTrue(z["ms"]["2026-Dec"]["vorab"])
        # weitere Läufe vor dem Patch Day: keine zweite Vorabmeldung
        self.assertEqual(notify.patch_nachrichten(self._lage(True), z, utc(2026, 12, 8, 14))[0], [])
        # nach der Veröffentlichung: die eigentliche Patch-Day-Meldung, genau einmal
        n2, z2 = notify.patch_nachrichten(self._lage(False), z, utc(2026, 12, 8, 20))
        self.assertEqual(len(n2), 1)
        self.assertNotIn("Vorabinfo", n2[0])
        self.assertIn("Dringlichkeit", n2[0])
        self.assertEqual(notify.patch_nachrichten(self._lage(False), z2, utc(2026, 12, 8, 23))[0], [])

    def test_review_am_folgetag_einmal(self):
        z = notify.patch_nachrichten(self._lage(True), {"ms": {}}, utc(2026, 12, 8, 11))[1]
        n, z = notify.patch_nachrichten(self._lage(False), z, utc(2026, 12, 8, 19))
        self.assertEqual(len(n), 1)
        self.assertEqual(z["ms"]["2026-Dec"]["melde"]["ausgenutzt"], 2)
        # am Patch Day selbst und am Morgen danach noch keine Review
        self.assertEqual(notify.patch_nachrichten(self._lage(False), z, utc(2026, 12, 9, 6))[0], [])
        # Microsoft ändert am Folgetag eine Zahl und nennt eine weitere ausgenutzte Lücke
        lage = self._lage(False)
        m = lage["patches"]["microsoft"]["monate"]["2026-Dec"]
        m.update({"cves": 5, "ausgenutzt": 3, "ausgenutzt_cves": ["CVE-2026-1", "CVE-2026-2"]})
        n2, z2 = notify.patch_nachrichten(lage, z, utc(2026, 12, 9, 12, 20))
        self.assertEqual(len(n2), 1)
        self.assertIn("Review nach einem Tag", n2[0])
        self.assertIn("CVEs 4 → <b>5</b>", n2[0])
        self.assertIn("ausgenutzt 2 → <b>3</b>", n2[0])
        self.assertIn("CVE-2026-2", n2[0])
        self.assertTrue(z2["ms"]["2026-Dec"]["review"])
        self.assertEqual(notify.patch_nachrichten(lage, z2, utc(2026, 12, 9, 14))[0], [])  # nur einmal
        # unverändert: die Review sagt das ausdrücklich
        n3, _ = notify.patch_nachrichten(self._lage(False), z, utc(2026, 12, 9, 12, 20))
        self.assertIn("nichts geändert", n3[0])

    def test_keine_review_ohne_patch_day_meldung(self):
        lage = self._lage(False)
        n, _ = notify.patch_nachrichten(lage, {"ms": {"2026-Dec": {"aktuell": "x", "nachtraege": 0}}}, utc(2026, 12, 9, 13))
        self.assertEqual(n, [])  # Monat ohne gemerkte Meldung (Altbestand): keine Review aus dem Nichts

    def test_feed_kennzeichnet_vorabinfo(self):
        import feed
        x = [e for e in feed.eintraege(self._lage(True)) if e["id"] == "ms-2026-Dec"][0]
        self.assertIn("Vorabinfo, noch keine Patches", x["titel"])
        self.assertTrue(x["text"].startswith("Vorabinfo."))
        y = [e for e in feed.eintraege(self._lage(False)) if e["id"] == "ms-2026-Dec"][0]
        self.assertNotIn("Vorabinfo", y["titel"])


if __name__ == "__main__":
    unittest.main()
