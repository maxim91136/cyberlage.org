# Bewertungsregeln

Diese Regeln bestimmen, was auf der Seite als Zahl und als Warnstufe erscheint. Sie werden öffentlich geführt. Jede Änderung ist im Verlauf des Repos sichtbar. Umgesetzt sind sie in `pipeline/score.py`, die Einstellungen stehen in `config/`.

## Der Dreier-Pegel

Der **Dreier-Pegel** (englisch: *Dreier Gauge*) ist der eigene Gesamtscore von Cyberlage und Dreier Labs, keine Norm und kein Branchenstandard. Er fasst die Bausteine zu einer Zahl von 0 bis 100 zusammen und leitet daraus eine Stufe ab (ruhig, unauffällig, angespannt, hoch, außergewöhnlich). Wer Fragen oder Einwände zur Methode hat, kann auf GitHub ein Issue öffnen.

**Bausteine** (zehn, in vier Gruppen; Schwellen und Gruppen stehen offen in `config/modell.json`, `config/regeln.json` und `config/radar_stufen.json`): KEV-Menge, Tempo bis KEV, EU-KEV, Microsoft (Gruppe Ausnutzung), CERT-Bund, NCSC-NL (Gruppe Warnungen), DShield, Ransomware (Gruppe Angriffsaktivität), BSI Cyber Index, SANS Infocon (Gruppe Externe Einschätzungen). Jeder Baustein hat eine feste Regelschwelle, sein Ausschlag ist der Messwert im Verhältnis zur Schwelle (höchstens 2,0). Erst wird je Gruppe gemittelt, dann über die Gruppen, umgerechnet auf 0 bis 100 (50: Schwellen im Schnitt erreicht, 100: im Schnitt doppelt so weit). Fehlt ein Messwert, zählt der Baustein nicht mit; die Zahl der beteiligten Bausteine steht dabei. Die Bausteine haben keinen eigenen Namen. Der Tagesstand des vollen Pegels wird seit dem 25.11.2026 in `data/radar/score.json` gespeichert; der Verlauf davor wird aus Archivdaten rückgerechnet (siehe unten).

Stufen: unter 35 ruhig, 35 bis 49 unauffällig, 50 bis 63 angespannt, 64 bis 79 hoch, ab 80 außergewöhnlich (seit 10.12.2026 fest, siehe unten). Maßgeblich ist der auf eine ganze Zahl gerundete Wert.

### Was der Dreier-Pegel ist und was nicht

Der Dreier-Pegel ist ein regelbasierter, zusammengesetzter Indikator für die Anspannung der internationalen Cybersicherheitslage auf Grundlage ausgewählter, öffentlich verfügbarer Quellen. Er verdichtet Beobachtungen zu Schwachstellenausnutzung, Sicherheitswarnungen, Angriffsaktivität und externen Lageeinschätzungen. Er zählt keine einzigartigen Cyberangriffe und ist keine Angriffswahrscheinlichkeit: 73 Punkte bedeuten nicht 73 Prozent. Er ist nicht wissenschaftlich validiert, sagt nichts voraus und ist von keiner Behörde anerkannt.

**Überschneidungen.** Die Bausteine sind nicht unabhängig voneinander; ein großes Ereignis kann mehrere zugleich bewegen. Besonders stark überschneiden sich die beiden Kataloge ausgenutzter Lücken: Am 28.12.2026 standen alle 59 Neuzugänge des CISA-KEV der letzten 30 Tage auch im EU-KEV, und in der Rückrechnung über 36 Monate laufen beide Zählungen fast gleich (Korrelation 0,99). Sie messen weitgehend dasselbe und stehen deshalb in derselben Gruppe; die Gruppenbildung begrenzt ihr Gewicht, hebt die Doppelung aber nicht auf. Beide bleiben bewusst getrennte Bausteine (Entscheidung vom 28.12.2026): Die europäische Sicht soll eigenständig im Pegel stehen, und der Pegel soll bei ausgenutzten Lücken nicht allein von einer US-Quelle abhängen. Am selben Tag waren 142 der 151 CVE-Nummern im gespeicherten EU-Bestand auch im CISA-KEV; 124 davon trugen dasselbe Datum, 18 in der EU ein früheres, keine ein späteres. Die Trennung bedeutet deshalb keine vollständige Unabhängigkeit. BSI Cyber Index und SANS Infocon sind Urteile anderer, die sich teils auf dieselben Ereignisse stützen wie die Zählungen; eine Unabhängigkeit ist nicht nachgewiesen.

**Räumliche Abdeckung.** Die Quellen sitzen in den USA, der EU, Deutschland und den Niederlanden oder sind Hersteller, Sensornetze und offene Projekte mit internationaler Reichweite. Amtliche Quellen aus Asien, Afrika, Südamerika und dem Nahen Osten fehlen, ebenso alles, was nicht veröffentlicht wird. „Weltweit“ beschreibt, was beobachtet wird (ausgenutzte Lücken in weltweit eingesetzten Produkten, ein international verteiltes Sensornetz, Leak-Seiten der Ransomware-Gruppen), nicht eine lückenlose Abdeckung.

**Externe Einschätzungen.** BSI Cyber Index und SANS Infocon zählen mit, weil neben den Zählungen das Urteil der Fachleute stehen soll, mit dem BSI auch eine deutsche amtliche Sicht. Der BSI-Wert ist ein Jahreswert und wirkt als Hintergrund, nicht als Tagesmessung; am 28.12.2026 trug er 8,9 von 73 Punkten.

**Deckel.** CERT-Bund lag an allen 34 Tagen vom 25.11. bis 28.12.2026 an der Obergrenze 2,0. Die Schwelle bleibt: Sie stammt aus dem Vergleichszeitraum und wird nicht angehoben, nur weil die Werte hoch sind. Geprüft wird sie nach den Regeln zu den Schwellen.

### Baustein KEV-Menge

Die **KEV-Menge** ist ein Baustein des Dreier-Pegels: die Zahl der in den letzten 30 Tagen neu in den CISA-KEV aufgenommenen Einträge. Aus ihm folgt die Stufe mit den Marken unten (erhöht ab 25, hoch ab 32, bei mindestens 5 Ransomware-Einträgen eine Stufe höher); der Ausschlag im Gesamtscore ist die Zahl geteilt durch 25. Es wird nichts gewichtet oder umgerechnet. Der Stand wird jeden Tag in `data/pegel.json` fortgeschrieben. Einträge mit `quelle: live` sind am Stichtag berechnet und werden danach nicht mehr geändert. Frühere Tage sind einmalig mit den heutigen Schwellen rückgerechnet und als `rueckgerechnet` gekennzeichnet.

## Grundsätze

1. Die Stufe entsteht nur aus den Regeln unten, nie von Hand.
2. Jeder Wert zeigt Quelle, Stand und Lizenz.
3. Fehlen Daten oder Freigaben, steht in der Ausgabe `null` bzw. „keine Daten“. Es wird nichts geschätzt.
4. Es werden keine einzelnen Betroffenen genannt. Die Stufe gilt allgemein, nicht für einen bestimmten Sektor.
5. Der Stand der Nutzungsbedingungen je Quelle steht in `data/sources.csv`. In die Berechnung gehen Quellen mit Status „grün“ (Lizenz geklärt) und „gelb“ (Lizenz nicht ausdrücklich geklärt: nur Zahlen, Kennungen, Titel und Links mit Quellenangabe) ein, Quellen mit Status „rot“ nicht.

## Eingaben

Die folgende Tabelle nennt die Eingaben der KEV-Stufe und des Ausblicks. Die Eingaben des Dreier-Pegels stehen im Abschnitt „Gesamtscore: Rechnung“.

| Eingabe | Quelle | Aktualisierung | Geltungsbereich |
| --- | --- | --- | --- |
| Neu aufgenommene ausgenutzte Schwachstellen | CISA KEV | täglich | weltweit |
| Kennzeichen „in Ransomware-Kampagnen genutzt“ | CISA KEV | täglich | weltweit |
| Neue CVEs der letzten 14 Tage ohne KEV-Eintrag, mit EPSS-Wahrscheinlichkeit (Ausblick, nicht Teil der Stufe) | NVD (Veröffentlichung, CVSS), FIRST EPSS | alle zwei Stunden | weltweit |
| Anteil der öffentlichen Verwaltung an erfassten Ereignissen (Einordnung, nicht Teil der Stufe) | ENISA Threat Landscape | jährlich, von Hand | EU |

ENISA-Werte werden nur übernommen, wenn sie in `data/enisa.csv` den Status `geprueft` haben und Seitenangabe, Berichtsjahr und Geltungsbereich tragen. Sie werden nie als deutsche Werte dargestellt.

## Berechnung

**Fenster.** Gezählt werden die Einträge der letzten `fenster_tage` Tage bis einschließlich des Stands (Standard 30 Tage, also bei Stand 23.11. der 25.10. bis 23.11.).

**Kennzahlen aus KEV (immer, ohne Produktliste):** Gesamtzahl, neu in 7 Tagen, neu im Fenster, davon mit bekannter Ransomware-Nutzung.

**Keine Produktliste.** Die Seite zeigt alle neu aufgenommenen Einträge mit Hersteller und Produkt. Wer verteidigt, weiß selbst, was im Einsatz ist, und gleicht die Liste mit dem eigenen Bestand ab (Filter im Browser, nichts wird übertragen). Es gibt keine Annahmen darüber, was in der Verwaltung läuft.

**Stufe.** Sie misst die Aktivität im KEV-Katalog, nicht die Zahl der Angriffe. Nur wenn die Schwellen in `config/regeln.json` den Status `freigegeben` haben:

| Neu aufgenommene Einträge im Fenster | Stufe |
| --- | --- |
| weniger als `erhoeht_ab` | niedrig |
| ab `erhoeht_ab` | erhöht |
| ab `hoch_ab` | hoch |

Sind mindestens `ransomware_aufschlag_ab` der Einträge mit bekannter Ransomware-Nutzung gekennzeichnet, steigt die Stufe um eine (höchstens bis „hoch“). Die Ausgabe nennt immer die Begründung in Worten.

**Herleitung der Schwellen.** Aus der Verteilung der 30-Tage-Zählung über die letzten 36 Monate (täglich gemessen 23.11.2023 bis 23.11.2026, das Anlaufjahr 2022 ausgenommen): Median 19, 75. Perzentil 25, 90. Perzentil 32; Ransomware-bekannt 90. Perzentil 5. Festgelegt: erhöht ab 25, hoch ab 32, Aufschlag ab 5. Zum Vergleich ergaben 12 Monate 31/37 und 24 Monate 29/34; der Katalog wird aktiver, deshalb die längere Basis. Die Werte stehen mit Begründung in `config/regeln.json` und müssen gelegentlich neu geprüft werden.

**Ausblick.** Er zeigt, was als Nächstes in den KEV-Katalog kommen könnte, und beeinflusst die Stufe nicht. Geprüft werden alle bei der NVD veröffentlichten CVEs der letzten 14 Tage, die nicht im KEV stehen. EPSS (FIRST) schätzt die Wahrscheinlichkeit, dass eine Schwachstelle in den nächsten 30 Tagen ausgenutzt wird. Gezählt werden die mit mindestens 10 %, angezeigt werden die zehn höchsten mit Datum, Wahrscheinlichkeit, CVSS und Link. Abgelehnte CVEs fallen weg, fehlt ein EPSS-Wert, wird die CVE nicht bewertet. Das ist eine Schätzung, kein Nachweis. Quellenhinweise: „See EPSS at https://www.first.org/epss“ und „This product uses data from the NVD API but is not endorsed or certified by the NVD“.

**Schlagzeile und Kennzahlen.** Der Satz oben auf der Seite folgt einer festen Regel: Verglichen wird der Median bis zur KEV-Aufnahme (frische Lücken, letzte 90 Tage) mit dem Wert vor 12 Monaten, vorausgesetzt beide beruhen auf mindestens 10 Einträgen. Ist der alte Wert mindestens 1,5-mal so hoch, steht „rund x-mal schneller“, ist er höchstens zwei Drittel so hoch, „langsamer“, sonst „ungefähr so schnell“. Die drei Kennzahlen sind: neu im KEV in 30 Tagen, Median bis zur Aufnahme und Anteil binnen 30 Tagen, jeweils mit dem Vergleichswert.

**Radar.** Eigene Messungen und Einschätzungen anderer. Die vier folgenden Darstellungen ändern weder die KEV-Stufe noch den Dreier-Pegel; BSI Cyber Index und SANS Infocon zählen im Pegel als eigene Bausteine. (1) Zeit bis zur Aufnahme: Tage zwischen Veröffentlichung einer CVE (CVE-Liste) und Aufnahme in den KEV, je Monat; der Median zählt nur „frische“ Lücken (bei Aufnahme höchstens 365 Tage alt), dazu der Anteil binnen 30 Tagen. Das ist die Aufnahme, nicht der erste Angriff. (2) Trefferquote: Jede Prognose des Ausblicks (EPSS ab 10 %) wird beim ersten Auftreten gespeichert (`data/radar/prognosen.json`); die Quote gilt erst für Prognosen, die älter als 30 Tage sind, und zählt, wie viele davon im KEV stehen. (3) Abgleich EU-KEV und CISA-KEV: Überschneidung und Abstand der Daten. (4) Vergleichsleiste: BSI-Gesamturteil (jährlich, von Hand, mit Beleg) und SANS-Infocon (live), jeweils mit dem, was sie messen. Gründe stehen mit Quelle in `data/radar/gruende.csv`. Geopolitik wird nicht gemessen.

