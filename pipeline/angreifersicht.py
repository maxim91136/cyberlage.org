"""Angreifersicht: sechs Kennzahlen dazu, wie schnell, wo und womit Angreifer vorgehen (RULES.md, Abschnitt Angreifersicht).

Grundgesamtheit sind die KEV-Einträge, die in den letzten fenster_tage Tagen bis zum Stand aufgenommen wurden; zum Vergleich dasselbe
Fenster ein Jahr früher. Liegen weniger als `mindestens` Einträge mit den nötigen Angaben vor, steht dort None (keine Aussage).
Kein Teil des Dreier-Pegels. Nichts wird geschätzt: Fehlt eine Angabe, zählt der Eintrag für diese Kennzahl nicht mit.
Nur Standardbibliothek.
"""
from datetime import date, timedelta


def _d(s):
    return date.fromisoformat(str(s)[:10])


def _anteil(z, n):
    return round(100.0 * z / n, 1) if n else None


def fenster(eintraege, ende, tage):
    beginn = ende - timedelta(days=tage)
    return [e for e in eintraege if beginn < _d(e["hinzugefuegt"]) <= ende]


def vorsprung(liste, veroeff, mind):
    """K1: Tage von der CVE-Veröffentlichung bis zur KEV-Aufnahme. tag0 = Aufnahme am oder vor dem Tag der Veröffentlichung."""
    abst = [(_d(e["hinzugefuegt"]) - _d(veroeff[e["cve"]])).days for e in liste if veroeff.get(e["cve"])]
    n = len(abst)
    if n < mind:
        return {"n": n, "wert": None}
    stufen = {"tag0": sum(a <= 0 for a in abst), "bis1": sum(a <= 1 for a in abst), "bis7": sum(a <= 7 for a in abst), "bis30": sum(a <= 30 for a in abst)}
    out = {"n": n, "wert": _anteil(stufen["tag0"], n)}
    for k, z in stufen.items():
        out[k] = z
        out[k + "_anteil"] = _anteil(z, n)
    return out


def massen(liste, ssvc, mind):
    """K2: Anteil mit CISA-SSVC Automatable = yes, dazu yes und Technical Impact = total."""
    mit = [ssvc[e["cve"]] for e in liste if e["cve"] in ssvc]
    n = len(mit)
    if n < mind:
        return {"n": n, "wert": None}
    auto = sum(x.get("automatable") == "yes" for x in mit)
    voll = sum(x.get("automatable") == "yes" and x.get("impact") == "total" for x in mit)
    return {"n": n, "wert": _anteil(auto, n), "auto": auto, "auto_total": voll, "auto_total_anteil": _anteil(voll, n)}


def einfallstor(liste, bereiche_cfg, rand, mind):
    """K3: Verteilung auf die Bereiche aus config/bereiche.json; wert = Anteil der Rand-Bereiche (Netzwerk/Randgeräte, Fernwartung)."""
    import bereiche
    n = len(liste)
    if n < mind:
        return {"n": n, "wert": None}
    zahl = {}
    for e in liste:
        b = bereiche.zuordnen(e.get("hersteller"), e.get("produkt"), bereiche_cfg)
        zahl[b] = zahl.get(b, 0) + 1
    alle = list((bereiche_cfg or {}).get("bereiche", [])) + [(bereiche_cfg or {}).get("sonstige") or {"id": "sonstige", "name": "Sonstige", "name_en": "Other"}]
    namen = {b["id"]: (b["name"], b.get("name_en", b["name"])) for b in alle}
    vert = sorted(({"id": k, "name": namen.get(k, (k, k))[0], "name_en": namen.get(k, (k, k))[1], "anzahl": z, "anteil": _anteil(z, n)} for k, z in zahl.items()),
                  key=lambda x: (-x["anzahl"], x["id"]))
    r = sum(zahl.get(b, 0) for b in rand)
    return {"n": n, "wert": _anteil(r, n), "rand": r, "liste": vert}


def klasse(cwes, cfg):
    """Erste Klasse, zu der eine der CWE-Kennungen gehört (Reihenfolge der CISA)."""
    if not cwes:
        return cfg["ohne_angabe"]["id"]
    nummern = {int(c.split("-")[1]): k["id"] for k in cfg["klassen"] for c in ["CWE-%d" % x for x in k["cwes"]]}
    for c in cwes:
        try:
            nr = int(str(c).split("-")[1])
        except (IndexError, ValueError):
            continue
        if nr in nummern:
            return nummern[nr]
    return cfg["sonstige"]["id"]


