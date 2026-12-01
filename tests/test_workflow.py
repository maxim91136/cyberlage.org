import re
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


if __name__ == "__main__":
    unittest.main()
