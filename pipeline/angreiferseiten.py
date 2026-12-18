"""Angreifersicht als feste Seiten (/angreifersicht/, /en/attacker-view/) und als Block für die Startseite.

Fertiges HTML ohne Skript aus site/data/lage.json (Abschnitt angreifersicht). Hier wird nichts gerechnet: Die Zahlen stammen aus
pipeline/angreifersicht.py, die Sätze folgen festen Vorlagen. Keine Namen von Angreifergruppen, keine Anleitungen, keine Exploit-Links.
"""
import html

import berichtseiten as bs

KURZ = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")
PFAD = {"de": "/angreifersicht/", "en": "/en/attacker-view/"}

T = {
    "de": {
        "titel": "Angreifersicht: so denkt der Gegner · Cyberlage",
        "beschr": "Wie schnell, wo und womit greifen Angreifer gerade an? Sechs Kennzahlen aus offenen Daten (CISA KEV, CISA SSVC, CVE), täglich neu, mit Regeln und Grenzen. Für Verteidiger.",
        "h1": "Angreifersicht: so denkt der Gegner",
        "frage": "Wie schnell, wo und womit greifen Angreifer gerade an, und was heißt das für deine Verteidigung?",
        "intro": "Stand %s. Grundlage sind die %d Lücken, die in den letzten 365 Tagen (%s bis %s) neu in den CISA-Katalog nachweislich ausgenutzter Schwachstellen (KEV) kamen; Vergleich mit demselben Zeitraum ein Jahr früher (%d Lücken).",
        "zweck": "Die Angreifersicht dient der Verteidigung. Sie nennt keine Gruppen, gibt keine Anleitung und verlinkt keine Exploits: Sie zählt nur, was offene Daten über das Vorgehen verraten. Sie ist kein Teil des Dreier-Pegels.",
        "gegner": "So denkt der Gegner:", "tun": "Was du tust:", "vorjahr": "Vorjahr", "pp": "Pp.", "keine": "noch keine Aussage (zu wenige Einträge)",
        "mind": "mind.", "von": "von", "grundlage": "Grundlage", "quelle": "Quelle",
        "grenzen_h": "Grenzen der Zahlen",
        "grenzen": [
            "Das KEV-Datum ist der Tag, an dem die CISA eine Ausnutzung als belegt aufnimmt, nicht der Tag des ersten Angriffs. Verglichen wird mit dem Veröffentlichungsdatum des CVE-Eintrags; Hersteller-Hinweise erscheinen manchmal früher.",
            "Der KEV ist eine Auswahl der US-Behörde CISA, keine Vollerhebung aller Angriffe. Lücken in Web-Baukästen wie WordPress sind kaum vertreten (8 von 1.825 Einträgen, Stand 10.12.2026).",
            "Die SSVC-Werte sind Einschätzungen der CISA. Gespeichert wird je Lücke die erste erfasste Einschätzung; für Lücken vor dem 11.12.2026 gilt die Einschätzung von diesem Tag.",
            "CWE-Angaben sind oft grob und stammen von verschiedenen Stellen. Deshalb werden Klassen gezählt, nicht einzelne Kennungen.",
            "Die Bereiche sind eine Zuordnung nach Hersteller- und Produktnamen, keine Aussage darüber, was bei dir im Einsatz ist.",
            "Länderbezogene Zahlen gibt es in diesen Quellen nicht. Die Angreifersicht gilt weltweit.",
        ],
        "quellen": "Quellen: CISA KEV (CC0 1.0), CISA Vulnrichment (CC0 1.0), CVE-Liste (Veröffentlichungsdatum).",
        "ransom": "Davon mit bekannter Nutzung durch Ransomware: %s (%d %s %d), Vorjahr %s.",
        "regeln": "Regeln und Formeln: RULES.md, Abschnitt Angreifersicht. Daten: data/lage.json.",
        "nav": (("/#patches", "Zuerst patchen (Blue Team)"), ("/", "Dreier-Pegel heute"), ("/RULES.md", "Regeln")),
        "andere": "English", "projekt": "Ein privates Projekt von Dreier Labs, keine amtliche Stelle. Feste Regeln, keine Vorhersage.",
        "block_intro": "Wie schnell, wo und womit Angreifer gerade vorgehen, gezählt aus offenen Daten der letzten 365 Tage. Für Verteidiger, ohne Namen und ohne Anleitung. Kein Teil des Dreier-Pegels.",
        "block_mehr": "Alle sechs Kennzahlen, Regeln und Grenzen",
    },
    "en": {
        "titel": "Attacker view: how the opponent thinks · Cyberlage",
        "beschr": "How fast, where and with what are attackers striking right now? Six measures from open data (CISA KEV, CISA SSVC, CVE), updated daily, with rules and limits. For defenders.",
        "h1": "Attacker view: how the opponent thinks",
        "frage": "How fast, where and with what are attackers striking right now, and what does that mean for your defence?",
        "intro": "As of %s. Based on the %d flaws newly added in the last 365 days (%s to %s) to the CISA catalogue of known exploited vulnerabilities (KEV); compared with the same period one year earlier (%d flaws).",
        "zweck": "The attacker view serves defence. It names no groups, gives no instructions and links no exploits: it only counts what open data reveals about how attackers operate. It is not part of the Dreier Gauge.",
        "gegner": "How the opponent thinks:", "tun": "What you do:", "vorjahr": "Year before", "pp": "pts", "keine": "no statement yet (too few entries)",
        "mind": "at least", "von": "of", "grundlage": "Basis", "quelle": "Source",
        "grenzen_h": "Limits of these numbers",
        "grenzen": [
            "The KEV date is the day CISA adds proven exploitation, not the day of the first attack. It is compared with the publication date of the CVE record; vendor advisories sometimes appear earlier.",
            "The KEV is a selection by the US agency CISA, not a census of all attacks. Flaws in website builders such as WordPress are barely represented (8 of 1,825 entries, as of 10 Dec 2026).",
            "SSVC values are CISA assessments. For each flaw the first recorded assessment is stored; for flaws before 11 Dec 2026 the assessment of that day applies.",
            "CWE entries are often coarse and come from different bodies. That is why classes are counted, not single identifiers.",
            "The areas are assigned by vendor and product name, not a statement about what you run.",
            "These sources have no per-country figures. The attacker view is worldwide.",
        ],
        "quellen": "Sources: CISA KEV (CC0 1.0), CISA Vulnrichment (CC0 1.0), CVE List (publication date).",
        "ransom": "Known use by ransomware among these flaws: %s (%d %s %d), year before %s.",
        "regeln": "Rules and formulas: RULES.md, section Angreifersicht (attacker view). Data: data/lage.json.",
        "nav": (("/en/#patches", "Patch first (Blue Team)"), ("/en/", "Dreier Gauge today"), ("/RULES.md", "Rules")),
        "andere": "Deutsch", "projekt": "A private project by Dreier Labs, not an official body. Fixed rules, no forecast.",
        "block_intro": "How fast, where and with what attackers are operating right now, counted from open data of the last 365 days. For defenders, without names and without instructions. Not part of the Dreier Gauge.",
        "block_mehr": "All six measures, rules and limits",
    },
}

