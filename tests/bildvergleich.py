"""Bildvergleich: die wichtigsten Ansichten mit einem freigegebenen Stand vergleichen.

Anlass: Der Kopfregen im Matrix-Stil war einen Tag lang auf die ganze Seite gestreckt; alle Tests waren grün,
weil sie prüfen, ob etwas da ist, nicht wie es aussieht.

Aufruf (vor jedem Push nach Änderungen an der Seite):
    python tests/bildvergleich.py          vergleichen; bei Abweichung Fehler und Bilder unter /tmp/bildvergleich/
    python tests/bildvergleich.py --neu    aktuellen Stand als neue Referenz freigeben (nur nach Ansehen der Abweichungen!)

Damit die Bilder vergleichbar sind:
- feste Daten (tests/referenz/daten/, beim Freigeben aus site/data kopiert) und feste Uhrzeit,
- Bewegung aus (reduzierte Bewegung, Ticker und Zeichenflächen ausgeblendet),
- gleiche Umgebung: Browser-Version und Schriften. Weicht die Umgebung ab (z. B. auf GitHub statt lokal),
  wird nicht verglichen, sondern ein Hinweis ausgegeben; mit --streng ist das ein Fehler.
"""
import datetime
import functools
import hashlib
import http.server
import json
import pathlib
import shutil
import subprocess
import sys
import tempfile
import threading

import io

import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright

WURZEL = pathlib.Path(__file__).resolve().parent.parent
REF = WURZEL / "tests" / "referenz"
AUS = pathlib.Path(tempfile.gettempdir()) / "bildvergleich"
SCHWELLE_PIXEL = 48       # Unterschied je Farbkanal, ab dem ein Pixel als verändert gilt
SCHWELLE_ANTEIL = 0.0001  # Anteil veränderter Pixel, ab dem eine Ansicht als abweichend gilt (0,01 %: ein umgefärbtes Wort reicht)

RUHIG = """
#ticker, canvas, audio { visibility: hidden !important; }   /* Bewegtes und Ladebalken: Platz bleibt, Inhalt nicht */
*, *::before, *::after { animation: none !important; transition: none !important; caret-color: transparent !important; }
"""

# (Name, Pfad, Breite, Höhe, Vorbereitung, Ausschnitt)
#   Vorbereitung: JavaScript nach dem Laden; Ausschnitt: CSS-Selektor für ein Element-Bild oder None für das Fenster
ANSICHTEN = []
for sprache, pfad in (("de", "/"), ("en", "/en/")):
    for breite, hoehe, geraet in ((390, 844, "handy"), (1280, 900, "desktop")):
        menue = "document.getElementById('menue-knopf') && getComputedStyle(document.getElementById('menue-knopf')).display !== 'none' && document.getElementById('menue-knopf').click();"
        ANSICHTEN += [
            ("%s-%s-oben" % (sprache, geraet), pfad, breite, hoehe, "", None),
            ("%s-%s-pegel" % (sprache, geraet), pfad, breite, hoehe, "", "#lage-box"),
            ("%s-%s-guide" % (sprache, geraet), pfad, breite, hoehe, "document.querySelector('#guide > summary').click();", "#guide"),
            ("%s-%s-abo" % (sprache, geraet), pfad, breite, hoehe, menue + "document.querySelector('#abo > summary').click(); document.querySelector('#abo').scrollIntoView({block: 'start'});", None),
            ("%s-%s-matrix" % (sprache, geraet), pfad + "?matrix=2", breite, hoehe, "", None),
            ("%s-%s-drive" % (sprache, geraet), pfad + "?skin=drive", breite, hoehe, "", None),
            ("%s-%s-skins" % (sprache, geraet), pfad, breite, hoehe, menue + "document.querySelector('#skins > summary').click(); document.querySelector('#skins').scrollIntoView({block: 'start'});", None),
        ]

# Jeder weitere Skin einmal oben (Deutsch, Handy und Desktop); Drive steht schon oben in der Liste
for skin in ("papier", "kontrast", "seismograph", "bernstein", "bauplan", "lagezentrum", "8bit"):
    for breite, hoehe, geraet in ((390, 844, "handy"), (1280, 900, "desktop")):
        ANSICHTEN.append(("skin-%s-%s" % (skin, geraet), "/?skin=" + skin, breite, hoehe, "", None))


def umgebung(browser):
    try:
        schriften = subprocess.run(["fc-list", ":", "family"], capture_output=True, text=True, timeout=30).stdout
    except Exception:
        schriften = ""
    h = hashlib.sha256("\n".join(sorted(set(schriften.splitlines()))).encode()).hexdigest()[:16]
    return "chromium %s · schriften %s" % (browser.version, h)


def feste_zeit():
    stand = json.loads((REF / "daten" / "lage.json").read_text(encoding="utf-8")).get("stand", "2026-12-01")
    return datetime.datetime.fromisoformat(str(stand)[:10] + "T12:00:00+00:00")


