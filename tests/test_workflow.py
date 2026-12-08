import unittest
from pathlib import Path

WF = Path(__file__).resolve().parent.parent / ".github" / "workflows"


class DatenLaufTests(unittest.TestCase):
    def test_wartender_lauf_holt_neuesten_stand(self):
        """Läufe der Gruppe "daten" warten aufeinander. Checkout ohne ref nähme den Commit vom Zeitpunkt der
        Einreihung: Der wartende Lauf kennt dann den Meldestand des ersten nicht und Telegram sendet doppelt."""
        text = (WF / "daten.yml").read_text(encoding="utf-8")
        self.assertIn("group: daten", text)
        self.assertRegex(text, r"actions/checkout@[0-9a-f]{40}[^\n]*\n\s+with:\n\s+ref: main")

    def test_kein_workflow_laedt_artefakte_hoch_oder_nutzt_cache(self):
        """Begründung der zizmor-Ausnahme artipacked in .github/zizmor.yml: Zugangsdaten aus dem Checkout können so nirgends hinein."""
        for f in WF.glob("*.yml"):
            text = f.read_text(encoding="utf-8")
            self.assertNotIn("upload-artifact", text, f.name)
            self.assertNotIn("actions/cache", text, f.name)

    def test_patchday_stoesst_datenlauf_an(self):
        """Am Patch Day (zweiter Dienstag, die Tagesangabe 8 bis 14 trifft ihn) läuft rund um 10 Uhr Pazifikzeit alle 15 Minuten ein Datenlauf, am Folgetag mittags einer für die Review."""
        text = (WF / "patchday.yml").read_text(encoding="utf-8")
        self.assertIn('cron: "*/15 17-20 8-14 * *"', text)
        self.assertIn('cron: "35 12 9-15 * *"', text)
        self.assertIn("gh workflow run daten.yml", text)
        self.assertIn("actions: write", text)
        self.assertNotIn("contents: write", text)


if __name__ == "__main__":
    unittest.main()