# Feste Texte je Kennzahl: Kennung, Überschrift, Satz zur Zahl, Gegner-Satz, Tun-Satz, Link, Grundlage
K = {
    "vorsprung": {
        "de": ("VORSPRUNG", "der angegriffenen Lücken standen spätestens am Tag, an dem ihre CVE veröffentlicht wurde, als ausgenutzt im KEV.",
               "Angreifer warten nicht auf den Patch Day. Binnen 7 Tagen nach Veröffentlichung der CVE standen %s der Lücken im KEV, binnen 30 Tagen %s.",
               "Nicht auf den nächsten Patch-Termin warten: Bei Systemen, die aus dem Internet erreichbar sind, zuerst den Zugang einschränken, dann patchen.",
               ("/#patches", "Zuerst patchen (Blue Team)"),
               "Tage zwischen Veröffentlichung des CVE-Eintrags (CVE-Liste) und Aufnahme in den CISA-KEV, %d Lücken mit Datum. Das KEV-Datum liegt nach dem ersten belegten Angriff; ein Hersteller-Hinweis kann aber vor dem CVE-Eintrag erscheinen."),
        "en": ("HEAD START", "of attacked flaws were in the KEV as exploited no later than the day their CVE was published.",
               "Attackers do not wait for patch day. Within 7 days of CVE publication %s of the flaws were in the KEV, within 30 days %s.",
               "Do not wait for the next patch date: for systems reachable from the internet, restrict access first, then patch.",
               ("/en/#patches", "Patch first (Blue Team)"),
               "Days between publication of the CVE record (CVE List) and addition to the CISA KEV, %d flaws with a date. The KEV date comes after the first proven attack; a vendor advisory may, however, appear before the CVE record."),
    },
    "massen": {
        "de": ("MASSENTAUGLICH", "der angegriffenen Lücken gelten bei der CISA als automatisierbar: Aufklärung, Ausnutzung und alles dazwischen lassen sich zuverlässig automatisieren.",
               "Was sich automatisieren lässt, kann breit statt gezielt angegriffen werden: Angreifer können das ganze Internet absuchen. %s sind automatisierbar und geben zugleich die volle Kontrolle über die betroffene Software.",
               "Wissen, welche eigenen Systeme aus dem Internet erreichbar sind, und diese zuerst schützen. Wer erreichbar und verwundbar ist, kann ohne Zutun gefunden werden.",
               ("/#patches", "Zuerst patchen (Blue Team)"),
               "CISA-Einschätzung SSVC „Automatable“ (Schritte 1 bis 4 der Angriffskette zuverlässig automatisierbar) und „Technical Impact“ (total = volle Kontrolle über die Software oder Offenlegung aller Daten des Systems), Quelle Vulnrichment, %d Lücken mit Einschätzung."),
        "en": ("MASS-SCALE", "of attacked flaws are rated automatable by CISA: reconnaissance through exploitation can be reliably automated.",
               "What can be automated can be attacked broadly instead of selectively: attackers can search the whole internet. %s are automatable and also give full control of the affected software.",
               "Know which of your systems are reachable from the internet and protect them first. Whoever is reachable and vulnerable can be found without lifting a finger.",
               ("/en/#patches", "Patch first (Blue Team)"),
               "CISA SSVC assessment “Automatable” (kill chain steps 1 to 4 reliably automatable) and “Technical Impact” (total = full control of the software or disclosure of all information on the system), source Vulnrichment, %d flaws with an assessment."),
    },
    "einfallstor": {
        "de": ("EINFALLSTOR", "der angegriffenen Lücken fallen in die Bereiche Netzwerk, Randgeräte und Industrie sowie Fernwartung, Verwaltung und Dateitransfer.",
               "Firewalls, VPN-Zugänge und Fernwartung stehen oft direkt im Internet, und auf solchen Geräten fehlt meist ein Virenschutz oder EDR. Am häufigsten: %s.",
               "Die Patch-Liste nach deinem Bereich filtern und Randgeräte nicht erst am Patch Day aktualisieren.",
               ("/#patches", "Patches nach Bereich"),
               "Zuordnung nach Hersteller und Produkt über feste Suchmuster (config/bereiche.json), %d Lücken."),
        "en": ("ENTRY POINT", "of attacked flaws fall into the areas network, edge devices and industrial plus remote management and file transfer.",
               "Firewalls, VPN gateways and remote management often face the internet directly, and such devices usually lack antivirus or EDR. Most frequent: %s.",
               "Filter the patch list by your area and do not wait for patch day to update edge devices.",
               ("/en/#patches", "Patches by area"),
               "Assigned by vendor and product using fixed patterns (config/bereiche.json), %d flaws."),
    },
    "schwaeche": {
        "de": ("ART DER SCHWÄCHE", "%s: die häufigste Art der Schwäche unter den angegriffenen Lücken.",
               "Danach folgen %s.",
               None, ("/#patches", "Zuerst patchen (Blue Team)"),
               "CWE-Angaben der CISA im KEV, in Klassen gezählt (config/angreifersicht.json), %d Lücken mit Angabe, %d ohne."),
        "en": ("TYPE OF WEAKNESS", "%s: the most common type of weakness among attacked flaws.",
               "Followed by %s.",
               None, ("/en/#patches", "Patch first (Blue Team)"),
               "CWE entries by CISA in the KEV, counted in classes (config/angreifersicht.json), %d flaws with an entry, %d without."),
    },
    "altlasten": {
        "de": ("ALTLASTEN", "der neu in den KEV aufgenommenen Lücken waren bei der Aufnahme älter als zwei Jahre.",
               "Alte Lücken bleiben nützlich, solange Systeme ungepatcht weiterlaufen. Älter als ein Jahr: %s.",
               "Systeme ohne Sicherheitsupdates ersetzen oder abschotten, alte Patch-Rückstände nicht liegen lassen.",
               ("/#lebenszyklen", "Lebenszyklen: Support-Ende"),
               "Alter der CVE bei Aufnahme in den KEV, %d Lücken mit Datum."),
        "en": ("LEGACY", "of flaws newly added to the KEV were more than two years old when added.",
               "Old flaws stay useful as long as systems keep running unpatched. Older than one year: %s.",
               "Replace or isolate systems without security updates, do not leave old patch backlogs lying around.",
               ("/en/#lebenszyklen", "Life cycles: end of support"),
               "Age of the CVE when added to the KEV, %d flaws with a date."),
    },
    "wiederkehr": {
        "de": ("WIEDERKEHRENDE ZIELE", "der angegriffenen Lücken betreffen ein Produkt, das schon in den zwei Jahren davor im KEV stand.",
               "Neue Einträge häufen sich bei denselben Produkten; verbreitete Produkte stehen allerdings auch deshalb öfter im KEV, weil sie verbreitet sind. Nach Hersteller gezählt sind es %s.",
               "Wer ein Produkt betreibt, das schon im KEV stand, sollte mit der nächsten Lücke rechnen: Patch-Wege bereithalten und den Austausch einplanen.",
               ("/#patches", "Patches nach Bereich"),
               "Hersteller und Produkt in der Schreibweise des KEV, Rückblick 730 Tage vor jeder Aufnahme, %d Lücken. Der KEV benennt Produkte nicht einheitlich (etwa „Windows“ und „Win32k“), der Wert ist deshalb eher zu niedrig."),
        "en": ("REPEAT TARGETS", "of attacked flaws concern a product that was already in the KEV in the two years before.",
               "New entries cluster on the same products; widely used products also appear more often simply because they are widely used. Counted by vendor it is %s.",
               "If you run a product that was already in the KEV, expect the next flaw: keep patch routes ready and plan for replacement.",
               ("/en/#patches", "Patches by area"),
               "Vendor and product as spelt in the KEV, looking back 730 days before each addition, %d flaws. The KEV does not name products consistently (e.g. “Windows” and “Win32k”), so the value tends to be too low."),
    },
}
REIHE = ("vorsprung", "massen", "einfallstor", "schwaeche", "altlasten", "wiederkehr")
BLOCK = ("vorsprung", "massen", "einfallstor")


