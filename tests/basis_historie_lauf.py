"""Gemeinsame Hilfen der Tests test_historie_lauf_*.py (aufgeteilt aus test_historie_lauf.py)."""
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest import mock
WURZEL = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(WURZEL / "pipeline"))
sys.path.insert(0, str(WURZEL))
import fetch_historie as fh  # noqa: E402


JETZT = datetime(2026, 11, 27, 12, 0, tzinfo=timezone.utc)


class HistorieBasis(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        p = mock.patch.object(fh, "ZIEL", Path(self.tmp.name))
        p.start()
        self.addCleanup(p.stop)
