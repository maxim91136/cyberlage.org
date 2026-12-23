"""Zwei feste Einstiegsseiten aus den Patch-Daten: /patchen/ (Was jetzt zuerst patchen?) und /patch-day/ (Rückblick je Monat), je Deutsch und Englisch.

Fertiges HTML ohne Skript aus site/data/lage.json (Abschnitt patches). Hier wird nichts gerechnet oder bewertet:
Reihenfolge, Gründe und Zählungen stammen aus der Pipeline und den Herstellerangaben, jede Zeile verweist auf ihre Quelle."""
import html
import re

import berichtseiten as bs

MONATE_EN = ("January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December")
KURZ = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")
CVE = re.compile(r"CVE-\d{4}-\d{4,}")
ANZAHL_PRIO = 15
ANZAHL_MONATE = 12
# Englische Fassung des Regelsatzes aus fetch_patches.priorisiere (dort nur deutsch)
REGELN_EN = ("Only flaws that have a patch or an advisory to check. Tier 1 in the CISA KEV, 2 reported as exploited by the vendor, 3 EPSS from 10 %, "
             "4 rated critical by the vendor. Within a tier by EPSS, then CVSS, then identifier")
DRING = {"dringend": "dringend", "zeitnah": "zeitnah", "erhoeht": "erhöht", "normal": "normal"}
DRING_EN = {"dringend": "urgent", "zeitnah": "prompt", "erhoeht": "raised", "normal": "normal"}

