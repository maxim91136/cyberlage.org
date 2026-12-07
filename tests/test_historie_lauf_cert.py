"""Archivabruf (fetch_historie): Cert (CertTest)."""
import json
import sys
import unittest
from pathlib import Path
WURZEL = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(WURZEL / "pipeline"))
sys.path.insert(0, str(WURZEL))
import fetch_historie as fh  # noqa: E402
from basis_historie_lauf import HistorieBasis, JETZT  # noqa: E402


class CertTest(HistorieBasis):
    def seite(self, *eintraege):
        return {"content": [{"name": n, "published": d, "classification": k} for n, d, k in eintraege]}

    def test_parse(self):
        s = self.seite(("WID-SEC-2026-1", "2026-11-20T10:00:00Z", "Kritisch"), ("WID-SEC-2026-2", "2026-11-19", "hoch"), ("falsch", "2026-11-19", "hoch"), ("WID-SEC-2026-3", "kaputt", "hoch"), ("WID-SEC-2026-4", "2026-11-18", "unbekannt"))
        self.assertEqual(fh.parse_cert(s), {"WID-SEC-2026-1": ["2026-11-20", "k"], "WID-SEC-2026-2": ["2026-11-19", "h"]})
        self.assertEqual(fh.parse_cert(None), {})

    def test_holen_blaettert_bis_zur_grenze(self):
        seiten = [self.seite(("WID-SEC-2026-1", "2026-11-20", "hoch")), self.seite(("WID-SEC-2020-1", "2020-01-01", "mittel"))]
        aufrufe = []

        def lade(url):
            aufrufe.append(url)
            return json.dumps(seiten[len(aufrufe) - 1]).encode()
        meldung = fh.hole_cert(JETZT, lade=lade, pause=0)
        self.assertEqual(len(aufrufe), 2)
        self.assertIn("2 Meldungen", meldung)
        d = fh.lese("cert_bund.json")
        self.assertEqual(set(d["eintraege"]), {"WID-SEC-2026-1", "WID-SEC-2020-1"})
        self.assertTrue(d["vollstaendig_bis"])

    def test_zweiter_lauf_blaettert_nur_kurz_zurueck(self):
        fh.schreibe("cert_bund.json", {"abgerufen_am": "2026-11-26T00:00:00+00:00", "vollstaendig_bis": "2023-10-01", "eintraege": {"WID-SEC-2026-9": ["2026-11-01", "h"]}})
        n = []

        def lade(url):
            n.append(1)
            return json.dumps(self.seite(("WID-SEC-2026-1", "2026-11-10", "hoch"))).encode()
        fh.hole_cert(JETZT, lade=lade, pause=0)
        self.assertEqual(len(n), 1)
        self.assertEqual(len(fh.lese("cert_bund.json")["eintraege"]), 2)

    def test_leere_antwort_beendet(self):
        fh.hole_cert(JETZT, lade=lambda u: b'{"content": []}', pause=0)
        self.assertEqual(fh.lese("cert_bund.json")["eintraege"], {})


if __name__ == "__main__":
    unittest.main()
