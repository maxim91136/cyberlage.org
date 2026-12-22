#!/usr/bin/env python3
"""Schreibt site/data/app.json: kleine Lagedatei für Widgets und App (nur Standardbibliothek).

Enthält nur, was die Seite ohnehin zeigt: Dreier-Pegel mit Stufe und Verlauf, die ersten Einträge der
Patch-Reihenfolge und Ereignisse mit fester ID (neue KEV-Einträge, kritische CERT-Bund-Warnungen, EU-KEV).
Feste IDs, damit ein Empfänger jedes Ereignis nur einmal meldet. Keine Daten über Nutzer.
"""
import json
import sys
from datetime import date, timedelta
from pathlib import Path

WURZEL = Path(__file__).resolve().parent.parent
LAGE = WURZEL / "site" / "data" / "lage.json"
PRIO = WURZEL / "data" / "patches" / "prioritaet.json"
BSI = WURZEL / "data" / "bsi" / "warnungen.json"
CERT_TAGE = 30
ZIEL = WURZEL / "site" / "data" / "app.json"
FORMAT = 1
VERLAUF_TAGE = 366  # ganzer gespeicherter Pegel seit 25.11.2026 (App-Kerzenchart wie die Seite)
MAX_PATCHES = 40  # ganze Patch-Reihenfolge (App zeigt sie gefiltert nach Herstellern)
MAX_EREIGNISSE = 120  # alle Ereignisse des Fensters, sonst fallen CERT-Bund-Warnungen heraus


