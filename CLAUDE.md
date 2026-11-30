# CLAUDE.md – Cyberlage

Dieses Repo ist öffentlich. Keine Schlüssel, nichts Privates, keine internen Inhalte hier ablegen.

## Zu Sitzungsbeginn

- `git fetch` und auf den neuesten Stand von `main` gehen. Nur `main` zählt; alte Branches nicht als aktuellen Stand lesen.
- Die internen Arbeitsregeln dieses Projekts stehen im privaten Repo `maxim91136/dreierlabs` unter `post/projekte/cyberlage.md`. Vor jeder Änderung lesen; sie gelten zusätzlich.

## Projekt

- Regeln zuerst: Schwellen, Stufen und Bausteine nur zusammen mit einem Eintrag in `RULES.md` ändern.
- Lieber eine Lücke als eine Schätzung. Jeder Wert braucht Quelle und Stand.
- Nach Änderungen an der Seite: Tests laufen lassen (`python -m unittest discover -s tests`), dazu den Klicktest (`python tests/klicktest.py --bericht`; prüft auch die Barrierefreiheit, braucht dafür einmal `npm ci --prefix werkzeuge --ignore-scripts`), und Handy (390 px) wie Desktop ansehen, Deutsch und Englisch.
- Vor dem Push den neuesten Stand holen; der Datenlauf schreibt ins selbe Repo.
