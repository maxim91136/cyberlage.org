"""Testabdeckung über allen eigenen Code eines Repos (seit 30.11.2026, Messfehler-Korrektur, Regelversion bleibt 1.0).

Vorher zählte bei Repos mit Python-Tests nur der Python-Code. Jetzt zählt alles, was im Repo als Code liegt:
Python (.py), JavaScript (.js, .mjs, .cjs) und TypeScript (.ts, .tsx), auch Skripte, die nur im Browser laufen.
Nicht mit: Tests selbst, fremder oder erzeugter Code (AUSSER), minifizierte Dateien (*.min.js), reine Typdateien (*.d.ts).

Gemessen wird je Datei: Python mit coverage.py (Anweisungen), JavaScript/TypeScript aus dem lcov-Bericht von node --test (Zeilen).
Eine Datei, die kein Test lädt, zählt mit ihren Codezeilen und 0 getroffen. Das Ergebnis ist der Anteil getroffener Zeilen an allen Zeilen.
"""
import json
import re
from pathlib import Path

PY = (".py",)
JS = (".js", ".mjs", ".cjs", ".ts", ".tsx")
TESTMUSTER = re.compile(r"(^|/)(tests?|__tests__)/|\.test\.|\.spec\.|(^|/)test_[^/]*\.py$|(^|/)conftest\.py$")


def ist_quelle(rel, ausser):
    """rel: Pfad relativ zum Repo mit / als Trenner."""
    teile = rel.split("/")
    if any(t in ausser or (t.startswith(".") and t not in (".", "..")) for t in teile[:-1]):
        return False
    if TESTMUSTER.search(rel) or rel.endswith((".min.js", ".d.ts")):
        return False
    return rel.endswith(PY + JS)


def quelldateien(w, ausser):
    w = Path(w)
    out = []
    for p in sorted(w.rglob("*")):
        if p.is_file():
            rel = p.relative_to(w).as_posix()
            if ist_quelle(rel, ausser):
                out.append(rel)
    return out


def codezeilen(text, python):
    """Zeilen mit Code: nicht leer und kein reiner Kommentar. Grobe, aber für beide Sprachen gleiche Zählung für Dateien ohne Messung."""
    n = 0
    im_block = False
    for z in text.splitlines():
        s = z.strip()
        if not s:
            continue
        if python:
            if s.startswith("#"):
                continue
        else:
            if im_block:
                if "*/" in s:
                    im_block = False
                continue
            if s.startswith("//"):
                continue
            if s.startswith("/*"):
                if "*/" not in s:
                    im_block = True
                continue
        n += 1
    return n


def aus_coverage_json(daten):
    """{datei: (anweisungen, getroffen)} aus `coverage json`."""
    out = {}
    for name, d in ((daten or {}).get("files") or {}).items():
        s = d.get("summary") or {}
        out[name.replace("\\", "/")] = (int(s.get("num_statements", 0)), int(s.get("covered_lines", 0)))
    return out


def aus_lcov(text, wurzel=None):
    """{datei: (LF, LH)} aus einem lcov-Bericht; absolute Pfade werden relativ zur Wurzel gemacht."""
    out, datei, lf, lh = {}, None, 0, 0
    w = str(Path(wurzel).resolve()).replace("\\", "/").rstrip("/") + "/" if wurzel else None
    for zeile in (text or "").splitlines():
        if zeile.startswith("SF:"):
            datei = zeile[3:].replace("\\", "/")
            if datei.startswith("file://"):
                datei = datei[7:]
            if w and datei.startswith(w):
                datei = datei[len(w):]
            lf = lh = 0
        elif zeile.startswith("LF:"):
            lf = int(zeile[3:] or 0)
        elif zeile.startswith("LH:"):
            lh = int(zeile[3:] or 0)
        elif zeile.startswith("end_of_record") and datei:
            alt = out.get(datei, (0, 0))
            out[datei] = (max(alt[0], lf), max(alt[1], lh))
            datei = None
    return out


def gesamt(wurzel, dateien, gemessen_py, gemessen_js):
    """Abdeckung in Prozent über alle Quelldateien und je Sprache die Zahlen. None, wenn es keinen Code gibt."""
    w = Path(wurzel)
    summe = {"python": [0, 0], "javascript": [0, 0]}
    for rel in dateien:
        python = rel.endswith(PY)
        quelle = gemessen_py if python else gemessen_js
        if rel in quelle:
            n, h = quelle[rel]
        else:
            try:
                n = codezeilen((w / rel).read_text(encoding="utf-8", errors="replace"), python)
            except OSError:
                n = 0
            h = 0
        k = "python" if python else "javascript"
        summe[k][0] += n
        summe[k][1] += min(h, n)
    alle = summe["python"][0] + summe["javascript"][0]
    if not alle:
        return None, summe
    return round(100.0 * (summe["python"][1] + summe["javascript"][1]) / alle, 1), summe


def lies_json(pfad):
    try:
        return json.loads(Path(pfad).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