T = {
    "de": {"p_pfad": "/patchen/", "d_pfad": "/patch-day/", "start": "/", "andere": "English", "heute": "Dreier-Pegel heute", "regeln": "Regeln",
           "p_titel": "Was jetzt zuerst patchen? Die Rangliste von heute · Cyberlage",
           "p_beschr": "Was jetzt zuerst patchen? Die tägliche Rangliste der Lücken, für die ein Patch vorliegt: zuerst nachweislich angegriffene, dann die wahrscheinlich ausgenutzten. Regelbasiert, mit Quelle.",
           "p_h1": "Was jetzt zuerst patchen?",
           "p_intro": ("Die Rangliste vom %s, neu berechnet mit jedem Datenlauf. Sie zeigt nur Lücken, für die ein Patch vorliegt oder im Advisory zu prüfen ist, und stammt aus offenen Quellen der Hersteller und Distributionen.",
                       "Die Regeln: %s",
                       "Die CISA-Frist gilt für US-Bundesbehörden. Für alle anderen ist sie ein guter Anhalt, wie eilig es ist."),
           "stufe": "Stufe", "grund": "Warum", "patch": "Patch", "quelle": "Quelle", "stand": "Meldung vom", "frist": "CISA-Frist", "epss": "EPSS", "weitere": "Insgesamt %d Einträge in der Rangliste, hier die ersten %d. Die ganze Liste mit Filtern steht auf der Startseite unter „Zuerst patchen“.",
           "p_hinweis": "Die Rangliste sagt nicht, was in Ihrer Umgebung läuft. Sie ersetzt keinen Abgleich mit dem eigenen Bestand und ist keine Beratung. Es gibt keine Garantie für Vollständigkeit.",
           "d_titel": "Microsoft Patch Day: Rückblick je Monat · Cyberlage",
           "d_beschr": "Microsoft Patch Day im Rückblick: je Monat Zahl der Lücken, kritische, bereits ausgenutzte und im CISA-KEV gelistete, mit Dringlichkeit und Quelle.",
           "d_h1": "Microsoft Patch Day: Rückblick",
           "d_intro": ("Je Monat die Zählung aus dem Sicherheits-Update-Katalog von Microsoft (Quelle: %s). Chromium-Lücken im Edge und Linux-Paketlücken von Azure Linux sind nicht mitgezählt. Schweregrad und Ausnutzung stammen von Microsoft.",
                       "Die Einschätzung „Dringlichkeit“ folgt festen Regeln aus RULES.md und ist keine Vorhersage."),
           "th": ("Patch Day", "Lücken", "kritisch", "ausgenutzt", "im KEV", "öffentlich bekannt", "Dringlichkeit"), "vorab": "Vorabinfo, noch keine Patches",
           "d_hinweis": "Zählung je CVE, Stand des Abrufs: %s. Spätere Korrekturen von Microsoft können die Zahlen ändern.",
           "d_leer": "Keine Patch-Day-Daten verfügbar.", "zu_p": "Was jetzt zuerst patchen?", "zu_d": "Patch-Day-Rückblick",
           "projekt": "Ein privates Projekt von Dreier Labs, keine amtliche Stelle. Feste Regeln, keine Vorhersage."},
    "en": {"p_pfad": "/en/patchen/", "d_pfad": "/en/patch-day/", "start": "/en/", "andere": "Deutsch", "heute": "Dreier Gauge today", "regeln": "Rules",
           "p_titel": "What to patch first? Today's ranking · Cyberlage",
           "p_beschr": "What to patch first? The daily ranking of flaws that have a patch: proven-attacked ones first, then those likely to be exploited. Rule-based, with sources.",
           "p_h1": "What to patch first?",
           "p_intro": ("The ranking as of %s, recalculated with every data run. It only lists flaws that have a patch or an advisory to check, and comes from open vendor and distribution sources.",
                       "The rules: %s",
                       "The CISA deadline applies to US federal agencies. For everyone else it is a good guide to how urgent it is."),
           "stufe": "Tier", "grund": "Why", "patch": "Patch", "quelle": "Source", "stand": "Advisory of", "frist": "CISA deadline", "epss": "EPSS", "weitere": "%d entries in the ranking in total, the first %d are shown. The full list with filters is on the home page under “Patch first”.",
           "p_hinweis": "The ranking does not know what runs in your environment. It does not replace a check against your own inventory and is not advice. No guarantee of completeness.",
           "d_titel": "Microsoft Patch Day: month-by-month review · Cyberlage",
           "d_beschr": "Microsoft Patch Day in review: per month the number of flaws, critical, already exploited and CISA KEV-listed ones, with urgency and source.",
           "d_h1": "Microsoft Patch Day: review",
           "d_intro": ("Per month the count from Microsoft's security update catalogue (source: %s). Chromium flaws in Edge and Linux package flaws of Azure Linux are not counted. Severity and exploitation come from Microsoft.",
                       "The “urgency” assessment follows fixed rules in RULES.md and is not a forecast."),
           "th": ("Patch Day", "Flaws", "critical", "exploited", "in KEV", "publicly known", "Urgency"), "vorab": "advance notice, no patches yet",
           "d_hinweis": "Counted per CVE, as of the retrieval on %s. Later corrections by Microsoft can change the numbers.",
           "d_leer": "No Patch Day data available.", "zu_p": "What to patch first?", "zu_d": "Patch Day review",
           "projekt": "A private project by Dreier Labs, not an official body. Fixed rules, no forecast."},
}


def _e(t):
    return html.escape(str(t), quote=True)


def _fuss_seite(sp, art):
    """Fuß mit Sprachwechsel auf die jeweils gleiche Seite der anderen Sprache."""
    t = T[sp]
    a = "en" if sp == "de" else "de"
    ziel = T[a]["p_pfad"] if art == "p" else T[a]["d_pfad"]
    return ('<p class="bs-nav mono"><a href="%s">%s</a> · <a href="%s">%s</a> · <a href="%s">%s</a> · <a href="/RULES.md">%s</a> · <a href="%s" hreflang="%s">%s</a></p>\n'
            '<p class="mono dim fine">%s</p>\n</main></body></html>\n'
            % (t["p_pfad"], _e(t["zu_p"]), t["d_pfad"], _e(t["zu_d"]), t["start"], _e(t["heute"]), _e(t["regeln"]), ziel, a, _e(t["andere"]), _e(t["projekt"])))


