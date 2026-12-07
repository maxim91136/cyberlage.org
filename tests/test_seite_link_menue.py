"""Seite: Das Aufklappmenü an /links zeigt genau die verlinkten Quellen, die im Pegel stecken, plus den Weg zur ganzen Liste (LinkMenue)."""
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "pipeline"))


class LinkMenue(unittest.TestCase):
    """Das Aufklappmenü an /links zeigt genau die verlinkten Quellen, die im Pegel stecken, plus den Weg zur ganzen Liste."""

    def test_menue_passt_zur_linkliste(self):
        import re
        wurzel = Path(__file__).resolve().parent.parent
        links = json.loads((wurzel / "data" / "links.json").read_text(encoding="utf-8"))["links"]
        im_pegel = {x["url"] for x in links if x.get("im_pegel")}
        for datei in ("index.html", "en/index.html"):
            seite = (wurzel / "site" / datei).read_text(encoding="utf-8")
            box = re.search(r'id="n-links">/links</a><span class="nm nm-mob">.*?<span class="nm-box">(.*?)</span></span>', seite, flags=re.S).group(1)
            ziele = re.findall(r'href="([^"]+)"', box)
            self.assertEqual(set(z for z in ziele if z.startswith("http")), im_pegel, datei)
            self.assertEqual(ziele[-1], "/en/links/" if datei.startswith("en") else "/links/")


if __name__ == "__main__":
    unittest.main()
