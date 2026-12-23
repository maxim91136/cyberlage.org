"""Lagezettel: die Lage des Tages auf einer Seite A4, unter /lagezettel/ und /en/lagezettel/.

Zum Ausdrucken, Weiterleiten oder für die Morgenrunde. Fertiges HTML aus site/data/lage.json; hier wird nichts bewertet:
Pegel, Fazit, Reihenfolge und Fristen stehen genauso auf der Startseite. Was fehlt, bleibt weg."""
from datetime import date, timedelta

import berichtseiten as bs

PATCHES = 5
TERMINE = 4
TERMIN_TAGE = 60
# Farben für weißes Papier, gleiche Stufen wie auf der Seite
FARBEN = {"ruhig": "#1f8a54", "unauffaellig": "#6fae8c", "angespannt": "#c48a10", "hoch": "#c23b2a", "ausserordentlich": "#a8123a"}
WOCHENTAG = ("Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag", "Sonntag")
WOCHENTAG_EN = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday")
T = {
    "de": {"pfad": "/lagezettel/", "titel": "Lagezettel: die Cyberlage von heute auf einer Seite · Cyberlage",
           "beschr": "Die Cyberlage des Tages auf einer Seite A4: Dreier-Pegel, Fazit, was zuerst zu patchen ist und die nächsten Termine. Zum Ausdrucken und Weitergeben, täglich neu.",
           "h1": "Lagezettel", "pegel": "Dreier-Pegel · weltweit", "von": "von 100", "gestern": "%s zum Vortag", "gleich": "unverändert zum Vortag", "verlauf": "Pegel je Tag seit %s, vergrößerter Ausschnitt von %s bis %s",
           "fazit": "Lage", "empf": "Empfehlung", "zuerst": "Zuerst patchen", "th": ("", "Was", "Kennung", "CISA-Frist", "Was tun"), "abgel": "abgelaufen", "ohne": "–",
           "leer": "Heute steht nichts in der Rangliste.", "termine": "Nächste Termine", "ende": "Support-Ende %s", "ende_erw": "Ende erweiterter Support %s", "zahlen": "Neu nachweislich angegriffen (CISA-KEV)",
           "z7": "in 7 Tagen", "z30": "in 30 Tagen", "zr": "davon mit Ransomware", "druck": "Drucken oder als PDF sichern", "teilen": "Link teilen", "kopiert": "Link kopiert",
           "fuss": "Stand %s. Feste Regeln, offene Quellen, keine Vorhersage. Der Zettel kennt das eigene Netz nicht und ersetzt keine Warnung des BSI. Fristen der CISA gelten für US-Bundesbehörden, für alle anderen sind sie ein Anhalt. Quellen und Regeln: cyberlage.org/RULES.md",
           "ein": "Ein privates Projekt von Dreier Labs", "start": "/"},
    "en": {"pfad": "/en/lagezettel/", "titel": "Briefing sheet: today's cyber situation on one page · Cyberlage",
           "beschr": "Today's cyber situation on one A4 page: Dreier Gauge, conclusion, what to patch first and the next dates. To print and pass on, new every day.",
           "h1": "Briefing sheet", "pegel": "Dreier Gauge · worldwide", "von": "out of 100", "gestern": "%s vs. the day before", "gleich": "unchanged from the day before", "verlauf": "Gauge per day since %s, enlarged section from %s to %s",
           "fazit": "Situation", "empf": "Advice", "zuerst": "Patch first", "th": ("", "What", "Identifier", "CISA deadline", "What to do"), "abgel": "passed", "ohne": "–",
           "leer": "Nothing in the ranking today.", "termine": "Next dates", "ende": "End of support %s", "ende_erw": "End of extended support %s", "zahlen": "Newly proven attacked (CISA KEV)",
           "z7": "in 7 days", "z30": "in 30 days", "zr": "of these with ransomware", "druck": "Print or save as PDF", "teilen": "Share link", "kopiert": "Link copied",
           "fuss": "As of %s. Fixed rules, open sources, no forecast. This sheet does not know your network and does not replace official warnings. CISA deadlines apply to US federal agencies, for everyone else they are a guide. Sources and rules: cyberlage.org/RULES.md",
           "ein": "A private project by Dreier Labs", "start": "/en/"},
}
_e = bs._e


