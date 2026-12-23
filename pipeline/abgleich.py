"""Abgleich mit der eigenen Produktliste: Seite /abgleich/ (und /en/abgleich/) samt Datendatei site/data/abgleich.json.

Die Liste der Besucher bleibt im Browser: abgleich.js lädt nur diese Datei und vergleicht Namen. Hier entsteht die Datei
aus dem CISA-KEV, der Rangliste und den Support-Enden aus lage.json. Regeln: RULES.md, Abschnitt Abgleich."""
import json
from datetime import date, timedelta

import berichtseiten as bs

NEUESTE = 3
T = {
    "de": {"pfad": "/abgleich/", "titel": "Was davon betrifft mich? Eigene Produkte mit dem CISA-KEV abgleichen · Cyberlage",
           "beschr": "Eigene Produktliste einfügen und sofort sehen, was davon nachweislich angegriffen wird, was diese Woche zuerst zu patchen ist und wo der Support endet. Der Abgleich läuft im Browser, nichts wird gesendet.",
           "h1": "Was davon betrifft mich?", "intro": "Produktliste einfügen, ein Produkt je Zeile. Tabellen aus Excel gehen auch. Die Seite zeigt, was davon im CISA-Katalog nachweislich angegriffener Lücken steht und wo der Support endet.",
           "label": "Deine Produkte", "platz": "Windows Server 2019\nFortiOS 7.4\n…", "los": "Abgleichen", "bsp": "Beispiel", "leeren": "Leeren",
           "privat": "Die Liste bleibt in diesem Browserfenster. Sie wird nicht gesendet und nicht gespeichert; beim Schließen ist sie weg.",
           "noscript": "Der Abgleich braucht JavaScript, weil er nur in deinem Browser läuft.",
           "g_h": "Was der Abgleich kann und was nicht",
           "g": ("Verglichen werden Namen, keine Versionen. Ein Treffer heißt: Für dieses Produkt gab es schon Angriffe. Ob deine Version betroffen ist, steht in der Meldung des Herstellers.",
                 "„Nicht gefunden“ ist keine Entwarnung. Der Katalog enthält nur Lücken, deren Ausnutzung die CISA belegt hat, und schreibt manche Namen anders.",
                 "Support-Enden kommen von endoflife.date und nur für die Systeme, die auch unter Lebenszyklen stehen. Dafür muss die Version in der Zeile stehen."),
           "quelle": "Quellen: CISA KEV (CC0 1.0), endoflife.date. Regeln: ", "heute": "Dreier-Pegel heute", "zu": "Was jetzt zuerst patchen?", "start": "/", "patch": "/patchen/", "andere": "English", "projekt": "Ein privates Projekt von Dreier Labs, keine amtliche Stelle."},
    "en": {"pfad": "/en/abgleich/", "titel": "Does this affect me? Check your products against the CISA KEV · Cyberlage",
           "beschr": "Paste your product list and see at once what is proven to be attacked, what to patch first this week and where support ends. The check runs in your browser, nothing is sent.",
           "h1": "Does this affect me?", "intro": "Paste your product list, one product per line. Spreadsheet rows work too. The page shows which of them are in the CISA catalogue of proven attacked flaws and where support ends.",
           "label": "Your products", "platz": "Windows Server 2019\nFortiOS 7.4\n…", "los": "Check", "bsp": "Example", "leeren": "Clear",
           "privat": "The list stays in this browser window. It is not sent and not stored; it is gone when you close the page.",
           "noscript": "The check needs JavaScript because it runs only in your browser.",
           "g_h": "What this check can and cannot do",
           "g": ("Names are compared, not versions. A match means: this product has been attacked before. Whether your version is affected is stated in the vendor's advisory.",
                 "“Not found” is not an all-clear. The catalogue only holds flaws whose exploitation CISA has confirmed, and it spells some names differently.",
                 "End-of-support dates come from endoflife.date and only for the systems also listed under lifecycles. The version has to be in the line."),
           "quelle": "Sources: CISA KEV (CC0 1.0), endoflife.date. Rules: ", "heute": "Dreier Gauge today", "zu": "What to patch first?", "start": "/en/", "patch": "/en/patchen/", "andere": "Deutsch", "projekt": "A private project by Dreier Labs, not an official body."},
}
_e = bs._e