def _e(t):
    return html.escape(str(t), quote=True)


def _p(v, sp):
    s = "%.1f" % v
    return (s.replace(".", ",") if sp == "de" else s) + " %"


def _pp(d, sp):
    s = "%.1f" % abs(d)
    s = s.replace(".", ",") if sp == "de" else s
    return ("+" if d > 0 else "−" if d < 0 else "±") + s + " " + T[sp]["pp"]


def _datum(iso, sp):
    j, m, d = int(iso[:4]), int(iso[5:7]), int(iso[8:10])
    return "%02d.%02d.%d" % (d, m, j) if sp == "de" else "%d %s %d" % (d, KURZ[m - 1], j)


def _vergleich(jetzt, vor, sp):
    if jetzt.get("wert") is None or (vor or {}).get("wert") is None:
        return ""
    return '<p class="aw-vgl mono dim">%s: %s (%s)</p>' % (_e(T[sp]["vorjahr"]), _e(_p(vor["wert"], sp)), _e(_pp(jetzt["wert"] - vor["wert"], sp)))


def _balken(teile, sp):
    """Waagrechte Balken: [(Name, Anteil in %, Zahl)]."""
    z = ['<ul class="aw-bal">']
    for name, anteil, zahl in teile:
        z.append('<li><span class="aw-bn">%s</span><span class="aw-bb"><span style="width:%.1f%%"></span></span><span class="aw-bz mono">%s</span></li>'
                 % (_e(name), max(0.0, min(100.0, anteil)), _e("%d · %s" % (zahl, _p(anteil, sp)))))
    z.append("</ul>")
    return "".join(z)


