#!/usr/bin/env python3
"""Schreibt die wichtigsten Werte als echten Text in site/index.html (Bereich <noscript>),
damit auch Crawler und Filter ohne JavaScript Inhalt sehen. Nur Standardbibliothek."""
import html
import json
import re
import sys
from pathlib import Path

WURZEL = Path(__file__).resolve().parent.parent
NAME = {"niedrig": "niedrig", "erhoeht": "erhöht", "ruhig": "ruhig", "unauffaellig": "unauffällig", "angespannt": "angespannt", "hoch": "hoch", "ausserordentlich": "außergewöhnlich", None: "keine Bewertung"}


def kurzlage(lage):
    """Ein Satz für Maschinen und Vorschauen: Stufe, Score, Zahl der Bausteine."""
    pg = lage.get("pegel") or {}
    if not lage.get("stufe") or not isinstance(pg.get("wert"), int):
        return ""
    return "Dreier-Pegel am %s: %s, %d von 100 (aus %s von %s Bausteinen)." % (".".join(reversed(str(lage["stand"])[:10].split("-"))), NAME.get(lage["stufe"], lage["stufe"]), pg["wert"], pg.get("signale"), pg.get("von"))


def baustein(lage):
    e = lambda t: html.escape(str(t))
    k = lage["kev"]
    fz = lage.get("fazit") or {}
    sig = [x for x in ((lage.get("radar") or {}).get("konsens") or {}).get("signale", []) if isinstance(x.get("ausschlag"), (int, float))]
    zahl = lambda v: ("%.2f" % v).rstrip("0").rstrip(".").replace(".", ",")
    zeilen = [
        f'<p class="panel pad"><b>Die globale Cyberlage, Stand {e(lage["stand"])}, Dreier-Pegel: {e(NAME.get(lage.get("stufe"), "keine Bewertung"))}.</b> '
        f'{e(lage.get("stufe_begruendung") or "")} Neu im CISA-Katalog ausgenutzter Schwachstellen: {e(k["neu_7_tage"])} in 7 Tagen, {e(k["neu_30_tage"])} in 30 Tagen. '
        'Regelbasiert und offen belegt. Ein privates Projekt von Dreier Labs, keine amtliche Stelle.</p>',
    ]
    if fz.get("stufe_satz"):
        zeilen.append(f'<p class="panel pad"><b>Lage:</b> {e(fz["stufe_satz"])} <b>Treiber:</b> {e(fz.get("treiber") or "")} <b>Empfehlung:</b> {e(fz.get("hinweis") or "")}</p>')
    if sig:
        zeilen.append('<p class="panel pad"><b>Bausteine des Dreier-Pegels</b> (Messwert im Verhältnis zur Schwelle, 1,0 = Schwelle erreicht): '
                      + "; ".join("%s %s" % (e(x["name"]), zahl(x["ausschlag"])) for x in sig)
                      + '. Stufen: unter 35 ruhig, 35 bis 49 unauffällig, 50 bis 63 angespannt, 64 bis 79 hoch, ab 80 außergewöhnlich.</p>')
    zeilen.append('<p class="panel pad">Die Zahlen stehen als Rohdaten unter <a href="data/lage.json">data/lage.json</a>, die Regeln unter <a href="RULES.md">RULES.md</a>. Für die Ansicht mit Verlauf und Listen wird JavaScript benötigt.</p>')
    return "".join(zeilen)


def siegel_fuss(en=False):
    """Fuß: das Dreier-360-Siegel. Geprüft wird nur noch zentral bei Dreier Labs (seit 01.12.2026, Entscheidung des Betreibers);
    das Siegelbild liegt als /dl360.svg hier und wird täglich per .github/workflows/dl360.yml abgeglichen."""
    q = lambda t: html.escape(t, quote=True)  # noqa: E731
    de, e_ = "Dreier-360-Siegel ↗", "Dreier 360 Seal ↗"
    return ('<a class="fuss-siegel" id="dl360-marke" href="%s" rel="noopener" data-de="%s" data-en="%s"><img src="/dl360.svg" width="72" height="72" alt="" loading="lazy">'
            '<span class="mono dim">%s</span></a>') % (DL360_EN if en else DL360_DE, q(de), q(e_), q(e_ if en else de))