def daten(kev, lage):
    """Kompakte Vergleichsdatei: je Hersteller und Produkt Zahl der KEV-Einträge, neueste Lücken und Platz in der Rangliste; dazu die Support-Enden."""
    heute = date.fromisoformat(str(lage["stand"])[:10])
    grenze = (heute - timedelta(days=30)).isoformat()
    patches = lage.get("patches") or {}
    rang = {}
    for x in (patches.get("prioritaet") or {}).get("liste") or []:
        for c in x.get("cves") or []:
            rang.setdefault(c, x["rang"])
    gruppen = {}
    for e in kev.get("eintraege") or []:
        gruppen.setdefault((e["hersteller"], e["produkt"]), []).append(e)
    produkte = []
    for (h, p), liste in sorted(gruppen.items()):
        liste.sort(key=lambda e: (e["hinzugefuegt"], e["cve"]), reverse=True)
        eintrag = {"h": h, "p": p, "n": len(liste), "neu": sum(e["hinzugefuegt"] > grenze for e in liste), "rw": sum(bool(e.get("ransomware_bekannt")) for e in liste),
                   "cves": [[e["cve"], e["hinzugefuegt"], e.get("frist")] for e in liste[:NEUESTE]]}
        plaetze = sorted((rang[e["cve"]], e["cve"]) for e in liste if e["cve"] in rang)
        if plaetze:
            eintrag["rang"] = list(plaetze[0])
        produkte.append(eintrag)
    enden = [{"id": slug, "name": p["name"], "z": [[z["zyklus"], z.get("eol"), z.get("erweitert")] for z in p.get("zyklen") or [] if z.get("eol") and isinstance(z["eol"], str)]}
             for slug, p in sorted(((patches.get("lifecycle") or {}).get("produkte") or {}).items())]
    return {"stand": heute.isoformat(), "gesamt": len(kev.get("eintraege") or []), "produkte": produkte, "enden": enden}


def seite(sp):
    t, a = T[sp], T["en" if sp == "de" else "de"]
    z = [bs._kopf(sp, t["titel"], t["beschr"], T["de"]["pfad"], T["en"]["pfad"], '\n<link rel="stylesheet" href="/abgleich.css"><script src="/abgleich.js" defer></script>'),
         '<main class="wrap bs-main ag"><h1>%s</h1>\n<p class="ag-intro">%s</p>\n<div class="ag-raster">\n' % (_e(t["h1"]), _e(t["intro"])),
         '<form class="ag-form" id="ag-form"><label for="ag-text">%s</label>\n<textarea id="ag-text" rows="13" spellcheck="false" autocomplete="off" autocapitalize="off" placeholder="%s"></textarea>\n'
         % (_e(t["label"]), _e(t["platz"]).replace("\n", "&#10;")),
         '<p class="ag-kn"><button type="submit" class="mono ag-los">%s</button><button type="button" class="mono" id="ag-bsp">%s</button><button type="button" class="mono" id="ag-leer">%s</button></p>\n<p class="fine dim">%s</p>\n<noscript><p>%s</p></noscript></form>\n'
         % (_e(t["los"]), _e(t["bsp"]), _e(t["leeren"]), _e(t["privat"]), _e(t["noscript"])),
         '<section class="ag-aus" id="ag-aus" aria-live="polite"></section>\n</div>\n',
         '<h2 class="mono">%s</h2>\n<ul class="ag-g">%s</ul>\n<p class="fine dim">%s<a href="/RULES.md">RULES.md</a>.</p>\n' % (_e(t["g_h"]), "".join("<li>%s</li>" % _e(x) for x in t["g"]), _e(t["quelle"])),
         '<p class="bs-nav mono"><a href="%s">%s</a> · <a href="%s">%s</a> · <a href="%s" hreflang="%s">%s</a></p>\n<p class="mono dim fine">%s</p>\n</main></body></html>\n'
         % (t["patch"], _e(t["zu"]), t["start"], _e(t["heute"]), a["pfad"], "en" if sp == "de" else "de", _e(t["andere"]), _e(t["projekt"]))]
    return "".join(z)


def schreibe(wurzel, lage):
    kev = json.loads((wurzel / "data" / "kev" / "kev.json").read_text(encoding="utf-8"))
    (wurzel / "site" / "data" / "abgleich.json").write_text(json.dumps(daten(kev, lage), ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    for sp, ziel in (("de", "abgleich"), ("en", "en/abgleich")):
        ordner = wurzel / "site" / ziel
        ordner.mkdir(parents=True, exist_ok=True)
        (ordner / "index.html").write_text(seite(sp), encoding="utf-8")
    return [(T["de"]["pfad"], T["en"]["pfad"], None)]
