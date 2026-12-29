"""Der gespeicherte Pegel muss sich aus den gespeicherten Ausschlägen nachrechnen lassen, und die Rechnung muss ihre Eigenschaften halten."""
import json
import random
import sys
import unittest
from pathlib import Path

W = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(W / "pipeline"))
import modell  # noqa: E402

CFG = json.loads((W / "config" / "modell.json").read_text(encoding="utf-8"))
IDS = [b["id"] for b in CFG["bausteine"] if b["status"] == "aktiv"]
# RULES.md, Nachtrag 28.12.2026: nachträglich geändertes EU-KEV-Archiv, damals wurden abgelaufene Tage neu gerechnet
AUSNAHMEN = {"2026-11-28": 66, "2026-11-29": 65}


class TestNachrechnung(unittest.TestCase):
    def test_jeder_gespeicherte_tag(self):
        lese = lambda n: json.loads((W / "data" / "radar" / n).read_text(encoding="utf-8"))["reihe"]
        aus = {x["stand"]: x for x in lese("bausteine.json")}
        for p in lese("score.json"):
            tag = aus[p["stand"]]
            werte, _ = modell.uebernimm_ausfall({i: tag["aktiv"].get(i) for i in IDS}, {"reihe": list(aus.values())}, p["stand"])
            sc = modell.score(werte, CFG)
            if p["stand"] in AUSNAHMEN:
                self.assertEqual(p["wert"], AUSNAHMEN[p["stand"]])
                continue
            # die gespeicherten Ausschläge haben drei Nachkommastellen: höchstens 0,025 Punkte Abweichung
            self.assertLessEqual(abs(sc["wert"] - p["wert"]), 0, p["stand"])
            if p.get("genau") is not None:
                self.assertAlmostEqual(sc["genau"], p["genau"], delta=0.1001, msg=p["stand"])

    def test_beispiel_in_den_regeln(self):
        # Das Rechenbeispiel muss dem gespeicherten Tagesstand entsprechen, nicht einem Zwischenstand
        zeile = next(z for z in (W / "RULES.md").read_text(encoding="utf-8").splitlines() if z.startswith("**Beispiel 28.12.2026.**"))
        reihe = json.loads((W / "data" / "radar" / "bausteine.json").read_text(encoding="utf-8"))["reihe"]
        tag = next(x for x in reihe if x["stand"] == "2026-12-28")["aktiv"]
        angriffe = "Angriffsaktivität (%s + 2,000) / 2" % ("%.3f" % tag["dshield"]).replace(".", ",")
        self.assertIn(angriffe, zeile)
        self.assertIn("angezeigt %s" % str(modell.score(tag, CFG)["genau"]).replace(".", ","), zeile)

    def test_eigenschaften(self):
        self.assertIsNone(modell.score({}, CFG))
        for x, soll in ((0, 0), (1, 50), (2, 100), (99, 100)):
            self.assertEqual(modell.score({i: x for i in IDS}, CFG)["wert"], soll)
        zufall = random.Random(1)
        for _ in range(200):
            e = {i: zufall.uniform(0, 3) for i in IDS}
            a = modell.score(e, CFG)
            self.assertTrue(0 <= a["wert"] <= 100)
            self.assertEqual(a, modell.score(dict(reversed(list(e.items()))), CFG))
            i = zufall.choice(IDS)
            self.assertGreaterEqual(modell.score(dict(e, **{i: e[i] + 0.3}), CFG)["genau"], a["genau"])
            for ohne in IDS:
                self.assertTrue(0 <= modell.score({k: v for k, v in e.items() if k != ohne}, CFG)["wert"] <= 100)


if __name__ == "__main__":
    unittest.main()