def _rennen(j, sp):
    """K1 als Strecke: Tag 0, 1 Tag, 2–7, 8–30, später (Anteile der Lücken mit Datum)."""
    n = j["n"]
    teile = [("Tag 0" if sp == "de" else "day 0", j["tag0"]), ("1 Tag" if sp == "de" else "1 day", j["bis1"] - j["tag0"]),
             ("2–7 Tage" if sp == "de" else "2–7 days", j["bis7"] - j["bis1"]), ("8–30 Tage" if sp == "de" else "8–30 days", j["bis30"] - j["bis7"]),
             ("später" if sp == "de" else "later", n - j["bis30"])]
    return _balken([(name, 100.0 * z / n, z) for name, z in teile], sp)


def _inhalt(key, a, sp):
    """Zahl, Satz, Gegner, Tun und Grundlage einer Kennzahl; None, wenn keine Aussage möglich ist."""
    kz = a["kennzahlen"][key]
    j, vor = kz["jetzt"], kz["vorjahr"]
    kenn, satz, gegner, tun, link, grund = K[key][sp]
    if j.get("wert") is None:
        return {"kenn": kenn, "gross": T[sp]["keine"], "satz": "", "vgl": "", "bild": "", "gegner": "", "tun": "", "link": link, "grund": ""}
    gross, bild = _p(j["wert"], sp), ""
    if key == "vorsprung":
        gegner = gegner % (_p(j["bis7_anteil"], sp), _p(j["bis30_anteil"], sp))
        bild, grund = _rennen(j, sp), grund % j["n"]
    elif key == "massen":
        gegner, grund = gegner % _p(j["auto_total_anteil"], sp), grund % j["n"]
    elif key == "einfallstor":
        oben = j["liste"][0]
        gegner = gegner % ("%s (%s)" % (oben["name_en" if sp == "en" else "name"], _p(oben["anteil"], sp)))
        bild, grund = _balken([(b["name_en" if sp == "en" else "name"], b["anteil"], b["anzahl"]) for b in j["liste"][:6]], sp), grund % j["n"]
    elif key == "schwaeche":
        nm = "name_en" if sp == "en" else "name"
        oben, rest = j["liste"][0], [b for b in j["liste"][1:3]]
        satz = satz % oben[nm]
        gegner = gegner % (" und " if sp == "de" else " and ").join("%s (%s)" % (b[nm], _p(b["anteil"], sp)) for b in rest)
        tun = (a.get("klassen_tun") or {}).get(oben["id"], {}).get(sp, "")
        bild, grund = _balken([(b[nm], b["anteil"], b["anzahl"]) for b in j["liste"]], sp), grund % (j["n"], j.get("ohne", 0))
    elif key == "altlasten":
        gegner, grund = gegner % _p(j["aelter_1j_anteil"], sp), grund % j["n"]
    elif key == "wiederkehr":
        gegner, grund = gegner % _p(j["hersteller_anteil"], sp), grund % j["n"]
    return {"kenn": kenn, "gross": gross, "satz": satz, "vgl": _vergleich(j, vor, sp), "bild": bild, "gegner": gegner, "tun": tun, "link": link, "grund": grund}


