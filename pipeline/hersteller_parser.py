"""Lesen der Herstellermeldungen: je Quelle eine Funktion, die den gelieferten Text (RSS, JSON, CSV, HTML) in dieselbe Form bringt.

Aus fetch_patches.py ausgelagert. Hier wird nichts geladen und nichts bewertet; jede Meldung wird zu
{id, datum, titel, link, schwere, cves}. Was eine Quelle nicht liefert, bleibt leer und wird nicht geraten."""
import html
import re
import xml.etree.ElementTree as ET
from datetime import datetime
from email.utils import parsedate_to_datetime

import sicher

CVE_RE = re.compile(r"CVE-\d{4}-\d{4,7}")
MONATE_EN = ["january", "february", "march", "april", "may", "june", "july", "august", "september", "october", "november", "december"]
_MONATE_EN = {m: i + 1 for i, m in enumerate(["january", "february", "march", "april", "may", "june", "july", "august", "september", "october", "november", "december"])}


class QuellFehler(Exception):
    pass


def _tag(e):
    return e.tag.rsplit("}", 1)[-1]


def _kind(e, name):
    for k in e:
        if _tag(k) == name:
            return (k.text or "").strip()
    return ""


def _datum(text):
    """ISO oder RFC 822 oder 'YYYY-MM-DD hh:mm:ss.0' -> date, sonst None."""
    t = (text or "").strip()
    m = re.match(r"(\d{4})-(\d{2})-(\d{2})", t)
    if m:
        return datetime(int(m.group(1)), int(m.group(2)), int(m.group(3))).date()
    try:
        return parsedate_to_datetime(t).date()
    except (TypeError, ValueError):
        pass
    m = re.search(r"(\d{1,2})\s+([A-Za-z]{3})[a-z]*\.?,?\s+(\d{4})", t)  # '10 Nov 2026', auch mit unbekannter Zeitzone dahinter
    mon = {k[:3]: v for k, v in _MONATE_EN.items()}.get(m.group(2).lower()) if m else None
    if mon:
        try:
            return datetime(int(m.group(3)), mon, int(m.group(1))).date()
        except ValueError:
            return None
    return None


def parse_ubuntu(daten):
    out = []
    for n in (daten or {}).get("notices", []):
        d = _datum(n.get("published"))
        if not d or n.get("is_hidden"):
            continue
        out.append({"id": n.get("id", ""), "datum": d, "titel": n.get("title") or n.get("summary") or "", "link": "https://ubuntu.com/security/notices/" + n.get("id", ""),
                    "schwere": None, "cves": [c for c in (n.get("cves_ids") or []) if CVE_RE.fullmatch(str(c))]})
    return out


def parse_redhat(daten):
    out = []
    for n in daten if isinstance(daten, list) else []:
        d = _datum(n.get("released_on"))
        rid = n.get("RHSA") or ""
        if not d or not rid:
            continue
        sev = (n.get("severity") or "").strip().lower() or None
        pakete = []
        for pk in n.get("released_packages") or []:
            name = re.sub(r"-\d.*$", "", str(pk).split(":")[0]).strip()
            name = re.sub(r"^registry\.redhat\.io/", "", name)
            name = re.sub(r"@sha\d+$", "", name)  # Container-Abbilder: Prüfsummen-Anhang weglassen
            if name.endswith(("-debuginfo", "-debugsource")):
                continue
            if name and name not in pakete:
                pakete.append(name)
        titel = rid if not pakete else "%s: %s%s" % (rid, ", ".join(pakete[:3]), " und weitere" if len(pakete) > 3 else "")
        out.append({"id": rid, "datum": d, "titel": titel, "link": n.get("resource_url") or "https://access.redhat.com/errata/" + rid.replace(":", "-"),
                    "schwere": {"critical": "kritisch", "important": "hoch", "moderate": "mittel", "low": "niedrig"}.get(sev, sev),
                    "cves": [c for c in (n.get("CVEs") or []) if CVE_RE.fullmatch(str(c))]})
    return out


