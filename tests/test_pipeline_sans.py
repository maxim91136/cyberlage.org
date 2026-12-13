"""Datenpipeline: SANS-Ampel mit Wiederholung (SansTests)."""
import io
import json
import sys
import unittest
import urllib.error
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "pipeline"))
import fetch_radar  # noqa: E402


class _Antwort(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


class SansTests(unittest.TestCase):
    def test_zweiter_versuch_liefert_wert(self):
        folge = [urllib.error.URLError("zeitüberschreitung"), _Antwort(json.dumps({"status": "green"}).encode())]
        with mock.patch.object(fetch_radar.urllib.request, "urlopen", side_effect=folge), mock.patch.object(fetch_radar.time, "sleep"):
            s = fetch_radar.hole_sans()
        self.assertEqual(s["status"], "green")

    def test_dauerhaft_weg_bleibt_fehlend(self):
        with mock.patch.object(fetch_radar.urllib.request, "urlopen", side_effect=urllib.error.URLError("weg")) as u, \
                mock.patch.object(fetch_radar.time, "sleep"), mock.patch("sys.stderr", new=io.StringIO()):
            self.assertIsNone(fetch_radar.hole_sans())
        self.assertEqual(u.call_count, 3)

    def test_unbekannter_status_wird_nicht_geschaetzt(self):
        antworten = [_Antwort(json.dumps({"status": "purple"}).encode()) for _ in range(3)]
        with mock.patch.object(fetch_radar.urllib.request, "urlopen", side_effect=antworten), \
                mock.patch.object(fetch_radar.time, "sleep"), mock.patch("sys.stderr", new=io.StringIO()):
            self.assertIsNone(fetch_radar.hole_sans())


if __name__ == "__main__":
    unittest.main()