def _kurz(text, n):
    text = " ".join(str(text).split())
    return text if len(text) <= n else text[:n].rsplit(" ", 1)[0].rstrip(" ,:;") + " …"


def _n_ter_dienstag(jahr, monat, n):
    erster = date(jahr, monat, 1)
    return erster + timedelta(days=(1 - erster.weekday()) % 7 + 7 * (n - 1))


def termine(lage, heute, sp):
    """[(Datum, Text)]: Patch Days nach den festen Regeln der Hersteller (wie termine.js) und Support-Enden aus lage.json."""
    t, bis, funde = T[sp], heute + timedelta(days=TERMIN_TAGE), []
    for i in range(3):
        j, m = heute.year + (heute.month - 1 + i) // 12, (heute.month - 1 + i) % 12 + 1
        funde.append((_n_ter_dienstag(j, m, 2), "Microsoft Patch Day, Adobe, SAP, Fortinet, Ivanti, Citrix"))
        funde.append((_n_ter_dienstag(j, m, 3), "Oracle Critical Patch Update" if m in (1, 4, 7, 10) else "Oracle Critical Security Patch Update"))
    enden = {}
    for slug, p in (((lage.get("patches") or {}).get("lifecycle") or {}).get("produkte") or {}).items():
        for z in p.get("zyklen") or []:
            if slug == "windows":
                continue  # Editionen dort mit eigenen Regeln, siehe Startseite
            for feld, text in (("eol", t["ende"]), ("erweitert", t["ende_erw"])):
                tag = z.get(feld)
                if isinstance(tag, str) and len(tag) == 10:
                    enden.setdefault((date.fromisoformat(tag), text), {}).setdefault(p["name"], []).append(str(z["zyklus"]))
    for (tag, text), namen in enden.items():
        funde.append((tag, text % ", ".join("%s %s" % (n, " und ".join(v) if sp == "de" else " and ".join(v)) for n, v in namen.items())))
    return sorted(f for f in funde if heute <= f[0] <= bis)[:TERMINE]


def _skala(stufen, wert):
    """Band mit den fünf Stufen und Zeiger, 0 bis 100. Die heutige Stufe ist höher gezeichnet, damit sie auch schwarzweiß auffällt."""
    z, von = [], 0
    for s in stufen:
        bis = min(s["bis"], 100)
        y, hoch = (12, 16) if von <= wert < bis or (bis == 100 and wert >= 100) else (17, 8)
        z.append('<rect x="%g" y="%d" width="%g" height="%d" fill="%s"/>' % (von * 6, y, (bis - von) * 6 - (3 if bis < 100 else 0), hoch, FARBEN.get(s["ampel"], "#999")))
        z.append('<text x="%g" y="42" class="m"%s>%d</text>' % (von * 6, ' text-anchor="middle"' if von else "", von))
        von = bis
    z.append('<text x="600" y="42" class="m" text-anchor="end">100</text>')
    x = min(max(wert, 0), 100) * 6
    z.append('<path d="M%g 11l-7 -10h14z" fill="#111"/><path d="M%g 11v18" stroke="#111" stroke-width="2.5"/>' % (x, x))
    return '<svg viewBox="0 0 600 46" class="lz-skala" aria-hidden="true">%s</svg>' % "".join(z)


