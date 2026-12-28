"""Ausfälle, ungültige Werte, Stufen- und Rundungsgrenzen des Dreier-Pegels."""
import itertools
import json
import sys
import unittest
from pathlib import Path

W = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(W / "pipeline"))
import modell  # noqa: E402
import score  # noqa: E402

CFG = json.loads((W / "config" / "modell.json").read_text(encoding="utf-8"))
STUFEN = json.loads((W / "config" / "radar_stufen.json").read_text(encoding="utf-8"))
AKTIV = [b for b in CFG["bausteine"] if b["status"] == "aktiv"]
IDS = [b["id"] for b in AKTIV]
GRUPPE = {b["id"]: b["gruppe"] for b in AKTIV}
EINS = dict.fromkeys(IDS, 1.0)


class TestRandfaelle(unittest.TestCase):
    def test_ein_und_zwei_bausteine_fehlen(self):
        for n in (1, 2):
            for fehlt in itertools.combinations(IDS, n):
                sc = modell.score({i: v for i, v in EINS.items() if i not in fehlt}, CFG)
                self.assertEqual((sc["wert"], sc["signale"]), (50, len(IDS) - n))

    def test_gruppen_fehlen(self):
        for g in {GRUPPE[i] for i in IDS}:
            ohne = modell.score({i: 1.0 for i in IDS if GRUPPE[i] != g}, CFG)
            nur = modell.score({i: 2.0 for i in IDS if GRUPPE[i] == g}, CFG)
            self.assertEqual((ohne["wert"], len(ohne["gruppen"])), (50, 3))
            self.assertEqual((nur["wert"], len(nur["gruppen"])), (100, 1))
            voll = dict.fromkeys(IDS, 0.0)
            voll.update({i: 2.0 for i in IDS if GRUPPE[i] == g})
            self.assertEqual(modell.score(voll, CFG)["wert"], 25)

    def test_ungueltige_werte_zaehlen_wie_fehlend(self):
        ohne = modell.score({i: 1.0 for i in IDS[1:]}, CFG)
        for x in (None, float("nan"), float("inf"), float("-inf"), -1.0, "2"):
            self.assertEqual(modell.score(dict(EINS, **{IDS[0]: x}), CFG), ohne, repr(x))
        self.assertIsNone(modell.score(dict.fromkeys(IDS, float("nan")), CFG))

    def test_deckel(self):
        self.assertEqual(modell.score(dict(EINS, dshield=2.0), CFG), modell.score(dict(EINS, dshield=1e9), CFG))

    def test_stufengrenzen(self):
        namen = [s["name"] for s in STUFEN["stufen"]]
        for i, grenze in enumerate((35, 50, 64, 80)):
            self.assertEqual(score.radar_stufe(grenze - 1, STUFEN)["name"], namen[i])
            self.assertEqual(score.radar_stufe(grenze, STUFEN)["name"], namen[i + 1])

    def test_rundung_bei_halben(self):
        # Python rundet exakte Halbe zur geraden Zahl; so steht es in RULES.md
        for x, soll in ((1.29, 64), (1.31, 66)):
            self.assertEqual(modell.score(dict.fromkeys(IDS, x), CFG)["wert"], soll, x)


if __name__ == "__main__":
    unittest.main()
