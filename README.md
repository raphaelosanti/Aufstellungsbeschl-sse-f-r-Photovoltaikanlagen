# PV-Beschlussregister

Hallo und willkommen. Dieses Projekt sammelt automatisch, wo in Deutschland Gemeinden Bebauungspläne für Photovoltaik-Freiflächenanlagen aufstellen. Es liest dafür die öffentlichen Ratsinformationssysteme, Amtsblätter und Homepages von mehreren tausend Gemeinden und macht daraus eine Excel-Tabelle und eine Karte.

Ich versuche hier zu erklären, wie alles zusammenhängt. Es ist ein ziemliches Paket geworden, deshalb ist die Reihenfolge wichtig: erst das Ziel, dann der aktuelle Stand, dann die Ordner.

## Was kommt am Ende heraus?

- **Eine Excel-Datei** mit den Tabellen *Projekte*, *Beschluesse*, *Quellen* und *Legende*.
- **Zwei GeoJSON-Dateien** für die Karte: alle Projekte und nur die mit Aufstellungsbeschluss.
- **[STAND.md](STAND.md)**, die Seite, die du zuerst aufmachen solltest.

Alles liegt in `register/ausgabe/` und wird jeden Tag aktualisiert.

## Wie weit ist das Projekt? Siehe STAND.md

[STAND.md](STAND.md) wird nach jedem Lauf automatisch neu geschrieben. Dort steht, wie viele Projekte und Beschlüsse gefunden wurden, was seit dem letzten Lauf neu ist, wie gut die einzelnen Bundesländer abgedeckt sind und wo noch Lücken sind (verglichen mit dem Marktstammdatenregister). Wenn du wissen willst, ob das Ganze funktioniert, schau dort nach. Diese Datei sollte nicht von Hand bearbeitet werden.

## Wie funktioniert das?

Drei GitHub-Actions erledigen alles. Sie laufen von selbst, du kannst sie aber auch unter *Actions → Workflow wählen → Run workflow* von Hand starten.

| Action | Wozu | Wann |
|---|---|---|
| **PV-Beschlussregister** | Sammelt die Beschlüsse in allen 16 Bundesländern, führt sie zusammen und erzeugt Excel, Karte und `STAND.md` | täglich 06:43 |
| **Quellen pflegen** | Findet neue Quellen (Ratsinformationssysteme, Amtsblätter, Landkreise, Ämter) und hält die Quellenlisten aktuell. Im Feld *schritt* wählst du, welcher Teil läuft | täglich nachts, montags zusätzlich |
| **Auswertung** | Vergleicht mit dem Marktstammdatenregister (wo steht eine Anlage, aber kein Beschluss im Register?) und klärt unklare Beschlusstypen mit Gemini | monatlich am 1. |

Bei jedem Lauf werden die Ergebnisse direkt ins Repository committet. Dadurch sieht man im Verlauf der Commits, was wann passiert ist.

## Was liegt wo?

Alles außer dieser README, `STAND.md` und `.github/` liegt im Ordner `register/`.

- **`.github/workflows/`**: die drei Actions. GitHub verlangt, dass sie genau hier liegen.
- **`register/src/`**: die Skripte.
  - `pv_beschluesse.py` ist das Herzstück und sammelt die Beschlüsse.
  - `adapter.py` liest Quellen, die kein Standard-Ratsinformationssystem sind (Amtsblätter, Homepages, IHK-Listen, Portale).
  - `pv_hilfen.py` enthält Koordinaten, den gespeicherten Zustand und das Nachklären.
  - `quellen_entdecken.py` und `quellen_nachsuche.py` finden und pflegen die Quellenlisten. Sie haben Unterbefehle, `--help` zeigt sie.
  - `ausgabe.py` erzeugt GeoJSON und `STAND.md`.
  - `mastr_abgleich.py` und `phase_gemini.py` gehören zur Action „Auswertung“.
- **`register/quellen/`**: die Listen der abgefragten Quellen als CSV. Die Hauptliste ist `alle.csv`, die anderen sind nach Art der Quelle sortiert.
- **`register/daten/`**: das, was das Projekt gelernt hat. In `beschluesse/` liegt je Bundesland eine Datei mit allen gefundenen Beschlüssen, in `marken/` merkt es sich, bis wohin es schon gelesen hat. Dazu kommen Tabellen wie `gemeinden.csv`, der Verlauf und das Protokoll.
- **`register/ausgabe/`**: das fertige Ergebnis (Excel und GeoJSON).
- **`register/entdeckung/`**: Berichte der Quellensuche, zum Beispiel die Abdeckung je Bundesland und die Lücken gegenüber dem Marktstammdatenregister.
- **`register/archiv/`**: Altes, das nicht mehr läuft, aber zum Nachvollziehen bleibt (Diagnose-Sonden und das ursprüngliche Konzept). Mehr steht in der README dort.

## Einrichtung auf GitHub (einmalig)

1. Das Repository anlegen (am besten privat) und den kompletten Inhalt hochladen, auch den Ordner `.github`.
2. *Settings → Actions → General → Workflow permissions*: **Read and write permissions** auswählen, sonst können die Actions nichts committen.
3. *Settings → Secrets and variables → Actions*:
   - **Secret** `GEMINI_API_KEY` (optional): schaltet die Gemini-Auswertung ein. Ohne Schlüssel arbeitet das Skript mit festen Suchregeln.
   - **Variable** `PV_KONTAKT` (empfohlen): zum Beispiel eine E-Mail-Adresse. Sie wird bei Abrufen mitgeschickt, damit die Betreiber der Systeme wissen, wer anfragt.
4. Tab *Actions* → „PV-Beschlussregister“ → **Run workflow** für einen ersten Lauf.

## Quellen erweitern

Neue Ämter oder Gemeinden trägst du als Zeile in `register/quellen/alle.csv` ein (direkt auf GitHub über das Stift-Symbol):

| Spalte | Bedeutung |
|---|---|
| name | Amt, Gemeinde oder Stadt (Träger des Ratsinformationssystems) |
| landkreis | für Auswertungen nach Kreis |
| typ | `auto` (empfohlen), `oparl` (OParl-System-URL), `sessionnet` (Somacos SessionNet) oder `html` (URL der Vorlagenübersicht) |
| url | Adresse des Ratsinformationssystems |

Liefert eine Quelle keine Treffer, zeigt der Tab *Quellen* in der Excel den Grund.

## Lokal ausführen

Alle Befehle werden im Ordner `register/` ausgeführt:

```bash
cd register
pip install -r requirements.txt
python src/pv_beschluesse.py --land Brandenburg --seit 2022-01-01
# optional mit Gemini: GEMINI_API_KEY setzen und --llm gemini anhängen
```

## Gut zu wissen

- Die Skripte beachten die `robots.txt`, warten eine Sekunde pro Server und speichern heruntergeladene Seiten zwischen (`register/.cache_pv/`, bei GitHub automatisch zwischen den Läufen).
- Das Landesportal bauleitplanung.brandenburg.de verbietet automatisierten Zugriff und wird nicht abgefragt.
- Nicht jedes Ratsinformationssystem lässt sich gleich gut lesen. Die Ergebnisse lohnen eine Stichprobe.
- Das Datum ist das Datum der Vorlage, nicht immer das der Sitzung.
