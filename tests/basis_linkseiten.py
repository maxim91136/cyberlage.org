"""Gemeinsame Hilfen der Tests test_linkseiten_*.py (aufgeteilt aus test_linkseiten.py)."""
import json
import sys
from pathlib import Path
WURZEL = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(WURZEL / "pipeline"))


DATEN = json.loads((WURZEL / "data" / "links.json").read_text(encoding="utf-8"))
