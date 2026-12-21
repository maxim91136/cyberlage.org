"""Datenpipeline: Melde (MeldeTests)."""
import sys
import unittest
from unittest import mock
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "pipeline"))
import notify  # noqa: E402
from basis_pipeline import kev_klein  # noqa: E402


class MeldeTests(unittest.TestCase):
    def setUp(self):
        from datetime import datetime, timezone
        self.jetzt = datetime(2026, 11, 23, 9, 0, tzinfo=timezone.utc)
        self.kev = {"meta": {}, "eintraege": [kev_klein("CVE-1", "Cisco", "X & Y", "2026-11-20"),
                                              kev_klein("CVE-2", "Apache", "Roller", "2026-11-20", ransom=True)]}
        self.bsi = {"eintraege": [{"id": "W1", "schwere": "kritisch", "titel": "Foo <b>", "link": "https://w/1", "datum": "2026-11-23"},
                                  {"id": "W2", "schwere": "hoch", "titel": "Bar", "link": "https://w/2", "datum": "2026-11-23"}]}
        self.lage = {"stufe": "erhoeht", "stufe_begruendung": "34 neu.", "kev": {"neu_7_tage": 9, "neu_30_tage": 34}}

    def test_erster_lauf_merkt_nur(self):
        n, z = notify.ermittle(self.kev, self.bsi, None, self.lage, None, self.jetzt)
        self.assertEqual(n, [])
        self.assertEqual(z["gesehen"]["kev"], ["CVE-1", "CVE-2"])

    def test_sofort_nur_ransomware_rest_in_tageslage(self):
        _, z = notify.ermittle(self.kev, self.bsi, None, self.lage, None, self.jetzt)
        z["zusammenfassung"] = "2026-11-23"
        kev2 = {"meta": {}, "eintraege": self.kev["eintraege"] + [
            kev_klein("CVE-3", "Fortinet", "FortiOS", "2026-11-23", ransom=True),
            kev_klein("CVE-4", "Zyxel", "Box", "2026-11-23")]}
        bsi2 = {"eintraege": self.bsi["eintraege"] + [
            {"id": "W3", "schwere": "kritisch", "titel": "Neu", "link": "https://w/3", "datum": "2026-11-23"},
            {"id": "W4", "schwere": "hoch", "titel": "Egal", "link": "https://w/4", "datum": "2026-11-23"}]}
        n, z2 = notify.ermittle(kev2, bsi2, None, self.lage, z, self.jetzt)
        self.assertEqual(len(n), 1)  # nur der Ransomware-Alarm
        self.assertIn("CVE-3", n[0]); self.assertIn("Alarm", n[0]); self.assertNotIn("CVE-4", n[0])
        self.assertEqual(len(z2["offen"]["kev"]), 1)
        self.assertEqual(len(z2["offen"]["bsi"]), 1)
        n2, z3 = notify.ermittle(kev2, bsi2, None, self.lage, z2, self.jetzt)
        self.assertEqual(n2, [])  # nichts doppelt, nichts zwischendurch
        from datetime import datetime, timezone
        morgen = datetime(2026, 11, 24, 8, 0, tzinfo=timezone.utc)
        n3, z4 = notify.ermittle(kev2, bsi2, None, self.lage, z3, morgen)
        self.assertEqual(len(n3), 1)  # eine Tageslage mit allem Offenen
        self.assertIn("CVE-4", n3[0]); self.assertIn("Neu", n3[0]); self.assertNotIn("Egal", n3[0]); self.assertNotIn("CVE-3", n3[0])
        self.assertEqual(z4["offen"], {"kev": [], "bsi": [], "eu": [], "ms": []})

    def test_html_wird_maskiert(self):
        _, z = notify.ermittle(self.kev, self.bsi, None, self.lage, None, self.jetzt)
        z["gesehen"]["bsi"] = []; z["zusammenfassung"] = None
        n, _ = notify.ermittle(self.kev, self.bsi, None, self.lage, z, self.jetzt)
        self.assertIn("Foo &lt;b&gt;", n[0])

    def test_stufenwechsel_und_tageslage_einmal(self):
        _, z = notify.ermittle(self.kev, self.bsi, None, self.lage, None, self.jetzt)
        z["zusammenfassung"] = None
        lage2 = dict(self.lage, stufe="hoch")
        n0, z1 = notify.ermittle(self.kev, self.bsi, None, lage2, z, self.jetzt)
        self.assertFalse(any("Dreier-Pegel geändert" in x for x in n0))  # erster Lauf mit neuer Stufe: noch kein Alarm (Flattern)
        n, z2 = notify.ermittle(self.kev, self.bsi, None, lage2, z1, self.jetzt)
        self.assertTrue(any("Dreier-Pegel geändert" in x and "hoch" in x for x in n))
        self.assertFalse(any("neu seit der letzten Meldung" in x for x in n + n0))  # Stufenwechsel ist schon gemeldet, keine zweite Nachricht dazu
        n2, _ = notify.ermittle(self.kev, self.bsi, None, lage2, z2, self.jetzt)
        self.assertEqual(n2, [])

    def test_flattern_an_der_grenze_meldet_nichts(self):
        _, z = notify.ermittle(self.kev, self.bsi, None, self.lage, None, self.jetzt)
        z["zusammenfassung"] = notify.datetime(2026, 11, 23, tzinfo=notify.timezone.utc).date().isoformat()
        hoch, alt = dict(self.lage, stufe="hoch"), self.lage["stufe"]
        gemeldet = []
        for l in (hoch, self.lage, hoch, self.lage, hoch):  # hoch, zurück, hoch, zurück, hoch: nie zweimal hintereinander
            n, z = notify.ermittle(self.kev, self.bsi, None, l, z, self.jetzt)
            gemeldet += [x for x in n if "Dreier-Pegel geändert" in x]
        self.assertEqual(gemeldet, [])
        self.assertEqual(z["stufe"], alt)

    def test_ausserordentlich_sofort(self):
        _, z = notify.ermittle(self.kev, self.bsi, None, self.lage, None, self.jetzt)
        z["zusammenfassung"] = "2026-11-23"
        n, z2 = notify.ermittle(self.kev, self.bsi, None, dict(self.lage, stufe="ausserordentlich"), z, self.jetzt)
        self.assertTrue(any("Dreier-Pegel geändert" in x for x in n))
        self.assertEqual(z2["stufe"], "ausserordentlich")

    def test_frische(self):
        from datetime import datetime, timedelta, timezone
        jetzt = datetime(2026, 11, 27, 12, 0, tzinfo=timezone.utc)
        kev = lambda t: {"meta": {"abgerufen_am": t.isoformat()}}
        self.assertIsNone(notify.frische_pruefen(kev(jetzt - timedelta(hours=3)), jetzt))
        self.assertIn("steht", notify.frische_pruefen(kev(jetzt - timedelta(hours=7)), jetzt))
        self.assertIn("fehlt", notify.frische_pruefen({"meta": {}}, jetzt))
        self.assertIn("fehlt", notify.frische_pruefen(None, jetzt))

    def test_privater_kanal_ohne_einrichtung_sendet_nichts(self):
        with mock.patch.dict(notify.os.environ, {}, clear=True), mock.patch.object(notify, "sende", side_effect=AssertionError("darf nicht senden")):
            self.assertEqual(notify.sende_privat("x"), 0)

    def test_lange_liste_wird_gekuerzt(self):
        _, z = notify.ermittle({"meta": {}, "eintraege": []}, None, None, self.lage, None, self.jetzt)
        z["zusammenfassung"] = None
        viele = {"meta": {}, "eintraege": [kev_klein(f"CVE-{i}", "H", "P", "2026-11-23") for i in range(25)]}
        n, _ = notify.ermittle(viele, None, None, self.lage, z, self.jetzt)
        self.assertIn("15 weitere", n[0])
        self.assertLessEqual(len(n[0]), notify.MAX_ZEICHEN)


if __name__ == "__main__":
    unittest.main()