def _karte(key, a, sp, kurz=False):
    t, x = T[sp], _inhalt(key, a, sp)
    z = ['<article class="aw-k" id="aw-%s"><p class="aw-kenn mono">%s</p><p class="aw-gross">%s</p>' % (key, _e(x["kenn"]), _e(x["gross"]))]
    if x["satz"]:
        z.append('<p class="aw-satz">%s</p>' % _e(x["satz"]))
    z.append(x["vgl"])
    if kurz:
        z.append("</article>")
        return "".join(z)
    z.append(x["bild"])
    if x["gegner"]:
        z.append('<p class="aw-g"><b>%s</b> %s</p>' % (_e(t["gegner"]), _e(x["gegner"])))
    if x["tun"]:
        z.append('<p class="aw-t"><b>%s</b> %s <a href="%s">%s →</a></p>' % (_e(t["tun"]), _e(x["tun"]), _e(x["link"][0]), _e(x["link"][1])))
    if x["grund"]:
        z.append('<p class="aw-meta mono dim">%s: %s</p>' % (_e(t["grundlage"]), _e(x["grund"])))
    z.append("</article>")
    return "".join(z)


def inhalt(sp, lage, h="h1"):
    """Kern der Angreifersicht: Überschrift, Leitfrage, Einordnung, sechs Kennzahlen, Ransomware-Zeile, Grenzen, Quellen."""
    t, a = T[sp], lage["angreifersicht"]
    fj = a["fenster"]["jetzt"]
    z = ['<%s class="aw-h1">%s</%s>\n<p class="aw-frage">%s</p>\n' % (h, _e(t["h1"]), h, _e(t["frage"])),
         '<p class="dim ln-intro">%s</p>\n' % _e(t["intro"] % (_datum(a["stand"], sp), a["eintraege"]["jetzt"], _datum(fj[0], sp), _datum(fj[1], sp), a["eintraege"]["vorjahr"])),
         '<p class="dim ln-intro">%s</p>\n' % _e(t["zweck"]),
         '<div class="aw-liste">\n']
    z += [_karte(k, a, sp) + "\n" for k in REIHE]
    z.append("</div>\n")
    r = a["kennzahlen"]["ransomware"]
    if r["jetzt"].get("wert") is not None and r["vorjahr"].get("wert") is not None:
        z.append('<p class="dim ln-intro">%s</p>\n' % _e(t["ransom"] % (_p(r["jetzt"]["wert"], sp), r["jetzt"]["anzahl"], t["von"], r["jetzt"]["n"], _p(r["vorjahr"]["wert"], sp))))
    z.append('<h2 class="mono aw-gh">%s</h2>\n<ul class="aw-grenzen dim">%s</ul>\n' % (_e(t["grenzen_h"]), "".join("<li>%s</li>" % _e(g) for g in t["grenzen"])))
    z.append('<p class="dim ln-intro">%s %s</p>\n' % (_e(t["quellen"]), _e(t["regeln"])))
    return "".join(z)


