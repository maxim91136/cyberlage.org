# CLAUDE.md – Cyberlage

Dieses Repo ist öffentlich. Keine Schlüssel oder Zugangsdaten hier ablegen.

## Vor der Arbeit

`git fetch` und auf den neuesten Stand von `main` gehen.

## Technik

- Tests: `python -m unittest discover -s tests`. Dazu der Klicktest (`python tests/klicktest.py --bericht`, einmal vorher `npm ci --prefix werkzeuge --ignore-scripts`) und der Bildvergleich (`python tests/bildvergleich.py`).
- Vor dem Push den neuesten Stand holen; der Datenlauf schreibt ins selbe Repo.
