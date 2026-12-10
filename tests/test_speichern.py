"""Das Speicher-Skript des Datenlaufs darf nur Pfade einchecken, die es gibt.

Am 01.12.2026 wurde site/audit entfernt, blieb aber in PFADE stehen. git add brach ab, der Lauf meldete trotzdem Erfolg,
nichts wurde gespeichert, und Telegram schickte dieselbe Meldung bei jedem Lauf neu.
"""
import os
import re
import unittest

WURZEL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class SpeichernPfade(unittest.TestCase):
    def setUp(self):
        with open(os.path.join(WURZEL, "pipeline", "speichern.sh"), encoding="utf-8") as f:
            self.skript = f.read()

    def test_alle_pfade_gibt_es(self):
        m = re.search(r'^PFADE="([^"]+)"', self.skript, re.MULTILINE)
        self.assertIsNotNone(m)
        fehlt = [p for p in m.group(1).split() if not os.path.exists(os.path.join(WURZEL, p))]
        self.assertEqual(fehlt, [], "Pfade in speichern.sh, die es nicht gibt")

    def test_erzeugte_dateien_werden_gespeichert(self):
        """prerender.py schreibt site/pegel.svg (deutsch) und site/en/pegel.svg; beide müssen mit gespeichert werden.
        Am 10.12.2026 stand die deutsche Datei noch auf dem Wert vom 07.12., weil nur site/en in PFADE war."""
        m = re.search(r'^PFADE="([^"]+)"', self.skript, re.MULTILINE)
        pfade = m.group(1).split()
        for datei in ("site/pegel.svg", "site/en/pegel.svg", "site/feed.xml", "site/alarm.xml"):
            self.assertTrue(any(datei == p or datei.startswith(p + "/") for p in pfade), datei + " fehlt in PFADE")

    def test_git_add_fehler_bricht_ab(self):
        for zeile in self.skript.splitlines():
            if zeile.strip().startswith("git add"):
                self.assertIn("exit 1", zeile, zeile)


if __name__ == "__main__":
    unittest.main()
