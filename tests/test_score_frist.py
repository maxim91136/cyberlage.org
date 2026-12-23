"""Rangliste: Frist der CISA als Anzeige, ohne Einfluss auf die Reihenfolge (MitFrist)."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "pipeline"))


class MitFrist(unittest.TestCase):
    def test_frueheste_frist_und_gleiche_reihenfolge(self):
        import score
        prio = {"liste": [{"cves": ["CVE-2026-1111", "CVE-2026-2222"]}, {"cves": ["CVE-2026-3333"]}, {"titel": "ohne Kennung"}]}
        kev = {"eintraege": [{"cve": "CVE-2026-1111", "frist": "2026-12-30"}, {"cve": "CVE-2026-2222", "frist": "2026-12-10"}, {"cve": "CVE-2026-3333", "frist": None}]}
        r = score.mit_frist(prio, kev)["liste"]
        self.assertEqual(r[0]["frist"], "2026-12-10")
        self.assertNotIn("frist", r[1])
        self.assertNotIn("frist", r[2])
        self.assertEqual(r[0]["cves"][0], "CVE-2026-1111")

    def test_ohne_kev(self):
        import score
        self.assertEqual(score.mit_frist({"liste": [{"cves": ["CVE-2026-1"]}]}, None), {"liste": [{"cves": ["CVE-2026-1"]}]})


if __name__ == "__main__":
    unittest.main()
