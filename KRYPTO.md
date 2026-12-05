# Krypto-Inventar

Stand: 05.12.2026. Eigene Kryptografie gibt es nur in zwei Stellen (SHA-256 als Prüfsumme). Alles Übrige ist Transportverschlüsselung (TLS) und Dienste von Dritten. Keine Schlüssel, Tokens oder Kennungen stehen in diesem Repo; Zugangsdaten liegen nur als GitHub Secrets.

| Stelle (Datei oder Dienst) | Verfahren | Zweck | quantenfest? | Plan bis 2030 |
|---|---|---|---|---|
| `pipeline/modell.py` (`pruefsumme`) | SHA-256 | Prüfsumme der Regeldateien des Pegels, damit Änderungen nur mit RULES.md-Eintrag möglich sind (Test) | ja (256 Bit) | keiner nötig |
| `tests/bildvergleich.py` | SHA-256 | Fingerabdruck der Schriftliste, ohne Sicherheitszweck | ja (256 Bit) | keiner nötig |
| Auslieferung über Cloudflare (cyberlage.org, HTTPS, HSTS in `site/_headers`) | TLS; Schlüsselaustausch und Zertifikat liegen beim Anbieter | Transport zu den Besuchern | hängt vom Anbieter ab (Zertifikate und klassischer Schlüsselaustausch sind nicht quantenfest) | Anbieter-Stand zur Post-Quanten-Umstellung beobachten, nichts Eigenes zu ändern |
| Abrufe der Pipeline (`pipeline/fetch_*.py`, `urllib`) bei CISA, ENISA, BSI, Microsoft usw. | HTTPS/TLS (Python-Standardbibliothek) | Quellen abrufen | hängt von den Quellen und der Python-/OpenSSL-Version ab | Python und Runner aktuell halten |
| Telegram Bot API (`pipeline/notify.py`, Workflows `daten.yml`, `wache.yml`) | HTTPS/TLS; Bot-Token als Bearer-Geheimnis | Meldungen senden | hängt vom Anbieter ab (Transport nicht quantenfest, der Token selbst ist ein Zufallswert) | Anbieter beobachten |
| GitHub Secrets und `github.token` (Workflows) | Anbieter-intern (TLS, Verschlüsselung ruhender Daten durch GitHub) | Zugangsdaten für Telegram und Repo-Zugriff im Datenlauf | hängt vom Anbieter ab | Anbieter beobachten |
| GitHub (Repo, Actions, Git-Zugriff per HTTPS) | TLS; Git-Objekt-Kennungen | Hosting, Datenlauf | hängt vom Anbieter ab | Anbieter beobachten |
| `.github/workflows/dl360.yml` (Siegel-Abruf von dreierlabs.com) | HTTPS/TLS (curl) | Siegelbild abgleichen | hängt vom Anbieter ab | keiner nötig |
| Browser-Seite (`site/*.js`) | keine eigene Kryptografie (kein WebCrypto) | – | – | – |

## Sofort zu beheben

Nichts. MD5, SHA-1, DES oder RC4 kommen im Code nicht für Sicherheitszwecke vor (Suche über `pipeline/`, `tests/`, `site/`, `.github/`).

## Bewertung

Die beiden eigenen Verfahren (SHA-256) gelten als quantenfest genug. Nicht quantenfest sind nur die TLS-Verbindungen, deren Schlüsselaustausch und Zertifikate bei Cloudflare, GitHub, Telegram und den Quellen liegen. Das Projekt hat keine eigenen Signaturen, Tokens (JWT/OIDC) oder Schlüsselpaare.
