"""Bedienung: jeden Link und jeden Knopf einmal auslösen und prüfen, dass er tut, wofür er da ist.

Gehört zum Klicktest (tests/klicktest.py ruft pruefe_bedienung auf). Anlass: Im Abo-Menü waren
Telegram-Link, Rohdatei und Bild eine Woche lang tot, weil ein Skript den Klick abfing; der Kopfregen
im Matrix-Stil war auf die ganze Seite gestreckt. Beides lag da, tat aber nicht das Richtige.

Regeln:
- Ein Link auf eine Stelle in der Seite (#id) zeigt auf etwas, das es gibt.
- Ein Link, der die Seite verlässt (andere Seite, Datei, fremde Adresse), wird von keinem Skript
  abgefangen. Ausnahme: Bilder, die bewusst im Fenster in der Seite aufgehen; dann muss das Fenster aufgehen.
- Ein Link auf eine eigene Seite oder Datei liefert Status 200.
- Ein Knopf bewirkt etwas (die Seite ändert sich, der Fokus wandert, es wird gescrollt) und löst keinen Skriptfehler aus.
- Eine Zeichenfläche (canvas) wird nicht stark gestreckt oder gestaucht dargestellt.
"""
from urllib.parse import urljoin, urlparse

# Links, die bewusst abgefangen werden und stattdessen das Bildfenster öffnen
FENSTER_LINKS = ".guide-blatt a, #einbett-bild"
# Knöpfe, die eigene Schritte im Klicktest haben (Sprachwahl: pruefe_sprachknopf; sie merkt sich die Sprache und leitet später um)
EIGENE_KNOEPFE = ("sprache",)

VORBEREITEN = """() => {
  window.__klicks = [];
  window.addEventListener('click', e => {           // läuft nach allen Skripten der Seite (Blasenphase am Fenster)
    const a = e.target.closest && e.target.closest('a[href]');
    if (a) { window.__klicks.push(e.defaultPrevented); e.preventDefault(); }   // Navigation selbst unterbinden
  });
  document.querySelectorAll('details').forEach(d => d.open = true);
}"""

LINKS = """(fenster) => [...document.querySelectorAll('a[href]')].map((a, i) => {
  a.setAttribute('data-kt', i);
  const h = a.getAttribute('href') || '';
  const weg = a.closest('[hidden]') !== null;
  return {i, h, text: (a.textContent || '').trim().slice(0, 40), fenster: a.matches(fenster), weg, offen: a.hasAttribute('data-offen')};
})"""

KLICK_LINK = """(i) => {
  const a = document.querySelector('[data-kt="' + i + '"]'); const vor = window.__klicks.length;
  a.dispatchEvent(new MouseEvent('click', {bubbles: true, cancelable: true, view: window}));
  const dlg = document.querySelector('dialog[open]'); const auf = !!dlg; if (dlg) dlg.close();
  return {abgefangen: window.__klicks.length > vor ? window.__klicks[window.__klicks.length - 1] : null, fenster: auf};
}"""

KNOEPFE = """() => [...document.querySelectorAll('button')].map((b, i) => {
  b.setAttribute('data-kb', i);
  return {i, id: b.id || '', text: (b.textContent || b.getAttribute('aria-label') || '').trim().slice(0, 40), aus: b.disabled || b.closest('[hidden]') !== null};
})"""

KLICK_KNOPF = """async (i) => {
  const b = document.querySelector('[data-kb="' + i + '"]'); if (!b) return {fehlt: true};
  let n = 0; const mo = new MutationObserver(m => { n += m.length; });
  mo.observe(document.documentElement, {subtree: true, childList: true, attributes: true, characterData: true});
  const y = scrollY, f = document.activeElement; b.click();
  await new Promise(r => setTimeout(r, 150)); mo.disconnect();
  const dlg = document.querySelector('dialog[open]'); if (dlg) dlg.close();
  return {wirkung: n > 0 || scrollY !== y || document.activeElement !== f};
}"""

LEINWAND = """() => [...document.querySelectorAll('canvas')].filter(c => c.offsetParent || getComputedStyle(c).position === 'fixed').map(c => {
  const r = c.getBoundingClientRect(), d = devicePixelRatio || 1;
  return {k: c.className || c.id || 'canvas', fx: r.width ? c.width / (r.width * d) : 1, fy: r.height ? c.height / (r.height * d) : 1, w: Math.round(r.width), h: Math.round(r.height)};
})"""


def _status(pg, url, cache):
    if url not in cache:
        try:
            st = pg.request.get(url, max_redirects=0).status
            pfad = urlparse(url).path
            if st == 404 and not pfad.endswith("/") and "." not in pfad.rsplit("/", 1)[-1]:
                # Cloudflare liefert /seite als /seite.html aus (html_handling, Standard); der Testserver kann das nicht
                st = pg.request.get(url.replace(pfad, pfad + ".html", 1), max_redirects=0).status
            cache[url] = st
        except Exception as e:  # nicht erreichbar zählt als Befund
            cache[url] = str(e).splitlines()[0][:60]
    return cache[url]


