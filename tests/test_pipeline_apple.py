"""Apple: CVEs und gemeldete Ausnutzung aus den Detailseiten, Einstufung in die Patch-Reihenfolge."""
import sys
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "pipeline"))
import fetch_patches  # noqa: E402

DETAIL = """<html><head><script>var x = "CVE-2099-0001";</script></head><body>
<h2>About the security content of iOS 27.3 and iPadOS 27.3</h2>
<h3>WebKit</h3><p>Available for: iPhone 11 and later</p>
<p>Impact: Processing maliciously crafted web content may lead to arbitrary code execution. Apple is aware of a report that this issue
may have been exploited in an extremely sophisticated attack against specific targeted individuals.</p>
<p>Description: A use-after-free issue was addressed with improved memory management.</p>
<p>WebKit Bugzilla: 300001</p><p>CVE-2026-90001: an anonymous researcher</p>
<h3>Kernel</h3><p>Available for: iPhone 11 and later</p>
<p>Impact: An app may be able to cause unexpected system termination.</p>
<p>Description: The issue was addressed with improved checks.</p>
<p>CVE-2026-90002: a researcher</p><p>CVE-2026-90003: a researcher</p>
<h2>Additional recognition</h2><p>We would like to acknowledge a researcher. This was exploited CVE-2026-90009</p>
</body></html>"""

UEBERSICHT = """<table>
<tr><th>Name</th><th>Available for</th><th>Release date</th></tr>
<tr><td><a href="/en-us/126101">iOS 27.3 and iPadOS 27.3</a></td><td>iPhone</td><td>14 Dec 2026</td></tr>
<tr><td><a href="/en-us/126102">macOS Golden Gate 27.3</a></td><td>Mac</td><td>14 Dec 2026</td></tr>
<tr><td>visionOS 27.2.1<br>This update has no published CVE entries.</td><td>Vision Pro</td><td>01 Dec 2026</td></tr>
<tr><td><a href="/en-us/120000">iOS 26.1</a></td><td>iPhone</td><td>01 Oct 2026</td></tr>
</table>"""


class AppleDetail(unittest.TestCase):
    def test_cves_und_ausgenutzt(self):
        cves, aus = fetch_patches.parse_apple_detail(DETAIL)
        self.assertEqual(cves, ["CVE-2026-90001", "CVE-2026-90002", "CVE-2026-90003"])  # ohne Skript und Danksagung
        self.assertEqual(aus, ["CVE-2026-90001"])

    def test_ohne_ausnutzung(self):
        self.assertEqual(fetch_patches.parse_apple_detail("<p>Impact: x</p><p>CVE-2026-1111: y</p>"), (["CVE-2026-1111"], []))

    def test_quelle_holt_nur_frische_detailseiten(self):
        geholt = []

        def lade(url):
            geholt.append(url)
            if url == fetch_patches.APPLE_URL:
                return UEBERSICHT.encode()
            if url.endswith("126102"):
                raise OSError("weg")
            return DETAIL.encode()
        items = {i["id"]: i for i in fetch_patches.hole_quelle("apple", date(2026, 12, 16), lade)}
        self.assertEqual(geholt, [fetch_patches.APPLE_URL, "https://support.apple.com/en-us/126101", "https://support.apple.com/en-us/126102"])
        self.assertEqual(items["iOS 27.3 and iPadOS 27.3"]["ausgenutzt"], ["CVE-2026-90001"])
        self.assertEqual(items["macOS Golden Gate 27.3"]["cves"], [])  # Fehler: Meldung bleibt, ohne CVEs
        z = fetch_patches.verdichte_quelle(list(items.values()), date(2026, 12, 16), kev={"CVE-2026-90002"})
        self.assertEqual(z["ausgenutzt_30"], 1)
        self.assertEqual(z["im_kev_meldungen"][0]["cves_kev"], ["CVE-2026-90002"])


class AppleReihenfolge(unittest.TestCase):
    def _hs(self, kev, aus):
        return {"quellen": {"apple": {"id": "apple", "name": "Apple Security Releases", "typ": "hersteller", "status": "ok", "letzte": [],
                                      "im_kev_meldungen": kev, "ausgenutzt_meldungen": aus}}}

    def test_ausgenutzt_ist_stufe_2_und_ein_eintrag_je_tag(self):
        aus = [{"id": "a", "datum": "2026-12-14", "titel": "iOS 27.3", "link": "https://support.apple.com/en-us/1", "cves_aus": ["CVE-2026-90001"]},
               {"id": "b", "datum": "2026-12-14", "titel": "macOS 27.3", "link": "https://support.apple.com/en-us/2", "cves_aus": ["CVE-2026-90001"]}]
        pr = fetch_patches.priorisiere([], self._hs([], aus), set(), {}, date(2026, 12, 16))
        self.assertEqual(len(pr["liste"]), 1)
        x = pr["liste"][0]
        self.assertEqual((x["stufe"], x["cves"], x["patch"]), (2, ["CVE-2026-90001"], "ja"))
        self.assertIn("iOS 27.3", x["patch_text"])
        self.assertIn("macOS 27.3", x["patch_text"])
        self.assertEqual(x["link"], fetch_patches.APPLE_URL)

    def test_kev_ist_stufe_1(self):
        kev = [{"id": "a", "datum": "2026-12-14", "titel": "iOS 27.3", "link": "https://support.apple.com/en-us/1", "cves_kev": ["CVE-2026-90002"]}]
        aus = [{"id": "a", "datum": "2026-12-14", "titel": "iOS 27.3", "link": "https://support.apple.com/en-us/1", "cves_aus": ["CVE-2026-90002", "CVE-2026-90001"]}]
        pr = fetch_patches.priorisiere([], self._hs(kev, aus), {"CVE-2026-90002"}, {}, date(2026, 12, 16))
        x = pr["liste"][0]
        self.assertEqual((x["stufe"], x["cves"], x["link"]), (1, ["CVE-2026-90002", "CVE-2026-90001"], "https://support.apple.com/en-us/1"))

    def test_alt_faellt_raus(self):
        aus = [{"id": "a", "datum": "2026-11-20", "titel": "iOS 27.2", "link": "x", "cves_aus": ["CVE-2026-90001"]}]
        self.assertEqual(fetch_patches.priorisiere([], self._hs([], aus), set(), {}, date(2026, 12, 16))["liste"], [])

    def test_lifecycle_mit_ios_und_ipados(self):
        slugs = [p[0] for p in fetch_patches.LIFE_PRODUKTE]
        self.assertIn("ios", slugs)
        self.assertIn("ipados", slugs)


if __name__ == "__main__":
    unittest.main()
