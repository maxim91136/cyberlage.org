#!/usr/bin/env python3
"""Patch-Berichte aus öffentlichen Herstellerquellen (nur Standardbibliothek, ohne Konto).

Stufe 1: Microsoft Security Response Center, CVRF v3.0 (JSON). Je Monat ein Bericht (Patch Day), spätere
Änderungen am Monatsdokument (Out-of-Band, Nachträge) werden als Nachtrag mit der Zahl neuer Lücken festgehalten.
Ausgenommen und getrennt gezählt: Chromium-Lücken im Edge und Paketlücken von Azure Linux (frühere Bezeichnung Mariner), weil sie den Patch Day sonst um ein Vielfaches aufblähen. Gezählt wird nur: Lücken je Schweregrad, ausgenutzt, öffentlich bekannt, Auswirkungsart, betroffene Produktfamilie,
Überschneidung mit dem CISA-KEV. Keine Beschreibungstexte, keine Eigenbewertung der Schwere.

Stufe 2 und 3: Sicherheitsmeldungen von Linux-Distributionen (Ubuntu, Debian, Red Hat, SUSE, AlmaLinux, Rocky Linux, Amazon Linux) und von Cisco, nur als Zählung
(neu in 7 und 30 Tagen, davon kritisch, genannte CVEs) mit Kennung, Titel, Datum und Link der letzten Meldungen. Keine Texte.
Schreibt data/patches/microsoft.json und data/patches/hersteller.json. Schlägt die Quelle fehl, bleibt die alte Datei bestehen und der Lauf meldet es.
"""
import html
import json
import re
import sys
import urllib.request
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from datetime import datetime, timezone
from pathlib import Path
from statistics import median
from zoneinfo import ZoneInfo
import sicher
from hersteller_parser import (  # noqa: F401  (einige nur für Tests und quellen_test.py unter altem Namen)
    _datum, _kind, _tag, ALMA_URLS, AMAZON_URLS, APPLE_DETAIL_MAX, APPLE_URL, CHROME_URL, CVE_RE, FEEDS, MONATE_EN, MONATSNAMEN, MOZILLA_URL,
    neueste_je_kanal, neueste_safari, parse_alma, parse_amazon, parse_apple, parse_apple_detail, parse_chrome, parse_cisco, parse_debian, parse_feed,
    parse_mozilla, parse_redhat, parse_redhat_csv, parse_rocky, parse_sap, parse_suse, parse_ubuntu, QuellFehler, ROCKY_URL, SUSE_URL)

WURZEL = Path(__file__).resolve().parent.parent
UA = "cyberlage.org (privates Projekt von Dreier Labs, https://cyberlage.org)"
MS_LISTE = "https://api.msrc.microsoft.com/cvrf/v3.0/updates"
MS_DOK = "https://api.msrc.microsoft.com/cvrf/v3.0/cvrf/%s"
MS_QUELLE = "https://msrc.microsoft.com/update-guide"
MS_DATEI = WURZEL / "data" / "patches" / "microsoft.json"
MONATE = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")
MONAT_ID = re.compile(r"^(\d{4})-(" + "|".join(MONATE) + r")$")
SCHWEREN = ("Critical", "Important", "Moderate", "Low")
BEHALTEN_MONATE = 36
HISTORIE_MONATE = 12  # Vergleichsbasis für die Bewertung
SCHEMA = 11  # erhöhen, wenn sich die Zählweise ändert: dann werden alle Monate neu geholt


