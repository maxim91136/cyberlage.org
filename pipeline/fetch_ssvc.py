#!/usr/bin/env python3
"""Holt die SSVC-Einschätzung der CISA (Vulnrichment) für KEV-Einträge der Angreifersicht.

Quelle: github.com/cisagov/vulnrichment (CC0 1.0), je CVE eine Datei. Gelesen werden nur zwei Entscheidungspunkte:
Automatable (yes/no: lässt sich die Ausnutzung ohne Handarbeit über viele Ziele wiederholen?) und
Technical Impact (partial/total: wie viel Kontrolle erlangt ein Angreifer?).

Erstes Erfassen zählt: Ein gespeicherter Wert wird nie überschrieben, damit spätere Neubewertungen der CISA den
Verlauf nicht nachträglich ändern (wie bei den Prognosen). Einträge vor dem 11.12.2026 wurden an diesem Tag
einmalig nacherfasst; das steht so in RULES.md.

Nur Standardbibliothek. Aufruf: python pipeline/fetch_ssvc.py
"""
import concurrent.futures as cf
import json
import re
import sys
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

import sicher

WURZEL = Path(__file__).resolve().parent.parent
ZIEL = WURZEL / "data" / "angreifersicht" / "ssvc.json"
BASIS = "https://raw.githubusercontent.com/cisagov/vulnrichment/develop/"
TAGE_ZURUECK = 800  # zwei 365-Tage-Fenster (heute und vor 12 Monaten) plus Spielraum
HOECHSTENS = 900    # Abrufe je Lauf, damit ein Ausfall der Quelle den Datenlauf nicht aufhält
WERTE = {"Automatable": ("yes", "no"), "Technical Impact": ("partial", "total")}


def pfad(cve):
    """CVE-2026-0342 -> 2026/0xxx/CVE-2026-0342.json (Ordner nach Tausendern wie im Repo der CISA)."""
    m = re.fullmatch(r"CVE-(\d{4})-(\d{4,7})", cve)
    if not m:
        raise ValueError("keine CVE-Kennung: " + cve[:30])
    return "%s/%dxxx/%s.json" % (m.group(1), int(m.group(2)) // 1000, cve)


def auslesen(doc):
    """Gibt {"automatable": "yes"|"no", "impact": "partial"|"total", "zeit": ...} oder None zurück."""
    for adp in ((doc or {}).get("containers") or {}).get("adp") or []:
        for m in adp.get("metrics") or []:
            o = (m or {}).get("other") or {}
            if o.get("type") != "ssvc":
                continue
            opt = {}
            for x in (o.get("content") or {}).get("options") or []:
                if isinstance(x, dict):
                    opt.update(x)
            a, i = opt.get("Automatable"), opt.get("Technical Impact")
            if a in WERTE["Automatable"] and i in WERTE["Technical Impact"]:
                return {"automatable": a, "impact": i, "zeit": str((o.get("content") or {}).get("timestamp") or "")[:10] or None}
    return None


def lade(cve, timeout=20):
    url = sicher.nur_https(BASIS + pfad(cve))
    req = urllib.request.Request(url, headers={"User-Agent": "cyberlage-datenabruf (privates Projekt)"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as antwort:  # nosec B310 (Adresse über sicher.nur_https geprüft)
            return cve, auslesen(json.load(antwort))
    except urllib.error.HTTPError as e:
        return cve, None if e.code == 404 else "fehler"
    except (OSError, ValueError):
        return cve, "fehler"


def offene(kev, gespeichert, stand, tage=TAGE_ZURUECK):
    grenze = (stand - timedelta(days=tage)).isoformat()
    return [e["cve"] for e in kev if e.get("hinzugefuegt", "") >= grenze and e["cve"] not in gespeichert]


def main():
    kev = json.loads((WURZEL / "data" / "kev" / "kev.json").read_text(encoding="utf-8"))["eintraege"]
    try:
        daten = json.loads(ZIEL.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        daten = {"meta": {}, "cves": {}}
    cves = daten.setdefault("cves", {})
    heute = datetime.now(timezone.utc).date()
    liste = offene(kev, cves, heute)[:HOECHSTENS]
    neu = fehler = ohne = 0
    with cf.ThreadPoolExecutor(8) as ex:
        for cve, wert in ex.map(lade, liste):
            if wert == "fehler":
                fehler += 1
            elif wert is None:
                ohne += 1  # noch keine Einschätzung: beim nächsten Lauf erneut versuchen
            else:
                wert["erfasst"] = heute.isoformat()
                cves[cve] = wert
                neu += 1
    daten["meta"] = {"quelle": "CISA Vulnrichment (SSVC)", "quelle_url": "https://github.com/cisagov/vulnrichment",
                     "lizenz": "CC0 1.0", "abgerufen_am": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
                     "regel": "erste Erfassung je CVE zählt und wird nicht überschrieben"}
    ZIEL.parent.mkdir(parents=True, exist_ok=True)
    ZIEL.write_text('{\n"meta": ' + json.dumps(daten["meta"], ensure_ascii=False) + ',\n"cves": {\n'
                    + ",\n".join("%s: %s" % (json.dumps(k), json.dumps(cves[k], ensure_ascii=False)) for k in sorted(cves))
                    + "\n}\n}\n", encoding="utf-8")
    print("OK: SSVC %d neu, %d noch ohne Einschätzung, %d Abruffehler, %d gespeichert" % (neu, ohne, fehler, len(cves)))
    return 0 if fehler <= max(5, len(liste) // 4) else 1


if __name__ == "__main__":
    sys.exit(main())
