# Stand des PV-Beschlussregisters (01.12.2026)

Diese Datei wird nach jedem Lauf automatisch erzeugt (`stand_bericht.py`). Konzept und Ablauf stehen in `KONZEPT.md`, der Verlauf in `daten/verlauf.csv`, das Protokoll in `daten/ereignisse.csv`.

## Kennzahlen

- **Projekte:** 3574 (+288 seit 2026-11-30)
- **davon mit Aufstellungsbeschluss:** 1521 (+111 seit 2026-11-30)
- **Phase noch unklar:** 1029 Projekte (+88 seit 2026-11-30); 1309 Beschlüsse mit unklarem Typ (+15 seit 2026-11-30)
- **Beschlüsse insgesamt:** 6113 (+347 seit 2026-11-30)
- **Quellen nach Art:** homepage 10165, amtsblatt 4582, sessionnet 630, auto 519, oparl 162, html 28, ihk 19, portal 10, bremen 1
- **Quellen:** 16116 angebunden, davon 15174 schon abgefragt, 6974 in den letzten 2 Tagen; letzter Abruf 2026-12-01
- **Gemeinden:** 11494 bekannt, 11471 geprüft (1651 mit RIS, 9237 ohne erkanntes RIS, 320 ohne Homepage, 263 gesperrt), 23 noch nie geprüft

## Trefferquote gegenüber der Erwartung (MaStR)

Erwartung: 2339 Gemeinden mit Freiflächen-PV ab 1 MW, im MaStR seit 2021 registriert (mindestens 2827 Parks). Wo ein Park gebaut oder geplant wird, gab es meist einen Bebauungsplan und damit einen Aufstellungsbeschluss. Das ist eine Näherung, kein Soll.

| Maß | Wert | Bedeutung |
|---|---|---|
| Gesamt-Trefferquote | 622 von 2339 = 26.6 % | Gemeinden mit MaStR-Freiflächenpark, für die das Register ein Projekt hat |
| Erreichbarkeit | 916 von 2339 = 39.2 % | Gemeinden, deren RIS angebunden ist (Treffer oder nicht) |
| Trefferquote bei erreichbarer Quelle | 622 von 916 = 67.9 % | Wo wir suchen können: wie oft finden wir etwas? |
| Register-Gemeinden außerhalb der MaStR-Liste | 1007 von 1629 | Gemeinden mit Projekt im Register, aber ohne MaStR-Freiflächenpark ab 1 MW: Frühphase, noch nicht registriert (der eigentliche Mehrwert) oder Namensabgleich |

Gesamt = Erreichbarkeit × Trefferquote bei Quelle (39.2 % × 67.9 %). Der Verlust liegt also vor allem bei der Erreichbarkeit, nicht beim Filter.

**Grobe Hochrechnung:** Wären alle 2339 Gemeinden erreichbar und die Trefferquote bliebe bei 67.9 %, ergäbe das etwa 1588 Gemeinden mit Projekt (heute 622). Die Quote ist vermutlich zu niedrig angesetzt: Aufstellungsbeschlüsse vor 2022 sind nicht erfasst, und privilegierte Anlagen haben keinen Beschluss. Andererseits sind Projekte, die noch nicht im MaStR stehen (genau die Frühphase), in der Erwartung gar nicht enthalten. Die wahre Zahl liegt also eher darüber.

Je Bundesland (MaStR-Gemeinden):

| Land | MaStR-Gemeinden | im Register | Quelle ohne Treffer | kein RIS | ungeprüft | sonstige | Treffer | erreichbar |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Baden-Württemberg | 236 | 98 | 18 | 112 | 1 | 7 | 41.5 % | 49.2 % |
| Bayern | 830 | 225 | 88 | 491 | 5 | 21 | 27.1 % | 37.7 % |
| Berlin | 1 | 0 | 1 | 0 | 0 | 0 | 0.0 % | 100.0 % |
| Brandenburg | 132 | 47 | 6 | 77 | 0 | 2 | 35.6 % | 40.2 % |
| Hamburg | 1 | 0 | 1 | 0 | 0 | 0 | 0.0 % | 100.0 % |
| Hessen | 96 | 28 | 10 | 57 | 0 | 1 | 29.2 % | 39.6 % |
| Mecklenburg-Vorpommern | 147 | 29 | 13 | 104 | 0 | 1 | 19.7 % | 28.6 % |
| Niedersachsen | 152 | 43 | 26 | 72 | 0 | 11 | 28.3 % | 45.4 % |
| Nordrhein-Westfalen | 140 | 25 | 67 | 44 | 0 | 4 | 17.9 % | 65.7 % |
| Rheinland-Pfalz | 173 | 41 | 22 | 110 | 0 | 0 | 23.7 % | 36.4 % |
| Saarland | 24 | 4 | 5 | 13 | 0 | 2 | 16.7 % | 37.5 % |
| Sachsen | 89 | 21 | 9 | 59 | 0 | 0 | 23.6 % | 33.7 % |
| Sachsen-Anhalt | 97 | 19 | 7 | 71 | 0 | 0 | 19.6 % | 26.8 % |
| Schleswig-Holstein | 142 | 21 | 13 | 94 | 0 | 14 | 14.8 % | 23.9 % |
| Thüringen | 79 | 21 | 8 | 49 | 0 | 1 | 26.6 % | 36.7 % |

