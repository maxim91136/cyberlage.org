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

    def test_git_add_fehler_bricht_ab(self):
        for zeile in self.skript.splitlines():
            if zeile.strip().startswith("git add"):
                self.assertIn("exit 1", zeile, zeile)


if __name__ == "__main__":
    unittest.main()
