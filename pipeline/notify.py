#!/usr/bin/env python3
"""Meldet Neues in einen Telegram-Kanal (nur Standardbibliothek).

Wenig Rauschen: sofort gesendet wird nur
  - ein Wechsel der Stufe
  - ein neuer KEV-Eintrag mit bekannter Ransomware-Nutzung
Alles andere Neue (KEV, kritische CERT-Bund-Warnungen, EU-KEV) wird gesammelt und einmal
täglich in einer Tageslage gesendet (ab 06:00 deutscher Zeit, also vor 07:00), aber nur, wenn sich gegenüber
der letzten Meldung etwas geändert hat. Ohne Änderung kommt keine Nachricht.

Zustand: data/notify_state.json. Beim ersten Lauf wird nur der Stand gemerkt, nichts gesendet.
Ohne TELEGRAM_BOT_TOKEN und TELEGRAM_CHAT_ID wird nur angezeigt, was gesendet würde, und der Zustand bleibt unverändert.
Schlägt das Senden fehl, bleibt der Zustand unverändert, der nächste Lauf versucht es erneut.
"""
import html
import json
import time
import os
import sys
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fetch_patches  # noqa: E402

WURZEL = Path(__file__).resolve().parent.parent
ZUSTAND = WURZEL / "data" / "notify_state.json"
SEITE = "https://cyberlage.org"
STUFENNAME = {"niedrig": "niedrig", "erhoeht": "erhöht", "ruhig": "ruhig", "unauffaellig": "unauffällig", "angespannt": "angespannt", "hoch": "hoch", "ausserordentlich": "außergewöhnlich", None: "keine Bewertung"}
TAGESLAGE_AB = 6  # volle Stunde, deutsche Zeit
MAX_ZEILEN = 10
MAX_ZEICHEN = 3800  # Telegram erlaubt 4096


def e(t):
    return html.escape(str(t), quote=False)


def verweis(url, text):
    """Link für Telegram (HTML-Modus). Nur https-Adressen werden zum Link, Anführungszeichen in der Adresse werden maskiert;
    sonst steht nur der Text da. Die Adressen kommen aus fremden Quellen."""
    url = str(url or "")
    if not url.startswith("https://"):
        return e(text)
    return '<a href="%s">%s</a>' % (html.escape(url, quote=True), e(text))


