"""Die EU-KEV-Liste liest alle Seiten der EUVD, nicht nur die erste."""
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "pipeline"))
import fetch_extra  # noqa: E402


class TestSeiten(unittest.TestCase):
    def test_alle_seiten(self):
        def holen(url):
            p = int(url.rsplit("=", 1)[1])
            n = {0: 100, 1: 100, 2: 7}.get(p, 0)
            return json.dumps({"items": [{"id": "EUVD-%d-%d" % (p, i), "exploitedSince": "2026-12-01"} for i in range(n)]})
        self.assertEqual(len(fetch_extra.hole_eu_seiten(fetch_extra.EU_URLS[0], holen, pause=0)), 207)


if __name__ == "__main__":
    unittest.main()
