"""Datenpipeline: 02.12.2026: Microsoft legte das Dezember-Dokument sechs Tage vor dem Patch Day an, nur mit Azure-Linux-Lücken (VorabMonatOhneLuecken)."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "pipeline"))
import notify  # noqa: E402
import fetch_patches  # noqa: E402
from basis_pipeline import _ms_dok  # noqa: E402


class VorabMonatOhneLuecken(unittest.TestCase):
    """02.12.2026: Microsoft legte das Dezember-Dokument sechs Tage vor dem Patch Day an, nur mit Azure-Linux-Lücken.
    Es wurde als Patch Day mit 0 CVEs gemeldet und senkte den Baustein „Microsoft ausgenutzt“ auf 0."""

    def test_aktualisiere_uebergeht_leeren_monat(self):
        from datetime import datetime, timezone
        jetzt = datetime(2026, 12, 3, tzinfo=timezone.utc)
        liste = {"value": [{"ID": "2026-Nov", "CurrentReleaseDate": "2026-11-10T08:00:00Z", "CvrfUrl": "nov"},
                           {"ID": "2026-Dec", "CurrentReleaseDate": "2026-12-02T08:00:00Z", "CvrfUrl": "dec"}]}
        def hole(url):
            if url == "dec":
                d = _ms_dok(aktuell="2026-12-02T08:00:00Z")
                d["Vulnerability"] = []
                return d
            return _ms_dok()
        a = fetch_patches.aktualisiere(None, liste, hole, [], jetzt)
        self.assertNotIn("2026-Dec", a["monate"])
        self.assertIn("2026-Nov", a["monate"])
        # ein früher schon gespeicherter leerer Monat fällt heraus
        alt = dict(a, monate=dict(a["monate"], **{"2026-Dec": {"id": "2026-Dec", "cves": 0, "aktuell": "alt", "schema": fetch_patches.SCHEMA}}))
        self.assertNotIn("2026-Dec", fetch_patches.aktualisiere(alt, liste, hole, [], jetzt)["monate"])

    def test_keine_meldung_fuer_leeren_monat(self):
        from datetime import datetime, timezone
        dez = {"id": "2026-Dec", "erste_veroeffentlichung": "2026-12-02T00:00:00", "aktuell": "2026-12-03T01:18:53", "cves": 0,
               "schwere": {}, "ausgenutzt": 0, "oeffentlich_bekannt": 0, "im_kev": 0, "nachtraege": [], "bewertung": {}}
        lage = {"patches": {"microsoft": {"monate": {"2026-Dec": dez}}}}
        n, z = notify.patch_nachrichten(lage, {"ms": {}}, datetime(2026, 12, 3, 9, 0, tzinfo=timezone.utc))
        self.assertEqual(n, [])
        self.assertNotIn("2026-Dec", z["ms"])  # sonst käme am echten Patch Day keine Meldung


if __name__ == "__main__":
    unittest.main()