DL360_DE = "https://dreierlabs.com/audit/#dl360-cyberlage.org"
DL360_EN = "https://dreierlabs.com/en/audit/#dl360-cyberlage.org"


def vorbelegen(s, lage):
    """Startwerte direkt ins HTML, damit vor dem Laden der Daten kein Platzhalter steht. JavaScript überschreibt sie danach."""
    e = lambda t: html.escape(str(t))
    k = lage["kev"]
    if lage.get("stufe"):
        s = re.sub(r'(<div class="stufe mono" id="stufe-wert">)[^<]*(</div>)', lambda m: m.group(1) + e(NAME[lage["stufe"]]) + m.group(2), s, count=1)
        s = re.sub(r'<div class="stufe-text" id="stufe-text"[^>]*>[^<]*</div>', '<div class="stufe-text" id="stufe-text" hidden></div>', s, count=1)
    for kennung, wert in (("k7", k.get("neu_7_tage")), ("k30", k.get("neu_30_tage")), ("kall", k.get("gesamt")), ("kr", k.get("ransomware_bekannt_30_tage"))):
        if isinstance(wert, int):
            s = re.sub(r'(<b id="%s">)[^<]*(</b>)' % kennung, lambda m: m.group(1) + f"{wert:,}".replace(",", ".") + m.group(2), s, count=1)  # noqa: B023 (Lambda läuft sofort in re.sub)
    kurz = kurzlage(lage)
    if kurz:
        fest = " Seismograph der Cyber-Bedrohungslage aus zehn offenen Bausteinen, regelbasiert und nachprüfbar. Ein Werkzeug für alle, die Systeme verteidigen. Ein Projekt von Dreier Labs."
        s = re.sub(r'(<meta name="description" content=")[^"]*(">)', lambda m: m.group(1) + e(kurz + fest) + m.group(2), s, count=1)
        s = re.sub(r'(<meta property="og:description" content=")[^"]*(">)', lambda m: m.group(1) + e(kurz + " Regelbasiert aus offenen Quellen.") + m.group(2), s, count=1)
    s = re.sub(r"<!--kt-start-->.*?<!--kt-end-->", lambda m: "<!--kt-start-->" + e(kurztext(lage)) + "<!--kt-end-->", s, count=1, flags=re.S)
    s = re.sub(r"<!--sg-start-->.*?<!--sg-end-->", lambda m: "<!--sg-start-->" + siegel_fuss() + "<!--sg-end-->", s, count=1, flags=re.S)
    s = angreifer_block(s, lage, "de")
    li = "".join(f"<li>{e(t)}</li>" for t in lage.get("hinweise") or [])
    if li:
        s = re.sub(r'(<ul id="hinweise" class="hinw">).*?(</ul>)', lambda m: m.group(1) + li + m.group(2), s, count=1, flags=re.S)
    return s


BASIS = "https://cyberlage.org"


def angreifer_block(s, lage, sp):
    """Kurzfassung der Angreifersicht in den Abschnitt #angreifer der Startseite (fertiges HTML, ohne Skript)."""
    import angreiferseiten
    return re.sub(r"<!--aw-start-->.*?<!--aw-end-->", lambda m: "<!--aw-start-->" + angreiferseiten.block(lage, sp) + "<!--aw-end-->", s, count=1, flags=re.S)


def kurztext(lage, en=False):
    """Sichtbarer Kurztext unter dem Pegel (derselbe Aufbau wie in app.js): Score, Zahl der Bausteine, neue KEV-Einträge."""
    pg, k = lage.get("pegel") or {}, lage.get("kev") or {}
    if not isinstance(pg.get("wert"), int):
        return ""
    tag = ".".join(reversed(str(lage.get("stand"))[:10].split("-")))
    g = pg.get("genau")  # dieselbe Zahl wie auf der Pegel-Karte: mit Nachkommastelle, sonst die ganze
    zahl = "%.1f" % g if isinstance(g, (int, float)) else str(pg["wert"])
    if en:
        return "Dreier Gauge today: %s, score %s out of 100 (as of %s), from %s of %s components. Newly added to the CISA catalogue of exploited vulnerabilities: %s in 7 days, %s in 30 days." % (
            stufe_en(lage) or "no rating", zahl, tag.replace(".", "/"), pg.get("signale"), pg.get("von"), k.get("neu_7_tage"), k.get("neu_30_tage"))
    return "Dreier-Pegel heute: %s, %s von 100 (Stand %s), aus %s von %s Bausteinen. Neu im CISA-Katalog ausgenutzter Schwachstellen: %s in 7 Tagen, %s in 30 Tagen." % (
        NAME.get(lage.get("stufe"), "keine Bewertung"), zahl.replace(".", ","), tag, pg.get("signale"), pg.get("von"), k.get("neu_7_tage"), k.get("neu_30_tage"))