def lese(pfad, vorgabe):
    try:
        return json.loads(Path(pfad).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return vorgabe


def kuerzen(zeilen, kopf, fuss=""):
    sichtbar = zeilen[:MAX_ZEILEN]
    text = kopf + "\n" + "\n".join(sichtbar)
    if len(zeilen) > MAX_ZEILEN:
        text += f"\n… und {len(zeilen) - MAX_ZEILEN} weitere, alle auf {SEITE}"
    if fuss:
        text += "\n\n" + fuss
    return text[:MAX_ZEICHEN]


def zeile_kev(x):
    return (f"• {e(x['hersteller'])} {e(x['produkt'])} – {verweis('https://nvd.nist.gov/vuln/detail/' + str(x['cve']), x['cve'])}"
            + (" – <b>Ransomware bekannt</b>" if x["ransomware_bekannt"] else ""))


def abschnitt(zeilen, kopf):
    if not zeilen:
        return ""
    text = kopf + "\n" + "\n".join(zeilen[:MAX_ZEILEN])
    if len(zeilen) > MAX_ZEILEN:
        text += f"\n… und {len(zeilen) - MAX_ZEILEN} weitere, alle auf {SEITE}"
    return text


def zahl(n):
    return f"{n:,}".replace(",", ".") if isinstance(n, int) else "–"


MONAT_DE = {"Jan": "Januar", "Feb": "Februar", "Mar": "März", "Apr": "April", "May": "Mai", "Jun": "Juni", "Jul": "Juli", "Aug": "August", "Sep": "September", "Oct": "Oktober", "Nov": "November", "Dec": "Dezember"}


def monatsname(kennung):
    """„2026-Mar“ -> „März 2026“; Unbekanntes bleibt unverändert."""
    jahr, _, mon = str(kennung).partition("-")
    return "%s %s" % (MONAT_DE[mon], jahr) if mon in MONAT_DE and jahr.isdigit() else str(kennung)


def _nachtrag_zeile(k, m, frueher):
    """Kurzzeile für die Tageslage: Nachtrag ohne ausgenutzte Lücke."""
    n = m["nachtraege"][-1].get("neue_cves")
    bekannt = set((frueher.get("cves") or "").split())
    neue = [str(c) for c in (m.get("cve_liste") or []) if str(c) not in bekannt] if bekannt else []
    return f"• {e(monatsname(k))}: {zahl(n)} {'Lücke' if n == 1 else 'Lücken'} nachträglich ergänzt" + (" (" + ", ".join(verweis("https://msrc.microsoft.com/update-guide/vulnerability/" + c, c) for c in neue[:4]) + ")" if neue else "") + ", keine als ausgenutzt gekennzeichnet"


def _nachtrag_text(k, m, frueher):
    """Meldung, wenn Microsoft ein älteres Monatsdokument nachträglich ergänzt hat. Das ist weder ein neuer Patch Day noch ein Notfall-Patch (Out-of-Band)."""
    x = m["nachtraege"][-1]
    n = x.get("neue_cves")
    bekannt = set((frueher.get("cves") or "").split())
    neue = [c for c in (m.get("cve_liste") or []) if str(c) not in bekannt] if bekannt else []
    ausg = x.get("ausgenutzt_neu")
    zeilen = [f"<b>Microsoft Patch Day {e(monatsname(k))}: nachträglich ergänzt</b>",
              f"Microsoft hat das Dokument zu diesem Patch Day später geändert. Neu dazugekommen: {zahl(n)} {'Lücke' if n == 1 else 'Lücken'}"
              + (": " + ", ".join(verweis("https://msrc.microsoft.com/update-guide/vulnerability/" + str(c), c) for c in neue[:6]) + (f" und {len(neue) - 6} weitere" if len(neue) > 6 else "") if neue else "") + ".",
              (f"Davon als ausgenutzt gekennzeichnet: <b>{zahl(ausg)}</b>." if ausg else "Davon als ausgenutzt gekennzeichnet: keine."),
              "Das ist kein neuer Patch Day und kein außerplanmäßiger Notfall-Patch.",
              f"{SEITE}/#patches"]
    return "\n".join(zeilen)


def _melde_stand(m):
    """Die Zahlen, mit denen die Patch-Day-Meldung rausging."""
    return {"cves": m.get("cves"), "kritisch": (m.get("schwere") or {}).get("Critical"), "ausgenutzt": m.get("ausgenutzt"),
            "oeffentlich_bekannt": m.get("oeffentlich_bekannt"), "im_kev": m.get("im_kev"), "ausgenutzt_cves": sorted(m.get("ausgenutzt_cves") or [])}


def _review_text(k, m, zust, jetzt):
    """Review am Tag nach dem Patch Day (ab 12 Uhr UTC, bis 3 Tage danach, einmal): Microsoft ändert Einträge gern noch am Folgetag. Nennt, was sich gegenüber der Patch-Day-Meldung geändert hat."""
    melde = zust.get("melde")
    tag = fetch_patches.patch_day_zeit(k)
    if not melde or zust.get("review") or m.get("vorab") or not tag:
        return None
    if not (tag.replace(hour=12, minute=0) + timedelta(days=1) <= jetzt <= tag + timedelta(days=3)):
        return None
    jetzt_stand = _melde_stand(m)
    aend = [f"{name} {zahl(melde.get(f))} → <b>{zahl(jetzt_stand.get(f))}</b>"
            for f, name in (("cves", "CVEs"), ("kritisch", "kritisch"), ("ausgenutzt", "ausgenutzt"), ("oeffentlich_bekannt", "öffentlich bekannt"), ("im_kev", "im CISA-KEV"))
            if melde.get(f) != jetzt_stand.get(f)]
    neu_aus = [c for c in jetzt_stand["ausgenutzt_cves"] if c not in set(melde.get("ausgenutzt_cves") or [])]
    zeilen = [f"<b>Microsoft Patch Day {e(k)}: Review nach einem Tag</b>",
              f"Stand jetzt: {zahl(jetzt_stand['cves'])} CVEs, davon {zahl(jetzt_stand['kritisch'])} kritisch; ausgenutzt: <b>{zahl(jetzt_stand['ausgenutzt'])}</b>, öffentlich bekannt: {zahl(jetzt_stand['oeffentlich_bekannt'])}, im CISA-KEV: <b>{zahl(jetzt_stand['im_kev'])}</b>.",
              ("Geändert seit der Patch-Day-Meldung: " + ", ".join(aend) + ".") if aend else "Seit der Patch-Day-Meldung hat sich an diesen Zahlen nichts geändert."]
    if neu_aus:
        zeilen.append("Neu als ausgenutzt: " + ", ".join(verweis("https://msrc.microsoft.com/update-guide/vulnerability/" + c, c) for c in neu_aus[:6]))
    zeilen.append(f"Empfehlung: {e((m.get('bewertung') or {}).get('empfehlung', ''))}\n{SEITE}/#patches")
    return "\n".join(zeilen)


def _tage_seit(m, jetzt):
    """Tage seit der ersten Veröffentlichung des Monatsdokuments; 999, wenn das Datum fehlt oder unlesbar ist."""
    try:
        return (jetzt.date() - datetime.fromisoformat(str(m.get("erste_veroeffentlichung")).replace("Z", "+00:00")).date()).days
    except (TypeError, ValueError):
        return 999


def _patch_day_text(k, m, b, vorab):
    """Meldung zum Patch Day (oder Vorabinfo davor) eines Monatsdokuments."""
    zeilen = [f"{'Bisher bekannt: ' if vorab else ''}{zahl(m['cves'])} CVEs, davon {zahl(m['schwere'].get('Critical'))} kritisch",
              f"ausgenutzt: <b>{zahl(m['ausgenutzt'])}</b>, öffentlich bekannt: {zahl(m['oeffentlich_bekannt'])}, im CISA-KEV: <b>{zahl(m['im_kev'])}</b>"]
    if not vorab:
        zeilen.append(f"Umfang: {e(b.get('groesse', '–'))}, Dringlichkeit: <b>{e(b.get('dringlichkeit', '–'))}</b>")
    zeilen.append(f"Empfehlung: {e(b.get('empfehlung', ''))}")
    if m.get("ausgenutzt_cves"):
        zeilen.append("Ausgenutzt: " + ", ".join(verweis("https://msrc.microsoft.com/update-guide/vulnerability/" + str(c), c) for c in m["ausgenutzt_cves"][:6]))
    kopf = f"<b>Microsoft Patch Day {e(k)}: Vorabinfo, noch keine Patches</b>" if vorab else f"<b>Microsoft Patch Day {e(k)}</b>"
    return kopf + "\n" + "\n".join(zeilen) + f"\nNicht mitgezählt: Chromium (Edge) und Azure-Linux-Paketlücken.\n{SEITE}/#patches"


def patch_nachrichten(lage, alt, jetzt, leise=None):
    """Meldungen zu Microsoft-Patch-Days und späteren Nachträgen (Microsoft ergänzt ein älteres Monatsdokument; kein Notfall-Patch). alt = {"ms": {id: {"aktuell", "nachtraege"}}} oder None.
    Gibt (nachrichten, neuer_stand) zurück. Ohne früheren Stand wird nur gemerkt (kein Rückblick-Spam), neue Monate nur bis 10 Tage nach Veröffentlichung gemeldet."""
    monate = ((((lage or {}).get("patches") or {}).get("microsoft") or {}).get("monate")) or {}
    # "cves": die Kennungen des Monatsdokuments in einer Zeile, damit ein Nachtrag mit Namen gemeldet werden kann
    neu = {"ms": {k: {"aktuell": m.get("aktuell"), "nachtraege": len(m.get("nachtraege") or []), "cves": " ".join(sorted(str(c) for c in (m.get("cve_liste") or []))), "vorab": bool(m.get("vorab"))} for k, m in monate.items() if m.get("cves")}}
    if alt is None or "ms" not in alt:
        return [], neu
    nachrichten = []
    for k, m in sorted(monate.items(), key=lambda kv: str(kv[1].get("erste_veroeffentlichung"))):
        frueher = alt["ms"].get(k)
        b = m.get("bewertung") or {}
        tage = _tage_seit(m, jetzt)
        if not m.get("cves"):
            continue  # vorab angelegtes Monatsdokument ohne gezählte Lücken: noch kein Patch Day
        if frueher:
            neu["ms"][k].update({x: frueher[x] for x in ("melde", "review") if frueher.get(x)})
        if (frueher is None or (frueher.get("vorab") and not m.get("vorab"))) and 0 <= tage <= 10:
            # Vorabinfo (vor dem Patch Day) und die eigentliche Patch-Day-Meldung sind zwei Meldungen; die erste sagt ausdrücklich, dass es noch keine Patches gibt
            vorab = bool(m.get("vorab"))
            nachrichten.append(_patch_day_text(k, m, b, vorab))
            if not vorab:
                neu["ms"][k]["melde"] = _melde_stand(m)  # Zahlen der Patch-Day-Meldung, für die Review am Folgetag
        elif frueher is not None and len(m.get("nachtraege") or []) > frueher.get("nachtraege", 0):
            if leise is not None and not (m["nachtraege"][-1].get("ausgenutzt_neu") or 0):
                leise.append(_nachtrag_zeile(k, m, frueher))  # nichts Ausgenutztes: kein Alarm, nur Zeile in der Tageslage
            else:
                nachrichten.append(_nachtrag_text(k, m, frueher))
        review = _review_text(k, m, neu["ms"][k], jetzt)
        if review:
            nachrichten.append(review)
            neu["ms"][k]["review"] = True
    return nachrichten, neu


def fazit_kombi(lage):
    f = (lage or {}).get("fazit") or {}
    return "|".join(str(f.get(k)) for k in ("ampel", "kev_stufe", "tempo_stufe")) if f else None


def zuerst_zeilen(lage, n=3):
    liste = ((((lage or {}).get("patches") or {}).get("prioritaet") or {}).get("liste")) or []
    return [f"{k['rang']}. {e(k['quelle'])}: {verweis(k['link'], (k['cves'] or [k['titel']])[0])} – {e(k['grund'])} {e(k.get('patch_text', ''))}." for k in liste[:n]]


def ermittle(kev, bsi, eu, lage, zustand, jetzt):
    """Gibt (nachrichten, neuer_zustand) zurück. Reine Funktion, gut testbar.

    Sofort gesendet wird nur, was Alarm ist: Stufenwechsel und neue KEV-Einträge mit
    bekannter Ransomware-Nutzung. Alles andere Neue sammelt sich in "offen" und geht
    einmal täglich (ab 07:00 UTC) in einer Tageslage hinaus."""
    kev_ids = [x["cve"] for x in kev["eintraege"]]
    bsi_ids = [x["id"] for x in (bsi or {}).get("eintraege", [])]
    eu_ids = [x["id"] for x in (eu or {}).get("eintraege", [])]
    stufe = lage.get("stufe")
    neu_zustand = {"gesehen": {"kev": kev_ids, "bsi": bsi_ids, "eu": eu_ids}, "stufe": stufe,
                   "zusammenfassung": zustand.get("zusammenfassung") if zustand else None,
                   "offen": {"kev": [], "bsi": [], "eu": [], "ms": []}}
    leise = []
    patch_msgs, patch_neu = patch_nachrichten(lage, (zustand or {}).get("patches"), jetzt, leise)
    neu_zustand["patches"] = patch_neu
    neu_zustand["fazit_gesendet"] = (zustand or {}).get("fazit_gesendet")
    neu_zustand["zuerst_gesendet"] = (zustand or {}).get("zuerst_gesendet")
    nachrichten = []
    if zustand is None:  # erster Lauf: nur merken
        neu_zustand["zusammenfassung"] = jetzt.date().isoformat()
        neu_zustand["zuerst_gesendet"] = zuerst_schluessel(lage)
        neu_zustand["fazit_gesendet"] = fazit_kombi(lage)
        return [], neu_zustand
    g = zustand.get("gesehen", {})
    offen = {k: list((zustand.get("offen") or {}).get(k, [])) for k in ("kev", "bsi", "eu", "ms")}
    offen["ms"] += leise
    nachrichten += _neue_meldungen(kev, bsi, eu, g, offen)
    nachrichten += patch_msgs
    if _stufe_melden(zustand, stufe, neu_zustand):
        nachrichten.append(f"<b>Dreier-Pegel geändert:</b> {STUFENNAME.get(zustand.get('stufe'), e(zustand.get('stufe')))} → "
                           f"<b>{STUFENNAME.get(stufe, e(stufe))}</b>\n{e(lage.get('stufe_begruendung', ''))}\n{SEITE}")

    lokal = jetzt.astimezone(ZoneInfo("Europe/Berlin"))  # Tageslage ab 06:00 deutscher Zeit, damit sie vor 07:00 da ist
    heute = lokal.date().isoformat()
    if zustand.get("zusammenfassung") != heute and lokal.hour >= TAGESLAGE_AB:
        tages = _tageslage(lage, zustand, stufe, lokal, offen, neu_zustand)
        if tages:
            nachrichten.append(tages)
        neu_zustand["zusammenfassung"] = heute
        offen = {"kev": [], "bsi": [], "eu": [], "ms": []}
    neu_zustand["offen"] = offen
    return nachrichten, neu_zustand


STUFE_LAEUFE = 2  # eine neue Stufe wird erst gemeldet, wenn sie in so vielen aufeinanderfolgenden Läufen (2 Stunden Abstand) bestand: gegen Flattern an der Grenze


def _stufe_melden(zustand, stufe, neu_zustand):
    """True, wenn der Stufenwechsel jetzt zu melden ist. Setzt in neu_zustand die gemeldete Stufe ("stufe") und den Kandidaten.
    "außergewöhnlich" (ausserordentlich) wird sofort gemeldet, beim Hin- wie beim Zurückwechseln."""
    alt = zustand.get("stufe")
    if alt == stufe:
        neu_zustand["stufe"], neu_zustand["stufe_kandidat"] = alt, None
        return False
    k = zustand.get("stufe_kandidat") or {}
    n = k.get("n", 0) + 1 if k.get("wert") == stufe else 1
    if n >= STUFE_LAEUFE or "ausserordentlich" in (alt, stufe):
        neu_zustand["stufe"], neu_zustand["stufe_kandidat"] = stufe, None
        return True
    neu_zustand["stufe"], neu_zustand["stufe_kandidat"] = alt, {"wert": stufe, "n": n}
    return False


def _neue_meldungen(kev, bsi, eu, g, offen):
    """Sammelt Neues in `offen` (verändert es) und gibt die Sofort-Alarme zurück."""
    nachrichten = []
    neu_kev = [x for x in kev["eintraege"] if x["cve"] not in set(g.get("kev", []))]
    neu_kev.sort(key=lambda x: (x["hersteller"], x["cve"]))
    alarm = [x for x in neu_kev if x["ransomware_bekannt"]]
    offen["kev"] += [zeile_kev(x) for x in neu_kev if not x["ransomware_bekannt"]]
    if alarm:
        nachrichten.append(kuerzen([zeile_kev(x) for x in alarm],
                                   f"<b>Alarm: {len(alarm)} neu im CISA-KEV, in Ransomware-Kampagnen genutzt</b>",
                                   "Quelle: CISA KEV (CC0)"))
    alt_bsi = set(g.get("bsi", []))
    offen["bsi"] += [f"• {verweis(x['link'], x['titel'])}" for x in (bsi or {}).get("eintraege", [])
                     if x["id"] not in alt_bsi and x["schwere"] == "kritisch"]
    alt_eu = set(g.get("eu", []))
    offen["eu"] += [f"• {e(', '.join(x['hersteller']) or '–')} – {verweis(x['link'], (x['cve'] or [x['id']])[0])}"
                    for x in (eu or {}).get("eintraege", []) if x["id"] not in alt_eu]
    return nachrichten


def zuerst_schluessel(lage, n=3):
    """Kennungen der obersten Einträge von „zuerst patchen“, um zu erkennen, was seit der letzten Meldung wirklich neu ist."""
    liste = ((((lage or {}).get("patches") or {}).get("prioritaet") or {}).get("liste")) or []
    return [str((k.get("cves") or [k.get("titel")])[0]) for k in liste[:n]]


def _tageslage(lage, zustand, stufe, lokal, offen, neu_zustand):
    """Baut die Tageslage, aber nur, wenn sich seit der letzten gesendeten Meldung etwas geändert hat; sonst None (keine Nachricht).
    Geändert heißt: neuer Eintrag (KEV, CERT-Bund, EU-KEV, Microsoft-Nachtrag), neuer Eintrag bei „zuerst patchen“ oder neues Fazit.
    Ein Stufenwechsel geht schon als eigene Meldung raus. Gleiches wird nie wiederholt."""
    zeilen = []
    kombi = fazit_kombi(lage)
    if kombi and kombi != zustand.get("fazit_gesendet"):
        f = lage["fazit"]
        zeilen.append("<b>Fazit neu</b>" + (" (vorläufig)" if f.get("status") == "vorlaeufig" else "") + f": {e(f['text'])}\nFür Verteidiger: {e(f['hinweis'])}")
        neu_zustand["fazit_gesendet"] = kombi
    # Erster Lauf nach der Umstellung: Stand nur merken, nicht als neu melden
    aktuell = zuerst_schluessel(lage)
    gesendet = zustand.get("zuerst_gesendet")
    neu_zustand["zuerst_gesendet"] = aktuell
    if gesendet is not None:
        liste = ((((lage or {}).get("patches") or {}).get("prioritaet") or {}).get("liste")) or []
        z = [zl for zl, key in zip(zuerst_zeilen(lage), aktuell) if key not in set(gesendet)]
        if z:
            zeilen.append("<b>Neu bei „zuerst patchen“</b>\n" + "\n".join(z) + f"\n{SEITE}/#patches")
    for liste, kopf in ((offen["kev"], f"<b>Neu im CISA-KEV ({len(offen['kev'])})</b>"),
                        (offen["bsi"], f"<b>CERT-Bund, neu kritisch ({len(offen['bsi'])})</b>"),
                        (offen["eu"], f"<b>Neu im EU-KEV ({len(offen['eu'])})</b>"),
                        (offen["ms"], f"<b>Microsoft, älterer Patch Day ergänzt ({len(offen['ms'])})</b>")):
        if liste:
            zeilen.append(abschnitt(liste, kopf))
    if not zeilen:
        return None
    pegel = (lage.get("pegel") or {}).get("wert")
    kopf = f"<b>Cyberlage, neu seit der letzten Meldung</b>\nDreier-Pegel: {STUFENNAME.get(stufe, e(stufe))}" + (f" ({pegel} von 100)" if pegel is not None else "")
    return ("\n\n".join([kopf] + zeilen) + f"\n\n{SEITE}")[:MAX_ZEICHEN]


def sende(text, token, chat):
    daten = urllib.parse.urlencode({"chat_id": chat, "text": text, "parse_mode": "HTML",
                                    "disable_web_page_preview": "true"}).encode()
    req = urllib.request.Request(f"https://api.telegram.org/bot{token}/sendMessage", data=daten)
    letzter = None
    for versuch in range(2):
        try:
            with urllib.request.urlopen(req, timeout=45) as r:  # nosec B310 (feste https-Adresse)
                if json.loads(r.read()).get("ok") is not True:
                    raise RuntimeError("Telegram hat die Nachricht nicht angenommen")
            return
        except urllib.error.HTTPError as ex:
            if ex.code == 429 and versuch < 1:
                try:
                    warte = int(json.loads(ex.read()).get("parameters", {}).get("retry_after", 30))
                except Exception:
                    warte = 30
                time.sleep(min(warte, 60) + 2 + versuch)
                continue
            raise RuntimeError(f"Telegram antwortet mit {ex.code}: {ex.read().decode(errors='replace')[:200]}") from None
        except (TimeoutError, OSError) as ex:
            letzter = ex
            time.sleep(5)
    raise RuntimeError(f"Telegram nicht erreichbar: {letzter}")


def diagnose():
    token, chat = os.environ.get("TELEGRAM_BOT_TOKEN", ""), os.environ.get("TELEGRAM_CHAT_ID", "")
    # Das Protokoll ist öffentlich: nur ausgeben, ob etwas gesetzt ist, nie Nummern, Namen oder Adressen
    print(f"Token gesetzt: {bool(token)}, Chat-ID gesetzt: {bool(chat)}")
    try:
        urllib.request.urlopen("https://api.telegram.org/bot0:fantasie/getMe", timeout=20)  # nosec B310 (feste https-Adresse)
    except urllib.error.HTTPError as ex:
        print("Fantasie-Token ->", ex.code, ex.read().decode(errors="replace")[:200])
    except Exception as ex:
        print("Fantasie-Token ->", type(ex).__name__, ex)
    for name, extra in (("getMe", {}), ("getChat", {"chat_id": chat}), ("getChatMember", {"chat_id": chat})):
        if name == "getChatMember":
            try:
                me = json.loads(urllib.request.urlopen(f"https://api.telegram.org/bot{token}/getMe", timeout=20).read())  # nosec B310 (feste https-Adresse)
                extra["user_id"] = me["result"]["id"]
            except Exception:
                continue
        url = f"https://api.telegram.org/bot{token}/{name}?" + urllib.parse.urlencode(extra)
        try:
            with urllib.request.urlopen(url, timeout=20) as r:  # nosec B310 (feste https-Adresse)
                antwort = json.loads(r.read())
        except urllib.error.HTTPError as ex:
            antwort = {"ok": False, "http": ex.code}
        except Exception as ex:
            antwort = {"ok": False, "fehler": type(ex).__name__}
        print(name, "->", {k: antwort.get(k) for k in ("ok", "error_code", "http", "fehler") if isinstance(antwort, dict) and k in antwort})
    return 0


def test_senden():
    token, chat = os.environ.get("TELEGRAM_BOT_TOKEN"), os.environ.get("TELEGRAM_CHAT_ID")
    if not (token and chat):
        print("FEHLER: TELEGRAM_BOT_TOKEN oder TELEGRAM_CHAT_ID fehlt", file=sys.stderr)
        return 1
    try:
        sende(f"<b>Cyberlage</b>: Testmeldung. Der Kanal ist verbunden, ab jetzt kommen neue Einträge und kritische Warnungen hierher.\n{SEITE}", token, chat)
    except Exception as ex:
        print(f"FEHLER beim Senden: {ex}", file=sys.stderr)
        return 1
    print("OK: Testmeldung gesendet")
    return 0


def cve_listen_ergaenzen(lage, ms_voll):
    """Die Lagedatei enthält die CVE-Listen der Monate nicht (zu groß); für Nachtrags-Meldungen kommen sie aus den vollen Patch-Daten."""
    monate = (((lage or {}).get("patches") or {}).get("microsoft") or {}).get("monate") or {}
    for k, m in ((ms_voll or {}).get("monate") or {}).items():
        if k in monate and m.get("cve_liste"):
            monate[k]["cve_liste"] = m["cve_liste"]


FRISCHE_MAX_STUNDEN = 6  # so alt darf der letzte Datenabruf höchstens sein, sonst Alarm (Lauf alle 2 Stunden)


def frische_pruefen(kev, jetzt, max_stunden=FRISCHE_MAX_STUNDEN):
    """None, wenn die Daten frisch sind, sonst der Alarmtext. Läuft der Datenlauf nicht mehr, bleibt sonst alles still und sieht nach ruhigem Tag aus."""
    try:
        t = datetime.fromisoformat(str((kev or {}).get("meta", {}).get("abgerufen_am")).replace("Z", "+00:00"))
    except ValueError:
        return "<b>Cyberlage: Datenlauf prüfen.</b> Der Zeitpunkt des letzten Abrufs fehlt in den Daten."
    alter = (jetzt - t).total_seconds() / 3600
    if alter > max_stunden:
        return f"<b>Cyberlage: Datenlauf steht.</b> Letzter Abruf vor {int(alter)} Stunden (erwartet: alle 2 Stunden). Keine Alarme und keine Tageslage, bis der Lauf wieder läuft.\nhttps://github.com/maxim91136/cyberlage.org/actions"
    return None


def sende_privat(text):
    """Technische Meldungen gehen in den privaten Audit-Kanal, nicht in den Kanal der Lagemeldungen."""
    token, chat = os.environ.get("TELEGRAM_BOT_TOKEN"), os.environ.get("TELEGRAM_AUDIT_CHAT_ID")
    if not (token and chat):
        print("Privater Kanal nicht eingerichtet, nichts gesendet:", text.replace("\n", " "))
        return 0
    sende(text, token, chat)
    return 0


def main():
    if "--diagnose" in sys.argv[1:]:
        return diagnose()
    if "--test" in sys.argv[1:]:
        return test_senden()
    if "--ausfall" in sys.argv[1:]:
        return sende_privat("<b>Cyberlage: Datenlauf fehlgeschlagen.</b> Ein Schritt im Lauf „daten“ ist abgebrochen. Bis zum nächsten erfolgreichen Lauf (alle 2 Stunden) können Meldungen ausbleiben.\nhttps://github.com/maxim91136/cyberlage.org/actions")
    if "--frische" in sys.argv[1:]:
        text = frische_pruefen(lese(WURZEL / "data" / "kev" / "kev.json", None), datetime.now(timezone.utc))
        print(text.replace("\n", " ") if text else "Daten sind frisch")
        return sende_privat(text) if text else 0
    jetzt = datetime.now(timezone.utc)
    kev = lese(WURZEL / "data" / "kev" / "kev.json", None)
    lage = lese(WURZEL / "site" / "data" / "lage.json", None)
    if not kev or not lage:
        print("FEHLER: Daten fehlen", file=sys.stderr)
        return 1
    cve_listen_ergaenzen(lage, lese(WURZEL / "data" / "patches" / "microsoft.json", None))
    bsi = lese(WURZEL / "data" / "bsi" / "warnungen.json", None)
    eu = lese(WURZEL / "data" / "eu" / "kev.json", None)
    zustand = lese(ZUSTAND, None)
    nachrichten, neu = ermittle(kev, bsi, eu, lage, zustand, jetzt)
    token, chat = os.environ.get("TELEGRAM_BOT_TOKEN"), os.environ.get("TELEGRAM_CHAT_ID")
    if not (token and chat):
        print(f"Trockenlauf (kein Token/Kanal): {len(nachrichten)} Nachricht(en) würden gesendet.")
        for n in nachrichten:
            print("---\n" + n)
        return 0
    try:
        for n in nachrichten:
            sende(n, token, chat)
    except Exception as ex:
        print(f"FEHLER beim Senden: {ex}", file=sys.stderr)
        return 1  # Zustand bleibt, nächster Lauf versucht es erneut
    ZUSTAND.parent.mkdir(parents=True, exist_ok=True)
    ZUSTAND.write_text(json.dumps(neu, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"OK: {len(nachrichten)} Nachricht(en) gesendet")
    return 0


if __name__ == "__main__":
    sys.exit(main())