def parse_redhat_csv(text):
    """changes.csv der Red-Hat-CSAF-Ablage: Zeilen wie "2026/rhsa-2026_1234.json","2026-11-10T12:00:00+00:00". Nur RHSA (Sicherheitsmeldungen), ohne Schweregrad."""
    out, gesehen = [], set()
    for zeile in text.splitlines():
        m = re.match(r'"?\d{4}/rhsa-(\d{4})_(\d+)\.json"?,"?([^",]+)"?', zeile, re.I)
        if not m:
            continue
        d = _datum(m.group(3))
        rid = "RHSA-%s:%s" % (m.group(1), m.group(2))
        if not d or rid in gesehen:
            continue
        gesehen.add(rid)
        out.append({"id": rid, "datum": d, "titel": rid, "link": "https://access.redhat.com/errata/RHSA-%s:%s" % (m.group(1), m.group(2)), "schwere": None, "cves": []})
    return out


def parse_debian(xml_bytes):
    try:
        wurzel = sicher.xml_lesen(xml_bytes)
    except ET.ParseError as e:
        raise QuellFehler("Debian-Feed kein gültiges XML: %s" % e) from None
    out = []
    for it in wurzel.iter():
        if _tag(it) != "item":
            continue
        titel, link, datum = _kind(it, "title"), _kind(it, "link"), _datum(_kind(it, "date") or _kind(it, "pubDate"))
        m = re.match(r"(DSA-\d+-\d+)", titel)
        if not datum or not m:
            continue
        out.append({"id": m.group(1), "datum": datum, "titel": titel, "link": link, "schwere": None,
                    "cves": sorted(set(CVE_RE.findall(" ".join((k.text or "") for k in it.iter()))))})
    return out


def parse_cisco(xml_bytes):
    try:
        wurzel = sicher.xml_lesen(xml_bytes)
    except ET.ParseError as e:
        raise QuellFehler("Cisco-Feed kein gültiges XML: %s" % e) from None
    out = []
    for it in wurzel.iter("item"):
        titel, link = _kind(it, "title"), _kind(it, "link").split("?")[0]
        datum = _datum(_kind(it, "pubDate"))
        text = re.sub(r"<[^>]+>", " ", html.unescape(_kind(it, "description")))  # Beschreibung ist HTML, das selbst maskiert geliefert wird
        m = re.search(r"Security Impact Rating:?\s*(Critical|High|Medium|Low|Informational)", text, re.I)
        sev = {"critical": "kritisch", "high": "hoch", "medium": "mittel", "low": "niedrig"}.get(m.group(1).lower()) if m else None
        if not datum or not titel:
            continue
        out.append({"id": link.rsplit("/", 1)[-1] or titel, "datum": datum, "titel": titel, "link": link, "schwere": sev, "cves": sorted(set(CVE_RE.findall(text)))})
    return out