## Je Bundesland

| Land | Quellen | Gemeinden | RIS | kein RIS | ungeprüft | Projekte | mit Aufst.-Beschl. | Frühphase | Auslegung/Abwägung | Satzung | Unklar |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Baden-Württemberg | 1994 | 1101 | 179 | 894 | 5 | 541 | 231 | 211 | 125 | 60 | 145 |
| Bayern | 3492 | 2205 | 285 | 1723 | 9 | 935 | 421 | 433 | 141 | 88 | 273 |
| Berlin | 14 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Brandenburg | 622 | 419 | 35 | 367 | 0 | 247 | 97 | 82 | 72 | 28 | 65 |
| Bremen | 6 | 2 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Hamburg | 9 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Hessen | 1216 | 432 | 66 | 356 | 0 | 134 | 62 | 59 | 32 | 11 | 32 |
| Mecklenburg-Vorpommern | 888 | 814 | 91 | 688 | 0 | 138 | 77 | 77 | 31 | 16 | 14 |
| Niedersachsen | 1365 | 1039 | 188 | 733 | 0 | 415 | 201 | 194 | 56 | 44 | 121 |
| Nordrhein-Westfalen | 640 | 396 | 186 | 192 | 0 | 199 | 81 | 73 | 38 | 26 | 62 |
| Rheinland-Pfalz | 2365 | 2307 | 415 | 1869 | 5 | 510 | 175 | 178 | 86 | 47 | 199 |
| Saarland | 95 | 53 | 8 | 32 | 0 | 9 | 2 | 5 | 2 | 1 | 1 |
| Sachsen | 762 | 468 | 22 | 434 | 0 | 113 | 34 | 36 | 37 | 10 | 30 |
| Sachsen-Anhalt | 310 | 227 | 38 | 185 | 0 | 105 | 53 | 42 | 20 | 17 | 26 |
| Schleswig-Holstein | 1287 | 1121 | 101 | 917 | 3 | 111 | 37 | 40 | 36 | 6 | 29 |
| Thüringen | 1051 | 908 | 33 | 847 | 1 | 117 | 50 | 51 | 27 | 7 | 32 |
| **Gesamt** | **16116** | **11494** | **1651** | **9237** | **23** | **3574** | **1521** | **1481** | **703** | **361** | **1029** |

## Was zuletzt passiert ist