**Konsens (Gegenüberstellung, nicht Teil der Stufe).** Der Radar stellt unserer Stufe unabhängige Quellen gegenüber und prüft, ob sie in dieselbe Richtung zeigen. Gemeint ist hier die Stufe des Bausteins KEV-Menge, nicht die des Dreier-Pegels: Sie wird dadurch nicht verändert und bleibt allein aus dem KEV berechenbar. Jedes Signal folgt einer festen Regel und steht auf erhöht, normal oder „noch keine Aussage“: BSI Cyber Index (erhöht ab 120 % des Basisjahres 2024, von Hand erfasst), SANS Infocon (erhöht, wenn nicht grün). Unsere eigenen Signale (Stufe, Tempo bis KEV) werden angezeigt, zählen aber nicht als Bestätigung, weil beide aus dem KEV stammen. Es wird nichts gemittelt.

**Telegram.** Wenig Rauschen: Sofort gesendet wird nur ein Stufenwechsel oder ein neuer KEV-Eintrag mit bekannter Ransomware-Nutzung. Alles andere Neue (KEV, kritische CERT-Bund-Warnungen, EU-KEV) wird gesammelt und einmal täglich ab 06:00 deutscher Zeit (vor 07:00) in einer Tageslage gesendet. Der Ausblick wird nicht gemeldet.

**Feed.** `site/feed.xml` enthält die neu aufgenommenen KEV-Einträge und die kritischen CERT-Bund-Warnungen (Titel, Datum, Link, Quelle), jeweils mit fester ID. Der Kanalkopf nennt die aktuelle Stufe. Der Ausblick steht nicht im Feed.

## Stand der Freigaben

- Schwellen: **freigegeben** am 23.11.2026 (erhöht ab 25, hoch ab 32, Ransomware-Aufschlag ab 5, Fenster 30 Tage, Basis 36 Monate).

## Offene Fragen

- Passen die Schwellen? Zum Beispiel Rückblick auf Monate mit bekannten Großlagen.
- Wie wird die EU-weite ENISA-Zahl neben den Tageswerten dargestellt, ohne sie als deutschen Wert auszugeben?
- Soll die Rückstufung nach einer Ruhephase eigens geregelt werden, oder reicht das gleitende Fenster?


## Radar-Grafik

Die Grafik zeigt je Baustein einen Punkt. Der Abstand zur Mitte ist der Ausschlag: Messwert im Verhältnis zur Schwelle (gestrichelter Ring = Schwelle erreicht, äußerer Ring = doppelt so weit oder mehr). Die Rechnung je Baustein steht im Abschnitt „Gesamtscore: Rechnung“. Ohne Messwert steht ein leerer Kreis nahe der Mitte. ENISA ist Einordnung, hat keine Schwelle und steht nur als Kachel darunter.


## Gesamtscore: Rechnung

Der Dreier-Pegel lässt sich mit diesem Abschnitt und den Rohdaten im Repo nachrechnen. S ist der Stichtag (Datum in UTC). „Fenster (S−n, S]“ heißt: die n Kalendertage bis einschließlich S.

| Baustein | Gruppe | Messwert | Ausschlag | Daten |
|---|---|---|---|---|
| KEV-Menge | Ausnutzung | CISA-KEV-Einträge mit Aufnahmedatum im Fenster (S−30, S] | Zahl / 25 | `data/kev/kev.json` |
| Tempo bis KEV | Ausnutzung | Median der Tage von der CVE-Veröffentlichung bis zur KEV-Aufnahme, Aufnahmen in (S−90, S], nur Werte bis 365 Tage, negative als 0, mindestens 10 Werte; Einträge ohne Veröffentlichungsdatum zählen nicht | 5 / höchster von (Median, 1) | `data/kev/kev.json`, `data/radar/veroeffentlicht.json` |
| EU-KEV | Ausnutzung | EUVD-Einträge mit „ausgenutzt seit“ in (S−30, S] | Zahl / 26 | `data/radar/historie/eu_kev.json` |
| Microsoft | Ausnutzung | als ausgenutzt gekennzeichnete Lücken im jüngsten Monatsdokument bis S | Zahl / 3 | `data/radar/historie/microsoft.json` |
| CERT-Bund | Warnungen | Warnungen kritisch und hoch mit Erstdatum in (S−30, S] | Zahl / 126 | `data/radar/historie/cert_bund.json` |
| NCSC-NL | Warnungen | Advisories mit Erstdatum in (S−30, S] | Zahl / 43 | `data/radar/historie/ncsc_nl.json` |
| DShield | Angriffsaktivität | Mittel der angreifenden Quellen der Tage S−7 bis S−1 (mindestens 5 Tage) | Mittel / 175.000 | `data/radar/historie/dshield.json` |
| Ransomware | Angriffsaktivität | Summe der Leak-Seiten-Einträge der Tage S−30 bis S−1 | Summe / 855 | `data/radar/historie/ransomware.json` |
| BSI Cyber Index | Externe Einschätzungen | Jahreswert des BSI (2024 = 100) | Wert / 120 | `data/radar/einschaetzungen.csv` |
| SANS Infocon | Externe Einschätzungen | Ampel zum Abrufzeitpunkt | grün 0,4, gelb 1,1, orange 1,5, rot 2,0 (gesetzte Werte) | `data/radar/radar.json` |

**Erstdatum** (CERT-Bund, NCSC-NL): das früheste Datum unter der Meldung selbst und allen Meldungen mit höherer Nummer desselben Jahres, höchstens der 31.12. des Jahres.

**Rechenweg.** (1) Die Ausschläge von KEV-Menge, Tempo, BSI und SANS werden auf zwei Nachkommastellen gerundet, die übrigen nicht. (2) Jeder Ausschlag wird auf höchstens 2,0 begrenzt. (3) Gruppenwert = arithmetisches Mittel der Ausschläge der Gruppe mit Messwert. (4) Pegel = 50 × arithmetisches Mittel der Gruppenwerte mit Messwert. (5) Gespeichert werden der Wert auf eine Nachkommastelle (Anzeige) und auf eine ganze Zahl (Stufe); bei genau ,5 wird zur geraden Zahl gerundet. Ein fehlender Messwert wird bis zu 3 Tage durch den letzten gültigen ersetzt (Nachtrag 07.12.2026), danach zählt der Baustein nicht mit. Ein Wert, der keine endliche Zahl ab 0 ist, gilt wie ein fehlender.

Bei vollständigen Daten ist das Gewicht je Baustein der Ausnutzung 6,25 %, je Baustein der anderen Gruppen 12,5 %. Fällt ein Baustein aus, übernehmen die übrigen seiner Gruppe dessen Gewicht; fällt eine Gruppe ganz aus, verteilt es sich auf die anderen Gruppen. Ein Ausfall kann den Pegel deshalb bewegen, ohne dass sich die Lage geändert hat; die Zahl der beteiligten Bausteine steht am Pegel.

**Beispiel 28.12.2026.** Ausnutzung (2,000 + 1,000 + 2,000 + 1,333) / 4 = 1,583; Warnungen (2,000 + 1,721) / 2 = 1,861; Angriffsaktivität (1,008 + 2,000) / 2 = 1,504; Externe Einschätzungen (1,42 + 0,40) / 2 = 0,910. Pegel 50 × (1,583 + 1,861 + 1,504 + 0,910) / 4 = 73,22, angezeigt 73,2, Stufe hoch. Gerechnet mit dem gespeicherten Tagesstand; bis zum 29.12.2026 stand hier ein Zwischenstand vom Mittag (DShield 0,965, Anzeige 73,0).

Der Tagesstand wird seit dem 25.11.2026 in `data/radar/score.json` gespeichert, die Ausschläge je Tag in `data/radar/bausteine.json`. Frühere Fassungen dieses Abschnitts beschrieben eine Gleichgewichtung aller Signale; so wurde in Modell v1 und 1.0 nie gerechnet, maßgeblich ist der Rechenweg oben.

## Prüfkalender
Von Hand gepflegte Angaben (`data/radar/gruende.csv`, `einschaetzungen.csv`) tragen `geprueft_am`. `pipeline/pruefen.py` läuft in jedem Lauf der Aktion und tut zweierlei: Es prüft höchstens einmal am Tag, ob jeder Link erreichbar ist (ein Link gilt erst als tot, wenn jeder Versuch 24 Stunden lang fehlschlägt), und es vergleicht `geprueft_am` mit der Frist: 330 Tage bei jährlichen Angaben, 90 Tage bei Gründen. Dazu gehören auch die Schwellen des Dreier-Pegels (`geprueft_am` in `config/regeln.json`), die alle 183 Tage von Hand neu abgeleitet und bestätigt werden: Sie sind feste Werte, und wird der KEV-Katalog dauerhaft aktiver, stünde der Pegel sonst immer häufiger auf „hoch“. Ist etwas fällig oder tot, steht es auf der Seite („Prüfung fällig“, „Link prüfen“) und ein GitHub-Issue „Prüfung fällig“ wird geöffnet; es schließt sich selbst, sobald alles geprüft ist. Das Skript prüft nur Frist und Erreichbarkeit, nicht den Inhalt; `geprueft_am` setzt ein Mensch, nachdem er die Quelle gelesen hat. Antwortet ein Server mit „verboten“ (401, 403, 429), weil er Automaten nicht liest, zählt das als erreichbar. Ergebnis: `data/radar/pruefung.json`.
Auf der Seite steht der Prüfkalender unter „info“ → „prüfkalender“ (jede Angabe mit Prüfdatum, Frist und Erreichbarkeit); unter den Gründen im Rückblick steht der Prüfstand in einer Zeile.

## Stufen des Dreier-Pegels und Fazit
Der Dreier-Pegel (0 bis 100) bekommt eine Stufe aus `config/radar_stufen.json`: unter 35 ruhig, 35 bis 49 unauffällig, 50 bis 63 angespannt, 64 bis 79 hoch, ab 80 außergewöhnlich. Die Grenzen hängen am Dreier-Pegel: Der Score ist 50, wenn die Signale im Schnitt ihre Regelschwelle erreichen; 28 entspricht dem 25. Perzentil der 30-Tage-Zählung der letzten 36 Monate, 38 dem Median, 50 dem 75. Perzentil (Schwelle erhöht), 64 dem 90. Perzentil (Schwelle hoch), 80 etwa dem 98. Perzentil. Gerundet ergab das 30, 50, 64, 80; die unterste Grenze wurde am 25.11.2026 auf 35 gesetzt (unter 35 liegt das ruhigste Fünftel der rückgerechneten Tage). Die Grenzen sind eine Festlegung mit Anhalt an der KEV-Verteilung, nicht aus der Verteilung des Pegels selbst abgeleitet. Das **Fazit** auf der Seite ist ein fester Satz aus der Stufe des Dreier-Pegels (zuerst) und den Aussagen der beiden KEV-Bausteine, dazu ein Hinweis für Verteidiger je Pegelstufe. Es rechnet nichts und sagt nichts voraus. Die Grenzen wurden am 10.12.2026 bestätigt und gelten als fest. Eine Ableitung aus der eigenen Verteilung des gespeicherten Pegels ist erst mit genügend Tagesständen möglich und steht noch aus. Das Fazit nennt zusätzlich, wie viele Bausteine an oder über ihrer Schwelle liegen, und die bis zu drei stärksten mit ihrem Ausschlag.

## Baustein Tempo bis KEV
Die KEV-Menge zählt die **Menge**, das Tempo bis KEV misst die **Geschwindigkeit**: gleitender 90-Tage-Median der Tage von der Veröffentlichung einer Lücke bis zu ihrer Aufnahme in den KEV (nur Lücken, die bei Aufnahme höchstens 365 Tage alt waren; mindestens 10 davon im Fenster, sonst keine Bewertung). Kleiner Median heißt schneller. Marken aus der Tagesverteilung der letzten 36 Monate (1098 Tage): 10. Perzentil 3 Tage, 25. Perzentil 5, Median 6,5, 75. Perzentil 8, 90. Perzentil 10,5. Festgelegt in `config/regeln.json` (Abschnitt `tempo`): **erhöht bis 5 Tage**, **hoch bis 3 Tage**. Beide Signale stammen aus demselben Katalog; sie sind verschiedene Achsen (mehr Lücken heißt nicht schnellere Aufnahme), zählen aber nicht als unabhängige Bestätigung. Im Radar-Score zählt das Tempo bis KEV mit Ausschlag `erhöht_bis / Median` (1,0 bei 5 Tagen, gedeckelt bei 2). Das Fazit nennt beide Stufen; der Hinweis für Verteidiger richtet sich nach der höheren. Die Marken werden mit den Schwellen des Dreier-Pegels halbjährlich geprüft (`geprueft_am` in `config/regeln.json`).