def parse_sap(html_text, monat_url):
    """Monatsseite des SAP Security Patch Day (öffentlich, ohne Konto). Je Sicherheitshinweis ein Eintrag mit CVE, Priorität und CVSS.
    Der Text der Hinweise selbst liegt hinter SAP for Me und wird nicht gelesen."""
    text = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", html_text, flags=re.S | re.I)
    text = re.sub(r"<[^>]+>", "\n", text)
    text = html.unescape(text)
    zeilen = [z.strip() for z in text.splitlines() if z.strip()]
    kopf = " ".join(zeilen)
    kopf = re.sub(r"\s+", " ", kopf)
    m = re.search(r"On (\d{1,2}) ?(?:st|nd|rd|th)? of (\w+),? (\d{4}),? SAP [Ss]ecurity [Pp]atch [Dd]ay saw the release of (\d+)", kopf, re.I)
    if not m or m.group(2).lower() not in MONATE_EN:
        raise QuellFehler("SAP-Seite ohne erkennbaren Patch-Day-Satz (%d Zeichen, Anfang: %s)" % (len(kopf), kopf[:80]))
    tag = datetime(int(m.group(3)), MONATE_EN.index(m.group(2).lower()) + 1, int(m.group(1))).date()
    # Nur der Teil bis zu den Aktualisierungen älterer Hinweise zählt als neu am Patch Day.
    ende = re.search(r"(previously released security notes? (?:was|were) updated|Update to Security Note released on)", kopf)
    neu = kopf[m.end(): ende.start() if ende else len(kopf)]
    out, nr, start = [], 0, 0
    for sev in re.finditer(r"\b(Hot News|Critical|High|Medium|Low)\s*(\d{1,2}\.\d)\b", neu):
        blk, start = neu[start:sev.end()], sev.end()
        c = CVE_RE.search(blk)
        if not c:
            continue
        titel = re.sub(r"\s+", " ", re.sub(r"\b(Product|Version)\b.*", "", blk[c.start():], flags=re.S)).strip(" []")
        nr += 1
        out.append({"id": "SAP-%s-%02d" % (tag.strftime("%Y-%m"), nr), "datum": tag, "titel": re.sub(r"^(CVE-[\d-]+)\s*\]", r"[\1]", titel)[:140], "link": monat_url,
                    "schwere": {"hot news": "kritisch", "critical": "kritisch", "high": "hoch", "medium": "mittel", "low": "niedrig"}[sev.group(1).lower()],
                    "cves": sorted(set(CVE_RE.findall(blk))), "cvss": float(sev.group(2))})
    return out


_SEV = {"critical": "kritisch", "important": "hoch", "moderate": "mittel", "medium": "mittel", "low": "niedrig"}
MONATSNAMEN = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
SUSE_URL = "https://lists.suse.com/pipermail/sle-security-updates/%d-%s.txt"
ALMA_URLS = ["https://errata.almalinux.org/%s/errata.rss" % v for v in ("10", "9", "8")]
ROCKY_URL = "https://errata.rockylinux.org/api/v2/advisories?filters.type=TYPE_SECURITY&page=%d&limit=100"
AMAZON_URLS = ["https://alas.aws.amazon.com/AL2023/alas.rss", "https://alas.aws.amazon.com/AL2/alas.rss"]


def parse_suse(text):
    """Monatsarchiv der Liste sle-security-updates (mbox-Text): Kennung, Schweregrad, Titel, Datum, CVEs."""
    out = []
    for teil in re.split(r"\n(?=From \S+ at \S+ )", "\n" + (text or "")):
        kopf, _, rumpf = teil.partition("\n\n")
        kopf = re.sub(r"\n[ \t]+", " ", kopf)
        m = re.search(r"^Subject: (SUSE-SU-(\d{4}):(\d+)-(\d+)): (\w+): (.+)$", kopf, re.M)
        d = re.search(r"^Date: (.+)$", kopf, re.M)
        datum = _datum(d.group(1)) if d else None
        if not m or not datum:
            continue
        titel = re.sub(r"^Security update for (the )?", "", m.group(6).strip())
        out.append({"id": m.group(1), "datum": datum, "titel": "%s: %s" % (m.group(1), titel),
                    "link": "https://www.suse.com/support/update/announcement/%s/suse-su-%s%s-%s/" % (m.group(2), m.group(2), m.group(3), m.group(4)),
                    "schwere": _SEV.get(m.group(5).lower()), "cves": sorted(set(CVE_RE.findall(rumpf)))})
    return out


def _rss_items(xml_bytes, name):
    try:
        wurzel = sicher.xml_lesen(xml_bytes)
    except ET.ParseError as e:
        raise QuellFehler("%s-Feed kein gültiges XML: %s" % (name, e)) from None
    return [it for it in wurzel.iter() if _tag(it) == "item"]