def lese(pfad, vorgabe):
    try:
        return json.loads(Path(pfad).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return vorgabe


def https(url):
    url = str(url or "")
    return url if url.startswith("https://") else None


def produkt_titel(hersteller, produkt):
    hersteller, produkt = str(hersteller or "").strip(), str(produkt or "").strip()
    if not hersteller or produkt.lower().startswith(hersteller.lower()):
        return produkt or hersteller
    return f"{hersteller} {produkt}".strip()


def pegel_teil(lage):
    p = lage.get("pegel") or {}
    stufe = p.get("stufe") or {}
    live = ((p.get("reihe_k") or {}).get("live") or {})
    verlauf = [[tag, wert[0]] for tag, wert in sorted(live.items()) if isinstance(wert, list) and wert][-VERLAUF_TAGE:]
    fein = (p.get("reihe_k") or {}).get("genau") or {}
    vortag = p.get("vortag") or {}
    return {
        "wert": p.get("wert"),
        "signale": p.get("signale"),
        "von": p.get("von"),
        "stufe": stufe.get("ampel"),
        "name": stufe.get("name"),
        "name_en": stufe.get("name_en"),
        "satz": stufe.get("satz"),
        "satz_en": stufe.get("satz_en"),
        "delta": vortag.get("delta"),
        "verlauf": verlauf,
        # Nachkommastelle als eigene Felder: ältere App-Versionen lesen weiter die ganzen Zahlen.
        "wert_genau": p.get("genau"),
        "delta_genau": vortag.get("delta_genau"),
        "verlauf_genau": [[tag, fein.get(tag, wert)] for tag, wert in verlauf],
    }


def hersteller_aus_quelle(quelle):
    """„Cisco Security Advisories“ → „Cisco“: Herstellername für die Auswahl in der App."""
    q = str(quelle or "").strip()
    for wort in (" Security", " PSIRT", " Errata", " Advisories", " Notices", " Updates"):
        if wort in q:
            q = q.split(wort)[0]
    return q.strip() or None


def patches_teil(prio):
    liste = []
    for x in (prio.get("liste") or [])[:MAX_PATCHES]:
        liste.append({
            "stufe": x.get("stufe"),
            "quelle": x.get("quelle"),
            "hersteller": hersteller_aus_quelle(x.get("quelle")),
            "titel": x.get("titel"),
            "cvss": x.get("cvss_max"),
            "cves": (x.get("cves") or [])[:3],
            "patch": x.get("patch"),
            "text": x.get("patch_text"),
            "text_en": x.get("patch_text_en"),
            "grund": x.get("grund"),
            "grund_en": x.get("grund_en"),
            "link": https(x.get("link")) or https(x.get("patch_link")),
            "datum": x.get("datum"),
        })
    return liste


def cert_kritisch(lage, bsi):
    """Kritische CERT-Bund-Warnungen der letzten CERT_TAGE Tage. Aus der vollen Warnungsdatei, denn die Liste in
    lage.json ist auf 40 Einträge gekürzt und enthält sonst fast nur „hoch“ vom selben Tag."""
    eintraege = (bsi or {}).get("eintraege")
    if not isinstance(eintraege, list):
        return [c for c in ((lage.get("cert_bund") or {}).get("liste") or []) if c.get("schwere") == "kritisch"]
    try:
        von = (date.fromisoformat(str(lage.get("stand"))[:10]) - timedelta(days=CERT_TAGE)).isoformat()
    except ValueError:
        von = ""
    return [e for e in eintraege if e.get("schwere") == "kritisch" and str(e.get("datum") or "") > von]


def ereignisse_teil(lage, bsi=None):
    liste = []
    for k in lage.get("neu") or []:
        liste.append({
            "id": "kev-" + str(k.get("cve")),
            "art": "kev_ransomware" if k.get("ransomware_bekannt") else "kev",
            "titel": produkt_titel(k.get("hersteller"), k.get("produkt")),
            "cve": k.get("cve"),
            "hersteller": k.get("hersteller"),
            "datum": k.get("hinzugefuegt"),
            "link": https(k.get("link")),
            "quelle": "CISA KEV",
        })
    for c in cert_kritisch(lage, bsi):
        liste.append({
            "id": "cert-" + str(c.get("id")),
            "art": "cert_kritisch",
            "titel": c.get("titel"),
            "datum": c.get("datum"),
            "status": c.get("status"),
            "link": https(c.get("link")),
            "quelle": "CERT-Bund",
        })
    for e in (lage.get("eu_kev") or {}).get("liste") or []:
        liste.append({
            "id": "euvd-" + str(e.get("id")),
            "art": "eu_kev",
            "titel": ", ".join(e.get("hersteller") or []) or e.get("id"),
            "cve": (e.get("cve") or [None])[0],
            "hersteller": (e.get("hersteller") or [None])[0],
            "datum": e.get("ausgenutzt_seit") or e.get("veroeffentlicht"),
            "link": https(e.get("link")),
            "quelle": "EUVD (ENISA)",
        })
    liste.sort(key=lambda x: (str(x.get("datum") or ""), x["id"]), reverse=True)
    return liste[:MAX_EREIGNISSE]


ANGREIFER = ("vorsprung", "massen", "einfallstor")


def angreifer_teil(lage):
    """Drei Kennzahlen der Angreifersicht (Prozent, 365 Tage) für die Red-Team-Ansicht der App."""
    kennzahlen = ((lage.get("angreifersicht") or {}).get("kennzahlen")) or {}
    teil = {}
    for name in ANGREIFER:
        jetzt = (kennzahlen.get(name) or {}).get("jetzt") or {}
        wert = jetzt.get("wert")
        if isinstance(wert, (int, float)) and not isinstance(wert, bool):
            teil[name] = wert
    return teil


def baue(lage, prio, bsi=None):
    kev = lage.get("kev") or {}
    cert = lage.get("cert_bund") or {}
    return {
        "format": FORMAT,
        "stand": lage.get("stand"),
        "seite": "https://cyberlage.org",
        "pegel": pegel_teil(lage),
        "zahlen": {
            "kev_neu_7_tage": kev.get("neu_7_tage"),
            "cert_kritisch_7_tage": cert.get("kritisch_7_tage"),
        },
        "angreifer": angreifer_teil(lage),
        "patches": patches_teil(prio),
        "ereignisse": ereignisse_teil(lage, bsi),
        "hinweis": "Regelbasiertes Lagebild aus offenen Quellen, Regeln: https://cyberlage.org/RULES.md. Kein Ersatz für Warnungen des BSI oder eines CERT.",
        "hinweis_en": "Rule-based picture from open sources, rules: https://cyberlage.org/RULES.md. No substitute for warnings from the BSI or a CERT.",
    }


def main():
    lage = lese(LAGE, None)
    if not lage:
        print("app_daten: lage.json fehlt, nichts geschrieben")
        return 1
    daten = baue(lage, lese(PRIO, {}), lese(BSI, None))
    text = json.dumps(daten, ensure_ascii=False, separators=(",", ":"))
    ZIEL.write_text(text + "\n", encoding="utf-8")
    print(f"app_daten: {ZIEL.relative_to(WURZEL)} ({len(text)} Byte)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
