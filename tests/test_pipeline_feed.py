"""Datenpipeline: Feed (FeedTests)."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "pipeline"))


class FeedTests(unittest.TestCase):
    def test_feed(self):
        import sys, xml.dom.minidom
        sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "pipeline"))
        import feed
        lage = {"stand": "2026-11-24", "stufe": "hoch", "stufe_begruendung": "36 & mehr.",
                "neu": [{"cve": "CVE-1-1", "hersteller": "A<b>", "produkt": "P", "hinzugefuegt": "2026-11-23", "frist": None, "ransomware_bekannt": True, "link": "https://x/y?a=1&b=2"}],
                "cert_bund": {"liste": [{"id": "WID-1", "schwere": "kritisch", "titel": "T", "datum": "2026-11-22", "link": "https://w"},
                                        {"id": "WID-2", "schwere": "hoch", "titel": "U", "datum": "2026-11-22", "link": "https://w"}]}}
        x = feed.baue(lage)
        xml.dom.minidom.parseString(x.encode())
        self.assertEqual(x.count("<item>"), 2)
        self.assertIn("kev-CVE-1-1", x)
        self.assertNotIn("wid-WID-2", x)
        self.assertIn("Ransomware", x)

    def test_feed_monatsbericht(self):
        import feed
        lage = {"stand": "2026-12-01", "stufe": "hoch", "neu": []}
        ber = {"berichte": [{"id": "2026-11", "art": "monat", "titel": "November 2026", "bis": "2026-11-30", "satz": "Mittel 50 & mehr."},
                            {"id": "2026-Q3", "art": "quartal", "titel": "Q3", "bis": "2026-09-30", "satz": "x"}]}
        x = feed.baue(lage, ber)
        self.assertEqual(x.count("<item>"), 1)
        self.assertIn("bericht-2026-11", x)
        self.assertIn("https://cyberlage.org/bericht/2026-11/", x)
        self.assertNotIn("2026-Q3", x)

    def test_ereignis_feed(self):
        import xml.dom.minidom
        import feed
        lage = {"stand": "2026-12-10", "stufe": "hoch", "neu": [
            {"cve": "CVE-1-1", "hersteller": "A", "produkt": "P", "hinzugefuegt": "2026-12-10", "frist": None, "ransomware_bekannt": True, "link": "https://x/1"},
            {"cve": "CVE-2-2", "hersteller": "B", "produkt": "Q", "hinzugefuegt": "2026-12-10", "frist": None, "ransomware_bekannt": False, "link": "https://x/2"}],
            "cert_bund": {"liste": [{"id": "WID-1", "schwere": "kritisch", "titel": "T", "datum": "2026-12-09", "link": "https://w"}]}}
        ber = {"berichte": [{"id": "2026-11", "art": "monat", "titel": "November 2026", "bis": "2026-11-30", "satz": "x"}]}
        voll, ruhig = feed.baue(lage, ber), feed.baue(lage, ber, ruhig=True)
        xml.dom.minidom.parseString(ruhig.encode())
        self.assertEqual(voll.count("<item>"), 4)
        self.assertEqual(ruhig.count("<item>"), 2)  # nur Ransomware-KEV und Monatsbericht
        self.assertIn("kev-CVE-1-1", ruhig)
        self.assertIn("bericht-2026-11", ruhig)
        self.assertNotIn("CVE-2-2", ruhig)
        self.assertNotIn("wid-WID-1", ruhig)
        self.assertIn("https://cyberlage.org/alarm.xml", ruhig)
        self.assertIn("https://cyberlage.org/feed.xml", voll)

    def test_ereignis_feed_ohne_ereignis_ist_gueltig(self):
        import xml.dom.minidom
        import feed
        x = feed.baue({"stand": "2026-12-10", "stufe": "hoch", "neu": []}, None, ruhig=True)
        xml.dom.minidom.parseString(x.encode())
        self.assertEqual(x.count("<item>"), 0)


if __name__ == "__main__":
    unittest.main()
