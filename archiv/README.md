# Archiv: Diagnose-Sonden

Hier liegt, was für den laufenden Betrieb nicht mehr gebraucht wird, aber zum Nachvollziehen nützlich bleibt.

- `sonden/`: die vier Diagnose-Skripte (`luecken_sonde`, `portale_sonde`, `rubin_sonde`, `xplan_sonde`) mit ihren Eingabelisten (`portale.csv`, `xplan_dienste.csv`).
- `workflows/`: die zugehörigen GitHub-Workflows. Sie liegen absichtlich nicht in `.github/workflows` und laufen deshalb nicht mehr automatisch.
- `ergebnisse/`: ihre früheren Berichte und Beispielseiten (`portale_proben`, `rubin_proben`, `*_bericht.md`, `luecken_sonde.*`).

Eine Sonde bei Bedarf von Hand starten (aus dem Hauptordner, die Importe liegen in `src/`):

```bash
PYTHONPATH=src python archiv/sonden/xplan_sonde.py
```

Soll ein Workflow wieder laufen, die Datei zurück nach `.github/workflows/` legen und den Skriptpfad auf `archiv/sonden/…` anpassen, plus `PYTHONPATH: src` als Umgebungsvariable setzen.