## Patch-Berichte (/patches)
Quellen ohne Konto: Microsoft Security Response Center (CVRF 3.0), Ubuntu Security Notices (JSON), Debian Security Advisories (RSS), Red Hat (CSAF-Verzeichnis), SUSE (Monatsarchiv der Liste sle-security-updates), AlmaLinux (RSS je Version), Rocky Linux (öffentliche JSON-Schnittstelle), Cisco (RSS). Adobe wird nur verlinkt: kein Feed ohne Konto. SAP, Apple und Amazon Linux werden seit dem 29.12.2026 nur verlinkt: Ihre Nutzungsbedingungen untersagen den automatischen Abruf. Es wird nur gezählt und verlinkt; Schweregrad, Ausnutzung und Bekanntheit stammen von den Herstellern und fehlen, wo sie nicht geliefert werden.
- **Microsoft, je Patch Day:** Zählung je CVE nach Schweregrad, ausgenutzt, öffentlich bekannt, Auswirkungsart, betroffener Produktfamilie, Überschneidung mit dem CISA-KEV. Nicht mitgezählt, aber ausgewiesen: Chromium-Lücken im Edge und Paketlücken von Azure Linux (früher Mariner), weil sie den Patch Day sonst um ein Vielfaches aufblähen. Spätere Ergänzungen des Monatsdokuments (Out-of-Band) stehen als Nachtrag.
- **Bewertung (fest, keine Vorhersage):** Umfang gegen den Median der bis zu 12 Vormonate (ab 3 Vormonaten): ab dem 1,25-Fachen „größer als üblich“, bis zum 0,8-Fachen „kleiner als üblich“, sonst „üblicher Umfang“. Dringlichkeit: „dringend“ bei mindestens einer vom Hersteller als ausgenutzt gemeldeten Lücke, „zeitnah“ bei kritischen Lücken, sonst „normal“.
- **Diese Woche zuerst:** höchstens acht Einträge in fester Reihenfolge: 1. im CISA-KEV, 2. vom Hersteller als ausgenutzt gemeldet, 3. EPSS ab 10 %, 4. vom Hersteller als kritisch eingestuft; innerhalb einer Stufe nach EPSS. Berücksichtigt werden Microsoft-Patch-Days der letzten 30 Tage, Linux-Meldungen (nur mit KEV-Bezug), und Cisco der letzten 14 Tage (Apple vom 16.12. bis 29.12.2026, siehe Nachtrag).
- **Distributionen und Hersteller:** neu in 7 und 30 Tagen, davon kritisch (nur wo geliefert), genannte CVEs, Meldungen mit KEV-Bezug. Jede Quelle wird einzeln und fail-soft abgerufen.
- **Telegram:** Patch Day (bis 10 Tage nach Veröffentlichung) und Nachträge sofort; das Fazit in der Tageslage nur bei geänderter Stufen-Kombination (Dreier-Pegel, Tempo bis KEV, Radar) und montags als Wochenstand; dazu die ersten drei Einträge von „Diese Woche zuerst“.

### Patch-Rangliste: Bewertung und Reihenfolge
- Je Eintrag zeigen wir den CVSS-Basiswert. Bei Microsoft stammt er aus dem Sicherheitsupdate-Datensatz (CVRF), bei den übrigen aus der NVD (Cache `data/patches/cvss.json`, höchstens 20 neue Abfragen je Lauf, Fehler lassen den Wert offen). Meldungen mit mehreren CVEs zeigen bis zu drei Werte, die höchsten zuerst.
- Die Reihenfolge bestimmt die Stufe (1 im CISA-KEV, 2 vom Hersteller als ausgenutzt gemeldet, 3 EPSS ab 10 %, 4 vom Hersteller als kritisch eingestuft), innerhalb der Stufe zuerst EPSS, dann CVSS, dann die Kennung. Der CVSS-Wert beschreibt die Schwere, nicht die Angriffslage: Er entscheidet deshalb nur innerhalb einer Stufe.

### Patch-Kalender, Filter und Export
- **Termine (/termine):** Microsoft Patch Day, Adobe und SAP Security Patch Day am zweiten Dienstag des Monats. Oracle am dritten Dienstag jedes Monats: Critical Patch Update im Januar, April, Juli und Oktober, in den übrigen Monaten das Critical Security Patch Update (Quelle: Oracle Security Alerts, oracle.com/security-alerts; Oracle meldet jeden Termin am Donnerstag davor an). Die Daten werden im Browser aus diesen Regeln berechnet und nicht gespeichert. Außerplanmäßige Updates sind nicht vorhersehbar und erscheinen im Ticker, sobald Microsoft einen Nachtrag meldet.
- **Betrifft mich?:** Der Filter sucht die eingegebenen Begriffe (durch Komma getrennt) im Text jedes Eintrags der Rangliste. Er läuft nur im Browser; der Suchtext und die „erledigt“-Haken liegen im lokalen Speicher des Browsers und werden nirgends hin übertragen.
- **Export:** Kurzfassung (Text), CSV und Markdown (Checkliste) enthalten die gerade sichtbaren, also gefilterten Einträge mit CVE, Titel, CVSS, EPSS, Stufe, Lösung und Link.

### Weitere Hersteller (Nachtrag 28.11.2026)
- **VMware (Broadcom):** Meldungen (VMSA) aus der öffentlichen, von Broadcom dokumentierten Abfrage der Sicherheitsmeldungen (Segment VC, ohne Anmeldung). Übernommen werden Kennung, Titel, Datum, Schweregrad des Herstellers, CVE-Kennungen und der Link. Bereich: Virtualisierung. Gezählt wie die anderen Hersteller (30 Tage); fließt nicht in den Dreier-Pegel ein.
- Für Atlassian, Citrix, Veeam und Oracle ist keine maschinenlesbare, offene Quelle angebunden; sie erscheinen weiter nur über den KEV-Katalog und als Verweis. Nichts wird geschätzt.

### Bekannte Probleme nach Updates (Nachtrag 28.11.2026)
- **Was:** Unter /patches steht, welche Probleme Microsoft selbst nach Windows-Updates als bekannt führt. Quelle sind die öffentlichen Seiten „Windows release health“, eine je Version: Windows 11 25H2, 24H2, 23H2, Windows 10 22H2, Windows Server 2025, 2022, 2019, 2016.
- **Übernommen wird** je Problem nur: Titel im Wortlaut von Microsoft, Status, KB-Nummer und Build des auslösenden Updates, behebendes KB, Änderungsdatum, Link. Keine Beschreibungstexte, keine eigene Bewertung.
- **Status:** „Confirmed“ = bestätigt, „Investigating“ = wird untersucht, „Mitigated“ = entschärft, „Resolved“ = behoben. Dasselbe Problem auf mehreren Versionen wird zusammengefasst und gilt als offen, solange es auf einer Version offen ist. Offene stehen oben, behobene eingeklappt.
- **Grenzen:** Es fehlt, was Microsoft nicht veröffentlicht, und alles außerhalb von Windows (Office, Exchange, andere Hersteller). Fällt eine Seite aus, bleibt ihr letzter Stand stehen und die Seite wird genannt; sind alle Seiten nicht abrufbar, steht „keine Daten“. Fließt nicht in den Dreier-Pegel und nicht in die Rangliste ein.

### Browser, Lücken ohne Patch
- **Browser (Abschnitt unter /patches):** Je Browser die neueste Version mit Datum und Verweis. Chrome: Stable und Extended Stable (verwaltetes Chrome auf Windows und Mac, per Richtlinie; Google: dieselben Sicherheitsfixes wie Stable, wo technisch möglich, mit älterem Versionsstand) aus dem Atom-Feed des Chrome-Releases-Blogs, je Kanal die neueste Meldung ohne Zeitfenster. Edge und Chrome teilen die Chromium-Lücken und stehen zusammen; die Chrome-Version in der Lösungsbox ist die höchste Mindestversion aus den Meldungen des Monats, nicht die neueste Ausgabe. Firefox ESR: je ESR-Linie die neueste Mozilla-Meldung. Safari: nur Verweis auf Apple (seit 29.12.2026). Opera: keine offene Quelle angebunden, deshalb „keine Daten“ mit Link. Wo eine Quelle nicht abrufbar ist, steht „keine Daten“, nichts wird geschätzt. Auswahl der Browser nach Anteil an der Desktop-Nutzung (StatCounter, weltweit, Oktober 2026: Chrome 66,98 %, Edge 13,24 %, Safari 7,83 %, Firefox 5,72 %, Opera 2,65 %; Auswertung von PiunikaWeb).
- **Chromium (Edge, Chrome):** Chromium-Lücken stehen in Microsofts Monatsdatensatz, kommen aber laufend mit den Browser-Updates. Wir zählen sie getrennt und zeigen als Lösung die höchste Edge-Fixversion des Monats (aus Microsofts Angaben je CVE) und die höchste Chrome-Version aus den Titeln der Meldungen („prior to …“). Als ausgenutzt gelten Lücken, die Microsoft so meldet oder die im CISA-KEV stehen.
- **Lücken ohne Patch:** Wir zeigen sie nur, wo der Hersteller selbst keinen Patch angibt (bei Microsoft: nur Umgehung oder Abmilderung). Der CISA-KEV enthält keinen Patch-Stand; sein Standardtext „Abmilderung oder Abschalten“ steht auch bei Lücken mit Patch und wird deshalb nicht dafür verwendet. Die Seite sagt offen, dass dadurch viele Lücken ohne Patch unsichtbar bleiben.
- **Kalender-Export:** Die Schaltflächen im Patch-Kalender erzeugen im Browser eine .ics-Datei (einzelner Termin oder vier wiederkehrende Serien: Microsoft, Adobe und SAP am zweiten Dienstag, Oracle am dritten Dienstag) mit Erinnerung am Vortag um 9 Uhr. Es wird nichts an einen Server gesendet.

### Texte der Seite (Nachtrag 28.11.2026, nur Darstellung)
Grundsatz: kurz und für Laien verständlich, Einzelheiten für Interessierte an einer Stelle statt mehrfach. Die Aufzählung aller zehn Bausteine steht in der FAQ und unter „Signale“, an anderen Stellen nur die vier Gruppen mit Verweis. CERT-Bund-Zähler: Die 7-Tage-Zahl wird erst gezeigt, wenn mindestens 7 Tage gesammelt sind (vorher wäre sie gleich der 30-Tage-Zahl). Lösungszeilen mit mehr als zwei Versionen zeigen zwei, der Rest erscheint auf Tipp; nichts wird weggelassen. Keine Zahl, Schwelle oder Rangfolge ändert sich dadurch.

### Rückgerechneter Verlauf des Dreier-Pegels
Der Verlauf im Rückblick zeigt eine Linie und, solange der volle Pegel erst wenige Tage alt ist, dazu einen Punkt (ab zwei Tagen eine kurze zweite Linie). (1) Der Pegel aus allen Bausteinen mit Archiv, je Tag aus echten Meldungen rückgerechnet (die heutigen Schwellen werden rückwirkend angewendet): KEV-Menge, Tempo bis KEV, EU-KEV, Microsoft, CERT-Bund, DShield und Ransomware über 36 Monate, NCSC-NL ab Juni 2024. An Tagen, für die eine Quelle noch kein Archiv hat, fehlt dieser Baustein; die Zahl der beteiligten Bausteine steht in der Legende. (2) Punkt beziehungsweise helles Stück: der volle Dreier-Pegel einschließlich der externen Einschätzungen, live gespeichert ab dem 25.11.2026. Für BSI Cyber Index (jährlich, von Hand) und SANS Infocon (nur Tagesstand) gibt es kein Archiv; für sie wird nichts geschätzt. Die Rückrechnung wird bei jedem Lauf neu aus den Archivdaten berechnet (`data/radar/historie/`); gespeichert wird zusätzlich der Live-Wert (`data/radar/score.json`).
- Nachtrag 28.11.2026 (Darstellung, keine Rechenänderung): Die Legende ist bewusst kurz und für Laien geschrieben: Linie (rückgerechnet nach heutigen Regeln), Punkt (Pegel von heute) und, falls beide abweichen, der Grund (BSI und SANS gibt es nur für heute). Die Zahl der Bausteine und die Quellenlage stehen in der Methode, nicht unter dem Chart. Der Satz zum heutigen Pegel richtet sich nach der Zahl der gespeicherten Tage und wird nie von Hand angepasst: bis 1 Tag „Punkt, mit jedem Tag kommt einer dazu“, bis 29 Tage „helles Stück, wird länger“ (mit Tageszahl), ab 30 Tagen „helle Linie“. Im Verlauf stehen alle vier Stufengrenzen (35, 50, 64, 80) als Hilfslinien mit Zahl am linken Rand, am Desktop zusätzlich die Stufennamen am rechten Rand (aus `radar_stufen.json`). Die Zeitachse zeigt echte Kalenderdaten (Jahreszahl am 1. Januar, Strich am 1. Juli), nicht Drittel der Datenpunkte; am Handy steht „heute“ statt des Datums.
- Nachtrag 28.11.2026: Der Text unter dem Verlauf nennt jetzt ausdrücklich „8 von 10 Bausteinen“ (die zwei ohne Archiv sind BSI und SANS). Die gepunktete Hilfslinie lag bei 30 statt auf der Stufengrenze 35 und ist korrigiert; die Stufengrenzen selbst sind unverändert.

### Entfallener Baustein: Feodo Tracker
Der Feodo Tracker (abuse.ch) war als Baustein „Botnetz-Server“ vorgesehen und ist entfernt. Grund: Seine Datensätze sind leer, weil Polizeiaktionen (Emotet 2021, Operation Endgame 2024) die verfolgten Botnetze zerschlagen haben; es gibt dort keine aktiven Steuerserver mehr, die man zählen könnte. Ein Baustein ohne Daten trägt nichts zum Score bei. Ein Ersatz mit Tageshistorie, ohne Konto und mit freier Nutzung für eine öffentliche Seite wird gesucht; bis dahin zählt der Score ohne ihn.