def stufe_en(lage):
    """Englischer Name der Stufe aus der Skala in lage.json."""
    for x in (lage.get("radar_skala") or {}).get("stufen") or []:
        if x.get("ampel") == lage.get("stufe"):
            return x.get("name_en")
    return None


def titel(lage, en=False):
    """Seitentitel: fest, ohne Tageswert. Suchmaschinen zeigen den Titel oft tagelang; ein Pegelwert dort wäre veraltet und stünde ohne Stand da."""
    return "Cyberlage: cyber threat level today" if en else "Cyberlage: Cyber-Bedrohungslage heute"


def kurzlage_en(lage):
    pg, name = lage.get("pegel") or {}, stufe_en(lage)
    if not name or not isinstance(pg.get("wert"), int):
        return ""
    return "Dreier Gauge on %s: %s, %d out of 100 (from %s of %s components)." % (str(lage["stand"])[:10], name, pg["wert"], pg.get("signale"), pg.get("von"))


def strukturierte_daten(lage, en=False):
    """JSON-LD: die Seite und der offene Datensatz dahinter. Nur Angaben, die auch auf der Seite stehen."""
    url = BASIS + ("/en/" if en else "/")
    wer = {"@type": "Organization", "name": "Dreier Labs", "url": "https://dreierlabs.com/"}
    steve = {"@type": "Person", "@id": "https://dreierlabs.com/#steve", "name": "Steve Dreier", "url": "https://dreierlabs.com/"}
    daten = [{"@context": "https://schema.org", "@type": "WebSite", "name": "Cyberlage", "url": url, "inLanguage": "en" if en else "de", "publisher": wer},
             {"@context": "https://schema.org", "@type": "Dataset", "name": "Dreier Gauge: daily cyber threat level" if en else "Dreier-Pegel: Tagesstand der Cyber-Bedrohungslage",
              "description": ("Daily score from 0 to 100 for the cyber threat level, computed by fixed rules from ten open components (exploited vulnerabilities, advisories, attack activity, external assessments). Rules and sources are published."
                              if en else "Täglicher Score von 0 bis 100 für die Cyber-Bedrohungslage, nach festen Regeln aus zehn offenen Bausteinen berechnet (ausgenutzte Schwachstellen, Warnungen, Angriffsaktivität, externe Einschätzungen). Regeln und Quellen sind veröffentlicht."),
              "url": url, "creator": steve, "isAccessibleForFree": True, "license": BASIS + "/LICENSE", "dateModified": str(lage.get("stand"))[:10],
              "distribution": [{"@type": "DataDownload", "encodingFormat": "application/json", "contentUrl": BASIS + "/data/lage.json"},
                               {"@type": "DataDownload", "encodingFormat": "application/json", "contentUrl": BASIS + "/data/berichte.json"}]}]
    return '<script type="application/ld+json">' + json.dumps(daten, ensure_ascii=False).replace("</", "<\\/") + "</script>"


def kopf(s, lage, en=False):
    """Titel und strukturierte Daten in den Kopf schreiben."""
    e = lambda t: html.escape(str(t))
    s = re.sub(r"<title>[^<]*</title>", lambda m: "<title>" + e(titel(lage, en)) + "</title>", s, count=1)
    return re.sub(r"<!--ld-start-->.*?<!--ld-end-->", lambda m: "<!--ld-start-->" + strukturierte_daten(lage, en) + "<!--ld-end-->", s, count=1, flags=re.S)


