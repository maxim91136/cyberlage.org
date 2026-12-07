"""Datenpipeline: Hersteller patch (HerstellerPatchTests)."""
import json
import sys
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "pipeline"))
import bereiche  # noqa: E402
import fetch_patches  # noqa: E402
import score  # noqa: E402
from basis_pipeline import REGELN_FREI  # noqa: E402


class HerstellerPatchTests(unittest.TestCase):
    def test_ubuntu_redhat(self):
        u = fetch_patches.parse_ubuntu({"notices": [
            {"id": "USN-1-1", "published": "2026-11-20T16:08:41.2", "title": "Kernel vulnerabilities", "cves_ids": ["CVE-2026-1111", "CVE-2026-2222"]},
            {"id": "USN-2-1", "published": "2026-10-01T10:00:00", "title": "alt", "cves_ids": []},
            {"id": "USN-3-1", "published": "kaputt", "title": "x"}]})
        self.assertEqual([x["id"] for x in u], ["USN-1-1", "USN-2-1"])
        z = fetch_patches.verdichte_quelle(u, date(2026, 11, 24))
        self.assertEqual((z["neu_7"], z["neu_30"], z["cves_30"], z["schwere_bekannt"], z["kritisch_30"]), (1, 1, 2, False, None))
        r = fetch_patches.parse_redhat([{"RHSA": "RHSA-2026:1", "severity": "Critical", "released_on": "2026-11-22T00:00:00Z", "CVEs": ["CVE-2026-3333"]},
                                         {"RHSA": "RHSA-2026:2", "severity": "Important", "released_on": "2026-11-23T00:00:00Z", "CVEs": []}])
        z = fetch_patches.verdichte_quelle(r, date(2026, 11, 24))
        self.assertEqual((z["neu_30"], z["kritisch_30"], z["hoch_30"]), (2, 1, 1))

    def test_bereiche_zuordnung(self):
        cfg = json.loads((Path(__file__).resolve().parent.parent / "config" / "bereiche.json").read_text(encoding="utf-8"))
        z = lambda h, p: bereiche.zuordnen(h, p, cfg)
        self.assertEqual(z("Cisco", "IOS XE"), "netzwerk")               # nicht Arbeitsplatz wegen "ios"
        self.assertEqual(z("Hewlett Packard Enterprise (HPE)", "Juniper Session Smart Router"), "netzwerk")
        self.assertEqual(z("Cisco", "Unified Communications Manager"), "zusammenarbeit")   # vor Netzwerk
        self.assertEqual(z("Ivanti", "Endpoint Manager (EPM)"), "fernwartung")              # vor Netzwerk
        self.assertEqual(z("Ivanti", "Connect Secure"), "netzwerk")
        self.assertEqual(z("Apple", "iOS and iPadOS"), "arbeitsplatz")
        self.assertEqual(z("Microsoft", "Office"), "arbeitsplatz")
        self.assertEqual(z("Microsoft", "Outlook Spoofing Vulnerability"), "arbeitsplatz")
        self.assertEqual(z("Microsoft", "Windows"), "windows")
        self.assertEqual(z("Microsoft", "SharePoint Server"), "zusammenarbeit")
        self.assertEqual(z("Microsoft", "Exchange Server"), "zusammenarbeit")
        self.assertEqual(z("Adobe", "Acrobat and Reader"), "arbeitsplatz")
        self.assertEqual(z("Adobe", "ColdFusion"), "anwendungen")
        self.assertEqual(z("SAP", "NetWeaver"), "anwendungen")
        self.assertEqual(z("ConnectWise", "ScreenConnect"), "fernwartung")
        self.assertEqual(z("JetBrains", "TeamCity"), "entwicklung")
        self.assertEqual(z("Langflow", "Langflow"), "entwicklung")
        self.assertEqual(z("WordPress", "Plugin"), "linux")               # nicht Arbeitsplatz wegen "word"
        self.assertEqual(z("Apache", "Tomcat"), "linux")
        self.assertEqual(z("Citrix", "NetScaler ADC and NetScaler Gateway"), "virtualisierung")   # vor Netzwerk
        self.assertEqual(z("Citrix", "StoreFront Server"), "virtualisierung")
        self.assertEqual(z("VMware", "ESXi"), "virtualisierung")                                   # vor Anwendungen
        self.assertEqual(z("Broadcom", "VMware vCenter Server"), "virtualisierung")
        self.assertEqual(z("Microsoft", "Remote Desktop Services"), "virtualisierung")             # Terminalserver
        self.assertEqual(z("VMware", "Spring Framework"), "anwendungen")                           # kein Virtualisierungs-Produkt
        self.assertEqual(z("VMware Tanzu", "Spring Cloud"), "anwendungen")
        self.assertEqual(z("Unbekannt GmbH", "Ding"), "sonstige")
        for b in cfg["bereiche"]:
            __import__("re").compile(b["muster"])

    def test_bereiche_in_der_lage(self):
        cfg = json.loads((Path(__file__).resolve().parent.parent / "config" / "bereiche.json").read_text(encoding="utf-8"))
        kev = {"meta": {"quelle": "CISA KEV", "quelle_url": "https://example.org", "abgerufen_am": "2026-11-23T00:00:00+00:00", "katalog_version": "t", "veroeffentlicht_am": "2026-11-23", "lizenz": "CC0"}, "eintraege": [{"cve": "CVE-2026-1", "hersteller": "Fortinet", "produkt": "FortiOS", "hinzugefuegt": "2026-11-20", "frist": "2026-12-11", "ransomware_bekannt": False},
                             {"cve": "CVE-2026-2", "hersteller": "Mozilla", "produkt": "Firefox", "hinzugefuegt": "2026-11-01", "frist": "2026-11-22", "ransomware_bekannt": False}]}
        r = score.werte_aus(kev, REGELN_FREI, [], date(2026, 11, 23), bereiche_cfg=cfg)
        self.assertEqual({e["cve"]: e["bereich"] for e in r["neu"]}, {"CVE-2026-1": "netzwerk", "CVE-2026-2": "arbeitsplatz"})
        b = {x["id"]: x for x in r["bereiche"]["liste"]}
        self.assertEqual((b["netzwerk"]["anzahl"], b["netzwerk"]["anzahl_7"], b["arbeitsplatz"]["anzahl"], b["arbeitsplatz"]["anzahl_7"], b["windows"]["anzahl"]), (1, 1, 1, 0, 0))
        self.assertNotIn("bereiche", score.werte_aus(kev, REGELN_FREI, [], date(2026, 11, 23)))

    def test_feed_rss_und_atom(self):
        rss = b"""<rss><channel><item><title>PAN-SA-2026-0004 Chromium: Monthly Vulnerability Update (Severity: MEDIUM)</title><link>https://security.paloaltonetworks.com/PAN-SA-2026-0004</link>
          <pubDate>Wed, 18 Nov 2026 17:00:00 GMT</pubDate><description>Fixes CVE-2026-1111 and CVE-2026-2222</description></item>
          <item><title>ohne Datum</title><link>https://x.example/1</link></item></channel></rss>"""
        r = fetch_patches.parse_feed(rss, "paloalto", fetch_patches.FEEDS["paloalto"][1])
        self.assertEqual(len(r), 1)
        self.assertEqual((r[0]["id"], r[0]["schwere"], r[0]["cves"], r[0]["datum"].isoformat()), ("PAN-SA-2026-0004", "mittel", ["CVE-2026-1111", "CVE-2026-2222"], "2026-11-18"))
        atom = b"""<feed xmlns="http://www.w3.org/2005/Atom"><entry><title>FG-IR-26-123 Buffer overflow in FortiOS</title><link href="https://fortiguard.fortinet.com/psirt/FG-IR-26-123"/><updated>2026-11-20T10:00:00Z</updated><summary>text</summary></entry></feed>"""
        r = fetch_patches.parse_feed(atom, "fortinet", fetch_patches.FEEDS["fortinet"][1])
        self.assertEqual((r[0]["id"], r[0]["link"], r[0]["schwere"], r[0]["cves"]), ("FG-IR-26-123", "https://fortiguard.fortinet.com/psirt/FG-IR-26-123", None, []))
        with self.assertRaises(fetch_patches.QuellFehler):
            fetch_patches.parse_feed(b"<html>kaputt", "x")

    def test_mozilla_uebersicht(self):
        seite = """<h2 class="c-h">November 17, 2026</h2><ul><li class="level-item"><a href="/en-US/security/advisories/mfsa2026-91/"><span class="level high">MFSA 2026-91</span> Security Vulnerabilities fixed in Firefox 158</a></li>
          <li><a href="/en-US/security/advisories/mfsa2026-90/">MFSA 2026-90 Security Vulnerabilities fixed in Thunderbird 158</a></li></ul><h2>October 20, 2026</h2><ul><li><a href="/en-US/security/advisories/mfsa2026-80/">MFSA 2026-80 Firefox ESR 140.16</a></li></ul>"""
        r = fetch_patches.parse_mozilla(seite)
        self.assertEqual([(i["id"], i["datum"].isoformat()) for i in r], [("MFSA 2026-91", "2026-11-17"), ("MFSA 2026-90", "2026-11-17"), ("MFSA 2026-80", "2026-10-20")])
        self.assertEqual(r[0]["titel"], "MFSA 2026-91 Security Vulnerabilities fixed in Firefox 158")
        self.assertEqual(r[0]["link"], "https://www.mozilla.org/en-US/security/advisories/mfsa2026-91/")
        self.assertEqual(fetch_patches.parse_mozilla("<p>nichts</p>"), [])

    def test_apple_und_datum_ohne_zone(self):
        seite = """<table><tr><th>Name</th><th>Available for</th><th>Release date</th></tr>
          <tr><td><a href="/en-us/126001">iOS 27.1 and iPadOS 27.1</a></td><td>iPhone 12 and later</td><td>17 Nov 2026</td></tr>
          <tr><td>watchOS 13.1<br>This update has no published CVE entries.</td><td>Apple Watch</td><td>17 Nov 2026</td></tr></table>"""
        r = fetch_patches.parse_apple(seite)
        self.assertEqual([(i["titel"][:24], i["datum"].isoformat()) for i in r], [("iOS 27.1 and iPadOS 27.1", "2026-11-17"), ("watchOS 13.1", "2026-11-17")])
        self.assertEqual(r[0]["link"], "https://support.apple.com/en-us/126001")
        self.assertEqual(fetch_patches._datum("Tue, 10 Nov 2026 21:46:16 Z").isoformat(), "2026-11-10")
        self.assertIsNone(fetch_patches._datum("irgendwas"))

    def test_bekannte_probleme(self):
        def seite(zeilen, h1="Windows 11, version 24H2 known issues and notifications"):
            return "<h1>%s</h1><h2>Known issues</h2><table><tr><th>Summary</th><th>Originating update</th><th>Status</th><th>Last updated</th></tr>%s</table><h2>Issue details</h2><table><tr><td>x</td></tr></table>" % (h1, zeilen)
        z1 = '<tr><td><a href="#3721msgdesc">SQL Server linked server connections might remain open</a><div>Connections to …</div></td><td>OS Build 26100.9711<br><a href="https://support.microsoft.com/help/5127648">KB5127648</a><br>2026-10-13</td><td>Confirmed</td><td>2026-11-23<br>18:35 PT</td></tr>'
        z2 = '<tr><td><a href="#4984msgdesc">USB audio devices might fail</a></td><td>OS Build 26100.9445 KB5124008 2026-09-08</td><td>Resolved<br><a href="x">KB5132061</a></td><td>2026-11-10 10:27 PT</td></tr>'
        r = fetch_patches.parse_bekannt(seite(z1 + z2), "status-windows-11-24h2")
        self.assertEqual([(x["id"], x["status"], x["kb"], x["build"], x["fix_kb"], x["geaendert"]) for x in r],
                         [("3721msgdesc", "bestaetigt", "KB5127648", "26100.9711", None, "2026-11-23"), ("4984msgdesc", "behoben", "KB5124008", "26100.9445", "KB5132061", "2026-11-10")])
        self.assertTrue(r[0]["link"].endswith("status-windows-11-24h2#3721msgdesc"))
        self.assertEqual(fetch_patches.parse_bekannt("<h1>Windows 10 known issues and notifications</h1><p>none</p>", "s"), [])
        with self.assertRaises(fetch_patches.QuellFehler):
            fetch_patches.parse_bekannt("<h1>Sign in</h1>", "s")
        from datetime import datetime, timezone
        jetzt = datetime(2026, 11, 28, 12, 0, tzinfo=timezone.utc)

        def lade(url):
            if "11-24h2" in url:
                return seite(z1 + z2).encode()
            if "server-2025" in url:
                return seite(z1.replace("26100.9711", "26100.33650").replace("5127648", "5126646"), "Windows Server 2025 known issues and notifications").encode()
            raise OSError("404")
        bk = fetch_patches.aktualisiere_bekannt(None, jetzt, lade)
        self.assertEqual((bk["offen"], len(bk["probleme"]), bk["meta"]["seiten"], len(bk["meta"]["fehler"])), (1, 2, ["Windows 11 24H2", "Windows Server 2025"], 6))
        self.assertEqual((bk["probleme"][0]["status"], [p["name"] for p in bk["probleme"][0]["produkte"]], bk["probleme"][0]["produkte"][1]["kb"]), ("bestaetigt", ["Windows 11 24H2", "Windows Server 2025"], "KB5126646"))
        self.assertEqual(bk["probleme"][1]["status"], "behoben")
        # Fällt eine Seite später aus, bleiben ihre Einträge stehen
        bk2 = fetch_patches.aktualisiere_bekannt(bk, jetzt, lambda u: lade(u) if "server-2025" in u else (_ for _ in ()).throw(OSError("aus")))
        self.assertEqual([p["name"] for p in bk2["probleme"][0]["produkte"]], ["Windows 11 24H2", "Windows Server 2025"])
        with self.assertRaises(fetch_patches.QuellFehler):
            fetch_patches.aktualisiere_bekannt(None, jetzt, lambda u: (_ for _ in ()).throw(OSError("aus")))

    def test_broadcom_vmware(self):
        roh = json.dumps({"success": True, "data": {"list": [
            {"affectedCve": "CVE-2026-123890, CVE-2026-123891", "documentId": "VCDSA39495", "notificationId": 39495,
             "notificationUrl": "https://support.broadcom.com/web/ecx/support-content-notification/-/external/content/SecurityAdvisories/0/39495",
             "published": "19 November 2026", "severity": "CRITICAL", "status": "OPEN",
             "title": "VMSA-2026-0009: VMware vCenter, Tools, and SDDC Manager updates address multiple vulnerabilities (CVE-2026-123890, CVE-2026-123891)"},
            {"title": "ohne Datum", "notificationUrl": "https://support.broadcom.com/x", "published": ""},
            {"title": "VMSA-2026-0001: fremder Link", "notificationUrl": "https://example.org/x", "published": "1 January 2026"}], "pageInfo": {}}}).encode()
        r = fetch_patches.parse_broadcom(roh)
        self.assertEqual(len(r), 1)
        self.assertEqual((r[0]["id"], r[0]["datum"].isoformat(), r[0]["schwere"], r[0]["cves"]), ("VMSA-2026-0009", "2026-11-19", "kritisch", ["CVE-2026-123890", "CVE-2026-123891"]))
        for kaputt in (b"<html>", b'{"data": {}}', b'{"data": {"list": 5}}'):
            with self.assertRaises(fetch_patches.QuellFehler):
                fetch_patches.parse_broadcom(kaputt)
        self.assertEqual(fetch_patches.hole_quelle("vmware", date(2026, 11, 28), lambda u: roh)[0]["id"], "VMSA-2026-0009")

    def test_chrome_kanaele_und_safari(self):
        atom = b"""<?xml version='1.0'?><feed xmlns='http://www.w3.org/2005/Atom'>
          <entry><title>Stable Channel Update for Desktop</title><published>2026-11-11T10:00:00-08:00</published><link rel='alternate' href='https://chromereleases.googleblog.com/2026/11/a.html'/>
            <content type='html'>&lt;p&gt;The Stable channel has been updated to 157.0.8103.78/.79 for Windows and Mac.&lt;/p&gt;</content></entry>
          <entry><title>Extended Stable Update for Desktop</title><published>2026-11-12T10:00:00-08:00</published><link rel='alternate' href='https://x/x.html'/>
            <content type='html'>&lt;p&gt;The Extended Stable channel has been updated to 156.0.8078.100 for Windows and Mac.&lt;/p&gt;</content></entry>
          <entry><title>Early Stable Update for Desktop</title><published>2026-11-04T10:00:00-08:00</published><link rel='alternate' href='https://x/e.html'/><content type='html'>The Stable channel has been updated to 157.0.8103.5</content></entry>
          <entry><title>Stable Channel Update for Desktop</title><published>2026-10-20T10:00:00-08:00</published><link rel='alternate' href='https://x/b.html'/><content type='html'>The Stable channel has been updated to 156.0.8078.35 for Windows</content></entry></feed>"""
        r = fetch_patches.parse_chrome(atom)
        self.assertEqual(sorted(i["id"] for i in r), ["Chrome Extended Stable 156.0.8078.100", "Chrome Stable 156.0.8078.35", "Chrome Stable 157.0.8103.78"])
        k = fetch_patches.neueste_je_kanal(r)
        self.assertEqual((k["Stable"]["version"], k["Stable"]["datum"], k["Extended Stable"]["version"]), ("157.0.8103.78", "2026-11-11", "156.0.8078.100"))
        self.assertEqual(k["Extended Stable"]["datum"], "2026-11-12")
        self.assertEqual(fetch_patches.neueste_je_kanal([i for i in r if "Extended" not in i["id"]]).get("Extended Stable"), None)
        with self.assertRaises(fetch_patches.QuellFehler):
            fetch_patches.parse_chrome(b"<html>kaputt")
        seite = """<table><tr><td><a href="/en-us/1">iOS 27.1</a></td><td>iPhone</td><td>17 Nov 2026</td></tr>
          <tr><td><a href="/en-us/2">Safari 26.4</a></td><td>macOS</td><td>3 Sep 2026</td></tr></table>"""
        sf = fetch_patches.neueste_safari(fetch_patches.parse_apple(seite))
        self.assertEqual((sf["titel"], sf["datum"]), ("Safari 26.4", "2026-09-03"))
        self.assertIsNone(fetch_patches.neueste_safari([]))

    def test_neue_quellen_fallen_weich_aus(self):
        def lade(url):
            if "paloaltonetworks" in url:
                return b"<rss><channel><item><title>CVE-2026-0233 ADEM (Severity: HIGH)</title><link>https://security.paloaltonetworks.com/CVE-2026-0233</link><pubDate>Fri, 20 Nov 2026 17:00:00 GMT</pubDate></item></channel></rss>"
            raise OSError("aus")
        heute = date(2026, 11, 23)
        self.assertEqual(len(fetch_patches.hole_quelle("paloalto", heute, lade)), 1)
        with self.assertRaises(fetch_patches.QuellFehler):
            fetch_patches.hole_quelle("fortinet", heute, lade)
        self.assertTrue(all(q.get("bereich") for q in fetch_patches.QUELLEN))

    def test_redhat_container_titel(self):
        r = fetch_patches.parse_redhat([{"RHSA": "RHSA-2026:7", "released_on": "2026-11-23T00:00:00Z", "CVEs": [],
                                         "released_packages": ["registry.redhat.io/exploit-intelligence/agent-client-rhel9@sha256:abc123", "ruby-3.3.1-1.el9", "ruby-debuginfo-3.3.1-1.el9"]}])
        self.assertEqual(r[0]["titel"], "RHSA-2026:7: exploit-intelligence/agent-client-rhel9, ruby")

    def test_redhat_csv(self):
        csv = '"2026/rhsa-2026_1234.json","2026-11-20T12:00:00+00:00"\n"2026/rhba-2026_9.json","2026-11-20T12:00:00+00:00"\n"2026/rhsa-2026_1234.json","2026-11-21T01:00:00+00:00"\n'
        r = fetch_patches.parse_redhat_csv(csv)
        self.assertEqual([(x["id"], str(x["datum"])) for x in r], [("RHSA-2026:1234", "2026-11-20")])  # RHBA ignoriert, Duplikat einmal

    def test_debian_cisco(self):
        rdf = b"""<?xml version="1.0"?><rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#" xmlns="http://purl.org/rss/1.0/" xmlns:dc="http://purl.org/dc/elements/1.1/">
        <item><title>DSA-6012-1 libfoo -- security update</title><link>https://www.debian.org/security/2026/dsa-6012</link><dc:date>2026-11-21</dc:date><description>CVE-2026-4444</description></item></rdf:RDF>"""
        d = fetch_patches.parse_debian(rdf)
        self.assertEqual((d[0]["id"], d[0]["cves"]), ("DSA-6012-1", ["CVE-2026-4444"]))
        rss = b"""<?xml version="1.0"?><rss version="2.0"><channel><item><title>PHP Affecting Cisco Products</title>
        <link>https://sec.cloudapps.cisco.com/security/center/content/CiscoSecurityAdvisory/cisco-sa-php?vs_f=x</link><pubDate>2026-11-23 20:20:00.0</pubDate>
        <description>&lt;b&gt;Security Impact Rating:&lt;/b&gt; Critical CVE-2026-5555</description></item></channel></rss>"""
        c = fetch_patches.parse_cisco(rss)
        self.assertEqual((c[0]["schwere"], c[0]["cves"], c[0]["link"].endswith("cisco-sa-php")), ("kritisch", ["CVE-2026-5555"], True))
        with self.assertRaises(fetch_patches.QuellFehler):
            fetch_patches.parse_cisco(b"kein xml")

    def test_aktualisieren_fail_soft(self):
        from datetime import datetime, timezone
        jetzt = datetime(2026, 11, 24, 6, tzinfo=timezone.utc)
        def lade(url):
            if "ubuntu" in url:
                return json.dumps({"notices": [{"id": "USN-9-1", "published": "2026-11-23T10:00:00", "title": "t", "cves_ids": []}]}).encode()
            raise OSError("gesperrt")
        r = fetch_patches.aktualisiere_hersteller(None, date(2026, 11, 24), jetzt, lade)
        self.assertEqual(r["quellen"]["ubuntu"]["status"], "ok")
        self.assertEqual(r["quellen"]["ubuntu"]["neu_30"], 1)
        self.assertEqual(r["quellen"]["cisco"]["status"], "fehler")
        # ein früher gültiger Stand bleibt bei einem Fehler erhalten
        r2 = fetch_patches.aktualisiere_hersteller(r, date(2026, 11, 25), jetzt, lambda u: (_ for _ in ()).throw(OSError("x")))
        self.assertEqual(r2["quellen"]["ubuntu"]["neu_30"], 1)
        self.assertEqual(r2["quellen"]["ubuntu"]["status"], "fehler")


if __name__ == "__main__":
    unittest.main()