### Modell des Dreier-Pegels (versioniert, `config/modell.json`)
Der Dreier-Pegel ist modular: ein Modell, zehn Bausteine in vier Gruppen. Rechenregel: Ausschlag = Messwert im Verhältnis zur Schwelle; Gruppenwert = Mittelwert der Ausschläge der Bausteine der Gruppe (je höchstens 2,0); Pegel = Mittelwert der Gruppenwerte, auf 0 bis 100 umgerechnet; Gruppen ohne Messwert zählen nicht mit. So wiegt ein Thema nicht doppelt, weil mehrere Bausteine dazu messen. Jede Gruppe beantwortet eine eigene Frage: Ausnutzung (was wird nachweislich angegriffen?), Warnungen (wovor wird gewarnt?), Angriffsaktivität (wie viel wird angegriffen?), Externe Einschätzungen (wie schätzen andere die Lage ein?). Gruppe Ausnutzung: KEV-Menge, Tempo bis KEV, EU-KEV (neu als ausgenutzt gemeldet, 30 Tage), Microsoft (ausgenutzte Lücken im letzten Patch Day). Gruppe Warnungen: CERT-Bund (neue Warnungen kritisch und hoch, 30 Tage), NCSC-NL (neue Advisories, 30 Tage). Gruppe Angriffsaktivität: DShield (angreifende Quellen je Tag aus der Tagesübersicht des SANS Internet Storm Center, Mittel der sieben vollständigen Tage vor dem Stichtag; gezählt werden die Quell-Adressen, nicht die Meldungen, weil ihre Zahl kaum davon abhängt, wie viele Sensoren melden) und Ransomware (neue Einträge auf den Leak-Seiten von Ransomware-Gruppen in den 30 vollständigen Tagen vor dem Stichtag, Quelle RansomLook; gespeichert wird nur die Zahl je Tag, keine Namen). Gruppe Externe Einschätzungen: BSI Cyber Index, SANS Infocon.

**Schwellen:** Bei den acht Bausteinen mit Archiv ist die Schwelle das obere Viertel der eigenen Historie (75. Perzentil; beim Tempo, wo kleiner schneller heißt, das 25. Perzentil der Tage), täglich gemessen über 36 Monate bis 25.11.2026 (NCSC-NL: seit Juni 2024): KEV-Menge 25, Tempo bis KEV 5 Tage, EU-KEV 26, Microsoft 3, CERT-Bund 126, NCSC-NL 43, DShield 175.000, Ransomware 855. BSI Cyber Index (120, also 20 % über dem Basisjahr) und SANS Infocon (Werte je Farbe) haben kein Archiv; ihre Marken sind gesetzt, nicht aus Daten abgeleitet. Grundlagen stehen in `config/modell.json` und `config/regeln.json`. Das Jahr 2026 liegt bei den Warnungen deutlich über den Vorjahren (CERT-Bund etwa dreimal so viele kritische und hohe Warnungen wie 2024); die Schwellen bleiben bewusst auf 36 Monate bezogen, damit dieser Anstieg sichtbar ist. **Erstdatum:** CERT-Bund und NCSC-NL nennen bei aktualisierten Meldungen nur das Datum der Aktualisierung. Die Kennungen werden je Jahr fortlaufend vergeben; als Erstdatum einer Meldung gilt deshalb das früheste Datum unter ihr selbst und allen Meldungen mit höherer Nummer desselben Jahres. Das ist eine Obergrenze aus echten Daten, keine Schätzung von Werten. **Microsoft:** Die Kennzeichnung „ausgenutzt“ ist der Stand des Monatsberichts beim Abruf.

**Fortschreibung:** Täglich werden die Einzelwerte gespeichert (`data/radar/bausteine.json`). Ändern sich Schwellen oder Bausteine, wird der Verlauf aus den Archivdaten neu gerechnet; es gibt immer nur ein gültiges Modell.

## Begründung der Modellentscheidungen

Jede Festlegung im Dreier-Pegel ist eine Entscheidung. Hier steht, warum sie so getroffen wurde und was eine Prüfung an den Daten ergibt. Prüfzeitraum: 25.11.2023 bis 25.11.2026 (1.097 Tage), rückgerechnete Reihe aus acht Bausteinen in drei Gruppen (ohne die Gruppe Externe Einschätzungen, die kein Archiv hat), gerechnet am 25.11.2026.

| Entscheidung | Begründung | Prüfung an den Daten |
|---|---|---|
| Messwert im Verhältnis zur Schwelle (Ausschlag) | Die Bausteine haben verschiedene Einheiten (Lücken, Tage, Warnungen, Adressen, Einträge). Erst das Verhältnis zur eigenen Schwelle macht sie vergleichbar. | Die acht Bausteine mit Archiv lagen je an 25 bis 33 Prozent der Tage an oder über ihrer Schwelle (Stand 25.11.2026). |
| Schwelle = 75. Perzentil der eigenen Historie | „Auffällig“ heißt: höher als an drei von vier Tagen. Das Perzentil ist unempfindlich gegen einzelne Ausreißer, anders als Mittelwert plus Standardabweichung. Die Wahl von 75 ist eine Konvention, kein Naturgesetz. | Siehe oben: 25 bis 33 Prozent der Tage über der Schwelle, wie beabsichtigt. |
| Kappung des Ausschlags bei 2,0 | Ein einzelner Ausreißer soll den Pegel nicht bestimmen. | An 18 Prozent der Tage war mindestens ein Baustein gekappt. Ohne Kappung wäre der Pegel an einzelnen Tagen um bis zu 35 Punkte abgewichen. Mit Kappung bei 1,5 oder 3,0 weicht er im Mittel um rund 1 Punkt ab. |
| Gruppen, erst je Gruppe mitteln | Mehrere Bausteine, die dasselbe messen, sollen nicht mehrfach zählen. | EU-KEV und KEV-Menge korrelieren mit 0,99, CERT-Bund und NCSC-NL mit 0,72. Ohne Gruppen wiche der Pegel im Mittel um 2,0 und höchstens um 7 Punkte ab. |
| Jede Gruppe hat mindestens zwei Bausteine | Hängt eine Gruppe an einem einzigen Wert, bestimmt dieser ein Viertel des Pegels und ein Ausfall nimmt dem Pegel eine ganze Sicht. | Mit DShield allein bewegte dessen Weglassen den Pegel im Mittel um 5,4 Punkte (höchstens 25). Seit Ransomware dazukam, sind es 3,0 (höchstens 13). |
| Gruppen gleich gewichtet | Es gibt keine belastbare Grundlage, eine Frage (was wird angegriffen, wovor wird gewarnt, wie viel wird angegriffen, wie schätzen andere ein) höher zu gewichten als eine andere. Gleichgewicht ist die Annahme mit den wenigsten Voraussetzungen. | Nicht prüfbar, weil es keine unabhängige Messung der „wahren“ Lage gibt. |
| Fenster: 30 Tage für Zählungen, 7 Tage für DShield | 30 Tage glätten Wochentage und Patch-Zyklen. DShield liefert Tageswerte mit hohem Grundrauschen, 7 Tage glätten den Wochenrhythmus und reagieren trotzdem zügig. | DShield: Median 153.956, 75. Perzentil 175.109 im 7-Tage-Mittel. |
| DShield zählt Quellen, nicht Meldungen | Die Zahl der Meldungen hängt davon ab, wie viele Sensoren gerade melden (zwischen rund 1.100 und 3.900 Ziele je Halbjahr). Die Zahl der angreifenden Adressen ist davon weitgehend unabhängig. | Halbjahres-Mediane der Quellen zwischen 135.000 und 171.000, ohne Sprung beim Wechsel der Sensorzahl. |
| Ransomware neben DShield in einer Gruppe | Beide messen Angriffe, aber Verschiedenes: DShield Versuche (wer klopft an), Ransomware Folgen (wer wurde getroffen). | Die beiden Reihen laufen nicht gleich (Korrelation −0,25), sie ergänzen sich also und doppeln sich nicht. |
| Stufengrenzen 35, 50, 64, 80 | 50 heißt: Schwellen im Schnitt erreicht. 64 trennt die obersten rund 8 Prozent der Tage ab, unter 35 liegt das ruhigste Fünftel. 80 ist für Ausnahmen reserviert. | Spanne der Reihe 22 bis 73; 80 wurde nie erreicht. Verteilung: ruhig 21 %, unauffällig 58 %, angespannt 13 %, hoch 8 %. |

**Empfindlichkeit: Was passiert, wenn ein Baustein fehlt?** Jeder Baustein wurde einmal weggelassen und der Pegel neu gerechnet.

| Ohne | Korrelation mit dem vollen Pegel | Mittlere Abweichung (Punkte) | Größte Abweichung | Gleiche Stufe an |
|---|---|---|---|---|
| KEV-Menge | 0,99 | 1,0 | 4 | 92 % der Tage |
| EU-KEV | 0,99 | 1,0 | 4 | 92 % |
| Tempo bis KEV | 0,98 | 1,6 | 8 | 86 % |
| NCSC-NL | 0,98 | 1,9 | 8 | 82 % |
| Microsoft | 0,97 | 2,1 | 6 | 81 % |
| CERT-Bund | 0,96 | 2,2 | 8 | 86 % |
| DShield | 0,95 | 3,0 | 13 | 78 % |
| Ransomware | 0,92 | 3,0 | 13 | 80 % |

Ergebnis für diese Reihe aus acht Bausteinen: Kein einzelner Baustein bestimmt den Pegel. Lässt man einen weg, ändert er sich im Mittel um 1 bis 3 Punkte und bleibt an 78 bis 92 Prozent der Tage in derselben Stufe. Am stärksten wirken die beiden Bausteine der Angriffsaktivität, weil ihre Gruppe nur zwei Bausteine hat.

**Mit allen zehn Bausteinen (34 gespeicherte Tage, 25.11. bis 28.12.2026).** Die Tabelle oben kennt BSI und SANS nicht. In den gespeicherten Tagen wirken gerade diese beiden stark, weil ihre Werte fast fest sind und ihre Gruppe nur zwei Bausteine hat.

| Ohne | Mittlere Abweichung | Größte Abweichung | Tage mit anderer Stufe |
|---|---|---|---|
| KEV-Menge | 1,8 | 2,5 | 6 |
| Tempo bis KEV | 1,8 | 2,7 | 0 |
| EU-KEV | 2,2 | 3,0 | 9 |
| Microsoft | 2,2 | 4,0 | 0 |
| CERT-Bund | 1,7 | 3,6 | 9 |
| NCSC-NL | 1,7 | 3,6 | 0 |
| DShield | 5,5 | 7,1 | 14 |
| Ransomware | 5,5 | 7,1 | 13 |
| BSI Cyber Index | 6,1 | 6,4 | 14 |
| SANS Infocon | 6,1 | 6,4 | 12 |
| beide externen Einschätzungen | 8,0 | 10,2 | 19 |

34 Tage sind zu wenig für eine statistische Prüfung. CERT-Bund stand an allen 34 Tagen am Deckel 2,0, EU-KEV an 27: Diese Bausteine halten den Pegel oben, bewegen ihn derzeit aber kaum.

**Prüfung außerhalb der Stichprobe.** Dass jeder Baustein an rund einem Viertel der Tage über seiner Schwelle liegt, folgt aus der Definition der Schwelle. Aussagekräftiger ist ein Test mit getrennten Zeiträumen: Schwellen nur aus den ersten zwei Jahren ableiten (25.11.2023 bis 24.11.2025), dann am dritten Jahr prüfen (25.11.2025 bis 25.11.2026, 366 Tage). Gerechnet am 25.11.2026.

| Baustein | Schwelle aus 2 Jahren | Schwelle aus 3 Jahren (gültig) | Tage über der Schwelle im Lernzeitraum | im Testjahr |
|---|---|---|---|---|
| Ransomware | 671 | 855 | 25 % | 99 % |
| CERT-Bund | 91 | 126 | 26 % | 92 % |
| KEV-Menge | 21 | 25 | 28 % | 75 % |
| EU-KEV | 21,5 | 26 | 25 % | 72 % |
| NCSC-NL (Lernzeitraum ab Juni 2024) | 40 | 43 | 27 % | 58 % |
| Tempo bis KEV | 5 Tage | 5 Tage | 30 % | 40 % |
| Microsoft | 3 | 3 | 37 % | 23 % |
| DShield | 179.172 | 175.000 | 25 % | 14 % |

Ergebnis: (1) Die Form des Pegels ist stabil. Mit den Schwellen aus zwei Jahren verläuft er im Testjahr fast gleich wie mit den gültigen (Korrelation 0,99). (2) Das Niveau ist es nicht. Mit den älteren Schwellen läge der Pegel im Testjahr im Mittel 7 Punkte höher (Median 56 statt 48,5) und nur an 51 Prozent der Tage in derselben Stufe. (3) Der Grund ist ein Niveausprung im Jahr 2026 bei allem, was Lücken, Warnungen und Ransomware-Einträge zählt: Ransomware lag an 99, CERT-Bund an 92 Prozent der Tage über der Schwelle der Vorjahre. Bei Ransomware kommt hinzu, dass die Quelle mit der Zeit mehr Gruppen beobachtet. Angriffsversuche (DShield) und Microsoft zeigen den Sprung nicht. (4) Folgerung: Der Pegel misst Abweichung von einem Bezugszeitraum, und das Ergebnis hängt davon ab, welcher Zeitraum das ist. Die Schwellen werden deshalb nicht laufend nachgezogen, sondern bleiben fest und werden zu den Terminen im Prüfkalender überprüft; jede Änderung steht mit Datum in diesen Regeln.