def pruefe_links(pg, url, p, cache):
    pg.goto(url)
    pg.wait_for_timeout(1200)
    pg.evaluate(VORBEREITEN)
    basis = urlparse(url)
    for l in pg.evaluate(LINKS, FENSTER_LINKS):
        h = l["h"]
        if l["weg"] or h in ("", "#") or h.startswith(("javascript:", "mailto:", "tel:")):
            continue
        r = pg.evaluate(KLICK_LINK, l["i"])
        wer = "Link „%s“ (%s)" % (l["text"] or "ohne Text", h)
        if h.startswith("#"):
            p.ok(l["offen"] or pg.evaluate("(id) => !!document.getElementById(id)", h[1:]), "%s: Ziel fehlt" % wer)
            continue
        if l["fenster"]:
            p.ok(r["fenster"], "%s: Bildfenster geht nicht auf" % wer)
        else:
            p.ok(r["abgefangen"] is False, "%s: Klick wird von einem Skript abgefangen" % wer)
        ziel = urlparse(urljoin(url, h))
        if ziel.netloc == basis.netloc:
            st = _status(pg, ziel._replace(fragment="").geturl(), cache)
            p.ok(st == 200, "%s: Status %s" % (wer, st))


def pruefe_knoepfe(pg, url, p):
    pg.goto(url)
    pg.wait_for_timeout(1200)
    pg.evaluate("document.querySelectorAll('details').forEach(d => d.open = true)")
    liste = pg.evaluate(KNOEPFE)
    for k in liste:
        if k["aus"] or k["id"] in EIGENE_KNOEPFE:
            continue
        wer = "Knopf „%s“%s" % (k["text"] or "ohne Text", " (#%s)" % k["id"] if k["id"] else "")
        try:
            r = pg.evaluate(KLICK_KNOPF, k["i"])
        except Exception:  # der Knopf hat die Seite gewechselt (z. B. Sprache): das ist eine Wirkung; zurück und weiter
            pg.goto(url)
            pg.wait_for_timeout(1200)
            pg.evaluate("document.querySelectorAll('details').forEach(d => d.open = true)")
            pg.evaluate(KNOEPFE)
            p.ok(True, wer)
            continue
        if r.get("fehlt"):
            continue
        p.ok(r["wirkung"], "%s bewirkt nichts" % wer)


def pruefe_leinwand(pg, url, p):
    for stufe in (1, 2):
        pg.goto(url)
        pg.evaluate("localStorage.clear()")  # Einstellungen aus dem Knopf-Schritt (Matrix, Sprache) zurücksetzen
        pg.goto(url + "?matrix=%d" % stufe)
        pg.wait_for_timeout(1500)
        for c in pg.evaluate(LEINWAND):
            p.ok(0.5 <= c["fx"] <= 2 and 0.5 <= c["fy"] <= 2,
                 "Matrix %d: Zeichenfläche %s gestreckt (Faktor %.2f × %.2f bei %d × %d px)" % (stufe, c["k"], c["fx"], c["fy"], c["w"], c["h"]))


def pruefe_bedienung(browser, basis, p, breite, hoehe, locale, pfad, cache):
    """Eigener Kontext, weil Knöpfe Einstellungen im Browser speichern (Matrix, Linien, Bereiche)."""
    ctx = browser.new_context(viewport={"width": breite, "height": hoehe}, locale=locale)
    try:
        ctx.grant_permissions(["clipboard-read", "clipboard-write"], origin=basis)
    except Exception:  # nicht jeder Browser kennt die Rechte; dann melden die Kopierknöpfe ihren Fehler selbst
        pass
    pg = ctx.new_page()
    fehler = []
    pg.on("pageerror", lambda e: fehler.append(str(e)[:200]))
    for titel, schritt in (("Links", lambda: pruefe_links(pg, basis + pfad, p, cache)), ("Knöpfe", lambda: pruefe_knoepfe(pg, basis + pfad, p)),
                           ("Zeichenflächen", lambda: pruefe_leinwand(pg, basis + pfad, p))):
        try:
            schritt()
        except Exception as e:
            p.ok(False, "Bedienung %s abgebrochen: %s" % (titel, str(e).splitlines()[0][:200]))
    p.ok(not fehler, "Skriptfehler beim Bedienen: %s" % fehler[:3])
    ctx.close()


def pruefe_unterseiten_links(browser, basis, p, unterseiten, cache):
    ctx = browser.new_context(viewport={"width": 1280, "height": 900})
    pg = ctx.new_page()
    fehler = []
    pg.on("pageerror", lambda e: fehler.append(str(e)[:200]))
    for pfad in unterseiten:
        p.wo = "Unterseite %s" % pfad
        try:
            pruefe_links(pg, basis + pfad, p, cache)
        except Exception as e:
            p.ok(False, "Links abgebrochen: %s" % str(e).splitlines()[0][:200])
    p.wo = "Unterseiten"
    p.ok(not fehler, "Skriptfehler beim Bedienen: %s" % fehler[:3])
    ctx.close()