def _verlauf(reihe, sp, t, farbe):
    """Linie des gespeicherten Pegels, nur echte Tageswerte."""
    w = [(x["stand"], x["genau"] if isinstance(x.get("genau"), (int, float)) else x["wert"]) for x in reihe if isinstance(x.get("wert"), (int, float))][-90:]
    if len(w) < 2:
        return ""
    lo, hi = min(v for _, v in w) - 2, max(v for _, v in w) + 2
    pkt = [(595 * i / (len(w) - 1), 8 + 62 * (hi - v) / (hi - lo)) for i, (_, v) in enumerate(w)]
    linie = " ".join("%.1f,%.1f" % p for p in pkt)
    return ('<figure class="lz-v"><figcaption>%s</figcaption><svg viewBox="0 0 600 92" aria-hidden="true"><polygon points="0,72 %s 595,72" fill="%s" opacity=".12"/>'
            '<polyline points="%s" fill="none" stroke="%s" stroke-width="2.4" stroke-linejoin="round"/><circle cx="%.1f" cy="%.1f" r="4.5" fill="%s"/>'
            '<text x="0" y="88" class="m">%s: %s</text><text x="600" y="88" class="m" text-anchor="end">%s: %s</text></svg></figure>\n'
            % (_e(t["verlauf"] % (bs._datum(w[0][0], sp), bs._zahl(lo + 2, 1, sp), bs._zahl(hi - 2, 1, sp))), linie, farbe, linie, farbe, pkt[-1][0], pkt[-1][1], farbe,
               _e(bs._datum(w[0][0], sp, True)), bs._zahl(w[0][1], 1, sp), _e(bs._datum(w[-1][0], sp, True)), bs._zahl(w[-1][1], 1, sp)))


def _patchzeile(x, sp, t, heute):
    en = sp == "en"
    cves = x.get("cves") or []
    frist, klasse = t["ohne"], ""
    if x.get("frist"):
        frist = bs._datum(x["frist"], sp)
        if date.fromisoformat(x["frist"]) < heute:
            frist, klasse = "%s (%s)" % (frist, t["abgel"]), ' class="lz-rot"'
    tun = x.get("patch_text_en" if en else "patch_text") or ""
    return ('<tr><td class="lz-r">%d</td><td><b>%s</b><small>%s</small></td><td class="lz-c">%s%s</td><td data-l="%s"%s>%s</td><td data-l="%s">%s</td></tr>\n'
            % (x.get("rang") or 0, _e(_kurz(x.get("titel") or "", 78)), _e(x.get("quelle") or ""), _e(cves[0] if cves else t["ohne"]),
               " +%d" % (len(cves) - 1) if len(cves) > 1 else "", _e(t["th"][3]), klasse, _e(frist), _e(t["th"][4]), _e(_kurz(tun, 60))))


def _delta(pg, reihe, heute, sp, t):
    """Vergleich mit gestern; leer, wenn für gestern oder heute keine Nachkommastelle gespeichert ist."""
    vor = next((x for x in reversed(reihe) if x["stand"] == (heute - timedelta(days=1)).isoformat()), None) or {}
    if not (isinstance(vor.get("genau"), (int, float)) and isinstance(pg.get("genau"), (int, float))):
        return ""
    d = round(pg["genau"] - vor["genau"], 1)
    return t["gestern"] % bs._vz(d, 1, sp) if d else t["gleich"]


def _pegelteil(lage, heute, sp, t):
    pg, st = lage["pegel"], lage["pegel"]["stufe"]
    farbe = FARBEN.get(st["ampel"], "#444")
    wert = pg["genau"] if isinstance(pg.get("genau"), (int, float)) else pg["wert"]
    reihe = (((lage.get("radar") or {}).get("konsens") or {}).get("score") or {}).get("reihe") or []
    return ('<section class="lz-oben"><div class="lz-pegel"><h2>%s</h2><p class="lz-wert" style="color:%s">%s</p><p class="lz-zahl"><b>%s</b> %s</p><p class="lz-delta">%s</p></div>\n<div class="lz-bild">%s%s</div></section>\n'
            % (_e(t["pegel"]), farbe, _e(st["name_en"] if sp == "en" else st["name"]), bs._zahl(wert, 1, sp) if isinstance(wert, float) else wert, _e(t["von"]), _e(_delta(pg, reihe, heute, sp, t)),
               _skala((lage.get("radar_skala") or {}).get("stufen") or [], wert), _verlauf(reihe, sp, t, farbe)))