**Verlässlichkeit der Quellen.** Ein Baustein nützt nur, wenn seine Quelle über Jahre liefert. Neun der zehn Bausteine kommen aus sechs Quellen, die Behörden oder Hersteller sind (CISA, ENISA, Microsoft, BSI mit CERT-Bund, NCSC-NL) oder ein seit über zwanzig Jahren betriebenes Institut (SANS ISC mit DShield und Infocon). Der zehnte, Ransomware, kommt von RansomLook, einem ehrenamtlich betriebenen offenen Projekt, und hat damit das höchste Ausfallrisiko. Zwei weitere Abhängigkeiten sind zu beachten: Der BSI Cyber Index erscheint nur jährlich und wird von Hand eingetragen; und je zwei Bausteine hängen an derselben Quelle (KEV-Menge und Tempo bis KEV an der CISA, DShield und Infocon am SANS ISC), ein Ausfall dort träfe also zwei Bausteine zugleich. Fällt eine Quelle aus, zählt ihr Baustein nicht mit, die Zahl der beteiligten Bausteine steht am Pegel, und die Gruppe wird aus den übrigen gebildet. Das Modell selbst muss dafür nicht geändert werden. Bleibt eine Quelle dauerhaft weg, wird der Baustein mit Datum und Begründung in diesen Regeln gestrichen (wie Feodo Tracker).

**Grenzen des Modells.** (1) Es gibt keine unabhängige Messung der tatsächlichen Bedrohung, an der sich der Pegel eichen ließe; geprüft werden kann nur seine innere Stimmigkeit. (2) Sechs von zehn Bausteinen zählen Meldungen und Warnungen, zwei messen Angriffsaktivität, zwei sind Einschätzungen. (3) Die Schwellen beziehen sich auf 36 Monate; steigt das Niveau dauerhaft, steht der Pegel länger im oberen Bereich. (4) BSI Cyber Index und SANS Infocon haben kein Tagesarchiv und fehlen in der rückgerechneten Reihe. (5) Erstdaten bei CERT-Bund und NCSC-NL sind aus der fortlaufenden Kennung abgeleitet. (6) Die Zeitreihen sind nicht stationär (siehe Prüfung außerhalb der Stichprobe): Die Stufe hängt vom gewählten Bezugszeitraum ab. (7) Ransomware-Einträge sind Behauptungen der Täter, keine bestätigten Vorfälle, und ihre Zahl hängt auch davon ab, wie viele Gruppen die Quelle beobachtet. (8) Programmcode, Regeln und Rohdaten liegen offen im Repo. (9) Die Bausteine sind nicht unabhängig voneinander, und die Quellen decken nicht alle Weltregionen ab (siehe „Was der Dreier-Pegel ist und was nicht“). (10) Der Pegel unterscheidet nicht sicher zwischen mehr Meldungen und mehr Angriffen. (11) Quellen tragen Einträge nach; ein heutiger Wert kann niedriger sein als derselbe Tag in der späteren Rückrechnung, vor allem beim EU-KEV.

## Bereiche: Angegriffenes nach Zuständigkeit (seit 25.11.2026, vorläufig)

**Zweck.** Wer nur einen Teil der IT betreut, soll sehen, was in seinem Teil nachweislich angegriffen wird. Grundlage sind allein die KEV-Einträge der letzten 30 Tage; es kommt keine neue Quelle dazu.

**Regel.** Jeder Eintrag bekommt genau einen Bereich, nach Hersteller und Produkt, über feste Suchmuster in `config/bereiche.json`. Die Muster werden in dieser Reihenfolge geprüft, das erste passende gilt: E-Mail und Zusammenarbeit; Fernwartung, Verwaltung und Dateitransfer; Netzwerk, Randgeräte und Industrie; Entwicklung, DevOps und KI-Werkzeuge; Arbeitsplatz; Windows und Microsoft; Unternehmens-Anwendungen; Linux, Webserver und Open Source. Passt keines, steht der Eintrag unter „Sonstige“. Die Reihenfolge entscheidet Zweifelsfälle: Die genauen Produktbereiche stehen vor den Herstellern. Exchange und SharePoint sind Zusammenarbeit (nicht Windows), Cisco Unified Communications ist Zusammenarbeit und Ivanti Endpoint Manager Fernwartung (nicht Netzwerk), Cisco IOS ist Netzwerk (nicht Arbeitsplatz wegen „ios“), Office und Acrobat sind Arbeitsplatz, ColdFusion und Adobe Commerce Unternehmens-Anwendungen.

**Prüfung der Zuordnung (25.11.2026).** An den 333 KEV-Einträgen der letzten 365 Tage: Zusammenarbeit 39, Fernwartung 31, Netzwerk 88, Entwicklung 39, Arbeitsplatz 36, Windows 27, Anwendungen 28, Linux 43, Sonstige 2. Die Muster wurden an genau diesen Einträgen geschärft; die niedrige Restzahl gilt deshalb für die Vergangenheit, nicht als Zusage für künftige Hersteller.

**Grenzen.** (1) Reine Zuordnung nach Namen, keine Aussage darüber, was bei wem im Einsatz ist. (2) Ein leerer Bereich heißt nur: In 30 Tagen kam dort nichts neu in den KEV; zu patchen gibt es trotzdem. (3) „Sonstige“ ist kein Fehler, sondern ehrlich: Dort steht, was die Muster noch nicht kennen. Neue Hersteller werden nachgetragen. (4) Die Zuordnung ändert weder Pegel noch die Reihenfolge unter „Diese Woche zuerst“.

**Hersteller-Quellen je Bereich (seit 25.11.2026).** Zusätzlich zu den KEV-Einträgen zeigt jeder Bereich die Meldungen der Hersteller, für die es eine offene Quelle ohne Konto gibt: Netzwerk (Cisco, Fortinet, Palo Alto Networks, Ivanti), Arbeitsplatz (Mozilla für Firefox und Thunderbird; Apple: nur Verweis), Unternehmens-Anwendungen (SAP, Oracle: nur Verweis und Patch-Tag), Fernwartung (Ivanti), Linux (Ubuntu, Debian, Red Hat, SUSE, AlmaLinux, Rocky Linux; Amazon Linux: nur Verweis), Windows und Zusammenarbeit (Microsoft Patch Day). Gezählt wird wie bei den übrigen Quellen: Meldungen der letzten 7 und 30 Tage, Schweregrad nur, wenn der Hersteller ihn im Feed nennt. Ivanti fasst seine Lücken in einer Monatsmeldung zusammen; seine Zahlen sind deshalb klein und nicht mit den anderen vergleichbar. Apple nennt in der Übersicht keine CVEs; seit 16.12.2026 werden sie aus den verlinkten Detailseiten gelesen (siehe Nachtrag). Jede neue Quelle wird vor der Aufnahme mit dem Prüflauf `quellen-test` abgerufen. Nicht aufgenommen: Oracle (Feed antwortet dem Lauf mit 403), Citrix (Feed liefert kein gültiges XML), Adobe (Hinweise nur noch im Trust Center, ohne abrufbare Liste), VMware/Broadcom (noch nicht geprüft); alle geprüft am 25.11.2026. Für Adobe, Oracle und Citrix steht der Patch-Tag im Kalender. Fehlt eine Quelle, heißt das nicht, dass dort nichts zu patchen ist.

**Patch-Tage im Kalender.** Zweiter Dienstag im Monat: Microsoft, Adobe, SAP, Fortinet, Ivanti, Citrix (jeweils nach eigener Angabe des Herstellers). Dritter Dienstag: Oracle. Außerplanmäßige Meldungen sind jederzeit möglich.

## Lebenszyklen (/lebenszyklen, seit 26.11.2026)

Die Rubrik zeigt, bis wann Hersteller ein System mit Sicherheitsupdates versorgen. Sie hat keinen Einfluss auf den Dreier-Pegel. Quelle: endoflife.date (offene Daten, Herstellerangaben), abgerufen im Datenlauf (`data/patches/lifecycle.json`, Stand je Abruf auf der Seite). Produkte: Windows, Windows Server, Ubuntu, Debian, Red Hat Enterprise Linux, SUSE Linux Enterprise Server, AlmaLinux, Rocky Linux, Amazon Linux, Apple macOS, Apple iOS, Apple iPadOS (seit 16.12.2026), Cisco IOS XE, Fortinet FortiOS, Palo Alto PAN-OS, Mozilla Firefox (nur ESR). Ohne Quelle bei endoflife.date und deshalb nicht geführt: Ivanti, SAP, Microsoft Edge. Es wird nichts geschätzt; nennt die Quelle kein Datum, steht „noch kein Datum genannt“.

Farbe nach Restzeit bis zum Support-Ende (Tage ab heute): schon vorbei = rot („beendet“); vorbei, aber erweiterter Support (ESU, ESM) läuft noch = blau; bis 182 Tage = gelb; bis 365 Tage = hell gelb; darüber = grün. Windows 10 und 11 werden für Enterprise/Education, Pro und LTSC geführt, Home und IoT nicht. Einträge, deren Support vor mehr als 400 Tagen endete, fallen heraus. Das Board im Seitenkopf nennt die nächsten Support-Enden der Betriebssysteme innerhalb von 120 Tagen.

## Linkseite (/links, seit 26.11.2026)

Die Seite sammelt von Hand ausgewählte Angebote zu Lage, Schwachstellen und Angriffsdaten (`data/links.json`). Sie hat keinen Einfluss auf den Dreier-Pegel, auf Schwellen oder Stufen. Aufnahme nur nach Einzelprüfung: erreichbar, Betreiber erkennbar, Aktualität sichtbar; Pflegeart (amtlich, automatisch, von Hand) und Prüfdatum stehen am Eintrag. Angebote, die in den Pegel einfließen, sind als „im Dreier-Pegel“ markiert. Keine bezahlten oder vermittelten Links, keine Abfrageteile oder Tracking in den Adressen. Von Hand gepflegte Fallsammlungen (etwa zu Kommunen) sind Einordnung und werden nicht in Werte übernommen. Der Prüfkalender prüft die Erreichbarkeit; die Frist je Eintrag beträgt 180 Tage.

## Logbuch

Das Logbuch (`data/logbuch.json`, auf der Seite unter „logbuch“) hält fest, was sich aus den Daten ergeben hat. Einträge werden nicht nachträglich geändert oder gelöscht, auch wenn sich die Lage ändert; Korrekturen stehen als neuer Eintrag. Drei Arten: **Erkenntnis** (von Hand geschrieben, jede mit Belegen aus den Daten oder aus diesen Regeln), **Ereignis** (schreibt der Datenlauf selbst: jeder Stufenwechsel des gespeicherten Tagesstands, mit altem und neuem Wert; ein neuer Höchststand der gespeicherten Tagesstände, erst ab 30 Tagen Reihe und höchstens einmal in sieben Tagen; ein Baustein ohne Wert, je Baustein höchstens einmal in sieben Tagen) und **Modell** (Änderungen an Bausteinen, Schwellen oder Stufen, mit Verweis auf diese Regeln). Aus dem Logbuch und den Jahresdaten entsteht der Jahresbericht.

**Stufe ohne Trägheit (festgelegt 25.11.2026).** Die Stufe folgt dem Pegel des Tages ohne Verzögerung und ohne Puffer: 63 ist „angespannt“, 64 ist „hoch“. Pendelt der Pegel um eine Grenze, wechselt die Stufe mit, und das Logbuch hält jeden Wechsel fest. Eine Regel, die Wechsel verzögert, wurde geprüft und verworfen: Sie würde die Stufe vom Wert lösen.

## Berichte je Monat, Quartal und Jahr

Für jeden abgeschlossenen Monat, jedes abgeschlossene Quartal und Jahr rechnet der Datenlauf einen Bericht (`site/data/berichte.json`, auf der Seite unter „berichte“, dazu je Bericht eine eigene Seite ohne eigenes Skript (einzige Ausnahme auf allen Unterseiten: das abschaltbare, rein optische Matrix-Modul `matrix.js`, standardmäßig aus, siehe QS): `/bericht/2026-10/`, `/bericht/2026-Q3/`, `/bericht/2025/`, englisch unter `/en/bericht/…`, Übersicht unter `/bericht/`). Der laufende Zeitraum bekommt keinen Bericht. Alle Zahlen stammen aus der Tagesreihe des Pegels, nichts wird geschätzt:

- **Grundlage.** Vor dem ersten gespeicherten Tagesstand (25.11.2026) ist der Tageswert aus den Archivdaten zurückgerechnet (acht Bausteine, ohne die Gruppe Externe Einschätzungen, für die es kein Archiv gibt); ab dann zählt der gespeicherte Tagesstand aller Bausteine. Fehlt danach ein gespeicherter Tagesstand, bleibt der Tag leer; er wird nicht aus den Archivdaten nachgerechnet. Jeder Bericht nennt, worauf er beruht. Ein Zeitraum bekommt nur einen Bericht, wenn für mindestens 90 % seiner Tage ein Wert vorliegt.
- **Kennzahlen.** Mittel der Tageswerte (eine Nachkommastelle), Stufe des gerundeten Mittels, Höchst- und Tiefststand mit Datum (bei gleichem Wert der spätere Tag), Zahl der Stufenwechsel von Tag zu Tag, Tage je Stufe, Veränderung des Mittels zum unmittelbar vorangehenden Zeitraum gleicher Art.
- **Bausteine.** Je Baustein das Mittel des Ausschlags (Messwert im Verhältnis zur Schwelle, wie im Pegel höchstens 2,0), der Anteil der Tage an oder über der Schwelle und die Veränderung zum vorangehenden Zeitraum. Ein Baustein erscheint nur, wenn er für mindestens 90 % der Tage einen Wert hat.
- **Text.** Der Satz zum Kopieren wird nach festem Muster aus diesen Zahlen gebildet, ohne Wertung.
- **Stand der Schwellen.** Berichte werden bei jedem Lauf mit dem heutigen Modell neu gerechnet. Ändern sich Schwellen oder Bausteine, ändern sich auch die Zahlen früherer Zeiträume; die Änderung steht dann als Modell-Eintrag im Logbuch.