def _datum(iso, sp):
    j, m, d = int(iso[:4]), int(iso[5:7]), int(iso[8:10])
    return "%02d.%02d.%d" % (d, m, j) if sp == "de" else "%d %s %d" % (d, KURZ[m - 1], j)


def _zahl(n, sp):
    return ("{:,}".format(n) if sp == "en" else "{:,}".format(n).replace(",", ".")) if isinstance(n, int) else n


def _kurz(text, n=110):
    text = " ".join(str(text).split())
    return text if len(text) <= n else text[: n - 1].rstrip() + "…"


def _prio_karte(sp, t, x):
    """Eine Karte der Prioritätenliste."""
    stufe = x.get("stufe_name_en" if sp == "en" else "stufe_name") or x.get("stufe_name") or ""
    grund = x.get("grund_en" if sp == "en" else "grund") or x.get("grund") or ""
    patch = x.get("patch_text_en" if sp == "en" else "patch_text") or x.get("patch_text") or ""
    alle = [str(c) for c in x.get("cves") or []]
    cves = ", ".join('<a href="https://nvd.nist.gov/vuln/detail/%s" target="_blank" rel="noopener">%s</a>' % (c, c) if CVE.fullmatch(c) else _e(c) for c in alle[:6]) + (" …" if len(alle) > 6 else "")
    titel = _kurz(x.get("titel") or ", ".join(alle))
    zeile = patch if patch.lower().startswith(t["patch"].lower()) else "%s: %s" % (t["patch"], patch)  # nicht „Patch: Patch liegt vor“
    meta = ["%s %d: %s" % (t["stufe"], x["stufe"], stufe)]
    if x.get("epss") is not None:
        meta.append("%s %s %%" % (t["epss"], ("%.1f" % (x["epss"] * 100)).replace(".", ",") if sp == "de" else "%.1f" % (x["epss"] * 100)))
    if x.get("cvss_max") is not None:
        meta.append("CVSS %s" % (("%.1f" % x["cvss_max"]).replace(".", ",") if sp == "de" else "%.1f" % x["cvss_max"]))
    if x.get("datum"):
        meta.append("%s %s" % (t["stand"], _datum(x["datum"], sp)))
    if x.get("frist"):
        zeile += ". %s: %s" % (t["frist"], _datum(x["frist"], sp))
    quelle = _e(x.get("quelle") or x.get("betrifft") or "")
    if x.get("link"):
        quelle = '<a href="%s" target="_blank" rel="noopener">%s</a>' % (_e(x["link"]), quelle)
    return ('<article class="ln-k"><h3>%d. %s</h3><p class="ln-text">%s %s<br>%s</p><p class="ln-meta mono dim">%s · %s: %s</p></article>\n'
             % (x.get("rang") or 0, _e(titel), cves + ":" if cves else "", _e(grund), _e(zeile), _e(" · ".join(meta)), _e(t["quelle"]), quelle))


def prio_seite(sp, lage):
    t = T[sp]
    p = (lage.get("patches") or {}).get("prioritaet") or {}
    liste = (p.get("liste") or [])[:ANZAHL_PRIO]
    regeln = p.get("regeln") or ""
    z = [bs._kopf(sp, t["p_titel"], t["p_beschr"], T["de"]["p_pfad"], T["en"]["p_pfad"]),
         '<main class="wrap bs-main"><h1>%s</h1>\n' % _e(t["p_h1"]),
         '<p class="dim ln-intro">%s</p>\n' % _e(t["p_intro"][0] % _datum(p.get("stand") or str(lage["stand"])[:10], sp))]
    if sp == "en":
        regeln = REGELN_EN
    if regeln:
        z.append('<p class="dim ln-intro">%s.</p>\n' % _e(t["p_intro"][1] % regeln.rstrip(".")))
    if any(x.get("frist") for x in liste):
        z.append('<p class="dim ln-intro">%s</p>\n' % _e(t["p_intro"][2]))
    z.append('<div class="ln-liste">\n')
    z.extend(_prio_karte(sp, t, x) for x in liste)
    z.append("</div>\n")
    if p.get("gesamt"):
        z.append('<p class="dim ln-intro">%s</p>\n' % _e(t["weitere"] % (p["gesamt"], len(liste))))
    z.append('<p class="dim ln-intro">%s</p>\n' % _e(t["p_hinweis"]))
    z.append(_fuss_seite(sp, "p"))
    return "".join(z)