def _fazit(lage, en, t):
    f, st = lage.get("fazit") or {}, lage["pegel"]["stufe"]
    satz, rat = f.get("stufe_satz_en" if en else "stufe_satz") or st.get("satz_en" if en else "satz"), f.get("hinweis_en" if en else "hinweis")
    zeilen = "".join("<p><b>%s</b> %s</p>" % (_e(t[k]), _e(x)) for k, x in (("fazit", satz), ("empf", rat)) if x)
    return '<section class="lz-fazit">%s</section>\n' % zeilen if zeilen else ""


def seite(sp, lage):
    t, en, k = T[sp], sp == "en", lage.get("kev") or {}
    heute = date.fromisoformat(str(lage["stand"])[:10])
    liste = ((lage.get("patches") or {}).get("prioritaet") or {}).get("liste") or []
    tag = "%s, %s" % ((WOCHENTAG_EN if en else WOCHENTAG)[heute.weekday()], bs._datum(heute.isoformat(), sp))
    z = [bs._kopf(sp, t["titel"], t["beschr"], T["de"]["pfad"], T["en"]["pfad"], '\n<link rel="stylesheet" href="/lagezettel.css"><script src="/lagezettel.js" defer></script>'),
         '<main class="lz-rahmen"><p class="lz-knoepfe"><button type="button" id="lz-druck" class="mono" hidden>%s</button><button type="button" id="lz-teilen" class="mono" data-ok="%s" hidden>%s</button></p>\n'
         % (_e(t["druck"]), _e(t["kopiert"]), _e(t["teilen"])),
         '<article class="lz">\n<header class="lz-kopf"><div><p class="lz-marke">cyberlage.org</p><h1>%s</h1></div><p class="lz-tag">%s</p></header>\n' % (_e(t["h1"]), _e(tag)),
         _pegelteil(lage, heute, sp, t), _fazit(lage, en, t)]
    z.append('<section><h2>%s</h2>\n' % _e(t["zuerst"]))
    if liste:
        z.append('<table><thead><tr>%s</tr></thead><tbody>\n' % "".join("<th>%s</th>" % _e(h) for h in t["th"]))
        z.extend(_patchzeile(x, sp, t, heute) for x in liste[:PATCHES])
        z.append("</tbody></table></section>\n")
    else:
        z.append("<p>%s</p></section>\n" % _e(t["leer"]))
    z.append('<section class="lz-unten"><div><h2>%s</h2><ul>%s</ul></div>\n' % (_e(t["termine"]), "".join(
        '<li><b>%s</b><span>%s</span></li>' % (_e(bs._datum(d.isoformat(), sp, d.year == heute.year)), _e(n)) for d, n in termine(lage, heute, sp))))
    z.append('<div><h2>%s</h2><p class="lz-kev">%s</p></div></section>\n' % (_e(t["zahlen"]), "".join(
        "<span><b>%s</b>%s</span>" % (_e(v), _e(n)) for v, n in ((k.get("neu_7_tage"), t["z7"]), (k.get("neu_30_tage"), t["z30"]), (k.get("ransomware_bekannt_30_tage"), t["zr"])) if v is not None)))
    andere = T["de" if en else "en"]["pfad"]
    z.append('<footer><p>%s</p><p><b>cyberlage.org%s</b><span>%s</span></p></footer>\n</article>\n' % (_e(t["fuss"] % bs._datum(heute.isoformat(), sp)), t["pfad"], _e(t["ein"])))
    z.append('<p class="bs-nav mono"><a href="%s">%s</a> · <a href="%s" hreflang="%s">%s</a></p>\n</main></body></html>\n' % (
        t["start"], "Dreier Gauge today" if en else "Dreier-Pegel heute", andere, "de" if en else "en", "Deutsch" if en else "English"))
    return "".join(z)


def schreibe(wurzel, lage):
    for sp, ziel in (("de", "lagezettel"), ("en", "en/lagezettel")):
        ordner = wurzel / "site" / ziel
        ordner.mkdir(parents=True, exist_ok=True)
        (ordner / "index.html").write_text(seite(sp, lage), encoding="utf-8")
    return [(T["de"]["pfad"], T["en"]["pfad"], str(lage["stand"])[:10])]