## Code-Audit (Entwurf 0.1, seit 27.11.2026)

Eigenes Siegel („Dreier-Code-Siegel“), eigener Score, getrennt vom Web-Audit. Regeln: `codeaudit/regeln.json`, Erklärung: `codeaudit/REGELN.md`. Sieben Gruppen, Gewichte 20/18/12/14/12/14/10, Skala, Stufen und Mindestabdeckung wie beim Web-Audit, Deckel 59 schon bei einer nicht bestandenen Prüfung in Geheimnisse oder Workflows. Noch nichts gemessen, nichts auf der Seite; Werkzeuge und Prüfpunkte sind vor Version 1.0 zu belegen (Stand, Lizenz). Einzelbefunde nur privat.
Schwellen Entwurf 0.1 (27.11.2026): Testabdeckung ab 80 % bestanden, ab 60 % Hinweis; Funktionen bis Komplexität 30; Dateien bis 1500 Zeilen ohne Hinweis. Einzelheiten: `codeaudit/REGELN.md`.
Das Dreier-Code-Siegel steht auf `/audit` (Abschnitt „Code-Audit“) und im Fuß der Startseite; solange die Regeln ein Entwurf sind, trägt es „ENTWURF 0.1“ statt „REGELN x“.

## Nachtrag: Bereich Citrix, Virtualisierung und Terminalserver (27.11.2026)

Neunter Bereich bei „Angegriffenes nach Zuständigkeit“, geprüft vor Netzwerk und Unternehmens-Anwendungen: Citrix einschließlich NetScaler, VMware (ESX, vCenter, Horizon, Tools), Microsoft Remote Desktop Services und Parallels RAS. Citrix und NetScaler standen vorher unter Netzwerk, VMware unter Unternehmens-Anwendungen, Remote Desktop Services unter Windows. VMware Spring und Tanzu bleiben bei den Anwendungen, VMware SD-WAN bleibt außerhalb, weil das keine Virtualisierung ist. Neu geprüft an den 342 KEV-Einträgen der letzten 365 Tage (Stand 27.11.2026): Zusammenarbeit 44, Fernwartung 31, Citrix/Virtualisierung 11, Netzwerk 82, Entwicklung 39, Arbeitsplatz 36, Windows 27, Anwendungen 23, Linux 43, Sonstige 6. Für Citrix gibt es keine offene Quelle der Meldungen des Herstellers, die sich ohne Konto abrufen lässt (der Feed lieferte dem Abruf am 25.11.2026 kein gültiges XML); angezeigt werden deshalb die angegriffenen Lücken aus dem KEV und der Patch-Tag im Kalender. Lebenszyklen: neu Citrix Virtual Apps and Desktops sowie VMware ESXi, Horizon und vCenter Server (endoflife.date); für Citrix NetScaler gibt es dort keinen Eintrag, das steht auf der Seite offen so.

## Nachtrag: Code-Audit Version 1.0 (27.11.2026)

Die Regeln des Code-Audits sind von „0.1-entwurf“ auf **1.0** festgeschrieben: sieben Gruppen, Gewichte 20/18/12/14/12/14/10, Stufen 95/80/60, Mindestabdeckung 90 %, Deckel 59 bei einem Fund in Geheimnisse oder Workflows, Schwellen unverändert (Testabdeckung 80 %/60 %, Komplexität bis 30, Dateien bis 1500 Zeilen). Das Dreier-Code-Siegel trägt damit „REGELN 1.0“ statt „ENTWURF 0.1“, der Entwurfshinweis auf `/audit` entfällt. Ab jetzt ändern sich Schwellen, Gruppen und Gewichte nur mit neuer Version und eigenem Eintrag hier.

## Nachtrag: Namen der Siegel (27.11.2026)

Das Siegel des Web-Audits heißt jetzt **Dreier-Web-Siegel** (bisher „Dreier-Siegel“), das des Code-Audits **Dreier-Code-Siegel**. „Dreier-Siegel“ ist der Familienname beider. Geändert wurden nur Name und Stempeltext (oben im Siegel: DREIER-WEB-SIEGEL); Prüfpunkte, Gewichte, Schwellen, Stufen und Regelversion bleiben unverändert (Web-Audit 1.0, Code-Audit 1.0). Ältere Einträge in dieser Datei sprechen noch vom „Dreier-Siegel“ und meinen das Web-Siegel.

## Nachtrag: Meldelogik Telegram (27.11.2026)

Keine Schwelle und keine Stufe der Lage ändert sich, nur wann gemeldet wird. (1) Ein **Stufenwechsel** wird erst gemeldet, wenn die neue Stufe in zwei aufeinanderfolgenden Läufen (2 Stunden Abstand) bestand; „ausserordentlich“ wird sofort gemeldet. Grund: Der Pegel flatterte an der Grenze (23.–25.11. viermal zwischen angespannt und hoch). (2) Ein **Nachtrag zu einem Microsoft-Patch-Day** kommt nur dann sofort, wenn die nachgetragene Lücke als ausgenutzt gekennzeichnet ist; sonst steht eine Zeile in der Tageslage. (3) **Wache:** ist der letzte Datenabruf älter als 6 Stunden oder scheitert der Datenlauf, geht eine technische Meldung in den privaten Audit-Kanal (nicht in den Lagekanal).

## Nachtrag: Modell-Version des Dreier-Pegels (27.11.2026)

Der Pegel hat eine feste Versionierung, wie das Code-Audit. Modell v1 galt seit 25.11.2026 (vorläufig), seit 27.11.2026 ist es als **Modell 1.0** festgeschrieben (gleiche Bausteine, Rechenweg und Schwellen, der Pegel ändert sich nicht). Schwellen, Bausteine und Stufengrenzen (`config/modell.json`, `config/radar_stufen.json`, `config/regeln.json`) sind über eine Prüfsumme im Test festgehalten. Eine Änderung braucht im selben Commit: neue Version in `config/modell.json`, einen Eintrag im Änderungsprotokoll (`aenderungen`: Version, Datum, was, warum, Wirkung auf den Pegel), die neue Prüfsumme im Test und einen Nachtrag hier. Der Protokolleintrag kommt automatisch als Modell-Eintrag ins Logbuch und wird auf der Seite unter dem Radar mit Version und Prüfsumme gezeigt. Anlass für eine Änderung sind nur: eine Quelle fällt dauerhaft weg oder ändert ihr Format, oder ein Baustein kommt hinzu. Nicht: der Pegel gefällt nicht. Nachträglich neu gerechnet wird weiter nur der rückgerechnete Teil der Reihe, die gespeicherten Live-Werte bleiben unverändert.

## Nachtrag: Wann das Modell geändert wird (27.11.2026)

**Anlässe.** Das Modell des Dreier-Pegels ändert sich nur, wenn (1) eine Quelle dauerhaft wegfällt oder ihr Format ändert, (2) ein Baustein dazukommt (bis er eine eigene Schwelle hat, steht er unter Beobachtung und zählt nicht) oder (3) die Halbjahresprüfung der Schwellen es verlangt. Nicht: der Pegel gefällt nicht, die Lage ist gerade ruhig oder heiß.

**Halbjahresprüfung (alle 183 Tage, bis 25.05.2027, Frist in `pipeline/pruefen.py`).** Die Schwellen werden aus der dann gültigen 36-Monats-Historie neu abgeleitet (75. Perzentil je Baustein, Rechenweg wie in v1). Weicht kein Wert um mehr als **20 %** vom gültigen ab, gilt das Ergebnis „bestätigt“: Schwellen und Version bleiben, nur `geprueft_am` wird gesetzt. Weicht mindestens ein Wert um mehr als 20 % ab, werden die Schwellen neu gesetzt: neue Version, Eintrag im Änderungsprotokoll mit Wirkung auf den Pegel (zum Beispiel „+3 Punkte“), neue Prüfsumme im Test, Nachtrag hier; die rückgerechnete Reihe wird neu berechnet, die gespeicherten Live-Werte bleiben. **Jede Prüfung steht im Protokoll** `config/modell_pruefungen.json`, auch ohne Änderung („bestätigt“, mit den Abweichungen). Die 20 % sind festgelegt (27.11.2026); die Prüfsumme ignoriert `geprueft_am`, sodass eine bestätigte Prüfung die Version nicht berührt. Hilfsfunktion: `modell.schwellen_entscheidung`.

## Nachtrag: Dreier-Pegel, Modell 1.0 (27.11.2026)

Das Modell des Dreier-Pegels ist als **Version 1.0** festgeschrieben (festgelegt): zehn Bausteine in vier Gruppen, Mittelwert der Gruppenwerte, Schwellen = 75. Perzentil der 36-Monats-Historie. „1.0“ gilt für das Modell, nicht für die Stufengrenzen 35/50/64/80: Sie und das Fazit bleiben **vorläufig**, bis sie nach etwa zwei Wochen Live-Betrieb (um den 9.12.2026) bestätigt sind; eine Bestätigung ändert die Modellversion nicht. Änderungen am Modell nur nach der Regel oben („Wann das Modell geändert wird“), jede mit neuer Version.

## Nachtrag: Aufbau der Lage-Anzeige und Wortlaut Tempo (27.11.2026)

Keine Regel der Berechnung ändert sich, nur die Anzeige (festgelegt): Auf dem Handy kommt zuerst das Hero-Badge mit dem Pegel, dann die Pegel-Karte, dann die **Bausteine des Dreier-Pegels als einklappbarer Block** (eingeklappt mit einer Zeile „8 von 10 Bausteinen liegen an oder über ihrer Schwelle“), dann das **Fazit in Kurzform**: Lage in einem Satz und der erste Satz der Empfehlung. Unter „Mehr zum Fazit“ stehen Treiber, die übrige Empfehlung, Tempo bis KEV, „Zuerst patchen“, die Begriffe und der Stand der Prüfung samt Hinweis „Stufengrenzen noch vorläufig“ (der Hinweis steht außerdem an der Stufenskala der Pegel-Karte). Der Satz zum Tempo lautet jetzt: „Neue Lücken stehen im Median 5 Tage nach ihrer Veröffentlichung auf der KEV-Liste, 73 % innerhalb von 30 Tagen (Aufnahmen der letzten 90 Tage).“ Gemeint ist unverändert: Median und Anteil der Tage zwischen Veröffentlichung der CVE und Aufnahme in den KEV, gemessen an den KEV-Aufnahmen der letzten 90 Tage.

## Nachtrag: Modellversion in den Berichten, Balken eingeklappt (27.11.2026)

Berichte (Übersicht und je Bericht, Startseite und eigene Seiten, Deutsch und Englisch) nennen jetzt die Modellversion, mit der sie gerechnet sind („Modell Version 1.0“; Quelle `site/data/berichte.json`, Feld `modell`). Ändert sich das Modell, werden die Berichte mit dem neuen Modell neu gerechnet und tragen die neue Version (siehe Abschnitt Berichte, „Stand der Schwellen“). Auf der Startseite stehen die Balken „Bausteine im Vergleich“ unter „Gruppen und Einzelwerte“ (eingeklappt), und ein Link führt von dort zu den Rohwerten, Regeln und Quellen unter „signale“. Die Berechnung bleibt unverändert.

## Nachtrag: Einstieg „So liest du die Seite“ (27.11.2026)
Der Block unter dem Hero erklärt nur die Bedienung (Zahl, Fazit, Belege, Menügruppen). Er enthält keine Zahlen und keine Schwellen und ändert das Modell nicht.

## Nachtrag: Hilfen für Erstbesucher (28.11.2026)
Reine Orientierung, ohne Einfluss auf Modell, Schwellen oder Stufen. (1) Am Pegel steht ein Satz, was die Stufe in der Alltagssprache heißt: ruhig = weniger Aktivität als üblich, unauffällig = Aktivität im üblichen Rahmen, angespannt = etwas mehr, hoch = deutlich mehr, außergewöhnlich = außergewöhnlich viel. Dazu immer: Das beschreibt die Lage weltweit, keine Warnung für dich persönlich. (2) Fachwörter im Fließtext zeigen auf Antippen die Erklärung aus der Begriffe-Liste (eine Quelle), je Absatz nur das erste Vorkommen. (3) Der Einstieg „Neu hier? So liest du die Seite“ steht als Pille unter dem Logo; es wird nichts gespeichert.

## Nachtrag: Vergleich mit gestern, Selbst-Aktualisierung, Pegel zum Einbetten (29.11.2026)
Reine Anzeige, ohne Einfluss auf Modell, Schwellen oder Stufen (festgelegt). (1) Unter der Stufe steht „Gestern …, heute … (±n)“ und dazu bis zu zwei Bausteine mit der größten Bewegung. Verglichen wird nur mit dem Kalendertag davor und nur, wenn dessen Tageswerte gespeichert sind und zum selben Modell gehören; sonst fehlt die Zeile. Die Ausschläge werden wie im Pegel an der Obergrenze gekappt: Bewegung oberhalb der Obergrenze ändert den Pegel nicht und wird nicht genannt. Die Zeile nennt die Bewegung, keinen Grund. (2) Eine offene Seite liest bei Rückkehr zum Tab und alle 30 Minuten die Statusdatei. Gibt es neuere Daten, lädt sie neu, wenn niemand liest (oben, kein Teil aufgeklappt, fünf Minuten keine Eingabe); sonst erscheint der Hinweis „Neue Daten liegen vor“ mit Knopf. (3) `pegel.svg` (deutsch) und `en/pegel.svg` (englisch) zeigen Wert, Stufe und Stand zum Einbetten in fremde Seiten und werden mit jedem Datenlauf neu geschrieben. Ohne Bewertung steht „keine Bewertung“ im Bild, kein alter Wert.

