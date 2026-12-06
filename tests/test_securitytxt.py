"""security.txt muss gültig bleiben (RFC 9116: Expires höchstens ein Jahr voraus, abgelaufen = ungültig).

Erinnerung zur Erneuerung: Dieser Test schlägt 45 Tage vor dem Ablauf fehl (bei Expires 2027-11-26 also ab 12.10.2027).
Erneuern = neues Expires-Datum, höchstens ein Jahr nach dem Erneuern.
"""
import os
import re
import unittest
from datetime import datetime, timedelta, timezone

WURZEL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VORLAUF_TAGE = 45


class SecurityTxt(unittest.TestCase):
    def setUp(self):
        with open(os.path.join(WURZEL, "site", ".well-known", "security.txt"), encoding="utf-8") as f:
            self.text = f.read()
        m = re.search(r"^Expires:\s*(\S+)", self.text, re.M)
        self.assertIsNotNone(m, "Expires fehlt")
        self.ablauf = datetime.fromisoformat(m.group(1).replace("Z", "+00:00"))

    def test_nicht_bald_abgelaufen(self):
        rest = self.ablauf - datetime.now(timezone.utc)
        self.assertGreater(rest, timedelta(days=VORLAUF_TAGE),
                           "security.txt läuft am %s ab: jetzt erneuern (Expires höchstens ein Jahr voraus)" % self.ablauf.date())

    def test_hoechstens_ein_jahr_voraus(self):
        self.assertLessEqual(self.ablauf - datetime.now(timezone.utc), timedelta(days=366))

    def test_pflichtfelder(self):
        self.assertRegex(self.text, r"(?m)^Contact:\s*\S+")


if __name__ == "__main__":
    unittest.main()