def parse_alma(xml_bytes):
    out = []
    for it in _rss_items(xml_bytes, "AlmaLinux"):
        titel, link, datum = _kind(it, "title"), _kind(it, "link"), _datum(_kind(it, "pubDate"))
        m = re.match(r"\[(ALSA-\d{4}:\d+)\]\s*(\w+):\s*(.+)", titel or "")
        if not datum or not m:
            continue
        out.append({"id": m.group(1), "datum": datum, "titel": "%s: %s" % (m.group(1), m.group(3).strip()), "link": link,
                    "schwere": _SEV.get(m.group(2).lower()), "cves": sorted(set(CVE_RE.findall(" ".join((k.text or "") for k in it.iter()))))})
    return out


def parse_rocky(daten):
    out = []
    for a in (daten or {}).get("advisories", []) if isinstance(daten, dict) else []:
        rid, datum = a.get("name") or "", _datum(a.get("publishedAt"))
        if not rid.startswith("RLSA-") or not datum:
            continue
        syn = re.sub(r"^\w+:\s*", "", a.get("synopsis") or "").strip()
        out.append({"id": rid, "datum": datum, "titel": "%s: %s" % (rid, syn) if syn else rid, "link": "https://errata.rockylinux.org/" + rid,
                    "schwere": _SEV.get(str(a.get("severity") or "").replace("SEVERITY_", "").lower()),
                    "cves": sorted({c.get("name") for c in (a.get("cves") or []) if isinstance(c, dict) and CVE_RE.fullmatch(str(c.get("name")))})})
    return out


def parse_amazon(xml_bytes):
    out = []
    for it in _rss_items(xml_bytes, "Amazon Linux"):
        titel, link, datum = _kind(it, "title"), _kind(it, "link"), _datum(_kind(it, "pubDate"))
        m = re.match(r"(ALAS[\w]*-\d{4}-\d+)\s*\((\w+)\):\s*(.+)", titel or "")
        if not datum or not m:
            continue
        out.append({"id": m.group(1), "datum": datum, "titel": "%s: %s" % (m.group(1), m.group(3).strip()), "link": link,
                    "schwere": _SEV.get(m.group(2).lower()), "cves": sorted(set(CVE_RE.findall(" ".join((k.text or "") for k in it.iter()))))})
    return out


FEEDS = {  # Hersteller mit offenem RSS- oder Atom-Feed: Adressen (erste, die antwortet, zählt weiter mit), Kennungsmuster
    "fortinet": (["https://www.fortiguard.com/rss/ir.xml", "https://filestore.fortinet.com/fortiguard/rss/ir.xml"], r"FG-IR-\d+-\d+"),
    "paloalto": (["https://security.paloaltonetworks.com/rss.xml"], r"PAN-SA-\d{4}-\d+|CVE-\d{4}-\d+"),
    "ivanti": (["https://www.ivanti.com/blog/topics/security-advisory/rss"], None),
    # Citrix (securitybulletins.rss) liefert dem Lauf kein gültiges XML (geprüft 25.11.2026) und bleibt draußen; der Patch-Tag steht im Kalender.
    # Oracle (rss-otn-sec.xml) antwortet dem Lauf mit 403 (geprüft 25.11.2026) und bleibt deshalb draußen; der Termin steht im Patch-Kalender.
}
MOZILLA_URL = "https://www.mozilla.org/en-US/security/advisories/"
APPLE_URL = "https://support.apple.com/en-us/100100"
CHROME_URL = "https://chromereleases.googleblog.com/feeds/posts/default?max-results=60"
_SEV_FEED = {"critical": "kritisch", "high": "hoch", "important": "hoch", "medium": "mittel", "moderate": "mittel", "low": "niedrig"}


