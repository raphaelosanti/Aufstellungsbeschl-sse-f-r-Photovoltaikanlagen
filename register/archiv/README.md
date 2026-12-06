# Archiv: Diagnose-Sonden

Hier liegt, was für den laufenden Betrieb nicht mehr gebraucht wird, aber zum Nachvollziehen nützlich bleibt.

- `sonden/sonden.py`: die vier Diagnose-Sonden (`luecken`, `portale`, `rubin`, `xplan`) mit ihren Eingabelisten (`portale.csv`, `xplan_dienste.csv`).
- `workflows/sonden.yml`: der zugehörige GitHub-Workflow. Er liegt absichtlich nicht in `.github/workflows` und läuft deshalb nicht von selbst.
- `KONZEPT.md`: das ursprüngliche Konzept des Registers (Ablauf, Einschränkungen). Er beschreibt den Stand von November 2026 und ist nicht mehr gepflegt.
- `ergebnisse/`: frühere Berichte und Beispielseiten (`portale_proben`, `rubin_proben`, `*_bericht.md`, `luecken_sonde.*`). Neue Läufe schreiben ebenfalls hierher.

Eine Sonde von Hand starten (aus dem Ordner `register/`, die Importe liegen in `src/`):

```bash
PYTHONPATH=src python archiv/sonden/sonden.py xplan
```

Soll der Workflow wieder laufen, die Datei nach `.github/workflows/` kopieren.
