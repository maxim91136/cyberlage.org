"""Datenpipeline: Pruefkalender (PruefkalenderTests)."""
import sys
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "pipeline"))
import pruefen  # noqa: E402


class PruefkalenderTests(unittest.TestCase):
    def test_faellig_und_link_tot(self):
        from datetime import datetime, timezone
        jetzt = datetime(2026, 11, 24, tzinfo=timezone.utc)
        fehl = lambda url: (False, 404)
        ok = lambda url: (True, 200)
        spaet = date(2027, 3, 1)  # nach der 90-Tage-Frist der Gründe, vor der der Jahresangaben
        r1 = pruefen.pruefen(spaet, None, pruefer=ok, jetzt=jetzt)
        namen = [e["id"] for e in r1["eintraege"] if e["faellig"]]
        self.assertIn("r7q3", namen)
        self.assertNotIn("BSI Cyber Index 2026", namen)
        self.assertNotIn("schwellen", namen)  # 183 Tage ab 23.11.2026, am 1.3.2027 noch nicht fällig
        spaeter = pruefen.pruefen(date(2027, 6, 1), None, pruefer=ok, jetzt=jetzt)
        self.assertIn("schwellen", [e["id"] for e in spaeter["eintraege"] if e["faellig"]])
        self.assertNotIn("radar_stufen", namen)  # bestätigt am 10.12.2026, 90 Tage: am 1.3.2027 noch nicht fällig
        self.assertIn("radar_stufen", [e["id"] for e in spaeter["eintraege"] if e["faellig"]])
        # ein Fehlschlag allein ist noch kein toter Link; erst wenn es 24 Stunden lang bei jedem Versuch scheitert
        r2 = pruefen.pruefen(date(2026, 11, 24), None, pruefer=fehl, jetzt=jetzt)
        self.assertFalse(any(e["link_tot"] for e in r2["eintraege"]))
        r2b = pruefen.pruefen(date(2026, 11, 24), r2, pruefer=fehl, jetzt=datetime(2026, 11, 24, 6, tzinfo=timezone.utc))
        self.assertFalse(any(e["link_tot"] for e in r2b["eintraege"]))
        r3 = pruefen.pruefen(date(2026, 11, 25), r2b, pruefer=fehl, jetzt=datetime(2026, 11, 25, 1, tzinfo=timezone.utc))
        self.assertTrue(all(e["link_tot"] for e in r3["eintraege"]))
        self.assertEqual(len(r3["offen"]), len(r3["eintraege"]))
        # eine Erholung setzt den Zähler zurück
        r4 = pruefen.pruefen(date(2026, 11, 25), r3, pruefer=ok, jetzt=datetime(2026, 11, 25, 3, tzinfo=timezone.utc))
        self.assertFalse(any(e["link_tot"] for e in r4["eintraege"]))

    def test_nicht_oefter_als_taeglich(self):
        from datetime import datetime, timezone
        jetzt = datetime(2026, 11, 24, 8, tzinfo=timezone.utc)
        n = []
        def zaehl(url):
            n.append(url)
            return True, 200
        r = pruefen.pruefen(date(2026, 11, 24), None, pruefer=zaehl, jetzt=jetzt)
        erste = len(n)
        pruefen.pruefen(date(2026, 11, 24), r, pruefer=zaehl, jetzt=jetzt.replace(hour=10))
        self.assertEqual(len(n), erste)


if __name__ == "__main__":
    unittest.main()