def lade_json(url):
    req = urllib.request.Request(sicher.nur_https(url), headers={"User-Agent": UA, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=120) as r:  # nosec B310 (Adresse über sicher.nur_https geprüft)
        return json.loads(r.read().decode("utf-8"))


def _wert(x):
    return x.get("Value", "") if isinstance(x, dict) else (x or "")


def _vt(txt):
    """Versionsstring "157.0.8103.50" -> Tupel von Zahlen für den Vergleich; leer bei ungültig."""
    try:
        return tuple(int(x) for x in str(txt).strip().split("."))
    except ValueError:
        return ()


def patch_stand(v):
    """Aus den Remediations einer CVE: ("ja", [KB...]) wenn ein Hersteller-Fix (Typ 2) vorliegt, ("nein", []) wenn nur
    Umgehung/Abmilderung/kein Fix, ("unbekannt", []) wenn Microsoft keine Angabe liefert."""
    rems = v.get("Remediations") or []
    if not rems:
        return "unbekannt", []
    kbs = []
    for r in rems:
        if r.get("Type") == 2:
            quelle = " ".join([_wert(r.get("Description")), str(r.get("URL") or ""), str(r.get("FixedBuild") or "")])
            m = re.search(r"\bKB\s*(\d{6,8})\b", quelle, re.I) or re.search(r"(?<![\d.])(\d{6,8})(?![\d.])", quelle)
            kb = m.group(1) if m else ""
            if kb and kb not in kbs:
                kbs.append(kb)
    if any(r.get("Type") == 2 for r in rems):
        return "ja", kbs[:3]
    return "nein", []


def fix_liste(v, produkte):
    """Je Hersteller-Fix (Typ 2): KB-Nummer (falls erkennbar) und für welche Produktfamilie. Bis zu 4, ohne Doppelte."""
    out, gesehen = [], set()
    for r in v.get("Remediations") or []:
        if r.get("Type") != 2:
            continue
        quelle = " ".join([_wert(r.get("Description")), str(r.get("URL") or ""), str(r.get("FixedBuild") or "")])
        m = re.search(r"\bKB\s*(\d{6,8})\b", quelle, re.I) or re.search(r"(?<![\d.])(\d{6,8})(?![\d.])", quelle)
        kb = m.group(1) if m else ""
        fams = sorted({familie(produkte.get(str(pid), "")) for pid in (r.get("ProductID") or [])} - {"Sonstige"})[:2]
        fuer = ", ".join(fams)
        fb = str(r.get("FixedBuild") or "").strip()
        url = str(r.get("URL") or "").strip()
        if fb.startswith("http"):
            url, fb = fb, ""
        build = "" if kb else fb[:40]
        namen = [produkte.get(str(pid), "") for pid in (r.get("ProductID") or [])]
        produkt = next((n[:60] for n in namen if n and n.lower().startswith(("microsoft 365", "microsoft office", "microsoft outlook", "microsoft word", "microsoft excel", "microsoft sharepoint", "office"))), "")
        schluessel = (kb, fuer, build, "" if kb or build else _wert(r.get("Description"))[:40])
        if schluessel in gesehen and not (url and not kb and not build):
            continue
        gesehen.add(schluessel)
        out.append({"kb": kb, "build": build, "fuer": fuer, "produkt": produkt, "text": "" if kb else _wert(r.get("Description"))[:90], "url": "" if kb else url[:200]})
        if len(out) >= 4:
            break
    return out


def fix_hinweis(v):
    """Erster Hersteller-Fix (Typ 2) mit Beschreibung und Link, wenn keine KB-Nummer erkennbar ist."""
    for r in v.get("Remediations") or []:
        if r.get("Type") == 2:
            return _wert(r.get("Description"))[:90], str(r.get("URL") or "")[:200]
    return "", ""


def sammle_produkte(knoten, out=None):
    """ProductID -> Name aus beliebig tief verschachtelten Zweigen des ProductTree."""
    out = {} if out is None else out
    if isinstance(knoten, dict):
        if "ProductID" in knoten and "Value" in knoten and not isinstance(knoten["Value"], (dict, list)):
            out[str(knoten["ProductID"])] = knoten["Value"]
        for v in knoten.values():
            sammle_produkte(v, out)
    elif isinstance(knoten, list):
        for v in knoten:
            sammle_produkte(v, out)
    return out


def familie(name):
    n = name or ""
    if re.search(r"Azure Linux|Mariner", n):
        return "Azure Linux"
    if re.search(r"Windows 11", n):
        return "Windows 11"
    if re.search(r"Windows 10", n):
        return "Windows 10"
    if re.search(r"Windows Server|Windows (Hyper-V|Admin)|Windows Server Update", n):
        return "Windows Server"
    if re.search(r"Windows", n):
        return "Windows (andere)"
    if re.search(r"Edge", n):
        return "Edge"
    if re.search(r"Office|Excel|Word|Outlook|PowerPoint|SharePoint|Teams|OneNote|Visio|Project", n):
        return "Office und SharePoint"
    if re.search(r"Exchange", n):
        return "Exchange"
    if re.search(r"SQL Server|\.NET|Visual Studio|ASP\.NET|PowerShell", n):
        return "Entwicklung und Server"
    if re.search(r"Azure|Dynamics|Power |Microsoft 365|Copilot|Defender|Intune|Entra", n):
        return "Cloud und Dienste"
    return "Sonstige"


OS_ZEILEN = ("Windows 11", "Windows 10", "Windows Server")
_OS_CLIENT = re.compile(r"^Windows (11|10) [Vv]ersion (\w+)")
_OS_SERVER = re.compile(r"^Windows Server (2012 R2|2012|2016|2019|2022|2025)\s*(?:\(Server Core installation\))?$")
_BUILD = re.compile(r"^\d+(?:\.\d+){2,3}$")


def os_schluessel(name):
    """Produktname -> Betriebssystem-Version („Windows 11 24H2“, „Windows Server 2025“); Erweiterungen, Edge u. a. ergeben None."""
    n = (name or "").strip()
    m = _OS_CLIENT.match(n)
    if m:
        return "Windows %s %s" % (m.group(1), m.group(2).upper())
    m = _OS_SERVER.match(n)
    if m:
        return "Windows Server %s" % m.group(1)
    return None


def os_fix(v, produkte):
    """Je Betriebssystem-Version der Fix dieser CVE: {Schlüssel: (Build, KB)}, nur Hersteller-Fixes (Typ 2) mit Build und KB-Nummer."""
    out = {}
    for r in v.get("Remediations") or []:
        if r.get("Type") != 2:
            continue
        fb = str(r.get("FixedBuild") or "").strip()
        kb = _wert(r.get("Description")).strip()
        if not _BUILD.match(fb) or not re.fullmatch(r"\d{6,8}", kb):
            continue
        for pid in r.get("ProductID") or []:
            k = os_schluessel(produkte.get(str(pid), ""))
            if k:
                out[k] = (fb, kb)
    return out


def verdichte_systeme(zaehler, fixe):
    """Je Betriebssystem-Version: CVEs, kritisch, ausgenutzt; Build und KB des Fixes, der am häufigsten genannt wird. Sortiert: 11, 10, Server (neu zuerst)."""
    def reihenfolge(k):
        gruppe = next((i for i, g in enumerate(OS_ZEILEN) if k.startswith(g)), 9)
        return (gruppe, [-int(x) if x.isdigit() else 0 for x in re.findall(r"\d+", k)], k)
    res = {}
    for k in sorted(zaehler, key=reihenfolge):
        z = zaehler[k]
        (build, kb), _ = fixe[k].most_common(1)[0] if fixe.get(k) else (("", ""), 0)
        res[k] = {"cves": z["cves"], "kritisch": z["kritisch"], "ausgenutzt": z["ausgenutzt"], "kb": kb, "build": build}
    return res


def _ist_chromium(titel):
    return titel.lower().startswith("chromium") or "in google chrome prior to" in titel.lower()


def _chromium_luecke(v, titel, cve, kev, chrom):
    """Chromium-Lücke: höchsten Edge- und Chrome-Stand merken, ausgenutzte Einträge sammeln."""
    for r in v.get("Remediations") or []:
        fb = str(r.get("FixedBuild") or "").strip()
        if r.get("Type") == 2 and _vt(fb) and (not chrom["edge"] or _vt(fb) > _vt(chrom["edge"])):
            chrom["edge"] = fb
    mv = re.search(r"prior to ([\d.]{5,})", titel)
    if mv and _vt(mv.group(1)) and (not chrom["chrome"] or _vt(mv.group(1)) > _vt(chrom["chrome"])):
        chrom["chrome"] = mv.group(1)
    ex_c = " ".join(_wert(t.get("Description")) for t in (v.get("Threats") or []) if t.get("Type") == 1)
    if cve in kev or re.search(r"Exploited:\s*Yes", ex_c, re.I):
        chrom["kev"].append({"cve": cve, "titel": titel[:110]})


def _produkt_namen(v, produkte):
    """Produktnamen aller Statuseinträge einer Lücke."""
    return [produkte.get(str(pid), "") for st in v.get("ProductStatuses") or [] for pid in st.get("ProductID") or []]


def _bedrohungen(v):
    """Schweregrad, Auswirkung und Ausnutzungstext (erster Treffer je Art)."""
    sev, imp, ex_text = None, None, ""
    for t in v.get("Threats") or []:
        art = t.get("Type")
        text = _wert(t.get("Description"))
        if art == 3 and sev is None:
            sev = text
        elif art == 0 and imp is None:
            imp = text
        elif art == 1 and not ex_text:
            ex_text = text
    return sev, imp, ex_text


def _os_zaehlen(v, produkte, sev, ist_aus, os_zaehler, os_fixe):
    """Je Betriebssystem Lücken, kritische und ausgenutzte zählen sowie die Fix-Builds."""
    os_da = {k for k in (os_schluessel(n) for n in _produkt_namen(v, produkte)) if k}
    for k in os_da:
        z = os_zaehler.setdefault(k, {"cves": 0, "kritisch": 0, "ausgenutzt": 0})
        z["cves"] += 1
        z["kritisch"] += 1 if sev == "Critical" else 0
        z["ausgenutzt"] += 1 if ist_aus else 0
    for k, bk in os_fix(v, produkte).items():
        os_fixe.setdefault(k, Counter())[bk] += 1


def _fix_roh(v):
    return [{kk: (str(vv)[:160] if not isinstance(vv, (list, dict)) else (_wert(vv) if isinstance(vv, dict) else "[%d]" % len(vv))) for kk, vv in r.items() if kk != "ProductID"}
            for r in (v.get("Remediations") or []) if r.get("Type") == 2][:4]


def _kandidat(v, cve, titel, sev, ist_aus, ist_oeff, ist_kev, cvss, patch_angaben, fixe, betroffen):
    patch, kbs, fix_t, fix_u = patch_angaben
    return {"cve": cve, "titel": titel[:120], "schwere": sev, "ausgenutzt": ist_aus, "oeffentlich": ist_oeff, "kev": ist_kev, "cvss": cvss,
            "fix_roh": _fix_roh(v) if (ist_aus or ist_kev) else [],
            "patch": patch, "kb": kbs, "fix_text": fix_t, "fix_url": fix_u, "fixe": fixe, "familien": sorted(betroffen - {"Sonstige"})[:3]}


def _cvss_max(v):
    wertung = [float(x.get("BaseScore")) for x in (v.get("CVSSScoreSets") or []) if isinstance(x.get("BaseScore"), (int, float))]
    return max(wertung) if wertung else None


def verdichte_dokument(doc, kev_cves=()):
    """CVRF-Dokument -> Kennzahlen eines Monats. Fehlende Felder bleiben unberücksichtigt, nichts wird geraten."""
    kev = set(kev_cves)
    ident = ((doc.get("DocumentTracking") or {}).get("Identification") or {}).get("ID")
    dok_id = _wert(ident)
    verfolgung = doc.get("DocumentTracking") or {}
    produkte = sammle_produkte(doc.get("ProductTree") or {})
    schwere = {k: 0 for k in SCHWEREN}
    schwere["unbekannt"] = 0
    auswirkung, fam = {}, {}
    ausgenutzt, oeffentlich, in_kev, cves, chromium, azure_linux, kandidaten = [], [], [], [], 0, 0, []
    ohne_fix = []
    chrom = {"edge": "", "chrome": "", "kev": []}
    gesehen = set()
    os_zaehler, os_fixe = {}, {}
    for v in doc.get("Vulnerability") or []:
        cve = v.get("CVE")
        if not cve or cve in gesehen:
            continue
        gesehen.add(cve)
        titel = _wert(v.get("Title"))
        if _ist_chromium(titel):
            chromium += 1  # Edge übernimmt Chromium-Lücken; getrennt gezählt, damit sie die Monatszahl nicht verzerren
            _chromium_luecke(v, titel, cve, kev, chrom)
            continue
        betroffen = {familie(n) for n in _produkt_namen(v, produkte)}
        if betroffen and betroffen <= {"Azure Linux"}:
            azure_linux += 1  # Linux-Paketlücken von Azure Linux (frühere Bezeichnung Mariner) sind kein Patch Day, getrennt gezählt
            continue
        cves.append(cve)
        sev, imp, ex_text = _bedrohungen(v)
        schwere[sev if sev in SCHWEREN else "unbekannt"] += 1
        patch, kbs = patch_stand(v)
        cvss = _cvss_max(v)
        fix_t, fix_u = fix_hinweis(v)
        fixe = fix_liste(v, produkte)
        if patch == "nein":
            ohne_fix.append(cve)
        ist_aus = bool(re.search(r"Exploited:\s*Yes", ex_text, re.I))
        ist_oeff = bool(re.search(r"Publicly Disclosed:\s*Yes", ex_text, re.I))
        _os_zaehlen(v, produkte, sev, ist_aus, os_zaehler, os_fixe)
        if ist_aus or ist_oeff or cve in kev or sev == "Critical":
            kandidaten.append(_kandidat(v, cve, titel, sev, ist_aus, ist_oeff, cve in kev, cvss, (patch, kbs, fix_t, fix_u), fixe, betroffen))
        if imp:
            auswirkung[imp] = auswirkung.get(imp, 0) + 1
        if ist_aus:
            ausgenutzt.append(cve)
        if ist_oeff:
            oeffentlich.append(cve)
        if cve in kev:
            in_kev.append(cve)
        for f in betroffen:
            fam[f] = fam.get(f, 0) + 1
    return {
        "id": dok_id,
        "erste_veroeffentlichung": verfolgung.get("InitialReleaseDate"),
        "aktuell": verfolgung.get("CurrentReleaseDate"),
        "schema": SCHEMA, "cves": len(cves), "davon_chromium_ausgenommen": chromium, "davon_azure_linux_ausgenommen": azure_linux,
        "schwere": schwere,
        "ausgenutzt": len(ausgenutzt), "ausgenutzt_cves": sorted(ausgenutzt)[:25],
        "oeffentlich_bekannt": len(oeffentlich), "oeffentlich_cves": sorted(oeffentlich)[:25],
        "chromium": {"anzahl": chromium, "edge": chrom["edge"], "chrome": chrom["chrome"], "kev": chrom["kev"][:5]},
        "ohne_fix": len(ohne_fix), "ohne_fix_cves": sorted(ohne_fix)[:25],
        "im_kev": len(in_kev), "im_kev_cves": sorted(in_kev)[:25],
        "auswirkung": dict(sorted(auswirkung.items(), key=lambda kv: -kv[1])[:8]),
        "familien": dict(sorted(fam.items(), key=lambda kv: -kv[1])),
        "systeme": verdichte_systeme(os_zaehler, os_fixe),
        "cve_liste": sorted(cves),
        "kandidaten": sorted(kandidaten, key=lambda k: (not k["kev"], not k["ausgenutzt"], not k["oeffentlich"], k["cve"]))[:40],
    }


def _krit(n):
    return "die als kritisch eingestufte Lücke" if n == 1 else "die %d als kritisch eingestuften Lücken" % n


def _krit_en(n):
    return "the flaw rated critical" if n == 1 else "the %d flaws rated critical" % n


def _bewerte_vorab(monat, med):
    """Vor dem Patch Day: nur Vorabinfo. Es gibt noch keine Patches zum Einspielen, und die Zahl der Lücken ist unvollständig (kein Vergleich mit den Vormonaten)."""
    tag = patch_day_zeit(monat.get("id"))
    fam = sorted({f for k in monat.get("kandidaten", []) for f in k.get("familien", [])})[:3]
    wo = " (%s)" % ", ".join(fam) if fam else ""
    aktionen = [{"cve": k["cve"], "titel": k.get("titel", ""), "betrifft": ", ".join(k.get("familien", [])), "fixe": [], "patch": "unbekannt"}
                for k in monat.get("kandidaten", []) if k.get("ausgenutzt")][:3]
    return {"aktionen": aktionen, "vorab": True, "patch_day": tag.date().isoformat() if tag else None,
            "groesse": "noch unvollständig, der Patch Day steht aus", "groesse_en": "still incomplete, patch day is ahead",
            "verhaeltnis_median": None, "median_vormonate": med, "dringlichkeit": "vorab",
            "empfehlung": "Noch keine Patches zum Einspielen: Microsoft veröffentlicht sie erst am Patch Day (%s). Bis dahin nur prüfen, ob die gemeldeten Lücken eure Systeme betreffen%s. Die Zahlen sind unvollständig und ändern sich am Patch Day." % (tag.strftime("%d.%m.%Y") if tag else "–", wo),
            "empfehlung_en": "No patches to apply yet: Microsoft releases them on patch day (%s). Until then, only check whether the reported flaws affect your systems%s. The numbers are incomplete and change on patch day." % (tag.strftime("%Y-%m-%d") if tag else "–", wo)}


def bewerte(monat, vorherige):
    """Feste Regeln, keine Vorhersage: Größe gegen den Median der bis zu 12 Vormonate, dazu Dringlichkeit nach Ausnutzung."""
    zahlen = [m["cves"] for m in vorherige[-HISTORIE_MONATE:] if isinstance(m.get("cves"), int)]
    med = median(zahlen) if len(zahlen) >= 3 else None
    if monat.get("vorab"):
        return _bewerte_vorab(monat, med)
    if med:
        verh = monat["cves"] / med
        groesse = "größer als üblich" if verh >= 1.25 else ("kleiner als üblich" if verh <= 0.8 else "üblicher Umfang")
        groesse_en = "larger than usual" if verh >= 1.25 else ("smaller than usual" if verh <= 0.8 else "usual size")
    else:
        verh, groesse, groesse_en = None, "noch kein Vergleich (zu wenig Vormonate)", "no comparison yet (too few earlier months)"
    kritisch = monat["schwere"].get("Critical", 0)
    n_aus = monat["ausgenutzt"]
    if n_aus > 0:
        stufe = "dringend"
        fam = sorted({f for k in monat.get("kandidaten", []) if k.get("ausgenutzt") for f in k.get("familien", [])})[:3]
        wo = " (betrifft: %s)" % ", ".join(fam) if fam else ""
        wo_en = " (affects: %s)" % ", ".join(fam) if fam else ""
        erst = "den Patch für die bereits ausgenutzte Lücke" if n_aus == 1 else "die Patches für die %d bereits ausgenutzten Lücken" % n_aus
        erst_en = "the patch for the already exploited flaw" if n_aus == 1 else "the patches for the %d already exploited flaws" % n_aus
        dann = "" if kritisch == 0 else " Danach die monatlichen Sammelupdates für Windows und Office einspielen: Sie enthalten auch %s." % _krit(kritisch)
        dann_en = "" if kritisch == 0 else " Then apply the monthly cumulative updates for Windows and Office: they also contain %s." % _krit_en(kritisch)
        empf = "Zuerst %s einspielen%s.%s" % (erst, wo, dann)
        empf_en = "Apply %s first%s.%s" % (erst_en, wo_en, dann_en)
    elif kritisch > 0:
        stufe = "zeitnah"
        empf = "Die monatlichen Sammelupdates für Windows und Office zeitnah einspielen: Sie enthalten auch %s." % _krit(kritisch)
        empf_en = "Apply the monthly cumulative updates for Windows and Office promptly: they also contain %s." % _krit_en(kritisch)
    else:
        stufe = "normal"
        empf = "Im normalen Patchzyklus einspielen."
        empf_en = "Apply in the normal patch cycle."
    aktionen = [{"cve": k["cve"], "titel": k.get("titel", ""), "betrifft": ", ".join(k.get("familien", [])), "fixe": k.get("fixe") or [], "patch": k.get("patch")}
                for k in monat.get("kandidaten", []) if k.get("ausgenutzt")][:3]
    return {"aktionen": aktionen, "groesse": groesse, "groesse_en": groesse_en, "verhaeltnis_median": round(verh, 2) if verh else None,
            "median_vormonate": med, "dringlichkeit": stufe, "empfehlung": empf, "empfehlung_en": empf_en}


def lese_datei(pfad):
    try:
        return json.loads(Path(pfad).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def monatsliste(liste_json, anzahl):
    """Die letzten Monatsdokumente (ID wie 2026-Nov) aus der Updateliste, neueste zuletzt."""
    eintraege = []
    for e in (liste_json or {}).get("value", []):
        m = MONAT_ID.match(e.get("ID", ""))
        if m:
            eintraege.append((int(m.group(1)), MONATE.index(m.group(2)), e))
    eintraege.sort(key=lambda t: (t[0], t[1]))
    return [e for _, _, e in eintraege][-anzahl:]


def ist_patch_day(m):
    """Ein Monatsdokument zählt erst als Patch Day, wenn es gezählte Lücken enthält. Microsoft legt das Dokument des
    nächsten Monats schon Tage vorher an, anfangs nur mit Paketlücken von Azure Linux (die nicht mitzählen); so geschehen
    am 02.12.2026, sechs Tage vor dem Patch Day."""
    return isinstance(m.get("cves"), int) and m["cves"] > 0


MIN_CVES_PATCH_DAY = 20  # ein Patch-Day-Dokument hat nach der Veröffentlichung weit mehr Lücken (seit 2025 mindestens 64); Vorabinfos nennen einzelne


def patch_day_zeit(mid):
    """Die Veröffentlichung eines Monats („2026-Dec“) als UTC-Zeit: zweiter Dienstag, 10 Uhr Pazifikzeit (Sommer- und Winterzeit der USA gerechnet),
    im Winter also 18:00 UTC, im Sommer 17:00 UTC."""
    t = MONAT_ID.match(str(mid))
    if not t:
        return None
    jahr, mon = int(t.group(1)), MONATE.index(t.group(2)) + 1
    zweiter_dienstag = 1 + (1 - datetime(jahr, mon, 1).weekday()) % 7 + 7
    return datetime(jahr, mon, zweiter_dienstag, 10, tzinfo=ZoneInfo("America/Los_Angeles")).astimezone(timezone.utc)


def ist_vorab(mid, jetzt, cves=None):
    """Wahr, solange der Patch Day des Monats noch nicht erreicht ist: Microsoft nennt einzelne Lücken schon Tage vorher, die Patches gibt es erst am Patch Day.
    Nach der Veröffentlichung endet die Vorabinfo, sobald das Dokument voll ist (mindestens MIN_CVES_PATCH_DAY Lücken), spätestens nach 30 Minuten.
    Die Zeitangaben im Monatsdokument sind nur tagesgenau und taugen dafür nicht; es zählt die Uhrzeit des Abrufs."""
    tag = patch_day_zeit(mid)
    if not tag or jetzt < tag:
        return bool(tag)
    return jetzt < tag + timedelta(minutes=30) and not (isinstance(cves, int) and cves >= MIN_CVES_PATCH_DAY)


def aktualisiere(alt, liste_json, hole_dok, kev_cves, jetzt):
    """Baut den neuen Stand. Nur Monate, deren Dokument sich seit dem letzten Abruf geändert hat (CurrentReleaseDate), werden neu geholt."""
    alt = alt or {}
    monate = dict(alt.get("monate", {}))
    ziel = monatsliste(liste_json, HISTORIE_MONATE + 1)
    fehler = []
    zu_holen = []
    for e in ziel:
        mid = e["ID"]
        vorher = monate.get(mid)
        if vorher and vorher.get("schema") != SCHEMA:
            vorher = None  # alte Zählweise: neu holen, keine Nachträge daraus ableiten
        nachholen = "systeme" not in (vorher or {}) and e in ziel[-2:]  # Betriebssystem-Zahlen einmalig für die letzten zwei Monate nachholen
        if vorher and vorher.get("aktuell") == e.get("CurrentReleaseDate") and not nachholen:
            continue
        zu_holen.append((e, vorher))

    def hole(paar):
        e, _ = paar
        try:
            return hole_dok(e.get("CvrfUrl") or MS_DOK % e["ID"]), None
        except Exception as ex:  # fail-soft je Monat
            return None, "%s: %s" % (e["ID"], ex)

    with ThreadPoolExecutor(max_workers=4) as pool:  # die Monatsdokumente sind groß, vier gleichzeitig
        ergebnisse = list(pool.map(hole, zu_holen))
    for (e, vorher), (doc, fehl) in zip(zu_holen, ergebnisse, strict=False):
        mid = e["ID"]
        if fehl:
            fehler.append(fehl)
            continue
        neu = verdichte_dokument(doc, kev_cves)
        if not ist_patch_day(neu):
            monate.pop(mid, None)  # Microsoft legt das Monatsdokument vor dem Patch Day an (nur Azure Linux): noch kein Patch Day
            continue
        neu["id"] = mid
        neu["erste_veroeffentlichung"] = neu["erste_veroeffentlichung"] or e.get("InitialReleaseDate")
        neu["aktuell"] = neu["aktuell"] or e.get("CurrentReleaseDate")
        nachtraege = list((vorher or {}).get("nachtraege", []))
        if vorher and not vorher.get("vorab"):  # Lücken, die am Patch Day zur Vorabinfo dazukommen, sind kein Nachtrag
            vorhanden = set(vorher.get("cve_liste", []))
            zusaetzlich = [c for c in neu["cve_liste"] if c not in vorhanden]
            if zusaetzlich:
                nachtraege.append({"am": neu["aktuell"], "neue_cves": len(zusaetzlich),
                                   "ausgenutzt_neu": len([c for c in zusaetzlich if c in set(neu["ausgenutzt_cves"])])})
        neu["nachtraege"] = nachtraege
        monate[mid] = neu
    reihe = sorted(monate.values(), key=lambda m: m.get("erste_veroeffentlichung") or "")
    for i, m in enumerate(reihe):
        m["vorab"] = ist_vorab(m.get("id"), jetzt, m.get("cves"))
        m["bewertung"] = bewerte(m, reihe[:i])
    reihe = reihe[-BEHALTEN_MONATE:]
    for m in reihe[:-2]:
        m.pop("kandidaten", None)
    if not reihe:
        raise QuellFehler("keine Monatsberichte")
    return {"meta": {"quelle": "Microsoft Security Response Center (CVRF 3.0)", "quelle_url": MS_QUELLE, "listen_url": MS_LISTE,
                     "abgerufen_am": jetzt.isoformat(timespec="seconds"),
                     "hinweis": "Zählung je CVE; Chromium-Lücken im Edge und Linux-Paketlücken von Azure Linux sind ausgenommen und getrennt ausgewiesen. Schweregrad, Ausnutzung und Bekanntheit stammen vom Hersteller.",
                     "fehler": fehler},
            "monate": {m["id"]: m for m in reihe}}


# ---------- Support-Ende der Betriebssysteme (endoflife.date) ----------
LIFE_DATEI = WURZEL / "data" / "patches" / "lifecycle.json"
LIFE_QUELLE = "https://endoflife.date"
# (Kennung bei endoflife.date, Anzeigename, Gruppe, nur Zyklen mit LTS-Kennzeichen)
LIFE_PRODUKTE = (
    ("windows", "Windows", "os", False), ("windows-server", "Windows Server", "os", False),
    ("ubuntu", "Ubuntu", "os", False), ("debian", "Debian", "os", False), ("rhel", "Red Hat Enterprise Linux", "os", False),
    ("sles", "SUSE Linux Enterprise Server", "os", False), ("almalinux", "AlmaLinux", "os", False), ("rocky-linux", "Rocky Linux", "os", False),
    ("amazon-linux", "Amazon Linux", "os", False), ("macos", "Apple macOS", "os", False),
    ("ios", "Apple iOS", "os", False), ("ipados", "Apple iPadOS", "os", False),
    ("cisco-ios-xe", "Cisco IOS XE", "netz", False), ("fortios", "Fortinet FortiOS", "netz", False), ("panos", "Palo Alto PAN-OS", "netz", False),
    ("firefox", "Mozilla Firefox ESR", "browser", True),
    ("citrix-vad", "Citrix Virtual Apps and Desktops", "virt", False), ("esxi", "VMware ESXi", "virt", False),
    ("horizon", "VMware Horizon", "virt", False), ("vcenter", "VMware vCenter Server", "virt", False),
)
# Ohne Quelle bei endoflife.date (Stand 26.11.2026): wird auf der Seite offen so genannt, nichts geschätzt.
LIFE_OHNE_QUELLE = ("Ivanti", "SAP", "Microsoft Edge", "Citrix NetScaler")
LIFE_RUECK_TAGE = 400  # Einträge, deren Support vor mehr als gut einem Jahr endete, bleiben draußen


def lifecycle_zyklus(slug, e):
    """Ein Eintrag von endoflife.date -> kompakt; Datumsfelder, die „false“ oder fehlen, bleiben leer."""
    def d(x):
        return x if isinstance(x, str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}", x) else ""
    return {"zyklus": str(e.get("cycle", "")), "eol": d(e.get("eol")), "support": d(e.get("support")), "erweitert": d(e.get("extendedSupport")),
            "erschienen": d(e.get("releaseDate")), "lts": bool(e.get("lts")), "neueste": str(e.get("latest", ""))[:24],
            "offen": e.get("eol") is False, "name": str(e.get("codename", ""))[:40]}


def aktualisiere_lifecycle(alt, heute, jetzt, lade=lade_json):
    """Support-Ende je Produktzyklus. Je Produkt fail-soft: Schlägt ein Abruf fehl, bleibt der alte Eintrag."""
    alt = alt or {}
    produkte, fehler = dict(alt.get("produkte") or {}), []
    grenze = (heute - timedelta(days=LIFE_RUECK_TAGE)).isoformat()
    for slug, name, gruppe, nur_lts in LIFE_PRODUKTE:
        try:
            roh = lade("https://endoflife.date/api/%s.json" % slug)
            zyklen = [lifecycle_zyklus(slug, e) for e in roh if isinstance(e, dict)]
            zyklen = [z for z in zyklen if z["zyklus"] and (z["lts"] or not nur_lts)
                      and ((z["eol"] and max(z["eol"], z["erweitert"]) >= grenze) or z["offen"])]
            if not zyklen:
                raise QuellFehler("keine Einträge")
            produkte[slug] = {"name": name, "gruppe": gruppe, "zyklen": sorted(zyklen, key=lambda z: (z["eol"] or "9999-99-99", z["zyklus"]))}
        except Exception as ex:
            fehler.append("%s: %s" % (slug, ex))
    return {"meta": {"quelle": "endoflife.date (offene Daten, Herstellerangaben)", "quelle_url": LIFE_QUELLE, "abgerufen_am": jetzt.isoformat(timespec="seconds"),
                     "hinweis": "Support-Ende laut Herstellerangaben, gesammelt von endoflife.date. Erweiterter Support (ESU, ESM, Extended) nur, wenn dort ein Datum steht; „offen“ heißt: dort ist noch kein Ende genannt.", "ohne_quelle": list(LIFE_OHNE_QUELLE), "fehler": fehler},
            "produkte": produkte}


# ---------- Stufe 2 und 3: Distributionen und Hersteller ----------
UBUNTU_URL = "https://ubuntu.com/security/notices.json?limit=20&offset=%d"
UBUNTU_SEITEN = 20  # höchstens 400 Meldungen, genug für 30 Tage
REDHAT_URLS = ["https://access.redhat.com/hydra/rest/securitydata/csaf.json?after=%s", "https://access.redhat.com/hydra/rest/securitydata/cvrf.json?after=%s"]
REDHAT_CSV = ["https://security.access.redhat.com/data/csaf/v2/advisories/releases.csv", "https://security.access.redhat.com/data/csaf/v2/advisories/changes.csv"]  # releases: Veröffentlichungsdatum, changes: letzte Änderung
DEBIAN_URLS = ["https://www.debian.org/security/dsa-long.rdf", "https://www.debian.org/security/dsa.rdf", "https://www.debian.org/security/dsa-long.en.rdf", "https://www.debian.org/security/dsa.en.rdf"]
CISCO_URL = "https://sec.cloudapps.cisco.com/security/center/psirtrss20/CiscoSecurityAdvisory.xml"
SAP_URL = "https://support.sap.com/en/my-support/knowledge-base/security-notes-news/%s-%d.html"
HERSTELLER_DATEI = WURZEL / "data" / "patches" / "hersteller.json"
PRIO_DATEI = WURZEL / "data" / "patches" / "prioritaet.json"
FENSTER = 30




BROADCOM_URL = "https://support.broadcom.com/web/ecx/security-advisory/-/securityadvisory/getSecurityAdvisoryList"
BROADCOM_ANFRAGE = {"pageNumber": 0, "pageSize": 50, "searchVal": "", "segment": "VC", "sortInfo": {"column": "", "order": ""}}


def lade_post(url, daten):
    """POST mit JSON-Körper (Broadcom liefert die Liste der Meldungen nur so)."""
    req = urllib.request.Request(sicher.nur_https(url), data=json.dumps(daten).encode("utf-8"), method="POST",
                                 headers={"User-Agent": UA, "Accept": "application/json", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=120) as r:  # nosec B310 (Adresse über sicher.nur_https geprüft)
        return r.read()


def parse_broadcom(roh):
    """Antwort der Broadcom-Abfrage (Segment VC = VMware): data.list mit title 'VMSA-2026-0011: …', published '24 November 2026', severity, affectedCve, notificationUrl."""
    try:
        d = json.loads(roh.decode("utf-8") if isinstance(roh, (bytes, bytearray)) else roh)
        liste = d["data"]["list"]
    except (ValueError, KeyError, TypeError) as e:
        raise QuellFehler("Broadcom-Antwort nicht lesbar: %s" % type(e).__name__) from None
    if not isinstance(liste, list):
        raise QuellFehler("Broadcom-Antwort ohne Liste")
    stufe = {"critical": "kritisch", "important": "hoch", "high": "hoch", "moderate": "mittel", "medium": "mittel", "low": "niedrig"}
    out = []
    for e in liste:
        if not isinstance(e, dict):
            continue
        titel = re.sub(r"\s+", " ", str(e.get("title") or "")).strip()
        datum = _datum(str(e.get("published") or ""))
        link = str(e.get("notificationUrl") or "")
        if not titel or not datum or not link.startswith("https://support.broadcom.com/"):
            continue
        m = re.match(r"(VMSA-\d{4}-\d{3,5})", titel)
        out.append({"id": m.group(1) if m else str(e.get("documentId") or titel), "datum": datum, "titel": titel, "link": link,
                    "schwere": stufe.get(str(e.get("severity") or "").lower()), "cves": sorted(set(CVE_RE.findall(str(e.get("affectedCve") or "") + " " + titel)))})
    return out


BEKANNT_DATEI = WURZEL / "data" / "patches" / "bekannt.json"
BEKANNT_BASIS = "https://learn.microsoft.com/en-us/windows/release-health/"
BEKANNT_SEITEN = (("status-windows-11-25h2", "Windows 11 25H2"), ("status-windows-11-24h2", "Windows 11 24H2"), ("status-windows-11-23h2", "Windows 11 23H2"),
                  ("status-windows-10-22h2", "Windows 10 22H2"), ("status-windows-server-2025", "Windows Server 2025"), ("status-windows-server-2022", "Windows Server 2022"),
                  ("status-windows-10-1809-and-windows-server-2019", "Windows Server 2019"), ("status-windows-10-1607-and-windows-server-2016", "Windows Server 2016"))
BEKANNT_STATUS = {"confirmed": "bestaetigt", "investigating": "untersucht", "mitigated": "entschaerft", "mitigated external": "entschaerft", "resolved": "behoben", "resolved external": "behoben"}


def _zelle(z):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", z))).strip()


def parse_bekannt(html_text, seite):
    """Öffentliche Seite 'Windows release health' eines Produkts: Tabelle 'Known issues' mit Summary, Originating update, Status, Last updated.
    Liefert je Zeile Kennung (Anker), Titel, Status, KB und Build des auslösenden Updates, behebendes KB und Änderungsdatum.
    Eine erreichbare Seite ohne Tabelle heißt: keine bekannten Probleme (leere Liste). Fehlt die Überschrift, ist es nicht die erwartete Seite."""
    if not re.search(r"<h1[^>]*>[^<]*known issues", html_text, re.I) and not re.search(r"<h2[^>]*>\s*Known issues\s*</h2>", html_text, re.I):
        raise QuellFehler("Seite %s ohne erwartete Überschrift" % seite)
    m = re.search(r"<h2[^>]*>\s*Known issues\s*</h2>(.*?)(?:<h2|\Z)", html_text, re.S | re.I)
    tab = re.search(r"<table.*?</table>", m.group(1), re.S) if m else None
    out = []
    for zeile in re.findall(r"<tr.*?</tr>", tab.group(0), re.S) if tab else []:
        zellen = re.findall(r"<td[^>]*>(.*?)</td>", zeile, re.S)
        if len(zellen) < 4:
            continue
        anker = re.search(r'href="#([A-Za-z0-9_-]+)"', zellen[0])
        t = re.search(r"<(a|b|strong)\b[^>]*>(.*?)</\1>", zellen[0], re.S)
        titel = _zelle(t.group(2)) if t else _zelle(zellen[0])[:160]
        ursprung, status_roh = _zelle(zellen[1]), _zelle(zellen[2])
        sm = re.match(r"([A-Za-z ]+?)(?:\s+KB\d+|\s*$)", status_roh)
        status = BEKANNT_STATUS.get((sm.group(1) if sm else status_roh).strip().lower())
        kb, build = re.search(r"KB(\d{6,8})", ursprung), re.search(r"OS Builds? ([\d.]+)", ursprung)
        fix, ud, gd = re.search(r"KB(\d{6,8})", status_roh), re.search(r"(\d{4}-\d{2}-\d{2})", ursprung), re.search(r"(\d{4}-\d{2}-\d{2})", _zelle(zellen[3]))
        if not titel or not status or not gd:
            continue
        out.append({"id": anker.group(1) if anker else titel, "titel": titel, "status": status, "kb": "KB" + kb.group(1) if kb else None, "build": build.group(1) if build else None,
                    "update": ud.group(1) if ud else None, "fix_kb": "KB" + fix.group(1) if fix else None, "geaendert": gd.group(1),
                    "link": BEKANNT_BASIS + seite + ("#" + anker.group(1) if anker else "")})
    return out


def aktualisiere_bekannt(alt, jetzt, lade=None):
    """Bekannte Probleme nach Windows-Updates über alle Produktseiten; gleiches Problem (gleiche Kennung und gleicher Titel) wird zusammengefasst.
    Fällt eine Seite aus, bleiben ihre Einträge aus dem alten Stand stehen und die Seite wird als Fehler genannt."""
    lade = lade or lade_roh
    alt = alt or {}
    fehler, gruppen, ok = [], {}, []
    for seite, name in BEKANNT_SEITEN:
        try:
            zeilen = parse_bekannt(lade(BEKANNT_BASIS + seite).decode("utf-8", "replace"), seite)
            ok.append(name)
        except Exception as e:  # je Seite weich ausfallen: Netz, 404 (Produkt ohne Seite), geänderter Aufbau
            fehler.append("%s: %s" % (name, str(e)[:80] or type(e).__name__))
            zeilen = [dict(p2, **{"titel": p["titel"], "status": p["status"], "geaendert": p["geaendert"], "fix_kb": p.get("fix_kb"), "id": p["id"]})
                      for p in alt.get("probleme", []) for p2 in p.get("produkte", []) if p2.get("name") == name]
            for z in zeilen:
                z.pop("name", None)
        for z in zeilen:
            g = gruppen.setdefault((z["id"], z["titel"]), {"id": z["id"], "titel": z["titel"], "status": z["status"], "fix_kb": z.get("fix_kb"), "geaendert": z["geaendert"], "produkte": []})
            g["produkte"].append({"name": name, "kb": z.get("kb"), "build": z.get("build"), "update": z.get("update"), "link": z.get("link")})
            if z["geaendert"] > g["geaendert"]:
                g["geaendert"] = z["geaendert"]
            if z["status"] != "behoben":  # offen, sobald es auf einem Produkt offen ist
                g["status"] = z["status"] if g["status"] == "behoben" else g["status"]
    if not ok:
        raise QuellFehler("keine Seite lesbar: " + "; ".join(fehler)[:300])
    probleme = sorted(gruppen.values(), key=lambda g: (g["status"] == "behoben", g["geaendert"]), reverse=False)
    probleme.sort(key=lambda g: g["geaendert"], reverse=True)
    probleme.sort(key=lambda g: g["status"] == "behoben")
    return {"meta": {"abgerufen_am": jetzt.strftime("%Y-%m-%dT%H:%MZ"), "quelle": "Microsoft, Windows release health", "quelle_url": BEKANNT_BASIS, "seiten": ok, "fehler": fehler},
            "offen": sum(1 for g in probleme if g["status"] != "behoben"), "probleme": probleme}


def lade_roh(url):
    req = urllib.request.Request(sicher.nur_https(url), headers={"User-Agent": UA, "Accept": "*/*"})
    with urllib.request.urlopen(req, timeout=120) as r:  # nosec B310 (Adresse über sicher.nur_https geprüft)
        return r.read()


def _apple_details(items, heute, lade):
    """CVEs und gemeldete Ausnutzung aus den Detailseiten der Meldungen der letzten 30 Tage; Fehler je Seite lassen die Meldung ohne CVEs."""
    offen = [i for i in items if 0 <= (heute - i["datum"]).days < FENSTER and i["link"].startswith("https://support.apple.com/") and i["link"].rstrip("/") != APPLE_URL]
    for i in sorted(offen, key=lambda i: i["datum"], reverse=True)[:APPLE_DETAIL_MAX]:
        try:
            i["cves"], i["ausgenutzt"] = parse_apple_detail(lade(i["link"]).decode("utf-8", "replace"))
        except Exception:
            continue
    return items


def _mehrere(urls, parse, lade, name):
    """Mehrere Feeds derselben Quelle: was erreichbar ist, zählt; doppelte Kennungen nur einmal."""
    alle, fehler = {}, []
    for u in urls:
        try:
            for i in parse(lade(u)):
                alle.setdefault(i["id"], i)
        except Exception as e:
            fehler.append(str(e))
    if not alle:
        raise QuellFehler("%s: %s" % (name, "; ".join(fehler) or "keine Meldungen"))
    return list(alle.values())


def verdichte_quelle(items, heute, kev=()):
    """Zählung der Meldungen der letzten 7 und 30 Tage. Fehlt eine Angabe (z. B. Schweregrad), wird sie nicht geraten."""
    inner = [i for i in items if 0 <= (heute - i["datum"]).days < FENSTER]
    sieben = [i for i in inner if (heute - i["datum"]).days < 7]
    mit_sev = [i for i in inner if i["schwere"]]
    cves = set(c for i in inner for c in i["cves"])
    letzte = sorted(inner, key=lambda i: (i["datum"], i["id"]), reverse=True)[:10]
    kev = set(kev)
    mit_kev = [dict(id=i["id"], datum=i["datum"].isoformat(), titel=i["titel"][:140], link=i["link"], cves_kev=sorted(set(i["cves"]) & kev)[:6])
               for i in sorted(inner, key=lambda i: (i["datum"], i["id"]), reverse=True) if set(i["cves"]) & kev]
    # vom Hersteller als ausgenutzt gemeldet (bisher nur Apple, aus den Detailseiten)
    mit_aus = [dict(id=i["id"], datum=i["datum"].isoformat(), titel=i["titel"][:140], link=i["link"], cves_aus=sorted(i["ausgenutzt"])[:6])
               for i in sorted(inner, key=lambda i: (i["datum"], i["id"]), reverse=True) if i.get("ausgenutzt")]
    return {"im_kev_30": len(mit_kev), "im_kev_meldungen": mit_kev[:12], "ausgenutzt_30": len(mit_aus), "ausgenutzt_meldungen": mit_aus[:12], "neu_7": len(sieben), "neu_30": len(inner), "kritisch_30": len([i for i in inner if i["schwere"] == "kritisch"]) if mit_sev else None,
            "hoch_30": len([i for i in inner if i["schwere"] == "hoch"]) if mit_sev else None, "cves_30": len(cves),
            "schwere_bekannt": bool(mit_sev),
            "letzte": [{"id": i["id"], "datum": i["datum"].isoformat(), "titel": i["titel"][:140], "link": i["link"], "schwere": i["schwere"]} for i in letzte]}


QUELLEN = [
    {"id": "ubuntu", "bereich": "linux", "name": "Ubuntu Security Notices", "typ": "distribution", "url": "https://ubuntu.com/security/notices", "lizenz": "Lizenz nicht ausdrücklich geklärt, nur Zählung, Kennung, Titel, Datum, Link"},
    {"id": "debian", "bereich": "linux", "name": "Debian Security Advisories", "typ": "distribution", "url": "https://www.debian.org/security/", "lizenz": "Lizenz nicht ausdrücklich geklärt, nur Zählung, Kennung, Titel, Datum, Link"},
    {"id": "redhat", "bereich": "linux", "name": "Red Hat Security Advisories", "typ": "distribution", "url": "https://access.redhat.com/security/security-updates/", "lizenz": "Lizenz nicht ausdrücklich geklärt, nur Zählung, Kennung, Titel, Datum, Link"},
    {"id": "suse", "bereich": "linux", "name": "SUSE Security Updates", "typ": "distribution", "url": "https://www.suse.com/support/update/", "lizenz": "Lizenz nicht ausdrücklich geklärt, nur Zählung, Kennung, Titel, Datum, Link"},
    {"id": "alma", "bereich": "linux", "name": "AlmaLinux Errata", "typ": "distribution", "url": "https://errata.almalinux.org/", "lizenz": "Lizenz nicht ausdrücklich geklärt, nur Zählung, Kennung, Titel, Datum, Link"},
    {"id": "rocky", "bereich": "linux", "name": "Rocky Linux Errata", "typ": "distribution", "url": "https://errata.rockylinux.org/", "lizenz": "Lizenz nicht ausdrücklich geklärt, nur Zählung, Kennung, Titel, Datum, Link"},
    {"id": "amazon", "bereich": "linux", "name": "Amazon Linux Security Center", "typ": "distribution", "url": "https://alas.aws.amazon.com/", "lizenz": "Lizenz nicht ausdrücklich geklärt, nur Zählung, Kennung, Titel, Datum, Link"},
    {"id": "sap", "bereich": "anwendungen", "name": "SAP Security Patch Day", "typ": "hersteller", "url": "https://support.sap.com/en/my-support/knowledge-base/security-notes-news.html", "lizenz": "Öffentliche Monatsseite ohne Konto; nur Zählung, CVE, Priorität, Link. Die Sicherheitshinweise selbst liegen hinter SAP for Me."},
    {"id": "cisco", "bereich": "netzwerk", "name": "Cisco Security Advisories", "typ": "hersteller", "url": "https://sec.cloudapps.cisco.com/security/center/publicationListing.x", "lizenz": "Feed nennt nur ein Urheberrecht, keine Nutzungsbedingungen; nur Zählung, Kennung, Titel, Datum, Link"},
    {"id": "fortinet", "bereich": "netzwerk", "name": "Fortinet PSIRT Advisories", "typ": "hersteller", "url": "https://www.fortiguard.com/psirt", "lizenz": "Öffentlicher Feed des Herstellers, Nutzungsbedingungen nicht ausdrücklich geklärt; nur Zählung, Kennung, Titel, Datum, Link"},
    {"id": "paloalto", "bereich": "netzwerk", "name": "Palo Alto Networks Security Advisories", "typ": "hersteller", "url": "https://security.paloaltonetworks.com/", "lizenz": "Öffentlicher Feed des Herstellers, Nutzungsbedingungen nicht ausdrücklich geklärt; nur Zählung, Kennung, Titel, Datum, Link"},
    {"id": "vmware", "bereich": "virtualisierung", "name": "VMware Security Advisories (Broadcom)", "typ": "hersteller", "url": "https://support.broadcom.com/web/ecx/security-advisory?segment=VC", "lizenz": "Öffentliche Abfrage des Herstellers (von Broadcom dokumentiert, ohne Anmeldung), Nutzungsbedingungen nicht ausdrücklich geklärt; nur Zählung, Kennung, Titel, Datum, Schweregrad, Link"},
    {"id": "ivanti", "bereich": "fernwartung", "name": "Ivanti Security Advisories", "typ": "hersteller", "url": "https://www.ivanti.com/blog/topics/security-advisory", "lizenz": "Öffentlicher Feed des Herstellers, Nutzungsbedingungen nicht ausdrücklich geklärt; nur Zählung, Titel, Datum, Link"},
    {"id": "apple", "bereich": "arbeitsplatz", "name": "Apple Security Releases", "typ": "hersteller", "url": "https://support.apple.com/en-us/100100", "lizenz": "Öffentliche Übersichts- und Detailseiten, Nutzungsbedingungen nicht ausdrücklich geklärt; nur Zählung, Name, Datum, CVE-Kennungen, Link"},
    {"id": "chrome", "bereich": "arbeitsplatz", "name": "Chrome Releases (Stable, Extended Stable)", "typ": "hersteller", "url": "https://chromereleases.googleblog.com/", "lizenz": "Öffentlicher Atom-Feed des Herstellers, nur Versionsnummer, Kanal, Datum und Verweis"},
    {"id": "mozilla", "bereich": "arbeitsplatz", "name": "Mozilla Security Advisories (Firefox, Thunderbird)", "typ": "hersteller", "url": "https://www.mozilla.org/en-US/security/advisories/", "lizenz": "Öffentliche Übersichtsseite (Inhalte unter CC BY-SA); nur Zählung, Kennung, Titel, Datum, Link"},
]


def _hole_ubuntu(heute, lade):
    alle = []
    for seite in range(UBUNTU_SEITEN):
        teil = parse_ubuntu(json.loads(lade(UBUNTU_URL % (seite * 20)).decode("utf-8")))
        if not teil:
            break
        alle += teil
        if min(i["datum"] for i in teil) < heute - timedelta(days=FENSTER):
            break
    return list({i["id"]: i for i in alle}.values())  # doppelte Kennungen (Seitenüberlappung) nur einmal


def _hole_redhat(heute, lade):
    ab = (heute - timedelta(days=FENSTER + 2)).isoformat()
    letzter = None
    for u in REDHAT_URLS:
        try:
            alle = []
            for seite in range(1, 11):  # die Schnittstelle liefert höchstens 1000 je Seite
                teil = json.loads(lade((u % ab) + "&per_page=1000&page=%d" % seite).decode("utf-8"))
                alle.extend(teil if isinstance(teil, list) else [])
                if not isinstance(teil, list) or len(teil) < 1000:
                    break
            return list({i["id"]: i for i in parse_redhat(alle)}.values())
        except Exception as e:
            letzter = e
    for u in REDHAT_CSV:
        try:
            r = parse_redhat_csv(lade(u).decode("utf-8", "replace"))
            if r:
                return r
        except Exception as e:
            letzter = e
    raise QuellFehler("Red Hat: %s" % letzter)


def _hole_debian(heute, lade):
    letzter = None
    for u in DEBIAN_URLS:
        try:
            return parse_debian(lade(u))
        except Exception as e:
            letzter = e
    raise QuellFehler("Debian: %s" % letzter)


def _hole_sap(heute, lade):
    alle, fehler = [], None
    for rueck in (0, 1, 2):
        j, mo = heute.year, heute.month - rueck
        while mo < 1:
            mo, j = mo + 12, j - 1
        u = SAP_URL % (MONATE_EN[mo - 1], j)
        try:
            alle += parse_sap(lade(u).decode("utf-8", "replace"), u)
        except Exception as e:
            fehler = e
    if not alle and fehler:
        raise QuellFehler("SAP: %s" % fehler)
    return alle


def _hole_suse(heute, lade):
    vor = (heute.replace(day=1) - timedelta(days=1))
    urls = [SUSE_URL % (heute.year, MONATSNAMEN[heute.month - 1]), SUSE_URL % (vor.year, MONATSNAMEN[vor.month - 1])]
    return _mehrere(urls, lambda b: parse_suse(b.decode("utf-8", "replace")), lade, "SUSE")


def _hole_rocky(heute, lade):
    alle = {}
    for seite in range(15):
        teil = parse_rocky(json.loads(lade(ROCKY_URL % seite).decode("utf-8")))
        for i in teil:
            alle.setdefault(i["id"], i)
        if not teil or min(i["datum"] for i in teil) < heute - timedelta(days=FENSTER + 2):
            break
    return list(alle.values())


def _hole_feed(qid, lade):
    urls, muster = FEEDS[qid]
    fehler = None
    for u in urls:  # Ausweichadresse nur, wenn die erste nicht antwortet oder nichts liefert
        try:
            items = parse_feed(lade(u), qid, muster)
            if items:
                return items
        except Exception as e:
            fehler = e
    raise QuellFehler("%s: %s" % (qid, fehler or "keine Einträge erkannt"))


def hole_quelle(qid, heute, lade=lade_roh):
    # Reihenfolge wie bisher: erst die Einzelquellen, dann die Feeds, dann Mozilla und Apple
    einzel = {"ubuntu": lambda: _hole_ubuntu(heute, lade), "redhat": lambda: _hole_redhat(heute, lade),
              "debian": lambda: _hole_debian(heute, lade), "sap": lambda: _hole_sap(heute, lade),
              "suse": lambda: _hole_suse(heute, lade),
              "alma": lambda: _mehrere(ALMA_URLS, parse_alma, lade, "AlmaLinux"),
              "amazon": lambda: _mehrere(AMAZON_URLS, parse_amazon, lade, "Amazon Linux"),
              "rocky": lambda: _hole_rocky(heute, lade), "cisco": lambda: parse_cisco(lade(CISCO_URL))}
    if qid in einzel:
        return einzel[qid]()
    if qid in FEEDS:
        return _hole_feed(qid, lade)
    if qid == "vmware":  # im echten Lauf per POST; in Tests liefert der übergebene Lader die Antwort
        return parse_broadcom(lade_post(BROADCOM_URL, BROADCOM_ANFRAGE) if lade is lade_roh else lade(BROADCOM_URL))
    if qid == "chrome":
        return parse_chrome(lade(CHROME_URL))
    if qid == "mozilla":
        return parse_mozilla(lade(MOZILLA_URL).decode("utf-8", "replace"))
    if qid == "apple":
        return _apple_details(parse_apple(lade(APPLE_URL).decode("utf-8", "replace")), heute, lade)
    raise QuellFehler("unbekannte Quelle " + qid)


def aktualisiere_hersteller(alt, heute, jetzt, lade=lade_roh, kev=()):
    alt = alt or {}
    quellen = dict(alt.get("quellen", {}))
    for q in QUELLEN:
        vorher = quellen.get(q["id"], {})
        try:
            items = hole_quelle(q["id"], heute, lade)
            if not items:
                raise QuellFehler("keine Einträge erkannt")
            z = verdichte_quelle(items, heute, kev)
            if q["id"] == "chrome":
                z["kanaele"] = neueste_je_kanal(items)
            elif q["id"] == "apple":
                z["safari"] = neueste_safari(items)
            reihe = [p for p in vorher.get("reihe", []) if p["stand"] != heute.isoformat()]
            reihe.append({"stand": heute.isoformat(), "neu_30": z["neu_30"]})
            quellen[q["id"]] = dict(q, **z, abgerufen_am=jetzt.isoformat(timespec="seconds"), status="ok", reihe=reihe[-400:])
        except Exception as e:  # fail-soft je Quelle: alter Stand bleibt, Fehler wird vermerkt
            if vorher:
                quellen[q["id"]] = dict(vorher, bereich=q.get("bereich"), status="fehler", fehler=str(e)[:200])
            else:
                quellen[q["id"]] = dict(q, status="fehler", fehler=str(e)[:200], neu_7=None, neu_30=None, letzte=[])
    return {"meta": {"hinweis": "Nur Zählung und Verweise auf die Meldungen der Hersteller. Schweregrade stammen von den Herstellern und fehlen, wo sie nicht geliefert werden.",
                     "abgerufen_am": jetzt.isoformat(timespec="seconds")}, "quellen": quellen}


# ---------- Diese Woche zuerst ----------
EPSS_HOCH = 0.10
ZEIT_MS_TAGE = 30
ZEIT_HERSTELLER_TAGE = 14


def hole_epss(cves, lade=lade_json):
    """EPSS-Wahrscheinlichkeiten (FIRST) für die Kandidaten; Fehler führen nur zu fehlenden Werten."""
    import fetch_ausblick
    out, liste = {}, sorted(set(cves))
    for i in range(0, len(liste), 100):
        try:
            out.update(fetch_ausblick.parse_epss(lade("%s?cve=%s" % (fetch_ausblick.EPSS_URL, ",".join(liste[i:i + 100])))))
        except Exception:
            continue
    return out


CVSS_DATEI = WURZEL / "data" / "patches" / "cvss.json"
NVD_EINZEL = "https://services.nvd.nist.gov/rest/json/cves/2.0?cveId="


def hole_cvss(cves, cache, lade=lade_json, pause=6.5, maximum=20):
    """CVSS-Basiswerte aus der NVD für CVEs ohne bekannten Wert (Cache in data/patches/cvss.json). Fehler lassen den Wert offen."""
    import fetch_ausblick
    import time
    neu = 0
    for c in sorted(set(cves)):
        if c in cache or neu >= maximum:
            continue
        try:
            d = lade(NVD_EINZEL + c)
            vs = d.get("vulnerabilities") or []
            cache[c] = fetch_ausblick.cvss_wert((vs[0].get("cve") or {}).get("metrics")) if vs else None
        except Exception:
            continue
        neu += 1
        time.sleep(pause)
    return cache


STUFEN_NAMEN = {1: ("im CISA-KEV, nachweislich angegriffen", "in the CISA KEV, proven attacked"), 2: ("vom Hersteller als ausgenutzt gemeldet", "reported exploited by the vendor"),
                3: ("hohe Ausnutzungswahrscheinlichkeit (EPSS)", "high likelihood of exploitation (EPSS)"), 4: ("vom Hersteller als kritisch eingestuft", "rated critical by the vendor")}


def _pm(name):
    n = name.lower()
    return "apt" if ("ubuntu" in n or "debian" in n) else ("zypper" if "suse" in n else ("dnf/yum" if any(x in n for x in ("red hat", "alma", "rocky", "amazon")) else "Paketverwaltung"))


def _stufe_und_grund(k, kev, e):
    """Stufe und Begründung (de, en) einer Microsoft-Lücke; None, wenn sie in keine Stufe fällt."""
    if k["cve"] in kev or k.get("kev"):
        return 1, "Steht im CISA-KEV: Die Lücke wird nachweislich angegriffen.", "Listed in the CISA KEV: the flaw is proven to be attacked."
    if k["ausgenutzt"]:
        return 2, "Microsoft meldet aktive Ausnutzung.", "Microsoft reports active exploitation."
    if e is not None and e >= EPSS_HOCH:
        return 3, "Hohe Ausnutzungswahrscheinlichkeit (EPSS %d %%)." % round(e * 100), "High likelihood of exploitation (EPSS %d%%)." % round(e * 100)
    if k["schwere"] == "Critical":
        return 4, "Von Microsoft als kritisch eingestuft.", "Rated critical by Microsoft."
    return None


def _patch_text(k, pst):
    """Patch-Hinweis (de, en) zu einer Microsoft-Lücke mit vorhandenem Patch oder unbekanntem Stand."""
    if pst != "ja":
        return "Patch-Stand bei Microsoft prüfen", "Check patch status with Microsoft"
    kb = k.get("kb") or []
    ft = k.get("fix_text") or ""
    if ft.strip().lower() == "release notes":
        ft = ""
    if kb:
        return "Patch liegt vor: KB" + ", KB".join(kb), "Patch available: KB" + ", KB".join(kb)
    if any(f.get("build") for f in (k.get("fixe") or [])):
        bl = ", ".join(sorted({f["build"] for f in k["fixe"] if f.get("build")})[:3])
        return "Patch liegt vor: Office-Version " + bl, "Patch available: Office version " + bl
    if ft:
        return "Patch liegt vor: " + ft, "Patch available: " + ft
    return ("Update liegt vor, Microsoft nennt keine KB-Nummer (Office-/Cloud-Update, Details auf der Microsoft-Seite)",
            "Update available, Microsoft names no KB number (Office/cloud update, details on the Microsoft page)")


def _ms_kandidaten(ms_monate, kev, epss, heute, gesehen, kand, ohne):
    """Microsoft-Lücken der letzten Tage in Kandidaten und Liste ohne Patch einsortieren."""
    for m in ms_monate or []:
        try:
            tage = (heute - datetime.fromisoformat(str(m.get("erste_veroeffentlichung")).replace("Z", "+00:00")).date()).days
        except (TypeError, ValueError):
            continue
        if tage > ZEIT_MS_TAGE or tage < 0:
            continue
        for k in m.get("kandidaten", []):
            e = (epss.get(k["cve"]) or (None,))[0]
            wertung = _stufe_und_grund(k, kev, e)
            if wertung is None:
                continue
            stufe, g, ge = wertung
            if k["cve"] in gesehen:
                continue
            gesehen.add(k["cve"])
            pst = k.get("patch", "unbekannt")
            gemeinsam = {"stufe": stufe, "quelle": "Microsoft", "titel": k["titel"], "cves": [k["cve"]], "grund": g, "grund_en": ge,
                         "betrifft": ", ".join(k["familien"]), "datum": str(m.get("erste_veroeffentlichung"))[:10],
                         "link": "https://msrc.microsoft.com/update-guide/vulnerability/" + k["cve"]}
            if pst == "nein":
                ohne.append(gemeinsam)
                continue
            pt, pt_en = _patch_text(k, pst)
            kand.append({"stufe": stufe, "epss": e, "quelle": "Microsoft", "titel": k["titel"], "cves": [k["cve"]], "grund": g, "grund_en": ge,
                         "cvss_ms": k.get("cvss"), "patch": pst, "patch_text": pt, "patch_text_en": pt_en, "patch_link": k.get("fix_url") or next((f["url"] for f in (k.get("fixe") or []) if f.get("url")), ""), "fixe": k.get("fixe") or [], "monat": m.get("id"),
                         "betrifft": ", ".join(k["familien"]), "datum": str(m.get("erste_veroeffentlichung"))[:10],
                         "link": "https://msrc.microsoft.com/update-guide/vulnerability/" + k["cve"]})


def _apple_kandidaten(q, heute, gesehen, kand):
    """Apple: alle Meldungen eines Tages (iOS, macOS, Safari …) schließen meist dieselben Lücken und werden zu einem Eintrag
    zusammengefasst. Stufe 1, wenn eine Lücke im CISA-KEV steht, sonst Stufe 2, wenn Apple sie als ausgenutzt meldet."""
    tage = {}
    for art, feld in (("kev", "cves_kev"), ("aus", "cves_aus")):
        for x in q.get("im_kev_meldungen" if art == "kev" else "ausgenutzt_meldungen", []):
            try:
                alter = (heute - datetime.fromisoformat(x["datum"]).date()).days
            except (TypeError, ValueError):
                continue
            if alter > ZEIT_HERSTELLER_TAGE or alter < 0:
                continue
            t = tage.setdefault(x["datum"], {"kev": [], "aus": [], "namen": [], "links": []})
            t[art] += [c for c in x.get(feld, []) if c not in t[art]]
            if x["titel"] not in t["namen"]:
                t["namen"].append(x["titel"])
                t["links"].append(x["link"])
    for datum, t in sorted(tage.items(), reverse=True):
        kev_neu = [c for c in t["kev"] if c not in gesehen]
        aus_neu = [c for c in t["aus"] if c not in gesehen and c not in t["kev"]]
        if not kev_neu and not aus_neu:
            continue
        gesehen.update(kev_neu + aus_neu)
        namen = sorted(t["namen"])
        liste = ", ".join(namen[:6]) + (" und %d weitere" % (len(namen) - 6) if len(namen) > 6 else "")
        liste_en = ", ".join(namen[:6]) + (" and %d more" % (len(namen) - 6) if len(namen) > 6 else "")
        if kev_neu:
            n = len(kev_neu)
            g = "Schließt 1 Lücke aus dem CISA-KEV: nachweislich angegriffen." if n == 1 else "Schließt %d Lücken aus dem CISA-KEV: nachweislich angegriffen." % n
            ge = "Closes 1 flaw from the CISA KEV: proven to be attacked." if n == 1 else "Closes %d flaws from the CISA KEV: proven to be attacked." % n
        else:
            n = len(aus_neu)
            g = "Apple meldet, dass die Lücke ausgenutzt worden sein könnte." if n == 1 else "Apple meldet für %d Lücken, dass sie ausgenutzt worden sein könnten." % n
            ge = "Apple reports that the flaw may have been exploited." if n == 1 else "Apple reports that %d flaws may have been exploited." % n
        kand.append({"stufe": 1 if kev_neu else 2, "epss": None, "quelle": q["name"], "titel": "Apple-Updates: " + liste, "cves": kev_neu + aus_neu,
                     "grund": g, "grund_en": ge, "patch": "ja", "patch_text": "Updates liegen vor: " + liste, "patch_text_en": "Updates available: " + liste_en,
                     "betrifft": q["name"], "datum": datum, "link": t["links"][0] if len(t["links"]) == 1 else APPLE_URL})


def _hersteller_kandidaten(hersteller, heute, gesehen, kand):
    """Meldungen der Hersteller: KEV-Schließungen (Stufe 1), vom Hersteller als ausgenutzt gemeldet (Stufe 2, bisher Apple)
    und kritische Hersteller-Meldungen (Stufe 4)."""
    for q in (hersteller or {}).get("quellen", {}).values():
        if q.get("status") != "ok":
            continue
        if q.get("id") == "apple":
            _apple_kandidaten(q, heute, gesehen, kand)
        for x in ([] if q.get("id") == "apple" else q.get("im_kev_meldungen", [])):
            try:
                tage = (heute - datetime.fromisoformat(x["datum"]).date()).days
            except (TypeError, ValueError):
                continue
            neue = [c for c in x["cves_kev"] if c not in gesehen]
            if tage > ZEIT_HERSTELLER_TAGE or not neue:
                continue
            gesehen.update(neue)
            kand.append({"stufe": 1, "epss": None, "quelle": q["name"], "titel": x["titel"], "cves": neue,
                         "grund": ("Schließt 1 Lücke aus dem CISA-KEV: nachweislich angegriffen." if len(neue) == 1 else "Schließt %d Lücken aus dem CISA-KEV: nachweislich angegriffen." % len(neue)),
                         "grund_en": ("Closes 1 flaw from the CISA KEV: proven to be attacked." if len(neue) == 1 else "Closes %d flaws from the CISA KEV: proven to be attacked." % len(neue)),
                         **({"patch": "ja", "patch_text": "Paket-Update liegt vor (" + _pm(q["name"]) + "), Version steht in der Meldung", "patch_text_en": "Package update available (" + _pm(q["name"]) + "), version is in the advisory"} if q.get("typ") != "hersteller" else
                            {"patch": "pruefen", "patch_text": "Fix-Stand im Advisory prüfen", "patch_text_en": "Check fix status in the advisory"}), "betrifft": q["name"], "datum": x["datum"], "link": x["link"]})
        for x in q.get("letzte", []):
            if x.get("schwere") != "kritisch" or q.get("typ") != "hersteller":
                continue
            try:
                tage = (heute - datetime.fromisoformat(x["datum"]).date()).days
            except (TypeError, ValueError):
                continue
            if tage <= ZEIT_HERSTELLER_TAGE and x["id"] not in gesehen:
                gesehen.add(x["id"])
                kand.append({"stufe": 4, "epss": None, "quelle": q["name"], "titel": x["titel"], "cves": [], "grund": "Vom Hersteller als kritisch eingestuft.",
                             "grund_en": "Rated critical by the vendor.", "patch": "pruefen", "patch_text": "Fix-Stand im Advisory prüfen", "patch_text_en": "Check fix status in the advisory", "betrifft": q["name"], "datum": x["datum"], "link": x["link"]})


def _anreichern(kand, epss, cvss):
    """EPSS, CVSS und Stufennamen an jeden Kandidaten schreiben."""
    for k in kand:
        if k["epss"] is None:
            ev = [(epss.get(c) or (None,))[0] for c in k["cves"]]
            ev = [x for x in ev if x is not None]
            k["epss"] = max(ev) if ev else None
        w = [{"cve": c, "score": cvss.get(c)} for c in k["cves"]]
        if k.get("cvss_ms") is not None:
            w = [{"cve": k["cves"][0], "score": k["cvss_ms"]}]
        w = [x for x in w if x["score"] is not None]
        k["cvss"] = sorted(w, key=lambda x: -x["score"])[:3]
        k["cvss_max"] = k["cvss"][0]["score"] if k["cvss"] else None
        k["stufe_name"] = STUFEN_NAMEN[k["stufe"]][0]
        k["stufe_name_en"] = STUFEN_NAMEN[k["stufe"]][1]
        k.pop("cvss_ms", None)


def priorisiere(ms_monate, hersteller, kev, epss, heute, maximum=24, cvss=None):
    """Rangliste nach festen Regeln: 1 im KEV (nachweislich angegriffen), 2 vom Hersteller als ausgenutzt gemeldet,
    3 EPSS ab 10 %, 4 vom Hersteller als kritisch eingestuft. Innerhalb einer Stufe nach EPSS, dann nach Kennung."""
    kev = set(kev)
    cvss = cvss or {}
    kand, gesehen, ohne = [], set(), []
    _ms_kandidaten(ms_monate, kev, epss, heute, gesehen, kand, ohne)
    _hersteller_kandidaten(hersteller, heute, gesehen, kand)
    _anreichern(kand, epss, cvss)
    kand.sort(key=lambda k: (k["stufe"], -(k["epss"] or 0), -(k["cvss_max"] or 0), k["cves"][0] if k["cves"] else k["titel"]))
    for i, k in enumerate(kand[:maximum], 1):
        k["rang"] = i
    return {"stand": heute.isoformat(), "regeln": "Nur Lücken, für die ein Patch vorliegt oder im Advisory zu prüfen ist. Stufe 1 im CISA-KEV, 2 vom Hersteller als ausgenutzt gemeldet, 3 EPSS ab 10 %, 4 vom Hersteller als kritisch eingestuft. Innerhalb einer Stufe nach EPSS, dann nach CVSS, dann nach Kennung",
            "gesamt": len(kand), "liste": kand[:maximum], "ohne_patch": sorted(ohne, key=lambda k: (k["stufe"], k["cves"][0]))[:6]}


def kev_cves():
    try:
        kev = json.loads((WURZEL / "data" / "kev" / "kev.json").read_text(encoding="utf-8"))
        return [x["cve"] for x in kev["eintraege"]]
    except (OSError, ValueError, KeyError):
        return []


def main():
    jetzt = datetime.now(timezone.utc)
    alt = lese_datei(MS_DATEI)
    try:
        liste = lade_json(MS_LISTE)
        neu = aktualisiere(alt, liste, lade_json, kev_cves(), jetzt)
        MS_DATEI.parent.mkdir(parents=True, exist_ok=True)
        MS_DATEI.write_text(json.dumps(neu, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
        letzter = list(neu["monate"].values())[-1]
        print("Microsoft-Patches: %d Monate, zuletzt %s mit %d CVEs (%d ausgenutzt)" % (len(neu["monate"]), letzter["id"], letzter["cves"], letzter["ausgenutzt"]))
        for f in neu["meta"]["fehler"]:
            print("  Fehler:", f)
    except Exception as e:
        print("Microsoft-Patches: Abruf fehlgeschlagen, alter Stand bleibt (%s)" % e)
    try:
        lc = aktualisiere_lifecycle(lese_datei(LIFE_DATEI), jetzt.date(), jetzt)
        LIFE_DATEI.write_text(json.dumps(lc, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
        print("Support-Ende: %s%s" % (", ".join("%s %d" % (k, len(v["zyklen"])) for k, v in lc["produkte"].items()), ("; Fehler: " + "; ".join(lc["meta"]["fehler"])) if lc["meta"]["fehler"] else ""))
    except Exception as e:
        print("Support-Ende: Fehler (%s)" % e)
    try:
        bk = aktualisiere_bekannt(lese_datei(BEKANNT_DATEI), jetzt)
        BEKANNT_DATEI.write_text(json.dumps(bk, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
        print("Bekannte Probleme: %d, davon %d offen; Seiten %d%s" % (len(bk["probleme"]), bk["offen"], len(bk["meta"]["seiten"]), ("; Fehler: " + "; ".join(bk["meta"]["fehler"])) if bk["meta"]["fehler"] else ""))
    except Exception as e:
        print("Bekannte Probleme: Abruf fehlgeschlagen, alter Stand bleibt (%s)" % e)
    try:
        hs = aktualisiere_hersteller(lese_datei(HERSTELLER_DATEI), jetzt.date(), jetzt, kev=kev_cves())
        HERSTELLER_DATEI.parent.mkdir(parents=True, exist_ok=True)
        HERSTELLER_DATEI.write_text(json.dumps(hs, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
        for k, q in hs["quellen"].items():
            print("  %s: %s, neu 7 Tage %s, 30 Tage %s%s" % (k, q["status"], q.get("neu_7"), q.get("neu_30"), (" (%s)" % q["fehler"]) if q.get("fehler") else ""))
    except Exception as e:
        print("Hersteller-Patches: Fehler (%s)" % e)
    try:
        ms = lese_datei(MS_DATEI) or {}
        hs = lese_datei(HERSTELLER_DATEI) or {}
        kev = set(kev_cves())
        monate = list((ms.get("monate") or {}).values())
        kand = [k["cve"] for m in monate[-2:] for k in m.get("kandidaten", [])]
        epss = hole_epss(kand + [c for q in (hs.get("quellen") or {}).values() for x in q.get("im_kev_meldungen", []) + q.get("ausgenutzt_meldungen", []) for c in x.get("cves_kev", []) + x.get("cves_aus", [])])
        vorab = priorisiere(monate, hs, kev, epss, jetzt.date())
        cache = lese_datei(CVSS_DATEI) or {}
        brauch = [c for k in vorab["liste"] if k.get("cvss_max") is None for c in k["cves"][:3]]
        try:
            hole_cvss(brauch, cache)
            CVSS_DATEI.write_text(json.dumps(cache, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
        except Exception as e:
            print("CVSS: Fehler (%s)" % e)
        pr = priorisiere(monate, hs, kev, epss, jetzt.date(), cvss=cache)
        PRIO_DATEI.write_text(json.dumps(pr, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
        print("Priorität: %d Einträge insgesamt, %d angezeigt, EPSS für %d Kandidaten" % (pr["gesamt"], len(pr["liste"]), len(epss)))
    except Exception as e:
        print("Priorität: Fehler (%s)" % e)
    return 0


if __name__ == "__main__":
    sys.exit(main())