def seite(sp, lage):
    t = T[sp]
    andere = "en" if sp == "de" else "de"
    return (bs._kopf(sp, t["titel"], t["beschr"], PFAD["de"], PFAD["en"]) + '<main class="wrap bs-main aw">' + inhalt(sp, lage)
            + '<p class="bs-nav mono">%s · <a href="%s" hreflang="%s">%s</a></p>\n<p class="mono dim fine">%s</p>\n</main></body></html>\n'
            % (" · ".join('<a href="%s">%s</a>' % (_e(u), _e(n)) for u, n in t["nav"]), PFAD[andere], andere, _e(t["andere"]), _e(t["projekt"])))


def block(lage, sp):
    """Red-Team-Ansicht der Startseite (#rot): derselbe Inhalt wie /angreifersicht/. Leer, wenn es keine Daten gibt."""
    if not lage.get("angreifersicht"):
        return ""
    return inhalt(sp, lage, h="h2")


def schreibe(wurzel, lage):
    """Schreibt beide Seiten; gibt [(pfad_de, pfad_en, lastmod)] für die Sitemap zurück. Ohne Daten nichts."""
    from pathlib import Path
    if not lage.get("angreifersicht"):
        return []
    for sp in ("de", "en"):
        ziel = Path(wurzel) / "site" / PFAD[sp].strip("/")
        ziel.mkdir(parents=True, exist_ok=True)
        (ziel / "index.html").write_text(seite(sp, lage), encoding="utf-8")
    return [(PFAD["de"], PFAD["en"], str(lage["angreifersicht"]["stand"])[:10])]