def schwaeche(liste, cfg, mind):
    """K4: Art der Schwäche nach CWE-Klassen. wert = Anteil der häufigsten Klasse unter den Einträgen mit CWE-Angabe."""
    zahl = {}
    for e in liste:
        k = klasse(e.get("cwes"), cfg)
        zahl[k] = zahl.get(k, 0) + 1
    ohne = zahl.pop(cfg["ohne_angabe"]["id"], 0)
    n = sum(zahl.values())
    if n < mind:
        return {"n": n, "ohne": ohne, "wert": None}
    namen = {k["id"]: k for k in cfg["klassen"]}
    namen[cfg["sonstige"]["id"]] = cfg["sonstige"]
    vert = sorted(({"id": k, "name": namen[k]["name"], "name_en": namen[k]["name_en"], "anzahl": z, "anteil": _anteil(z, n)} for k, z in zahl.items()),
                  key=lambda x: (x["id"] == cfg["sonstige"]["id"], -x["anzahl"], x["id"]))
    oben = vert[0]
    return {"n": n, "ohne": ohne, "wert": oben["anteil"], "oben": oben["id"], "liste": vert}


def altlasten(liste, veroeff, tage, mind):
    """K5: Anteil der Einträge, deren CVE bei Aufnahme älter als `tage` Tage war; dazu älter als ein Jahr."""
    abst = [(_d(e["hinzugefuegt"]) - _d(veroeff[e["cve"]])).days for e in liste if veroeff.get(e["cve"])]
    n = len(abst)
    if n < mind:
        return {"n": n, "wert": None}
    alt, jahr = sum(a > tage for a in abst), sum(a > 365 for a in abst)
    return {"n": n, "wert": _anteil(alt, n), "aelter": alt, "aelter_1j": jahr, "aelter_1j_anteil": _anteil(jahr, n)}


def wiederkehr(liste, alle, tage, mind):
    """K6: Anteil der Einträge, deren Hersteller und Produkt (KEV-Schreibweise) in den `tage` Tagen davor schon im KEV stand."""
    n = len(liste)
    if n < mind:
        return {"n": n, "wert": None}
    nach_p, nach_h = {}, {}
    for e in alle:
        nach_p.setdefault((e["hersteller"], e["produkt"]), []).append(_d(e["hinzugefuegt"]))
        nach_h.setdefault(e["hersteller"], []).append(_d(e["hinzugefuegt"]))

    def vorher(daten, tag):
        return any(tag - timedelta(days=tage) <= d < tag for d in daten)
    p = sum(vorher(nach_p[(e["hersteller"], e["produkt"])], _d(e["hinzugefuegt"])) for e in liste)
    h = sum(vorher(nach_h[e["hersteller"]], _d(e["hinzugefuegt"])) for e in liste)
    return {"n": n, "wert": _anteil(p, n), "produkt": p, "hersteller": h, "hersteller_anteil": _anteil(h, n)}


def ransomware(liste):
    n = len(liste)
    z = sum(bool(e.get("ransomware_bekannt")) for e in liste)
    return {"n": n, "wert": _anteil(z, n), "anzahl": z}


def berechne(kev, veroeff, ssvc, cfg, bereiche_cfg, stand):
    """Alle Kennzahlen für den Stand und für dasselbe Fenster ein Jahr früher."""
    alle = kev["eintraege"] if isinstance(kev, dict) else kev
    tage, mind = cfg.get("fenster_tage", 365), cfg.get("mindestens", 50)
    stand = stand if isinstance(stand, date) else _d(stand)

    def je(ende):
        f = fenster(alle, ende, tage)
        return {"vorsprung": vorsprung(f, veroeff, mind), "massen": massen(f, ssvc, mind),
                "einfallstor": einfallstor(f, bereiche_cfg, cfg.get("rand_bereiche", []), mind),
                "schwaeche": schwaeche(f, cfg, mind), "altlasten": altlasten(f, veroeff, cfg.get("altlast_tage", 730), mind),
                "wiederkehr": wiederkehr(f, alle, cfg.get("wiederkehr_tage", 730), mind), "ransomware": ransomware(f), "eintraege": len(f)}
    vor = stand - timedelta(days=365)
    jetzt, vorjahr = je(stand), je(vor)
    kz = {k: {"jetzt": jetzt[k], "vorjahr": vorjahr[k]} for k in ("vorsprung", "massen", "einfallstor", "schwaeche", "altlasten", "wiederkehr", "ransomware")}
    return {"stand": stand.isoformat(), "version": cfg.get("version"), "fenster_tage": tage, "mindestens": mind,
            "fenster": {"jetzt": [(stand - timedelta(days=tage - 1)).isoformat(), stand.isoformat()],
                        "vorjahr": [(vor - timedelta(days=tage - 1)).isoformat(), vor.isoformat()]},
            "eintraege": {"jetzt": jetzt["eintraege"], "vorjahr": vorjahr["eintraege"]},
            "klassen_tun": {k["id"]: {"de": k["tun"], "en": k["tun_en"]} for k in cfg.get("klassen", [])},
            "kennzahlen": kz}