## Nachtrag: Barrierefreiheit als Pilot (29.11.2026)
Die Seiten werden im Klicktest automatisch auf Barrieren geprüft (axe-core, feste Version in `werkzeuge/`, Maßstab WCAG 2.0, 2.1 und 2.2, Stufe A und AA, dazu Best Practices); jede Beanstandung ist ein Fehler. Die Audit-Seite zeigt das Ergebnis als eigene Zeile mit Stand, Werkzeug, Zahl der Ansichten und Zahl der Beanstandungen aus `data/barrierefreiheit.json`. Das ist ein Pilot (festgelegt): Er zählt weder ins Dreier-Web-Siegel noch ins Dreier-Code-Siegel und ändert deren Regeln nicht. Der Bericht entsteht nur aus einem vollständigen Lauf (`python tests/klicktest.py --bericht`); ohne Bericht fehlt die Zeile. Ob und wie Barrierefreiheit in die Audits einfließt, wird später einheitlich für alle Projekte entschieden. Die Zeile behauptet keine Barrierefreiheit nach BITV.

## Nachtrag: Prüfung nur noch bei Dreier Labs (01.12.2026)

Web-Audit und Code-Audit laufen nicht mehr in diesem Repo. Cyberlage wird wie alle Seiten von Dreier Labs zentral geprüft; das Ergebnis steht als **Dreier-360-Siegel** im Fuß der Startseite und unter dreierlabs.com/audit. Die Seite `/audit` leitet dorthin weiter. Die Regeln und Siegel der Abschnitte oben (Code-Audit, Dreier-Web-Siegel, Dreier-Code-Siegel) gelten damit für dieses Repo nicht mehr; sie bleiben als Verlauf stehen. Der Dreier-Pegel, seine Bausteine, Schwellen und Stufen ändern sich dadurch nicht. Die Barrierefreiheitsprüfung im Klicktest bleibt.

## Nachtrag: Microsoft-Monat erst mit gezählten Lücken (03.12.2026)

Ein Microsoft-Monatsdokument zählt erst als Patch Day, wenn es mindestens eine gezählte Lücke enthält. Microsoft legt das Dokument des nächsten Monats schon Tage vor dem Patch Day an, anfangs nur mit Paketlücken von Azure Linux, die hier nicht mitzählen. Am 02.12.2026 wurde ein solches Dezember-Dokument (0 gezählte Lücken) als Patch Day gemeldet und als „letzter Patch Day“ genommen; dadurch fiel der Baustein „Microsoft, ausgenutzt im letzten Patch Day“ am 03.12. für einen Lauf auf 0 und der Pegel um einen Punkt. Ab jetzt bleibt ein solches Dokument außen vor: keine Telegram-Meldung, keine Anzeige als aktueller Patch Day, kein Wert für den Baustein. Schwellen, Stufen und die Rechenregel des Pegels ändern sich nicht.

## Nachtrag: Ausfall eines Bausteins und endgültige Tageswerte (07.12.2026)

Zwei Korrekturen an der Speicherung, die Rechnung des Pegels (Bausteine, Schwellen, Gruppen, Deckel 2,0, Stufen) bleibt unverändert, Modell 1.0.

- **Kurzer Ausfall:** Liefert eine Quelle keinen Wert, gilt bis zu 3 Tage der letzte gültige Wert des Bausteins aus den gespeicherten Tageswerten (`data/radar/bausteine.json`). Die Seite nennt dann den Baustein und das Datum des Werts. Gespeichert wird weiter der echte Tageswert (leer), damit nichts über die Frist hinaus weitergetragen wird. Fehlt ein Baustein länger als 3 Tage, zählt er wie bisher nicht mit. Das Logbuch meldet jeden Ausfall. Grund: Am 05.12.2026 lieferte SANS Infocon für einen Lauf keinen Wert; in der Gruppe „Externe Einschätzungen“ zählte dadurch nur das BSI, und der Pegel stand kurz bei 73 statt 67. Das ersetzt für die ersten 3 Tage den Satz „Ein Signal ohne Messwert zählt nicht mit“ im Abschnitt zur Rechnung.
- **Abgelaufene Tage sind endgültig:** Der gespeicherte Tageswert (`data/radar/score.json`) wird nur am laufenden Tag bei jedem Lauf neu gesetzt. Frühere Tage werden nicht mehr neu gerechnet, auch nicht nach Nachträgen in den Archivdaten oder bei einer Modelländerung. Bisher rechnete der Code sie bei jedem Lauf neu; seit dem 27.11.2026 hatten sich gespeicherte Werte dadurch neunmal nachträglich geändert, entgegen dem Abschnitt „Fortschreibung“ und dem Nachtrag zur Versionierung. Die Werte bis zum 06.12.2026 bleiben so, wie sie am 07.12.2026 gespeichert waren. Die rückgerechnete Kurve aus den Archivdaten wird weiter bei jedem Lauf neu berechnet.

Gefunden bei einer Prüfung des Modells mit Gemini Notebook, im Code und in der Historie des Repos nachgeprüft.

## Nachtrag: Microsoft-Vorabinfo vor dem Patch Day (08.12.2026)

Microsoft nennt einzelne Lücken schon Tage vor dem Patch Day, etwa Cloud-Dienste, die serverseitig behoben werden, oder bereits ausgenutzte Fälle. Die Patches für Windows, Office und Exchange gibt es erst am Patch Day (zweiter Dienstag, 10 Uhr Pazifikzeit). Am 08.12.2026 kam trotzdem die Empfehlung, „zuerst die Patches einzuspielen“, obwohl keine vorlagen.

- **Vorabinfo:** Bis zur Veröffentlichung (10 Uhr Pazifikzeit am zweiten Dienstag, im Winter 18:00 UTC, im Sommer 17:00 UTC; die Sommerzeit der USA ist gerechnet) gilt der Monat als Vorabinfo. Nach der Veröffentlichung endet sie, sobald das Monatsdokument voll ist (mindestens 20 Lücken; Patch-Day-Monate hatten seit 2025 mindestens 64), spätestens 30 Minuten danach. So zeigt die Seite nicht noch „Vorabinfo“, wenn die Zahlen schon da sind (am 08.12.2026 war das Dokument um 18:05 UTC voll: 1.329 Lücken, 107 kritisch, 2 ausgenutzt, 2 öffentlich bekannt, ohne Azure-Linux-Pakete; eine Zählung direkt bei Microsoft stimmte exakt überein). Die Dringlichkeit heißt in der Vorabinfo „Vorabinfo, noch keine Patches“, die Empfehlung lautet, nur zu prüfen, ob die gemeldeten Lücken die eigenen Systeme betreffen. Der Umfang wird nicht mit den Vormonaten verglichen, weil der Monat unvollständig ist. Maßgeblich ist die Uhrzeit des Abrufs, nicht die Zeitangabe im Monatsdokument (die ist nur tagesgenau).
- **Prüfung zur Veröffentlichung:** Am Patch Day stößt ein eigener Lauf (`patchday.yml`) von 17 bis 21 Uhr UTC alle 15 Minuten einen Datenlauf an, damit die Meldung kurz nach der Veröffentlichung rausgeht (GitHub kann Läufe verzögern).
- **Telegram:** Die Vorabmeldung sagt schon in der Überschrift, dass es noch keine Patches gibt, und kommt einmal. Nach der Veröffentlichung folgt die eigentliche Patch-Day-Meldung, ebenfalls einmal.
- **Review am Folgetag:** Am Tag nach dem Patch Day (mittags UTC, einmal) kommt eine Review-Meldung: aktueller Stand und was sich gegenüber der Patch-Day-Meldung geändert hat (Anzahl, kritisch, ausgenutzt, öffentlich bekannt, KEV, neu als ausgenutzt). Microsoft ändert Einträge gern noch am Folgetag.
- **Kein Nachtrag:** Lücken, die am Patch Day zur Vorabinfo dazukommen, zählen nicht als „nachträglich ergänzt“.
- Der Baustein „Microsoft, ausgenutzt im letzten Patch Day“ rechnet unverändert mit dem jeweils letzten Monatsdokument, auch vor dem Patch Day. Schwellen, Stufen und die Rechenregel des Pegels ändern sich nicht.

## Nachtrag: Stufengrenzen bestätigt, Hinweis auf die Meldungsmenge (10.12.2026)

Die Stufengrenzen 35/50/64/80 waren bis zur Prüfung nach zwei Wochen Live-Betrieb vorläufig. Geprüft am 10.12.2026, sie bleiben **unverändert** und gelten jetzt als fest (`config/radar_stufen.json`, Status `fest`). Das Modell bleibt 1.0, der Pegel ändert sich dadurch nicht.

- **Befund:** Live lag der Pegel an 15 von 16 Tagen in „hoch“, rückgerechnet war das nur an rund 9 % der Tage seit 2023 so. Ursache ist kein Rechenfehler: Seit Mitte 2026 melden Hersteller und Behörden ein Vielfaches an Lücken (Microsoft: Dezember 2025 72, Dezember 2026 1.329). Die Bausteine, die Meldungen zählen, liegen deshalb seit dem zweiten Halbjahr 2026 im Mittel über ihren Schwellen (CERT-Bund 2,04, EU-KEV 1,49, NCSC-NL 1,37, KEV-Menge 1,32, Ransomware 1,24; 2024 jeweils 0,5 bis 0,9). DShield, der einzige Baustein mit gemessenem Angriffsverkehr, liegt unverändert um 1,0.
- **Entscheidung:** Die Grenzen sind aus drei Jahren Historie abgeleitet. Sie nachträglich anzuheben, damit der Pegel ruhiger aussieht, wäre Kosmetik. Der Pegel bildet die gestiegene Menge ab; die Seite sagt das unter dem Pegel in einem Satz.
- **Für die Halbjahresprüfung (bis 25.05.2027):** ob zählende Bausteine künftig im Verhältnis zur Meldungsmenge gerechnet werden (das wäre Modell 1.1) und wie stark SANS Infocon zählt (die Ausschläge je Farbe sind gesetzt, nicht aus Daten abgeleitet; Gelb seit 09.12.2026 bringt rund 4 Punkte).

## Nachtrag: Ruhiger Ereignis-Feed (10.12.2026)
Reine Anzeige, ohne Einfluss auf Modell, Schwellen oder Stufen. Neben dem vollen Feed (`/feed.xml`: jeder neue KEV-Eintrag, kritische CERT-Bund-Warnungen, Microsoft Patch Day, Monatsberichte) gibt es `/alarm.xml` mit nur zwei Arten von Einträgen: neue KEV-Einträge mit bekannter Ransomware-Nutzung (dieselbe Auswahl wie die Sofort-Meldung bei Telegram) und neue Monatsberichte. Beide Feeds entstehen aus denselben Einträgen mit denselben Kennungen, der ruhige ist eine Teilmenge. **Nicht enthalten:** der Wechsel der Stufe des Dreier-Pegels, weil die Stufe des Vortags nicht gespeichert wird; er kommt nur über Telegram. Kein Konto, keine Adressen, kein Tracking. Das Menü `/abo` zeigt den Feed mit Kopierknopf und nennt Feed-Dienste, die aus einem Feed auf Wunsch E-Mails machen (Beispiele, keine Empfehlung); Cyberlage verschickt und speichert dafür nichts.

## Nachtrag: Wochenkerzen zeigen den vollen Pegel, wo es ihn gibt (10.12.2026)
Reine Anzeige, ohne Einfluss auf Modell, Schwellen oder Stufen. Der Kerzenchart im Rückblick nutzt zwei Quellen und trennt sie sichtbar. (1) **Farbig:** Wochen, in denen alle sieben Tage der volle Dreier-Pegel mit allen zehn Bausteinen live gespeichert ist (seit 25.11.2026). Farbe = Stufe, in der die Woche schloss. (2) **Grau:** alle Wochen davor, aus der rückgerechneten Reihe der Bausteine mit Archiv (ohne BSI Cyber Index und SANS Infocon, für die es vor dem 25.11.2026 keine Daten gibt; nichts wird geschätzt). Zwischen beiden steht eine gestrichelte Linie; die Eröffnung der ersten farbigen Kerze ist ihr eigener erster Tageswert, nicht der Schluss der grauen Vorwoche (andere Skala). Die Legende nennt den mittleren Abstand beider Reihen an den gemeinsamen Tagen (heute 7 Punkte), damit der Sprung an der Linie nicht als Lage gelesen wird. Mit jeder Woche kommt eine farbige Kerze dazu. Die gleitenden Linien (50 und 200 Tage) bleiben auf der grauen Reihe berechnet.

## Nachtrag: Kerzenchart mit zwei Ansichten (10.12.2026)
Reine Anzeige, ohne Einfluss auf Modell, Schwellen oder Stufen. Ersetzt den Nachtrag „Wochenkerzen zeigen den vollen Pegel, wo es ihn gibt“. Der Chart hat zwei Ansichten mit Umschalter. (1) **Seit 25.11.2026 (Standard):** der volle Dreier-Pegel mit allen zehn Bausteinen als Tageskerzen (Eröffnung = Vortagswert, Schluss = Tageswert), Farbe = Stufe des Tages. Er wird erst seit dem 25.11.2026 gespeichert: für BSI Cyber Index (Jahreswert von Hand) und SANS Infocon (Schnittstelle liefert nur den heutigen Stand) gibt es keine frühere Historie, und es wird nichts geschätzt. Jeden Tag kommt eine Kerze dazu. (2) **1 Jahr:** graue Wochenkerzen der rückgerechneten Reihe aus den Bausteinen mit Archiv (acht von zehn, ohne BSI und SANS), auf eigener Skala, ohne Stufenfarben, ausdrücklich als Trend beschriftet; die Legende nennt den heutigen Wert der Reihe neben dem Pegel. Die gleitenden Linien (50 und 200 Tage) gehören zur Jahresansicht.

