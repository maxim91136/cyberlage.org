"""Datenpipeline: Logbuch (LogbuchTests)."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "pipeline"))
import modell  # noqa: E402


class LogbuchTests(unittest.TestCase):
    def test_modellregeln_sind_festgehalten(self):
        """Schwellen, Bausteine oder Stufen ändern sich nur zusammen mit neuer Version, Änderungsprotokoll und RULES.md-Eintrag:
        wer hier die Prüfsumme anpasst, muss config/modell.json (version, aenderungen) und RULES.md im selben Commit mitführen."""
        from pathlib import Path
        wurzel = Path(__file__).resolve().parents[1]
        self.assertEqual(modell.pruefsumme(wurzel / "config"), "5056511dcf8ce68b534d259e2706fc50bbcca3afd40ac2c99e8bb036ed75a79d")  # 10.12.2026: Stufengrenzen bestätigt (Status fest), Modell 1.0 unverändert
        cfg = json.loads((wurzel / "config" / "modell.json").read_text(encoding="utf-8"))
        self.assertEqual(cfg["aenderungen"][-1]["version"], cfg["version"])  # jede Version hat ihren Protokolleintrag
        self.assertIn("Modell " + cfg["version"], (wurzel / "RULES.md").read_text(encoding="utf-8"))

    def test_pruefdatum_aendert_die_pruefsumme_nicht(self):
        import shutil
        wurzel = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as t:
            for n in modell.PRUEFSUMME_DATEIEN:
                shutil.copy(wurzel / "config" / n, t)
            f = Path(t) / "regeln.json"
            f.write_text(f.read_text(encoding="utf-8").replace("2026-11-23", "2027-05-20"), encoding="utf-8")
            self.assertEqual(modell.pruefsumme(t), modell.pruefsumme(wurzel / "config"))

    def test_schwellen_entscheidung_nach_20_prozent(self):
        gueltig = {"kev_menge": 25, "tempo": 5}
        self.assertEqual(modell.schwellen_entscheidung(gueltig, {"kev_menge": 29, "tempo": 5})[0], "bestätigt")  # 16 %
        e, abw = modell.schwellen_entscheidung(gueltig, {"kev_menge": 31, "tempo": 5})  # 24 %
        self.assertEqual((e, abw["kev_menge"]), ("neu setzen", 24.0))

    def test_pruefprotokoll_gehoert_zur_version(self):
        from pathlib import Path
        wurzel = Path(__file__).resolve().parents[1]
        cfg = json.loads((wurzel / "config" / "modell.json").read_text(encoding="utf-8"))
        pr = json.loads((wurzel / "config" / "modell_pruefungen.json").read_text(encoding="utf-8"))["pruefungen"]
        self.assertEqual(pr[-1]["version"], cfg["version"])
        versionen = {a["version"] for a in cfg["aenderungen"]}
        for x in pr:
            self.assertIn(x["ergebnis"], ("Erstableitung", "Festschreibung", "bestätigt", "neu gesetzt"))
            if x["ergebnis"] != "bestätigt":
                self.assertIn(x["version"], versionen)  # jede Neusetzung hat ihren Änderungseintrag

    def test_modell_ins_logbuch_einmal(self):
        lb = {"eintraege": []}
        cfg = {"aenderungen": [{"version": "v1", "datum": "2026-11-25", "text": "a", "text_en": "b"}]}
        self.assertEqual(len(modell.logbuch_modell(lb, cfg)), 1)
        self.assertEqual(modell.logbuch_modell(lb, cfg), [])
        cfg["aenderungen"].append({"version": "v1.1", "datum": "2026-12-01", "text": "c", "text_en": "d"})
        self.assertEqual([e["schluessel"] for e in modell.logbuch_modell(lb, cfg)], ["modell:v1.1"])

    def test_stufenwechsel_wird_einmal_eingetragen(self):
        import modell
        stufe = lambda w: "hoch" if w >= 64 else "angespannt"
        namen = {"hoch": ("hoch", "high"), "angespannt": ("angespannt", "tense")}
        lb = {"eintraege": []}
        reihe = [{"stand": "2026-11-25", "wert": 63}, {"stand": "2026-11-26", "wert": 66}, {"stand": "2026-11-27", "wert": 67}]
        neu = modell.logbuch_stufenwechsel(lb, reihe, stufe, namen)
        self.assertEqual(len(neu), 1)
        self.assertEqual((neu[0]["datum"], neu[0]["art"]), ("2026-11-26", "ereignis"))
        self.assertIn("stieg von 63 auf 66", neu[0]["text"])
        self.assertEqual(modell.logbuch_stufenwechsel(lb, reihe, stufe, namen), [])  # zweiter Lauf trägt nichts doppelt ein


    def test_ausfall_einmal_in_sieben_tagen(self):
        import modell
        lb = {"eintraege": []}
        self.assertEqual(len(modell.logbuch_ausfall(lb, "2026-12-01", ["Ransomware"])), 1)
        self.assertEqual(modell.logbuch_ausfall(lb, "2026-12-03", ["Ransomware"]), [])
        self.assertEqual(len(modell.logbuch_ausfall(lb, "2026-12-09", ["Ransomware"])), 1)

    def test_hoechststand_erst_ab_dreissig_tagen(self):
        import modell
        from datetime import date, timedelta
        reihe = [{"stand": (date(2026, 11, 25) + timedelta(days=i)).isoformat(), "wert": 60} for i in range(30)]
        reihe[-1]["wert"] = 71
        self.assertEqual(modell.logbuch_hoechststand({"eintraege": []}, reihe[:10] + [reihe[-1]]), [])
        lb = {"eintraege": []}
        e = modell.logbuch_hoechststand(lb, reihe)
        self.assertEqual(e[0]["schluessel"], "hoechst:71")
        self.assertIn("Bisher höchster Wert: 60", e[0]["text"])
        self.assertEqual(modell.logbuch_hoechststand(lb, reihe), [])


if __name__ == "__main__":
    unittest.main()
