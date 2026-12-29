"""Ausfall und unbrauchbare Werte: eine Prüfung für alle Wege (Ersatzwert, Speicher, Archiv, Hauptlauf, Berichte, JSON)."""
import contextlib
import io
import json
import math
import shutil
import sys
import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path
from unittest.mock import patch

WURZEL = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(WURZEL / "pipeline"))
import fetch_radar
import modell
import score

CFG = modell.lade(WURZEL / "config" / "modell.json")
STUFEN = modell.lade(WURZEL / "config" / "radar_stufen.json")["stufen"]
ALLE = {b["id"]: 1.0 for b in CFG["bausteine"] if b["status"] == "aktiv"}
HEUTE = date(2026, 12, 28)
UNBRAUCHBAR = (None, -1, -0.0001, float("nan"), float("inf"), "2", True, False)


def tag(vor):
    return (HEUTE - timedelta(days=vor)).isoformat()


def reihe(*paare):
    return {"reihe": [{"stand": tag(n), "aktiv": dict(ALLE, dshield=v), "modell": CFG["version"]} for n, v in paare]}


def streng(text):
    def nein(x):
        raise ValueError("kein JSON-Zahlenwert: " + x)
    return json.loads(text, parse_constant=nein)


@contextlib.contextmanager
def ordner():
    """Leerer Projektordner mit den echten Regeln; score.py arbeitet darin."""
    with tempfile.TemporaryDirectory() as tmp, patch.object(score, "WURZEL", Path(tmp)):
        p = Path(tmp)
        for d in ("config", "data/kev", "data/radar/historie", "site/data"):
            (p / d).mkdir(parents=True)
        for k in ("regeln", "modell", "radar_stufen"):
            shutil.copyfile(WURZEL / "config" / (k + ".json"), p / "config" / (k + ".json"))
        yield p


def schreibe(p, wo, x):
    (p / wo).write_text(json.dumps(x), encoding="utf-8")


def lauf(p):
    with contextlib.redirect_stdout(io.StringIO()):
        score.main(["--stand", tag(0)])
    return {f.name: streng(f.read_text(encoding="utf-8")) for f in (p / "site" / "data").glob("*.json")}


def grundlage(p, radar):
    (p / "data" / "enisa.csv").write_text("status\n", encoding="utf-8")
    schreibe(p, "data/kev/kev.json", {"meta": {}, "eintraege": []})
    schreibe(p, "data/radar/radar.json", dict({"zeit_bis_kev": {"jetzt": {}}, "einschaetzungen": []}, **radar))


class Ersatzwert(unittest.TestCase):
    def test_heute_unbrauchbar_nimmt_den_letzten_gueltigen_wert(self):
        for x in UNBRAUCHBAR:
            for gestern in UNBRAUCHBAR:
                werte, von = modell.uebernimm_ausfall(dict(ALLE, dshield=x), reihe((2, 2), (1, gestern)), HEUTE)
                self.assertEqual((werte["dshield"], von), (2, {"dshield": tag(2)}), (x, gestern))

    def test_ohne_gueltigen_wert_in_der_frist_zaehlt_der_baustein_nicht(self):
        werte, von = modell.uebernimm_ausfall(dict(ALLE, dshield=-1), reihe((4, 2), (1, float("nan"))), HEUTE)
        self.assertEqual((werte["dshield"], von), (None, {}))

    def test_gespeichert_wird_nur_ein_gueltiger_messwert(self):
        for x in UNBRAUCHBAR:
            alt = reihe((1, x))
            neu = modell.speichern(alt, HEUTE, CFG["version"], dict(ALLE, dshield=x), {})
            self.assertEqual([t["aktiv"]["dshield"] for t in neu["reihe"]], [None, None], x)
            json.dumps(neu, allow_nan=False)


class Quellen(unittest.TestCase):
    def test_dshield_mittelt_nur_brauchbare_tage(self):
        for gut, erwartet in ((4, None), (5, 100), (6, 100)):
            for x in UNBRAUCHBAR:
                werte = [100] * gut + [x] * (7 - gut)
                tage = {tag(7 - i): [0, 0, v] for i, v in enumerate(werte)}
                r = {t["stand"]: t["wert"] for t in modell.archiv_reihen({"dshield": {"tage": tage}}, tag(0)).get("dshield", [])}
                self.assertEqual(r.get(tag(0)), erwartet, (gut, x))

    def test_dshield_zu_kurze_zeile(self):
        tage = {tag(n): [0, 0, 100] for n in range(1, 8)}
        tage[tag(1)], tage[tag(2)] = [], None
        r = modell.archiv_reihen({"dshield": {"tage": tage}}, tag(0))["dshield"]
        self.assertEqual(r[-1], {"stand": tag(0), "wert": 100})

    def test_ransomware_summe_mit_unbrauchbarem_tag_ist_kein_wert(self):
        for x in (-1, float("nan"), "2"):
            r = modell.archiv_reihen({"ransomware": {"tage": {tag(70): 0, tag(40): x, tag(1): 5}}}, tag(0))["ransomware"]
            werte = {t["stand"]: t["wert"] for t in r}
            self.assertNotIn(tag(10), werte)
            self.assertEqual(werte[tag(0)], 5)

    def test_radar_signal(self):
        for x in UNBRAUCHBAR[1:]:
            s = fetch_radar._signal("x", "x", True, "", "", ausschlag=x)
            self.assertEqual((s["ausschlag"], s["erhoeht"]), (None, None), x)
            self.assertIsNone(fetch_radar.radar_score([{"ausschlag": x}]))


