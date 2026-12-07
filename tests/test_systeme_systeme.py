"""Systeme und Lebenszyklen: Systeme (SystemeTests)."""
import copy
import unittest
from datetime import datetime, timezone
import fetch_patches
from basis_systeme import _dok_mit_fix  # noqa: E402


class SystemeTests(unittest.TestCase):
    def test_schluessel(self):
        k = fetch_patches.os_schluessel
        self.assertEqual(k("Windows 11 Version 24H2 for x64-based Systems"), "Windows 11 24H2")
        self.assertEqual(k("Windows 11 version 26H1 for ARM64-based Systems"), "Windows 11 26H1")
        self.assertEqual(k("Windows 10 Version 22H2 for 32-bit Systems"), "Windows 10 22H2")
        self.assertEqual(k("Windows Server 2025 (Server Core installation)"), "Windows Server 2025")
        self.assertEqual(k("Windows Server 2012 R2"), "Windows Server 2012 R2")
        for kein in ("HEIF Image Extension on Windows 11 version 24H2", "Windows Server 2022, 23H2 Edition (Server Core installation)",
                     "Microsoft Edge (Chromium-based)", "Azure Linux 3.0", ""):
            self.assertIsNone(k(kein), kein)

    def test_zaehlung_build_und_kb(self):
        s = fetch_patches.verdichte_dokument(_dok_mit_fix(), [])["systeme"]
        self.assertEqual(list(s), ["Windows 11 25H2", "Windows 11 24H2", "Windows Server 2025", "Windows Server 2012 R2"])  # 11 vor Server, neu zuerst
        self.assertEqual(s["Windows 11 24H2"], {"cves": 1, "kritisch": 1, "ausgenutzt": 1, "kb": "5132043", "build": "10.0.26100.9911"})
        self.assertEqual(s["Windows 11 25H2"]["build"], "10.0.26200.9911")
        self.assertEqual(s["Windows Server 2025"]["kb"], "5131080")
        self.assertEqual((s["Windows Server 2025"]["kritisch"], s["Windows Server 2025"]["ausgenutzt"]), (0, 0))
        self.assertEqual(s["Windows Server 2012 R2"]["kb"], "")  # ohne Fix-Angabe bleibt es leer, nichts wird geraten

    def test_letzte_zwei_monate_werden_nachgeholt(self):
        jetzt = datetime(2026, 11, 20, tzinfo=timezone.utc)
        liste = {"value": [{"ID": "2026-Nov", "CurrentReleaseDate": "2026-11-10T08:00:00Z", "CvrfUrl": "u"}]}
        geholt = []

        def hole(url):
            geholt.append(url)
            return _dok_mit_fix()
        a = fetch_patches.aktualisiere(None, liste, hole, [], jetzt)
        alt = copy.deepcopy(a)
        alt["monate"]["2026-Nov"].pop("systeme")  # Stand vor dieser Änderung
        fetch_patches.aktualisiere(alt, liste, hole, [], jetzt)
        self.assertEqual(len(geholt), 2)  # nachgeholt
        fetch_patches.aktualisiere(a, liste, hole, [], jetzt)
        self.assertEqual(len(geholt), 2)  # mit Systemen und unverändert: nicht erneut


if __name__ == "__main__":
    unittest.main()
