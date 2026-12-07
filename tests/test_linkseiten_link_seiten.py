"""Linkseiten: Link seiten (LinkSeitenTests)."""
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path
WURZEL = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(WURZEL / "pipeline"))
import linkseiten  # noqa: E402
from basis_linkseiten import DATEN  # noqa: E402


class LinkSeitenTests(unittest.TestCase):
    def schreibe(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        w = Path(tmp.name)
        (w / "data").mkdir()
        (w / "data" / "links.json").write_text(json.dumps(DATEN), encoding="utf-8")
        return w, linkseiten.schreibe(w)

    def test_beide_sprachen_alle_eintraege(self):
        w, sm = self.schreibe()
        self.assertEqual(sm[0][:2], ("/links/", "/en/links/"))
        for pfad, sp in (("links", "de"), ("en/links", "en")):
            s = (w / "site" / pfad / "index.html").read_text(encoding="utf-8")
            self.assertEqual(s.count('class="ln-k"'), len(DATEN["links"]))
            self.assertNotRegex(s, r'<script(?![^>]*matrix\.js)')
            self.assertIn('lang="%s"' % sp, s)
            for x in DATEN["links"]:
                self.assertIn(x["url"], s)
            for a in re.findall(r"<a [^>]*>", s):
                if 'href="https://' in a and "cyberlage.org" not in a:
                    self.assertIn('target="_blank"', a)
                    self.assertIn('rel="noopener"', a)
            self.assertEqual(s.count('class="ln-pegel'), sum(1 for x in DATEN["links"] if x["im_pegel"]))

    def test_menue_zeigt_auf_die_seite(self):
        s = (WURZEL / "site" / "index.html").read_text(encoding="utf-8")
        self.assertIn('<a href="/links/" id="n-links">', s)
        en = (WURZEL / "site" / "en" / "index.html").read_text(encoding="utf-8")
        self.assertIn('<a href="/en/links/" id="n-links">', en)


if __name__ == "__main__":
    unittest.main()