- 2026-12-01 · neues Projekt · Fockendorf (Thüringen): Pleißenaue (Phase: Unklar)
- 2026-12-01 · neues Projekt · Bad Frankenhausen/Kyffhäuser (Thüringen): Bad Frankenhausen/Kyffhäuser (Phase: Unklar)
- 2026-12-01 · neues Projekt · Sömmerda (Thüringen): Photovoltaik-Freifl ächenan-
lage Frohndorf (Phase: Frühphase)
- 2026-12-01 · neues Projekt · Kölleda (Thüringen): PV An der Eisenbahn + Batteriespeicher (Phase: Frühphase)
- 2026-12-01 · neues Projekt · Föritz (Thüringen): RaiBa Bürgersolarpark Mitwitz (Phase: Frühphase)
- 2026-12-01 · neues Projekt · Judenbach (Thüringen): Neuerrichtung Kinderspielplatz Heu-
bisch am Standort Vorstadt (Phase: Unklar)
- 2026-12-01 · neues Projekt · Leinefelde-Worbis (Thüringen): Sachlichen Teilplans Energie (Phase: Unklar)
- 2026-12-01 · neues Projekt · Henneberg (Thüringen): Sondergebiet für die Nutzung von Solarenergie (Photovoltaik) (Phase: Auslegung/Abwägung)
- 2026-12-01 · neues Projekt · Lehesten (Thüringen): Lehesten (Phase: Unklar)
- 2026-12-01 · neues Projekt · Föritz (Thüringen): Solarpark mit Energiespeicher Liebau (Phase: Frühphase)
- 2026-12-01 · neues Projekt · Brunnhartshausen (Thüringen): Photovoltaik-Freiflächenanlage (Phase: Auslegung/Abwägung)
- 2026-12-01 · neues Projekt · Henneberg (Thüringen): Einfacher Bebauungsplan Nr. 43
Defertshäuser Weg, Stadt Meiningen (Phase: Frühphase)
- 2026-12-01 · neues Projekt · Kölleda (Thüringen): Bahnhofsviertel (Phase: Unklar)
- 2026-12-01 · neues Projekt · Weida (Thüringen): PV-FFA Schüptitz – Ortsrand Süd (Phase: Auslegung/Abwägung)
- 2026-12-01 · neues Projekt · Günthersleben-Wechmar (Thüringen): Karl-Marx-Straße (Phase: Unklar)
- 2026-12-01 · neues Projekt · Hohenfelden (Thüringen): Hohenfelden (Phase: Unklar)
- 2026-12-01 · neues Projekt · Schleusegrund (Thüringen): Installation einer 
PV-Anlage mit Stromspeicher am Terrassenbad Schönbrunn (Phase: Unklar)
- 2026-12-01 · neues Projekt · Meiningen (Thüringen): Sondergebiet für die Nutzung von Solarenergie (Photovoltaik) (Phase: Auslegung/Abwägung)
- 2026-12-01 · neues Projekt · Ködderitzsch (Thüringen): Sicherheit Aller (Phase: Unklar)
- 2026-12-01 · neues Projekt · Sonnenstein (Thüringen): Auf dem Scherenberg (Phase: Auslegung/Abwägung)
- 2026-12-01 · neues Projekt · Weida (Thüringen): Windenergie und Sicherung des Kulturerbes (Phase: Unklar)
- 2026-12-01 · neues Projekt · Probstzella (Thüringen): Erweiterung und Instandsetzung 
Feuerwehrgerätehaus Lehesten - Los 6 Stahlbau und Tore (Phase: Unklar)
- 2026-12-01 · neues Projekt · Gräfenthal (Thüringen): Solarpark Gräfenthal Deponie (Phase: Frühphase)
- 2026-12-01 · neues Projekt · Diedorf (Thüringen): Teilsanierung 
des ehem. Bahnhofsgebäudes in Dermbach (Phase: Auslegung/Abwägung)
- 2026-12-01 · neues Projekt · Kölleda (Thüringen): geerntet (Phase: Unklar)
- 2026-12-01 · neues Projekt · Ponitz (Thüringen): Potenzialanalyse für 
Freiflächen-Photovoltaikanlagen (Phase: Auslegung/Abwägung)
- 2026-12-01 · neues Projekt · Kleinneuhausen (Thüringen): Bürgersolarpark Kleinneuhausen (Phase: Frühphase)
- 2026-12-01 · neues Projekt · Sonnenstein (Thüringen): Eichsfelder Kessel (Phase: Auslegung/Abwägung)
- 2026-12-01 · neues Projekt · Rastenberg (Thüringen): Meiselblick (Phase: Unklar)
- 2026-12-01 · neues Projekt · Ködderitzsch (Thüringen): Am Bach (Phase: Unklar)

## Verlauf

| Datum | Projekte | mit Aufst.-Beschl. | Unklar | Beschlüsse | Quellen abgefragt | Gemeinden geprüft | MaStR im Register |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2026-12-01 | 3574 | 1521 | 1029 | 6113 | 15174 | 11471 | 622 |
| 2026-11-30 | 3286 | 1410 | 941 | 5766 | 14722 | 11471 | 558 |
| 2026-11-29 | 3267 | 1354 | 1028 | 5914 | 14037 | 11471 | 558 |
| 2026-11-28 | 2646 | 1165 | 803 | 4471 | 10349 | 11470 | 443 |
| 2026-11-27 | 2499 | 1100 | 770 | 4211 | 9983 | 11470 | 418 |
| 2026-11-26 | 1506 | 625 | 504 | 2549 | 5880 | 9552 | 244 |
| 2026-11-25 | 375 | 147 | 133 | 738 | 114 | 6480 | 46 |

## Offene Hebel (Zahlen von heute)

- 294 MaStR-Gemeinden haben ein angebundenes RIS, aber keinen Treffer: Filter, Zeitraum (ab 2022) und Adapter prüfen.
- 1353 MaStR-Gemeinden ohne erkanntes RIS: Homepage-Crawler (`quellen_homepage.csv`) und Amt-Zuordnung.
- 6 MaStR-Gemeinden noch nie geprüft: Quellensuche läuft täglich weiter.
- 23 Gemeinden insgesamt noch nie geprüft.
- 1029 Projekte mit unklarer Phase: Schritt „Phase nachklären“ (Detailseiten/PDFs).