def aufnehmen(browser, basis, name, pfad, breite, hoehe, vorbereitung, ausschnitt, zeit):
    ctx = browser.new_context(viewport={"width": breite, "height": hoehe}, device_scale_factor=1, reduced_motion="reduce", locale="de-DE")
    pg = ctx.new_page()
    pg.clock.set_fixed_time(zeit)
    pg.goto(basis + pfad)
    pg.wait_for_function("document.getElementById('stand') && document.getElementById('stand').textContent.trim().length > 3", timeout=15000)
    pg.add_style_tag(content=RUHIG)
    if vorbereitung:
        pg.evaluate("() => { %s }" % vorbereitung)
    pg.wait_for_timeout(600)
    if ausschnitt:
        bild = pg.locator(ausschnitt).screenshot()
    else:
        bild = pg.screenshot()
    ctx.close()
    return bild


def vergleiche(alt, neu, name):
    a, b = Image.open(alt).convert("RGB"), Image.open(neu).convert("RGB")
    if a.size != b.size:
        return 1.0, "Größe %s statt %s" % (b.size, a.size)
    diff = np.abs(np.asarray(a, dtype=np.int16) - np.asarray(b, dtype=np.int16)).max(axis=2) > SCHWELLE_PIXEL
    anteil = float(diff.mean())
    if anteil > SCHWELLE_ANTEIL:
        AUS.mkdir(parents=True, exist_ok=True)
        maske = Image.fromarray((diff * 255).astype("uint8"))
        rot = Image.new("RGB", b.size, (255, 0, 80))
        markiert = Image.composite(rot, b, maske)
        nebeneinander = Image.new("RGB", (a.size[0] * 3 + 40, a.size[1]), (40, 40, 40))
        for i, im in enumerate((a, b, markiert)):
            nebeneinander.paste(im, (i * (a.size[0] + 20), 0))
        nebeneinander.save(AUS / ("%s.png" % name))
    return anteil, ""


def main():
    neu = "--neu" in sys.argv[1:]
    streng = "--streng" in sys.argv[1:]
    if neu:
        if (REF / "daten").exists():
            shutil.rmtree(REF / "daten")
        shutil.copytree(WURZEL / "site" / "data", REF / "daten")
    if not (REF / "daten").exists():
        print("Bildvergleich: keine Referenz vorhanden; zuerst mit --neu freigeben.")
        return 1
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="cl-bild-"))
    seite = tmp / "site"
    shutil.copytree(WURZEL / "site", seite)
    shutil.rmtree(seite / "data")
    shutil.copytree(REF / "daten", seite / "data")

    class Still(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Still, directory=str(seite)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    basis = "http://127.0.0.1:%d" % server.server_port
    fehler, gemessen = [], []
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch()
            u = umgebung(browser)
            datei_u = REF / "umgebung.txt"
            if not neu and datei_u.exists() and datei_u.read_text(encoding="utf-8").strip() != u:
                print("Bildvergleich übersprungen: andere Umgebung (%s, Referenz: %s)." % (u, datei_u.read_text(encoding="utf-8").strip()))
                browser.close()
                return 1 if streng else 0
            zeit = feste_zeit()
            for name, pfad, breite, hoehe, vorb, aus in ANSICHTEN:
                ziel = REF / ("%s.webp" % name)
                try:
                    bild = aufnehmen(browser, basis, name, pfad, breite, hoehe, vorb, aus, zeit)
                except Exception as e:
                    fehler.append("%s: nicht aufgenommen: %s" % (name, str(e).splitlines()[0][:160]))
                    continue
                if neu:  # verlustfrei als WebP, damit das Repo klein bleibt
                    Image.open(io.BytesIO(bild)).convert("RGB").save(ziel, "WEBP", lossless=True, method=6)
                    continue
                if not ziel.exists():
                    fehler.append("%s: keine Referenz" % name)
                    continue
                probe = tmp / ("%s.png" % name)
                probe.write_bytes(bild)
                anteil, grund = vergleiche(ziel, probe, name)
                gemessen.append((name, anteil))
                if grund or anteil > SCHWELLE_ANTEIL:
                    fehler.append("%s: %s" % (name, grund or "%.2f %% der Pixel verändert" % (anteil * 100)))
            if neu:
                datei_u.write_text(u + "\n", encoding="utf-8")
            browser.close()
    finally:
        server.shutdown()
        shutil.rmtree(tmp, ignore_errors=True)
    if neu:
        print("Bildvergleich: %d Ansichten als Referenz freigegeben (%s)." % (len(ANSICHTEN), REF))
        return 0
    print("Bildvergleich: %d Ansichten, %d abweichend (größte Abweichung %.3f %%)." % (len(gemessen), len(fehler), max([a for _, a in gemessen] or [0]) * 100))
    for f in fehler:
        print("  ABWEICHUNG", f)
    if fehler:
        print("  Bilder (Referenz | jetzt | Abweichung rot): %s" % AUS)
    return 1 if fehler else 0


if __name__ == "__main__":
    sys.exit(main())
