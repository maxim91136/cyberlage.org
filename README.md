# Cyberlage

**Seismograph der Cyber-Bedrohungslage.** Cyberlage zeigt jeden Tag, wie angespannt die Lage ist, was gerade angegriffen wird und was zuerst gepatcht werden sollte. Alles regelbasiert, aus offenen Quellen und mit Beleg. Ein Werkzeug für die Verteidigung: für Admins, Blue Teams, SOCs und alle, die Systeme schützen.

Live: **https://cyberlage.org** (Deutsch und [Englisch](https://cyberlage.org/en/)). Neues gibt es auch im [Telegram-Kanal](https://t.me/cyberlage_org) und als [RSS-Feed](https://cyberlage.org/feed.xml).

Ein Projekt von [Dreier Labs](https://dreierlabs.com). Ein privates Projekt, keine amtliche Stelle und keine Zusammenarbeit mit einer Behörde.

*In English: Cyberlage is a rule-based, openly sourced daily gauge of the global cyber threat situation (the "Dreier Gauge", 0 to 100) with patch priorities, patch calendar and lifecycle dates. The site is bilingual; this README is in German, the rules in [RULES.md](RULES.md) are the reference for every number.*

## Warum das Repository öffentlich ist

Jede Zahl auf der Seite soll nachprüfbar sein: woher sie kommt, wie sie gerechnet wird und wann sie zuletzt aktualisiert wurde. Deshalb liegen Regeln, Rohdaten, Quellenliste, Auswertung und Tests offen hier. Es soll helfen und zeigen, wie so etwas sauber gebaut werden kann. Die Nutzungsbedingungen stehen unten im Abschnitt Lizenz.

## Was die Seite zeigt

| Teil | Inhalt |
| --- | --- |
| **Lage** | Der Dreier-Pegel mit Verlauf, die zehn Bausteine als Radar, Signale und Rückblick |
| **Handeln** | Patches (was zuerst, womit), Windows-Patch-Level, Patch-Kalender, Lebenszyklen mit Support-Ende (Daten von endoflife.date), Neues zu ausgenutzten Schwachstellen, Hersteller und Linux-Distributionen |
| **Belege** | Logbuch jeder Stufenänderung, Monats-, Quartals- und Jahresberichte; im Fuß das Dreier-360-Siegel |
| **Info** | Quellen, Begriffe, Methode, Hinweise, FAQ |

## Der Dreier-Pegel

Der **Dreier-Pegel** (englisch *Dreier Gauge*) ist der eigene Gesamtscore: eine Zahl von 0 bis 100 und eine Stufe (ruhig, unauffällig, angespannt, hoch, außergewöhnlich). Er entsteht aus **zehn Bausteinen in vier Gruppen**:

- **Ausnutzung:** KEV-Menge, Tempo bis KEV, EU-KEV, Microsoft (ausgenutzte Lücken im letzten Patch Day)
- **Warnungen:** CERT-Bund, NCSC-NL
- **Angriffsaktivität:** DShield, Ransomware-Opfereinträge
- **Externe Einschätzungen:** BSI Cyber Index, SANS Infocon

Jeder Baustein folgt einer festen Regel mit Schwelle (abgeleitet aus 36 Monaten Verlauf, wo die Quelle so weit zurückreicht). Das Modell ist versioniert (`config/modell.json`, Version 1.0) und wird nur zusammen mit einem Eintrag in [RULES.md](RULES.md) geändert. Der Name steht für Dreier Labs. Daneben zeigt der **Radar** weitere Messungen, ohne sie mit dem Pegel zu vermischen.

## Grundregeln

- **Quelle, Stand und Lizenz an jedem Wert.** Nichts erscheint ohne Beleg.
- **Regeln statt Bauchgefühl.** Die Bewertung folgt den offenen Regeln in [RULES.md](RULES.md). Schwellen, Stufen und Bausteine ändern sich nur zusammen mit einem Eintrag dort.
- **Lieber leer als geschätzt.** Was nicht belegt ist, heißt „keine Daten“.
- **Keine einzelnen Betroffenen.** Es wird nur gezeigt, was die Quellen veröffentlichen.
- **Lizenzen zuerst.** Wo die Nutzungsbedingungen nicht ausdrücklich geklärt sind, werden nur Zahlen, Kennungen, Titel und Links mit Quellenangabe übernommen; ausgeschlossene Quellen werden nur verlinkt. Siehe [data/sources.csv](data/sources.csv).

## Prüfung von außen

Cyberlage wird von Dreier Labs geprüft, zusammen mit den anderen Seiten von Dreier Labs. Das Ergebnis steht als **Dreier-360-Siegel** im Fuß der Startseite und unter [dreierlabs.com/audit](https://dreierlabs.com/audit/#dl360-cyberlage.org). Die Prüfung läuft nicht in diesem Repo; hier liegt nur das Siegelbild (`site/dl360.svg`), das `.github/workflows/dl360.yml` einmal täglich abgleicht.

## Aufbau

| Pfad | Zweck |
| --- | --- |
| `data/` | Quellenregister (`sources.csv`), Rohdaten und Verläufe (KEV, BSI, EU, ENISA, Patches, Radar, Pegel) |
| `config/` | Regeln als Daten: `modell.json` (Dreier-Pegel), `regeln.json`, `bereiche.json`, `radar_stufen.json`, `telegram.json` |
| `pipeline/` | Abruf und Auswertung (`fetch_*.py`, `pruefen.py`), Bewertung (`score.py`, `modell.py`), Seiten und Feed (`prerender.py`, `feed.py`, `berichtseiten.py`, `lagezettel.py`, `abgleich.py`), kleine Lagedatei für Widgets und App (`app_daten.py` → `site/data/app.json`), Telegram (`notify.py`), gemeinsame Schutzfunktionen (`sicher.py`) |
| `tests/` | Unit-Tests und der Klicktest (`klicktest.py`, bedient die Seite im Browser) |
| `site/` | Die Seite (Deutsch und Englisch), Ausgabedaten und Feed |
| `werkzeuge/` | Feste Versionen von axe-core (Barrierefreiheit im Klicktest) und ESLint, per `npm ci` installiert |
| `.github/workflows/` | `daten.yml` (Datenlauf alle zwei Stunden), `wache.yml` (meldet, wenn der Datenlauf ausfällt), `dl360.yml` (Siegel abgleichen), `klicktest.yml`, `quellen-test.yml` |
| `RULES.md` | Alle Regeln: Schwellen, Stufen, Bausteine, Bewertung, Begründungen |

Die Seite wird als statische Dateien über Cloudflare ausgeliefert (`wrangler.jsonc`). Die Daten schreibt der Datenlauf in GitHub Actions ins Repo; die Pipeline braucht nur Python 3 und die Standardbibliothek.

## Lokal ausführen

Nur Python 3, keine weiteren Pakete:

```
python3 -m unittest discover -s tests
node --test tests/*.test.mjs   # Skripte der Seite, braucht nur Node
python3 pipeline/fetch_kev.py
python3 pipeline/score.py
python3 pipeline/feed.py
python3 pipeline/prerender.py
```

Die übrigen Abrufe (`fetch_*.py`) brauchen Internetzugang zu den jeweiligen Quellen. Der Klicktest (`python3 tests/klicktest.py`) braucht zusätzlich Playwright mit Chromium (`pip install playwright && playwright install chromium`) und für die Prüfung der Barrierefreiheit einmal `npm ci --prefix werkzeuge --ignore-scripts`. Zum Ansehen genügt jeder statische Webserver im Ordner `site/`.

## Hinweis

Die Seite zeigt Zahlen aus öffentlichen Quellen. Sie ersetzt keine Warnung des BSI oder eines CERT. Die Verlinkung auf amtliche Quellen ist kein Hinweis auf eine Zusammenarbeit. Kontakt: siehe [Impressum](https://cyberlage.org/impressum.html); Sicherheitslücken bitte nach [security.txt](https://cyberlage.org/.well-known/security.txt) melden.

## Lizenz

Das Repository ist öffentlich, damit alles nachprüfbar ist. Programme und Skripte stehen unter der MIT-Lizenz. Texte, Regeln und Modell, darunter der Dreier-Pegel, stehen unter CC BY 4.0 mit Namensnennung „Dreier-Pegel von Steve Dreier (Dreier Labs), cyberlage.org, CC BY 4.0“. Die Namen „Cyberlage“ und „Dreier-Pegel“ sowie Logo und Bilder sind nicht freigegeben. Daten Dritter bleiben bei ihren Urhebern und unterliegen deren Bedingungen. Einzelheiten in [LICENSE](LICENSE).

## Dank

Danke an alle, deren offene Daten diese Seite möglich machen: CISA, ENISA, BSI und CERT-Bund, NCSC-NL, SANS ISC, FIRST (EPSS), NIST (NVD), RansomLook, Microsoft, Red Hat, SUSE, Canonical, Debian, AlmaLinux, Rocky Linux, Amazon, Cisco und endoflife.date. Lizenz je Quelle: [data/sources.csv](data/sources.csv).