def englisch(s, lage):
    """Aus der fertigen deutschen Startseite die englische unter /en/: eigene Adresse, Sprache, Titel, Beschreibung und Kurztext.
    Die übrigen Texte tauscht i18n.js im Browser, die Daten kommen aus derselben lage.json."""
    e = lambda t: html.escape(str(t))
    k, kurz = lage["kev"], kurzlage_en(lage)
    fest = " Seismograph of the cyber threat level from ten open components, rule-based and verifiable. A tool for everyone who defends systems. A project by Dreier Labs."
    for muster, neu in (
            (r'<html lang="de">', '<html lang="en">'),
            (r'(<meta name="description" content=")[^"]*(">)', lambda m: m.group(1) + e((kurz or "") + fest).strip() + m.group(2)),
            (r'(<meta property="og:description" content=")[^"]*(">)', lambda m: m.group(1) + e(((kurz + " ") if kurz else "") + "Rule-based from open sources.") + m.group(2)),
            (r'(<meta property="og:title" content=")[^"]*(">)', lambda m: m.group(1) + "Seismograph of the cyber threat level. Worldwide, rule-based, openly sourced." + m.group(2)),
            (r'(<meta property="og:url" content=")[^"]*(">)', lambda m: m.group(1) + BASIS + "/en/" + m.group(2)),
            (r'(<link rel="canonical" href=")[^"]*(">)', lambda m: m.group(1) + BASIS + "/en/" + m.group(2))):
        s, n = re.subn(muster, neu, s, count=1)
        if n != 1:
            raise ValueError("englische Seite: Muster fehlt: " + muster[:40])
    # Was es nur auf Deutsch gibt (Klasse nur-de), steht in der englischen Seite gar nicht erst drin
    s = re.sub(r'[ \t]*<(h3|h4|p|li|div)\b[^>]*\bclass="[^"]*\bnur-de\b[^"]*"[^>]*>.*?</\1>\n?', "", s, flags=re.S)
    # Was es nur auf Englisch gibt (Klasse nur-en), ist in der deutschen Seite verborgen und wird hier sichtbar; die Aufnahme lädt dann ihre Eckdaten vor
    s = re.sub(r'(<div class="[^"]*\bnur-en\b[^"]*"(?: lang="en")?) hidden>', r"\1>", s)
    s = s.replace('<audio controls preload="none" src="/guide-en.m4a"', '<audio controls preload="metadata" src="/guide-en.m4a"')
    s = s.replace('<a href="/links/"', '<a href="/en/links/"')  # Menüpunkt Links zeigt auf die englische Seite
    s = re.sub(r"<!--sg-start-->.*?<!--sg-end-->", lambda m: "<!--sg-start-->" + siegel_fuss(True) + "<!--sg-end-->", s, count=1, flags=re.S)
    s = angreifer_block(s, lage, "en")
    s = s.replace('<a href="/angreifersicht/"', '<a href="/en/attacker-view/"')
    s = s.replace('<a href="/abgleich/"', '<a href="/en/abgleich/"').replace('<a href="/lagezettel/"', '<a href="/en/lagezettel/"')
    s = s.replace('title="Blue Team: die Sicht der Verteidiger"', 'title="Blue Team: the defenders\' view"').replace('title="Red Team: so denkt der Gegner"', 'title="Red Team: how the opponent thinks"')
    s = s.replace('role="group" aria-label="Ansicht"', 'role="group" aria-label="View"')
    name = stufe_en(lage)
    if name and isinstance((lage.get("pegel") or {}).get("wert"), int):
        s = re.sub(r'(<div class="stufe mono" id="stufe-wert">)[^<]*(</div>)', lambda m: m.group(1) + e(name) + m.group(2), s, count=1)
    s = re.sub(r"<!--kt-start-->.*?<!--kt-end-->", lambda m: "<!--kt-start-->" + e(kurztext(lage, True)) + "<!--kt-end-->", s, count=1, flags=re.S)
    text = ('<p class="panel pad"><b>The global cyber situation, as of %s. %s</b> Newly added to the CISA catalogue of exploited vulnerabilities: %s in 7 days, %s in 30 days. '
            'Rule-based and openly sourced. A private project by Dreier Labs, not an official body. Data: <a href="/data/lage.json">data/lage.json</a>, rules: <a href="/RULES.md">RULES.md</a>. '
            'German version: <a href="/">cyberlage.org</a>.</p>') % (e(str(lage["stand"])[:10]), e(kurz), e(k["neu_7_tage"]), e(k["neu_30_tage"]))
    s = re.sub(r"<!--ssr-start-->.*?<!--ssr-end-->", lambda m: "<!--ssr-start-->" + text + "<!--ssr-end-->", s, count=1, flags=re.S)
    return kopf(s, lage, en=True)


