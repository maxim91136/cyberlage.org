"""Linkseiten: Link daten (LinkDatenTests)."""
import sys
import unittest
from pathlib import Path
from urllib.parse import urlparse
WURZEL = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(WURZEL / "pipeline"))
import pruefen  # noqa: E402
from basis_linkseiten import DATEN  # noqa: E402


class LinkDatenTests(unittest.TestCase):
    def test_jeder_eintrag_vollstaendig(self):
        gruppen = {g["id"] for g in DATEN["gruppen"]}
        for x in DATEN["links"]:
            for k in ("id", "gruppe", "name", "url", "betreiber", "pflege", "de", "en", "geprueft_am"):
                self.assertTrue(x.get(k), (x.get("id"), k))
            self.assertIn(x["gruppe"], gruppen)
            self.assertIsInstance(x["im_pegel"], bool)
            self.assertRegex(x["geprueft_am"], r"^\d{4}-\d{2}-\d{2}$")

    def test_adressen_https_ohne_tracking(self):
        for x in DATEN["links"]:
            u = urlparse(x["url"])
            self.assertEqual(u.scheme, "https", x["id"])
            self.assertEqual(u.query, "", "Abfrageteil in %s" % x["id"])
            self.assertEqual(u.fragment, "", x["id"])

    def test_eindeutig(self):
        self.assertEqual(len({x["id"] for x in DATEN["links"]}), len(DATEN["links"]))
        self.assertEqual(len({x["url"] for x in DATEN["links"]}), len(DATEN["links"]))

    def test_kommunaler_notbetrieb_ist_drin(self):
        self.assertIn("kommunaler-notbetrieb.de", [urlparse(x["url"]).netloc for x in DATEN["links"]])

    def test_keine_werbe_oder_sicherheitsversprechen(self):
        for x in DATEN["links"]:
            for sp in ("de", "en"):
                self.assertNotRegex(x[sp].lower(), r"\b(beste[rns]?|sicher|garantiert|best)\b", x["id"])

    def test_prueflauf_kennt_die_links(self):
        ids = {e["id"] for e in pruefen.eintraege()}
        for x in DATEN["links"]:
            self.assertIn("link:" + x["id"], ids)


if __name__ == "__main__":
    unittest.main()