def patchday_seite(sp, lage):
    t = T[sp]
    ms = ((lage.get("patches") or {}).get("microsoft") or {})
    meta = ms.get("meta") or {}
    monate = [m for m in (ms.get("monate") or {}).values() if len(str(m.get("erste_veroeffentlichung") or "")) >= 10]
    monate.sort(key=lambda m: m["erste_veroeffentlichung"], reverse=True)
    monate = monate[:ANZAHL_MONATE]
    z = [bs._kopf(sp, t["d_titel"], t["d_beschr"], T["de"]["d_pfad"], T["en"]["d_pfad"]),
         '<main class="wrap bs-main"><h1>%s</h1>\n' % _e(t["d_h1"])]
    quelle = '<a href="%s" target="_blank" rel="noopener">%s</a>' % (_e(meta.get("quelle_url") or "https://msrc.microsoft.com/update-guide"), _e(meta.get("quelle") or "Microsoft Security Response Center"))
    z.append('<p class="dim ln-intro">%s</p>\n<p class="dim ln-intro">%s</p>\n' % (t["d_intro"][0] % quelle, _e(t["d_intro"][1])))
    if not monate:
        z.append('<p class="dim">%s</p>\n' % _e(t["d_leer"]))
    else:
        groesste = max([m["cves"] for m in monate if isinstance(m.get("cves"), int)] or [1]) or 1
        balken = lambda n: '<i class="pd-b" style="width:%d%%"></i>' % round(100 * n / groesste) if isinstance(n, int) else ""  # noqa: E731
        z.append('<div class="bs-tab pd-tab"><table><thead><tr>%s</tr></thead><tbody>\n' % "".join("<th>%s</th>" % _e(h) for h in t["th"]))
        for m in monate:
            d = (m.get("erste_veroeffentlichung") or "")[:10]
            b = m.get("bewertung") or {}
            dring = (DRING_EN if sp == "en" else DRING).get(b.get("dringlichkeit"), b.get("dringlichkeit") or "–")
            if m.get("vorab"):
                dring = t["vorab"]
            kritisch = (m.get("schwere") or {}).get("Critical", "–")
            z.append("<tr><td>%s<small class='pd-d'>%s</small></td><td>%s%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>\n"
                     % (_e(_datum(d, sp)), _e(dring), _zahl(m.get("cves", "–"), sp), balken(m.get("cves")), kritisch, m.get("ausgenutzt", "–"), m.get("im_kev", "–"), m.get("oeffentlich_bekannt", "–"), _e(dring)))
        z.append("</tbody></table></div>\n")
    ab = str(meta.get("abgerufen_am") or lage["stand"])[:10]
    z.append('<p class="dim ln-intro">%s</p>\n' % _e(t["d_hinweis"] % _datum(ab, sp)))
    z.append(_fuss_seite(sp, "d"))
    return "".join(z)


def schreibe(wurzel, lage):
    """Schreibt die vier Seiten; gibt [(pfad_de, pfad_en, lastmod)] für die Sitemap zurück."""
    from pathlib import Path
    wurzel = Path(wurzel)
    stand = str(lage.get("stand"))[:10]
    for sp in ("de", "en"):
        for pfad, fn in ((T[sp]["p_pfad"], prio_seite), (T[sp]["d_pfad"], patchday_seite)):
            ziel = wurzel / "site" / pfad.strip("/")
            ziel.mkdir(parents=True, exist_ok=True)
            (ziel / "index.html").write_text(fn(sp, lage), encoding="utf-8")
    return [(T["de"]["p_pfad"], T["en"]["p_pfad"], stand), (T["de"]["d_pfad"], T["en"]["d_pfad"], stand)]