class Hauptlauf(unittest.TestCase):
    def test_fehlendes_archiv_bekommt_ersatzwert_und_wird_gemeldet(self):
        with ordner() as p:
            grundlage(p, {"sans": {"status": "green", "abgerufen_am": tag(0)}})
            schreibe(p, "data/radar/bausteine.json", reihe((1, 2)))
            aus = lauf(p)
            self.assertEqual(aus["lage.json"]["pegel"]["uebernommen"]["dshield"], tag(1))
            self.assertIn("DShield", aus["status.json"]["fehlend"])
            self.assertFalse(aus["status.json"]["vollstaendig"])

    def test_ohne_jeden_wert_gibt_es_keinen_pegel(self):
        for vorab in ({"wert": 77, "signale": 4, "von": 4}, None):
            with ordner() as p:
                grundlage(p, {})
                alt = {"stand": tag(9), "wert": 70, "signale": 10, "von": 10, "modell": CFG["version"]}
                schreibe(p, "data/radar/score.json", {"reihe": [alt]})
                with patch.object(fetch_radar, "konsens", lambda *a, **k: {"score": vorab, "signale": [], "erhoeht": 0, "bewertet": 0}), \
                        patch.object(fetch_radar, "_signal_kev", lambda *a: None):
                    aus = lauf(p)
                self.assertIsNone(aus["lage.json"]["pegel"])
                self.assertIsNone(aus["status.json"]["pegel"])
                self.assertEqual(json.loads((p / "data/radar/score.json").read_text())["reihe"], [alt])

    def test_nicht_darstellbare_zahl_bricht_ab_statt_zu_veroeffentlichen(self):
        with ordner() as p:
            grundlage(p, {})
            (p / "site/data/lage.json").write_text("alt", encoding="utf-8")
            schreibe(p, "data/radar/score.json", {"reihe": [{"stand": tag(1), "wert": float("nan"), "signale": 10, "von": 10}]})
            with self.assertRaises(ValueError):
                lauf(p)
            self.assertEqual((p / "site/data/lage.json").read_text(encoding="utf-8"), "alt")


class Berichte(unittest.TestCase):
    def bericht(self, gut, x):
        tage = [(date(2026, 4, 1) + timedelta(days=i)).isoformat() for i in range(30)]
        werte = [{"stand": d, "wert": 50 if i < gut else x} for i, d in enumerate(tage)]
        aus = {d: 1.0 if i < gut else x for i, d in enumerate(tage)}
        return modell.berichte(werte, [{"id": "dshield", "name": "D", "name_en": "D", "aus": aus}], {}, STUFEN, "2026-05-01")

    def test_unbrauchbare_tage_zaehlen_weder_im_mittel_noch_in_der_abdeckung(self):
        for x in UNBRAUCHBAR[1:] + (101,):
            self.assertEqual(self.bericht(26, x), [], x)
            b = self.bericht(27, x)[0]
            self.assertEqual((b["tage"], b["mittel"]), (27, 50), x)
            self.assertFalse(isinstance(x, float) and math.isnan(x) and "nan" in json.dumps(b).lower())

    def test_luecke_nach_beginn_der_live_reihe_wird_nicht_nachgerechnet(self):
        with ordner() as p:
            tage = [(date(2026, 4, 1) + timedelta(days=i)).isoformat() for i in range(30)]
            live = [{"stand": d, "wert": 56, "signale": 10} for d in tage if d != tage[10]]
            score._rueckrechnung({"radar": {"konsens": {"score": {}}}}, {"erhoeht_ab": 25}, CFG, date(2026, 5, 1),
                                 [{"stand": d, "wert": 25} for d in tage], {}, live)
            b = json.loads((p / "site/data/berichte.json").read_text(encoding="utf-8"))["berichte"][0]
            self.assertEqual((b["tage"], b["mittel"]), (29, 56))


if __name__ == "__main__":
    unittest.main()