def parse_feed(xml_bytes, name, id_muster=None):
    """RSS (item) oder Atom (entry). Schweregrad nur, wenn der Feed ihn ausdrücklich nennt ('Severity: …'); sonst None."""
    try:
        wurzel = sicher.xml_lesen(xml_bytes)
    except ET.ParseError as e:
        raise QuellFehler("%s-Feed kein gültiges XML: %s" % (name, e)) from None
    out = []
    for it in wurzel.iter():
        if _tag(it) not in ("item", "entry"):
            continue
        titel = re.sub(r"\s+", " ", html.unescape(_kind(it, "title"))).strip()
        link = _kind(it, "link")
        if not link:
            for k in it:
                if _tag(k) == "link" and k.get("href"):
                    link = k.get("href")
                    break
        datum = _datum(_kind(it, "pubDate") or _kind(it, "published") or _kind(it, "updated") or _kind(it, "date"))
        text = re.sub(r"<[^>]+>", " ", html.unescape(" ".join((k.text or "") for k in it.iter())))
        if not datum or not titel:
            continue
        m = re.search(r"Severity:?\s*\(?(Critical|High|Important|Medium|Moderate|Low)\b", text, re.I)
        kid = re.search(id_muster, titel + " " + link) if id_muster else None
        out.append({"id": kid.group(0) if kid else (link.rstrip("/").rsplit("/", 1)[-1] or titel)[:80], "datum": datum, "titel": titel[:200], "link": link.strip(),
                    "schwere": _SEV_FEED.get(m.group(1).lower()) if m else None, "cves": sorted(set(CVE_RE.findall(text)))})
    return list({i["id"]: i for i in out}.values())


def parse_chrome(xml_bytes):
    """Atom-Feed des Chrome-Releases-Blogs: Beiträge 'Stable Channel Update for Desktop' und 'Extended Stable Update for Desktop' mit der Version je Kanal.
    Eintrag je Kanal: id 'Chrome Stable 157.0.8103.78', Kanal steht im Titel. Early Stable und andere Plattformen zählen nicht."""
    try:
        wurzel = sicher.xml_lesen(xml_bytes)
    except ET.ParseError as e:
        raise QuellFehler("Chrome-Feed kein gültiges XML: %s" % e) from None
    out = []
    for it in wurzel.iter():
        if _tag(it) != "entry":
            continue
        titel = re.sub(r"\s+", " ", html.unescape(_kind(it, "title"))).strip()
        if not re.match(r"(Extended )?Stable (Channel )?Update for Desktop", titel, re.I):  # Extended Stable hat einen eigenen Beitrag
            continue
        datum = _datum(_kind(it, "published") or _kind(it, "updated"))
        link = ""
        for k in it:
            if _tag(k) == "link" and k.get("rel") == "alternate" and k.get("href"):
                link = k.get("href")
        text = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html.unescape(_kind(it, "content"))))
        if not datum:
            continue
        for kanal, muster in (("Stable", r"(?<!Extended )Stable channel has been updated to (\d+\.\d+\.\d+\.\d+)"), ("Extended Stable", r"Extended Stable channel has been updated to (\d+\.\d+\.\d+\.\d+)")):
            m = re.search(muster, text)
            if m:
                out.append({"id": "Chrome %s %s" % (kanal, m.group(1)), "datum": datum, "titel": "Chrome %s %s" % (kanal, m.group(1)), "link": (link or CHROME_URL).replace("http://", "https://", 1), "schwere": None, "cves": []})
    return list({i["id"]: i for i in out}.values())


def neueste_je_kanal(items):
    """Neueste Version je Chrome-Kanal, unabhängig vom 30-Tage-Fenster; sonst gäbe es für selten aktualisierte Kanäle 'keine Daten'."""
    out = {}
    for i in sorted(items, key=lambda i: (i["datum"], i["id"]), reverse=True):
        m = re.match(r"Chrome (Extended Stable|Stable) (\S+)$", i["id"])
        if m and m.group(1) not in out:
            out[m.group(1)] = {"version": m.group(2), "datum": i["datum"].isoformat(), "link": i["link"]}
    return out