## Angreifersicht (/angreifersicht, seit 11.12.2026)

**Zweck.** Die Angreifersicht zeigt Verteidigern, wie schnell, wo und womit Angreifer vorgehen („so denkt der Gegner“), und sagt zu jeder Zahl, was daraus für die Verteidigung folgt. Sie nennt keine Gruppen, gibt keine Anleitung und verlinkt keine Exploits. Sie ist **kein Teil des Dreier-Pegels**: Ihre Zahlen stammen größtenteils aus demselben Katalog wie KEV-Menge und Tempo bis KEV und würden sonst doppelt zählen. Umgesetzt in `pipeline/angreifersicht.py`, Einstellungen in `config/angreifersicht.json` (Version 1.0).

**Grundgesamtheit.** Alle KEV-Einträge, die in den letzten 365 Tagen bis einschließlich Stand aufgenommen wurden; Vergleich mit demselben Fenster ein Jahr früher. Liegen für eine Kennzahl weniger als 50 Einträge mit den nötigen Angaben vor, steht dort „noch keine Aussage“. Fehlt einem Eintrag eine Angabe, zählt er für diese Kennzahl nicht mit; geschätzt wird nichts.

**Kennzahlen.**
1. **Vorsprung:** Anteil der Einträge mit KEV-Aufnahme am oder vor dem Tag der CVE-Veröffentlichung (Tage = Aufnahme minus Veröffentlichung ≤ 0, Datum der CVE-Liste wie im Radar). Dazu die Verteilung: Tag 0, 1 Tag, 2–7, 8–30 Tage, später. Zwei Verzerrungen wirken gegeneinander: Das KEV-Datum liegt nach dem ersten belegten Angriff (der Anteil wäre sonst höher), ein Hersteller-Hinweis kann aber vor dem CVE-Eintrag erscheinen (dann zählt eine Lücke als Tag 0, obwohl sie schon bekannt war). Der Wert ist deshalb weder Unter- noch Obergrenze und wird ohne „mind.“ angezeigt (geändert am 11.12.2026 nach Prüfung).
2. **Massentauglich:** Anteil mit CISA-SSVC `Automatable = yes` (laut SSVC-Definition: Schritte 1 bis 4 der Angriffskette, also Aufklärung, Bewaffnung, Zustellung und Ausnutzung, lassen sich zuverlässig automatisieren; `total` heißt volle Kontrolle über die betroffene Software oder Offenlegung aller Daten des Systems) (Quelle: CISA Vulnrichment, CC0), dazu Anteil mit `Automatable = yes` und `Technical Impact = total`. Je CVE zählt die erste erfasste Einschätzung (`data/angreifersicht/ssvc.json`, wird nicht überschrieben). Für Einträge vor dem 11.12.2026 wurde die Einschätzung an diesem Tag einmalig nacherfasst; der Vorjahresvergleich beruht deshalb auf Einschätzungen von heute.
3. **Einfallstor:** Verteilung auf die Bereiche (`config/bereiche.json`, Regeln siehe Abschnitt Bereiche); Zahl ist der Anteil der Bereiche Netzwerk/Randgeräte und Fernwartung.
4. **Art der Schwäche:** CWE-Angaben der CISA im KEV in sieben Klassen (`config/angreifersicht.json`). Ein Eintrag zählt in der ersten Klasse, zu der eine seiner CWE-Kennungen gehört (Reihenfolge der CISA); passt keine, unter „Sonstige oder zu allgemein“; ohne CWE wird er gesondert gezählt und fällt aus den Anteilen. Zahl ist der Anteil der häufigsten Klasse (ohne „Sonstige“). Der Satz „Was du tust“ ist je Klasse fest.
5. **Altlasten:** Anteil der Einträge, deren CVE bei Aufnahme älter als 730 Tage war; dazu älter als 365 Tage.
6. **Wiederkehrende Ziele:** Anteil der Einträge, deren Hersteller und Produkt (Schreibweise des KEV) in den 730 Tagen vor der Aufnahme schon einen KEV-Eintrag hatte; dazu derselbe Anteil nur nach Hersteller.
Außerdem steht der Anteil mit bekannter Ransomware-Nutzung (KEV-Kennzeichen) als Zahl darunter.

**Grenzen.** Der KEV ist eine Auswahl der CISA, keine Vollerhebung; Lücken in Web-Baukästen wie WordPress fehlen fast ganz. SSVC-Werte sind Einschätzungen und können sich ändern. CWE-Angaben sind oft grob. Die Bereiche sind Namenszuordnung. Es gibt keine Zahlen je Land. Die Sätze „So denkt der Gegner“ und „Was du tust“ sind feste Vorlagen; nur die Zahlen darin wechseln.

## Nachtrag: Apple-Updates in der Patch-Reihenfolge (16.12.2026)

**Seit 29.12.2026 außer Kraft:** Apple wird nur noch verlinkt, weil die Nutzungsbedingungen den automatischen Abruf untersagen. Angegriffene Apple-Lücken aus dem CISA-KEV bleiben sichtbar.

**Warum.** Apples Übersicht (support.apple.com/100100) nennt nur Name und Datum, keine CVEs und keine Ausnutzung. Apple-Updates konnten deshalb nie in „Diese Woche zuerst“ (und damit nicht in die App) gelangen, auch wenn Apple selbst von Angriffen berichtet.

**Was gilt.**
- Für jede Apple-Meldung der letzten 30 Tage mit Detailseite (höchstens 25 je Lauf) werden die dort genannten CVE-Kennungen gelesen. Als „vom Hersteller als ausgenutzt gemeldet“ zählt eine CVE, wenn im selben Eintrag (von „Impact:“ bis zum nächsten „Impact:“) steht, die Lücke sei ausgenutzt worden oder könnte ausgenutzt worden sein („may have been exploited“). Der Abschnitt „Additional recognition“ zählt nicht. Keine Texte, nur Kennungen.
- Stufen wie für alle: 1, wenn eine dieser CVEs im CISA-KEV steht; sonst 2, wenn Apple sie als ausgenutzt meldet. Zeitfenster 14 Tage wie bei den übrigen Herstellern.
- Apple veröffentlicht dieselben Fixes meist am selben Tag für mehrere Systeme. Alle Meldungen eines Tages bilden deshalb **einen** Eintrag, der die betroffenen Updates nennt (iOS, macOS, Safari …). Das Update ist der Fix: „Updates liegen vor“.
- Ist eine Detailseite nicht abrufbar, bleibt die Meldung ohne CVEs; geschätzt wird nichts.
- Support-Ende: zusätzlich Apple iOS und iPadOS aus endoflife.date.
- Kein Einfluss auf den Dreier-Pegel.

## Nachtrag: Nachkommastelle und Linie statt Kerzen (22.12.2026)

Reine Anzeige, Modell 1.0 bleibt: Bausteine, Schwellen, Gruppen, Deckel 2,0 und Stufengrenzen sind unverändert (festgelegt).

- **Nachkommastelle:** Die große Zahl, der Zeiger, der Vergleich mit gestern, der Kurztext darunter und der Verlauf zeigen den Pegel mit einer Nachkommastelle (deutsch mit Komma, englisch mit Punkt). Stufe, Logbuch, Berichte, Meldungen, Einbett-Grafik und die Felder `wert`, `delta`, `verlauf` in `app.json` bleiben ganzzahlig. Deshalb kann nahe einer Grenze die Zahl 63,7 mit der Stufe „hoch“ (ab gerundet 64) stehen.
- **Frühere Tage:** Die Nachkommastelle wurde einmalig aus den gespeicherten Tageswerten der Bausteine nachgetragen, nur wo sie gerundet genau den gespeicherten Pegel ergibt (26 von 28 Tagen). Am 28. und 29.11. weicht die Nachrechnung ab; dort bleibt die ganze Zahl. Kein gespeicherter Pegel wurde geändert.
- **Verlauf seit 25.11.:** Eine Linie mit Fläche und Endpunkt statt Tageskerzen. Der Pegel hat nur einen Wert je Tag, Kerzen zeigten deshalb an ruhigen Tagen nur Striche.

## Nachtrag: Frist der CISA in der Rangliste (23.12.2026)

Reine Anzeige. Steht eine Lücke aus „Diese Woche zuerst“ im CISA-KEV, zeigt der Eintrag die dort genannte Frist (Feld `dueDate`), bei mehreren Lücken die früheste. Die Reihenfolge, die Stufen und der Dreier-Pegel ändern sich dadurch nicht. Die Frist gilt für US-Bundesbehörden; für alle anderen ist sie ein Anhalt. Ohne Frist im Katalog steht keine da.

## Nachtrag: Abgleich mit der eigenen Produktliste und Lagezettel (23.12.2026)

Reine Anzeige, ohne Einfluss auf Modell, Schwellen, Stufen und Rangliste.

**Abgleich (`/abgleich/`).** Besucher fügen eine Produktliste ein, die Seite vergleicht sie im Browser mit `data/abgleich.json`. Die Liste wird nicht gesendet und nicht gespeichert.
- **Daten:** alle Einträge des CISA-KEV, zusammengefasst nach Hersteller und Produkt in der Schreibweise des KEV (Zahl der Einträge, neu in 30 Tagen, mit Ransomware-Kennzeichen, die drei neuesten CVEs), dazu der Platz einer dieser CVEs in „Diese Woche zuerst“ und die Support-Enden aus endoflife.date, soweit sie unter Lebenszyklen stehen.
- **Vergleich:** Groß- und Kleinschreibung, Akzente und Satzzeichen zählen nicht. Steht ein Hersteller aus dem KEV in der Zeile, werden nur seine Produkte verglichen. Ein Produkt passt, wenn alle kennzeichnenden Wörter seines Namens in der Zeile stehen; allgemeine Wörter wie „Server“ oder „Gateway“ reichen nie allein. Ohne Hersteller muss der Name am Zeilenanfang stehen oder eindeutig sein. Tabellenzeilen werden als Ganzes und Zelle für Zelle verglichen. Eine feste kurze Liste übersetzt gängige Namen (Chrome für „Chromium“, FortiGate für „FortiOS“, „WS2019“ für „Windows Server 2019“). Linux-Distributionen stehen nicht selbst im Katalog; bei ihnen zählen die Einträge zum Linux-Kern. Passt sonst nichts, wird höchstens ein Tippfehler je Wort (ab sechs Buchstaben) angenommen und offen genannt. „Gefunden als“ zeigt immer, was der Katalog nennt.
- **Ergebnis:** „im KEV“, „nur Hersteller“ (Hersteller im Katalog, dieses Produkt nicht) oder „nicht gefunden“. Bei „nur Hersteller“ stehen die Produkte, die der Katalog von ihm nennt. Einträge ohne einzelnes Produkt („Multiple Products“) stehen gesondert dabei.
- **Grenzen:** Versionen werden mit dem KEV nicht verglichen, weil er keine nennt. „Nicht gefunden“ ist keine Entwarnung; das steht auch direkt über den Ergebnissen. Ein Support-Ende erscheint nur, wenn die Version in der Zeile steht, oder wenn von einem Windows alle normalen Versionen ausgelaufen sind; fehlt das Datum, wird das gesagt. Verglichen werden bis zu 2.000 verschiedene Zeilen; sind es mehr, steht die Zahl der übrigen dabei.

**Lagezettel (`/lagezettel/`).** Eine Seite A4 aus denselben Daten wie die Startseite: Pegel mit Verlauf, Fazit, die ersten Plätze der Rangliste, nächste Termine und die KEV-Zahlen. Keine eigene Rechnung. Der Stand steht auf dem Blatt; ein gedrucktes Blatt veraltet.

## Nachtrag: Prüfung der Methode und Wortlaut (28.12.2026)

Modell 1.0 bleibt: Bausteine, Schwellen, Gruppen, Deckel, Stufengrenzen und alle gespeicherten Werte sind unverändert.

- **28. und 29.11.2026.** Die Nachrechnung aus den gespeicherten Ausschlägen ergibt 65 und 64, gespeichert sind 66 und 65. Am Tag selbst wurden 65 und 64 gespeichert. Am 30.11.2026 kamen im EU-KEV-Archiv Einträge mit früherem „ausgenutzt seit“ hinzu (für den 28.11. stieg die Zählung von 46 auf 51, für den 29.11. von 44 auf 49), und der damalige Programmcode rechnete abgelaufene Tage neu. Seit dem 07.12.2026 sind abgelaufene Tage endgültig. Die gespeicherten Werte bleiben als dokumentierte Ausnahme stehen; beide liegen in derselben Stufe wie die Nachrechnung.
- **Texte.** Berichtigt: die Beschreibung des Rechenwegs (keine Gleichgewichtung aller Signale), die Radar-Grafik, die Herkunft der Schwellen (BSI und SANS sind gesetzte Marken), die Zulassung von Quellen mit Lizenzstatus „gelb“, der Hinweis zum Programmcode und der Satz zur Stufe „außergewöhnlich“, der etwas über die KEV-Menge behauptete.
- **Anzeige.** Die Liste EU-KEV las nur die erste Seite der EUVD und zeigte dadurch weniger Einträge, als im Pegel zählen; sie liest jetzt alle Seiten. Beim CERT-Bund steht jetzt dabei, dass die Liste auch aktualisierte Meldungen zählt, der Pegel nur neu erschienene.
