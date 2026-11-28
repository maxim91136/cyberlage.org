"""Prüft einzelne Hersteller-Quellen, ohne etwas zu speichern: python pipeline/quellen_test.py fortinet paloalto …
Zeigt je Quelle Zahl der Einträge, davon in 30 Tagen, neuestes Datum und einen Beispieltitel. Für neue Quellen vor dem ersten echten Lauf."""
import sys
from datetime import datetime, timezone

import fetch_patches as fp


def chrome_roh():
    """Diagnose: Titel, Datum und Kanalsatz jedes Eintrags im Chrome-Feed, um zu sehen, was parse_chrome nicht erkennt."""
    import html
    import re
    wurzel = fp.sicher.xml_lesen(fp.lade_roh(fp.CHROME_URL))
    n = 0
    for it in wurzel.iter():
        if fp._tag(it) != "entry":
            continue
        n += 1
        text = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html.unescape(fp._kind(it, "content"))))
        m = re.search(r"[^.]{0,60}channel[^.]{0,30}updated to [^.]{0,60}", text)
        print("%2d %s | %s | %s" % (n, (fp._kind(it, "published") or "")[:10], fp._kind(it, "title")[:60], m.group(0) if m else "-"))
    return 0


def broadcom_roh():
    """Diagnose: Aufbau der Antwort der Broadcom-Sicherheitsmeldungen (VMware, Segment VC). Nur Feldnamen und zwei Einträge."""
    import json
    import urllib.request
    url = fp.sicher.nur_https("https://support.broadcom.com/web/ecx/security-advisory/-/securityadvisory/getSecurityAdvisoryList")
    body = json.dumps({"pageNumber": 0, "pageSize": 5, "searchVal": "", "segment": "VC", "sortInfo": {"column": "", "order": ""}}).encode("utf-8")
    req = urllib.request.Request(url, data=body, headers={"User-Agent": fp.UA, "Accept": "application/json", "Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(req, timeout=60) as r:  # nosec B310 (Adresse über sicher.nur_https geprüft)
        d = json.loads(r.read().decode("utf-8"))
    print("oben:", list(d.keys()) if isinstance(d, dict) else type(d))
    data = d.get("data") if isinstance(d, dict) else None
    print("data:", list(data.keys()) if isinstance(data, dict) else type(data))
    for e in ((data or {}).get("list") or [])[:2]:
        print(json.dumps(e, ensure_ascii=False)[:900])
    return 0


def winhealth_roh():
    """Diagnose: Aufbau der öffentlichen Seite 'Windows release health' (bekannte Probleme): Überschriften und Tabellenkopf."""
    import html
    import re
    for seite in ("status-windows-11-24h2", "status-windows-server-2022"):
        try:
            t = fp.lade_roh("https://learn.microsoft.com/en-us/windows/release-health/" + seite).decode("utf-8", "replace")
        except Exception as e:  # Diagnose: jede Störung nur melden
            print(seite, "FEHLER", type(e).__name__, str(e)[:120])
            continue
        print("==", seite, len(t))
        for m in re.finditer(r"<h([1-4])[^>]*>(.*?)</h\1>", t, re.S):
            print(" h%s %s" % (m.group(1), html.unescape(re.sub(r"<[^>]+>", "", m.group(2))).strip()[:110]))
        for tb in re.findall(r"<table.*?</table>", t, re.S)[:2]:
            zeilen = re.findall(r"<tr.*?</tr>", tb, re.S)
            print(" tabelle, zeilen:", len(zeilen))
            for z in zeilen[:3]:
                print("  |", " | ".join(html.unescape(re.sub(r"<[^>]+>", " ", c)).strip()[:70] for c in re.findall(r"<t[hd][^>]*>(.*?)</t[hd]>", z, re.S)))
                print("   links:", re.findall(r'href="([^"]+)"', z)[:3])
    return 0


def main(ids):
    if ids == ["chrome-roh"]:
        return chrome_roh()
    if ids == ["broadcom-roh"]:
        return broadcom_roh()
    if ids == ["winhealth-roh"]:
        return winhealth_roh()
    if ids == ["bekannt"]:
        bk = fp.aktualisiere_bekannt(None, datetime.now(timezone.utc))
        print("Seiten:", bk["meta"]["seiten"], "| Fehler:", bk["meta"]["fehler"], "| offen:", bk["offen"])
        for g in bk["probleme"]:
            print(" %-11s %s | %s | fix %s | %s" % (g["status"], g["geaendert"], g["titel"][:70], g["fix_kb"], ", ".join("%s %s" % (x["name"], x["kb"]) for x in g["produkte"])))
        return 0
    heute = datetime.now(timezone.utc).date()
    ok = True
    for qid in ids or [q["id"] for q in fp.QUELLEN]:
        try:
            items = fp.hole_quelle(qid, heute)
            z = fp.verdichte_quelle(items, heute)
            neu = max(items, key=lambda i: i["datum"]) if items else None
            print("OK   %-9s %4d Einträge, %3d in 30 Tagen, %2d in 7, neuestes %s | %s | Schwere bekannt: %s | CVEs 30 T: %s" % (
                qid, len(items), z["neu_30"], z["neu_7"], neu["datum"] if neu else "-", (neu["titel"][:70] if neu else "-"), z["schwere_bekannt"], z["cves_30"]))
            if not items:
                ok = False
        except Exception as e:
            ok = False
            print("FEHL %-9s %s: %s" % (qid, type(e).__name__, str(e)[:200]))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