def neueste_safari(items):
    """Neuester Safari-Eintrag der Apple-Liste, unabhängig vom 30-Tage-Fenster (Safari erscheint nur alle paar Wochen)."""
    for i in sorted(items, key=lambda i: (i["datum"], i["id"]), reverse=True):
        if re.match(r"Safari\b", i["titel"]):
            return {"titel": i["titel"], "datum": i["datum"].isoformat(), "link": i["link"]}
    return None


def parse_mozilla(html_text):
    """Übersichtsseite der Mozilla Foundation Security Advisories: Datumsüberschrift, darunter die Meldungen des Tages. Ohne Schweregrad und CVEs (stehen nur in den Einzelmeldungen)."""
    out, datum = [], None
    for m in re.finditer(r">\s*([A-Z][a-z]+)\s+(\d{1,2}),\s+(\d{4})\s*<|href=\"([^\"]*mfsa(\d{4}-\d+)[^\"]*)\"[^>]*>(.*?)</a>", html_text, re.S):
        if m.group(1):
            mon = _MONATE_EN.get(m.group(1).lower())
            if mon:
                try:
                    datum = datetime(int(m.group(3)), mon, int(m.group(2))).date()
                except ValueError:
                    pass
            continue
        if not datum:
            continue
        titel = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", m.group(6)))).strip()
        link = m.group(4) if m.group(4).startswith("http") else "https://www.mozilla.org" + m.group(4)
        out.append({"id": "MFSA " + m.group(5), "datum": datum, "titel": titel if titel.upper().startswith("MFSA") else "MFSA %s %s" % (m.group(5), titel), "link": link, "schwere": None, "cves": []})
    return list({i["id"]: i for i in out}.values())


def parse_apple(html_text):
    """Tabelle 'Apple security releases': Name (mit Link, wenn es Sicherheitsinhalte gibt), verfügbar für, Datum. Ohne Schweregrad und CVEs."""
    out = []
    for zeile in re.findall(r"<tr[^>]*>(.*?)</tr>", html_text, re.S):
        zellen = re.findall(r"<td[^>]*>(.*?)</td>", zeile, re.S)
        if len(zellen) < 3:
            continue
        name = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", zellen[0]))).strip()
        name = re.sub(r"\s*This update has no published CVE entries\.?", "", name).strip()
        datum = _datum(re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", zellen[-1]))).strip())
        m = re.search(r'href="([^"]+)"', zellen[0])
        if not name or not datum:
            continue
        link = m.group(1) if m else APPLE_URL
        out.append({"id": name[:80], "datum": datum, "titel": name[:200], "link": link if link.startswith("http") else "https://support.apple.com" + link, "schwere": None, "cves": []})
    return list({i["id"]: i for i in out}.values())


APPLE_AUSGENUTZT = re.compile(r"\b(?:may have been|might have been|has been|have been|was|were)\s+(?:actively\s+)?exploited\b", re.I)
APPLE_DETAIL_MAX = 25  # höchstens so viele Detailseiten je Lauf (nur Meldungen der letzten 30 Tage)


def parse_apple_detail(html_text):
    """Detailseite einer Apple-Meldung („About the security content of …“): alle genannten CVEs und die CVEs der Einträge,
    zu denen Apple schreibt, die Lücke sei (möglicherweise) ausgenutzt worden („Apple is aware of a report that this issue
    may have been exploited …“). Ein Eintrag reicht von „Impact:“ bis zum nächsten „Impact:“; der Abschnitt
    „Additional recognition“ zählt nicht. Keine Texte, nur Kennungen."""
    text = re.sub(r"<(script|style)\b.*?</\1>", " ", html_text, flags=re.S | re.I)
    text = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", text)))
    text = re.split(r"Additional recognition", text, maxsplit=1)[0]
    cves = set(CVE_RE.findall(text))
    aus = set()
    for teil in re.split(r"\bImpact:", text)[1:]:
        if APPLE_AUSGENUTZT.search(teil):
            aus.update(CVE_RE.findall(teil))
    return sorted(cves), sorted(aus)