PEGEL_FARBEN = {"ruhig": "#6fe0a0", "unauffaellig": "#a6f0c4", "angespannt": "#e3b341", "hoch": "#ff8a7a", "ausserordentlich": "#ff3b5c"}


def pegel_svg(lage, en=False):
    """Pegel zum Einbetten: kleines Bild mit Stufe, Wert und Stand. Ohne Bewertung steht das im Bild, kein alter Wert."""
    pg = lage.get("pegel") or {}
    st = pg.get("stufe") or {}
    wert, stand = pg.get("wert"), str(lage.get("stand") or "")
    ok = isinstance(wert, (int, float)) and st.get("ampel") in PEGEL_FARBEN and re.fullmatch(r"\d{4}-\d{2}-\d{2}", stand)
    farbe = PEGEL_FARBEN[st["ampel"]] if ok else "#8a99a6"
    if ok:
        j, m, t = stand.split("-")
        tag = ("%d %s %s" % (int(t), ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")[int(m) - 1], j)) if en else "%s.%s.%s" % (t, m, j)
        gross = "%d · %s" % (wert, st["name_en"] if en else st["name"])
        klein = ("as of %s · cyberlage.org" if en else "Stand %s · cyberlage.org") % tag
        titel = ("Dreier Gauge %d of 100, level %s, as of %s" if en else "Dreier-Pegel %d von 100, Stufe %s, Stand %s") % (wert, st["name_en"] if en else st["name"], tag)
    else:
        gross = "no rating" if en else "keine Bewertung"
        klein = "cyberlage.org"
        titel = "Dreier Gauge: no rating available" if en else "Dreier-Pegel: keine Bewertung verfügbar"
    kopf = "Cyber threat level · Dreier Gauge" if en else "Cyber-Bedrohungslage · Dreier-Pegel"
    mono = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="320" height="72" viewBox="0 0 320 72" role="img" aria-labelledby="t">'
            '<title id="t">%s</title>'
            '<rect x=".5" y=".5" width="319" height="71" rx="6" fill="#06090b" stroke="#1d262e"/>'
            '<rect x=".5" y=".5" width="5" height="71" rx="2" fill="%s"/>'
            '<text x="18" y="20" fill="#8a99a6" font-family="%s" font-size="11">%s</text>'
            '<text x="18" y="45" fill="%s" font-family="%s" font-size="22" font-weight="700">%s</text>'
            '<text x="18" y="62" fill="#8a99a6" font-family="%s" font-size="11">%s</text>'
            '</svg>\n') % (html.escape(titel), farbe, mono, html.escape(kopf), farbe, mono, html.escape(gross), mono, html.escape(klein))


def sitemap(lage, berichte=()):
    """Nur die Adressen, die im Index stehen sollen; lastmod für die beiden Startseiten ist der Stand der Daten.
    berichte: [(pfad_de, pfad_en, lastmod oder None)] aus berichtseiten.schreibe."""
    tag = str(lage.get("stand"))[:10]
    zeilen = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
    alt = "".join('<xhtml:link rel="alternate" hreflang="%s" href="%s"/>' % (c, BASIS + u) for c, u in (("de", "/"), ("en", "/en/"), ("x-default", "/")))
    for u in ("/", "/en/"):
        zeilen.append("  <url><loc>%s%s</loc><lastmod>%s</lastmod>%s</url>" % (BASIS, u, tag, alt))
    for u in ("/hinweise", "/impressum"):
        zeilen.append("  <url><loc>%s%s</loc></url>" % (BASIS, u))
    for de, en_, tag_b in berichte:
        alt_b = "".join('<xhtml:link rel="alternate" hreflang="%s" href="%s"/>' % (c, BASIS + u) for c, u in (("de", de), ("en", en_), ("x-default", de)))
        for u in (de, en_):
            zeilen.append("  <url><loc>%s%s</loc>%s%s</url>" % (BASIS, u, "<lastmod>%s</lastmod>" % tag_b if tag_b else "", alt_b))
    return "\n".join(zeilen + ["</urlset>"]) + "\n"


def main():
    try:
        lage = json.loads((WURZEL / "site" / "data" / "lage.json").read_text(encoding="utf-8"))
        text = baustein(lage)
        pfad = WURZEL / "site" / "index.html"
        s = pfad.read_text(encoding="utf-8")
        neu, n = re.subn(r"<!--ssr-start-->.*?<!--ssr-end-->", lambda m: "<!--ssr-start-->" + text + "<!--ssr-end-->", s, flags=re.S)
        if n != 1:
            raise ValueError("Marker fehlen")
        neu = kopf(vorbelegen(neu, lage), lage)
        en = englisch(neu, lage)
    except (OSError, ValueError, KeyError) as err:
        print("FEHLER:", err)
        return 1
    pfad.write_text(neu, encoding="utf-8")
    (WURZEL / "site" / "en").mkdir(exist_ok=True)
    (WURZEL / "site" / "en" / "index.html").write_text(en, encoding="utf-8")  # englische Startseite unter /en/
    import berichtseiten
    try:
        bs = berichtseiten.schreibe(WURZEL / "site", json.loads((WURZEL / "site" / "data" / "berichte.json").read_text(encoding="utf-8")))
    except (OSError, ValueError, KeyError) as err:  # ohne Berichte bleibt die Startseite trotzdem aktuell
        print("Hinweis: Berichtsseiten nicht geschrieben:", err)
        bs = []
    if (WURZEL / "site" / "jahresbericht" / "2026" / "index.html").exists():  # festes Dokument, einmal erzeugt
        bs.append(("/jahresbericht/2026/", "/en/jahresbericht/2026/", None))
    import linkseiten
    try:
        bs += linkseiten.schreibe(WURZEL)  # Linkseite aus data/links.json
    except (OSError, ValueError, KeyError) as err:
        print("Hinweis: Linkseite nicht geschrieben:", err)
    import patchseiten
    try:
        bs += patchseiten.schreibe(WURZEL, lage)  # /patchen/ und /patch-day/
    except (OSError, ValueError, KeyError) as err:
        print("Hinweis: Patchseiten nicht geschrieben:", err)
    import angreiferseiten
    try:
        bs += angreiferseiten.schreibe(WURZEL, lage)  # /angreifersicht/ und /en/attacker-view/
    except (OSError, ValueError, KeyError, TypeError, IndexError) as err:
        print("Hinweis: Angreifersicht nicht geschrieben:", err)
    import lagezettel
    try:
        bs += lagezettel.schreibe(WURZEL, lage)  # /lagezettel/ und /en/lagezettel/
    except (OSError, ValueError, KeyError, TypeError) as err:
        print("Hinweis: Lagezettel nicht geschrieben:", err)
    import abgleich
    try:
        bs += abgleich.schreibe(WURZEL, lage)  # /abgleich/, /en/abgleich/ und site/data/abgleich.json
    except (OSError, ValueError, KeyError, TypeError) as err:
        print("Hinweis: Abgleich nicht geschrieben:", err)
    (WURZEL / "site" / "pegel.svg").write_text(pegel_svg(lage), encoding="utf-8")  # Pegel zum Einbetten
    (WURZEL / "site" / "en" / "pegel.svg").write_text(pegel_svg(lage, en=True), encoding="utf-8")
    (WURZEL / "site" / "sitemap.xml").write_text(sitemap(lage, bs), encoding="utf-8")
    (WURZEL / "site" / "RULES.md").write_text((WURZEL / "RULES.md").read_text(encoding="utf-8"), encoding="utf-8")  # Regeln auch unter cyberlage.org/RULES.md
    (WURZEL / "site" / "data" / "sources.csv").write_text((WURZEL / "data" / "sources.csv").read_text(encoding="utf-8"), encoding="utf-8")  # Quellenliste öffentlich
    (WURZEL / "site" / "LICENSE").write_text((WURZEL / "LICENSE").read_text(encoding="utf-8"), encoding="utf-8")
    print("OK: site/index.html (Text für Crawler)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
