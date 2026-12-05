# Stand des PV-Beschlussregisters (05.12.2026)

Diese Datei wird nach jedem Lauf automatisch erzeugt (`stand_bericht.py`). Konzept und Ablauf stehen in `KONZEPT.md`, der Verlauf in `daten/verlauf.csv`, das Protokoll in `daten/ereignisse.csv`.

## Kennzahlen

- **Projekte:** 3853 (+100 seit 2026-12-04)
- **davon mit Aufstellungsbeschluss:** 1627 (+40 seit 2026-12-04)
- **Phase noch unklar:** 1119 Projekte (+31 seit 2026-12-04); 1371 Beschlüsse mit unklarem Typ (+15 seit 2026-12-04)
- **Beschlüsse insgesamt:** 6460 (+102 seit 2026-12-04)
- **Quellen nach Art:** homepage 10165, amtsblatt 4736, sessionnet 630, auto 519, oparl 162, html 28, ihk 19, portal 10, bremen 1
- **Quellen:** 16270 angebunden, davon 15904 schon abgefragt, 6621 in den letzten 2 Tagen; letzter Abruf 2026-12-05
- **Gemeinden:** 11494 bekannt, 11471 geprüft (1651 mit RIS, 9237 ohne erkanntes RIS, 320 ohne Homepage, 263 gesperrt), 23 noch nie geprüft

## Trefferquote gegenüber der Erwartung (MaStR)

Erwartung: 2352 Gemeinden mit Freiflächen-PV ab 1 MW, im MaStR seit 2021 registriert (mindestens 2848 Parks). Wo ein Park gebaut oder geplant wird, gab es meist einen Bebauungsplan und damit einen Aufstellungsbeschluss. Das ist eine Näherung, kein Soll.

| Maß | Wert | Bedeutung |
|---|---|---|
| Gesamt-Trefferquote | 659 von 2352 = 28.0 % | Gemeinden mit MaStR-Freiflächenpark, für die das Register ein Projekt hat |
| Erreichbarkeit | 951 von 2352 = 40.4 % | Gemeinden, deren RIS angebunden ist (Treffer oder nicht) |
| Trefferquote bei erreichbarer Quelle | 659 von 951 = 69.3 % | Wo wir suchen können: wie oft finden wir etwas? |
| Register-Gemeinden außerhalb der MaStR-Liste | 1085 von 1744 | Gemeinden mit Projekt im Register, aber ohne MaStR-Freiflächenpark ab 1 MW: Frühphase, noch nicht registriert (der eigentliche Mehrwert) oder Namensabgleich |

Gesamt = Erreichbarkeit × Trefferquote bei Quelle (40.4 % × 69.3 %). Der Verlust liegt also vor allem bei der Erreichbarkeit, nicht beim Filter.

**Grobe Hochrechnung:** Wären alle 2352 Gemeinden erreichbar und die Trefferquote bliebe bei 69.3 %, ergäbe das etwa 1630 Gemeinden mit Projekt (heute 659). Die Quote ist vermutlich zu niedrig angesetzt: Aufstellungsbeschlüsse vor 2022 sind nicht erfasst, und privilegierte Anlagen haben keinen Beschluss. Andererseits sind Projekte, die noch nicht im MaStR stehen (genau die Frühphase), in der Erwartung gar nicht enthalten. Die wahre Zahl liegt also eher darüber.

Je Bundesland (MaStR-Gemeinden):

| Land | MaStR-Gemeinden | im Register | Quelle ohne Treffer | kein RIS | ungeprüft | sonstige | Treffer | erreichbar |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Baden-Württemberg | 237 | 102 | 18 | 110 | 1 | 6 | 43.0 % | 50.6 % |
| Bayern | 835 | 245 | 87 | 477 | 5 | 21 | 29.3 % | 39.8 % |
| Berlin | 1 | 0 | 1 | 0 | 0 | 0 | 0.0 % | 100.0 % |
| Brandenburg | 132 | 48 | 6 | 76 | 0 | 2 | 36.4 % | 40.9 % |
| Hamburg | 1 | 0 | 1 | 0 | 0 | 0 | 0.0 % | 100.0 % |
| Hessen | 96 | 30 | 10 | 55 | 0 | 1 | 31.2 % | 41.7 % |
| Mecklenburg-Vorpommern | 147 | 29 | 13 | 104 | 0 | 1 | 19.7 % | 28.6 % |
| Niedersachsen | 153 | 44 | 26 | 72 | 0 | 11 | 28.8 % | 45.8 % |
| Nordrhein-Westfalen | 142 | 27 | 66 | 45 | 0 | 4 | 19.0 % | 65.5 % |
| Rheinland-Pfalz | 175 | 42 | 22 | 111 | 0 | 0 | 24.0 % | 36.6 % |
| Saarland | 24 | 4 | 5 | 13 | 0 | 2 | 16.7 % | 37.5 % |
| Sachsen | 89 | 23 | 9 | 57 | 0 | 0 | 25.8 % | 36.0 % |
| Sachsen-Anhalt | 98 | 20 | 7 | 71 | 0 | 0 | 20.4 % | 27.6 % |
| Schleswig-Holstein | 143 | 22 | 13 | 94 | 0 | 14 | 15.4 % | 24.5 % |
| Thüringen | 79 | 23 | 8 | 47 | 0 | 1 | 29.1 % | 39.2 % |

## Je Bundesland

| Land | Quellen | Gemeinden | RIS | kein RIS | ungeprüft | Projekte | mit Aufst.-Beschl. | Frühphase | Auslegung/Abwägung | Satzung | Unklar |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Baden-Württemberg | 1994 | 1101 | 179 | 894 | 5 | 571 | 242 | 223 | 130 | 63 | 155 |
| Bayern | 3492 | 2205 | 285 | 1723 | 9 | 1075 | 473 | 488 | 157 | 102 | 328 |
| Berlin | 14 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Brandenburg | 622 | 419 | 35 | 367 | 0 | 275 | 108 | 90 | 83 | 31 | 71 |
| Bremen | 6 | 2 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Hamburg | 9 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Hessen | 1216 | 432 | 66 | 356 | 0 | 139 | 66 | 63 | 32 | 11 | 33 |
| Mecklenburg-Vorpommern | 888 | 814 | 91 | 688 | 0 | 147 | 80 | 80 | 34 | 16 | 17 |
| Niedersachsen | 1369 | 1039 | 188 | 733 | 0 | 421 | 203 | 196 | 57 | 47 | 121 |
| Nordrhein-Westfalen | 640 | 396 | 186 | 192 | 0 | 206 | 84 | 76 | 40 | 26 | 64 |
| Rheinland-Pfalz | 2378 | 2307 | 415 | 1869 | 5 | 524 | 176 | 180 | 89 | 48 | 207 |
| Saarland | 95 | 53 | 8 | 32 | 0 | 11 | 2 | 5 | 3 | 2 | 1 |
| Sachsen | 805 | 468 | 22 | 434 | 0 | 128 | 39 | 39 | 40 | 12 | 37 |
| Sachsen-Anhalt | 321 | 227 | 38 | 185 | 0 | 106 | 53 | 42 | 20 | 17 | 27 |
| Schleswig-Holstein | 1317 | 1121 | 101 | 917 | 3 | 120 | 42 | 46 | 38 | 6 | 30 |
| Thüringen | 1104 | 908 | 33 | 847 | 1 | 130 | 59 | 61 | 31 | 10 | 28 |
| **Gesamt** | **16270** | **11494** | **1651** | **9237** | **23** | **3853** | **1627** | **1589** | **754** | **391** | **1119** |

## Was zuletzt passiert ist

- 2026-12-05 · neues Projekt · Günthersleben-Wechmar (Thüringen): Photovoltaikfreiflächenanlage 
Seebergen (Phase: Frühphase)
- 2026-12-05 · neues Projekt · Niederau (Sachsen): Erweiterung Gewerbegebiet Grö-
bern (Phase: Unklar)
- 2026-12-05 · Phase geändert · Klipphausen (Sachsen): Solarpark
Hirschfeld, südlich der A4: Unklar → Satzung/rechtskräftig
- 2026-12-05 · neues Projekt · Perl (Saarland): Zum Kreckelberg (Phase: Auslegung/Abwägung)
- 2026-12-05 · neues Projekt · Wöllstein (Rheinland-Pfalz): Auf der Kissel/Eckelsheimer Straße II (Phase: Unklar)
- 2026-12-05 · Phase geändert · Wöllstein (Rheinland-Pfalz): Sonderbauflächen großflächiger Einzelhandel: Unklar → Auslegung/Abwägung
- 2026-12-05 · neues Projekt · Herne (Nordrhein-Westfalen): Herne (Phase: Frühphase)
- 2026-12-05 · neues Projekt · Herne (Nordrhein-Westfalen): Am Revierpark (Phase: Auslegung/Abwägung)
- 2026-12-05 · neues Projekt · Beckum (Nordrhein-Westfalen): Neubeckumer Straße/Grüner Weg (Phase: Unklar)
- 2026-12-05 · neues Projekt · Sternberg (Mecklenburg-Vorpommern): Tag und Nacht für Toleranz (Phase: Frühphase)
- 2026-12-05 · neues Projekt · Sternberg (Mecklenburg-Vorpommern): Sternberg (Phase: Frühphase)
- 2026-12-05 · neues Projekt · Walkendorf (Mecklenburg-Vorpommern): Agri-Photovoltaikanlage Friedrichshof (Phase: Auslegung/Abwägung)
- 2026-12-05 · Phase geändert · Landkreis Vorpommern-Greifswald (Mecklenburg-Vorpommern): Grundwerk 2024: Unklar → Auslegung/Abwägung
- 2026-12-05 · neues Projekt · Grünberg (Hessen): Grünberg (Phase: Frühphase)
- 2026-12-05 · neues Projekt · Grünberg (Hessen): Photovoltaik-Freiflächenanlage Mühlenweg/Auf der Gänsweide (Phase: Frühphase)
- 2026-12-05 · neues Projekt · Marktgemeinderat - 20.10.2026 - 19:30-23:30 Uhr (Bayern): Marktgemeinderat - 20.10.2026 - 19:30-23:30 Uhr (Phase: Unklar)
- 2026-12-05 · neues Projekt · Finsing (Bayern): Marktanreizprogramm Solarthermie (Phase: Unklar)
- 2026-12-05 · neues Projekt · Nordheim am Main (Bayern): Agri-PV-Anlage Strehlhof (Phase: Frühphase)
- 2026-12-05 · neues Projekt · Münnerstadt (Bayern): sanfter (Phase: Unklar)
- 2026-12-05 · neues Projekt · Redwitz an der Rodach (Bayern): Batteriepark an der Hei-
de (Phase: Unklar)
- 2026-12-05 · neues Projekt · Kulmbach (Bayern): Solarpark Ludwigschorgast II (Phase: Frühphase)
- 2026-12-05 · neues Projekt · Reichenberg (Bayern): Lebensmittelmarkt westlich der 
 Bundesstraße B19 (Phase: Unklar)
- 2026-12-05 · neues Projekt · Reichenberg (Bayern): KIDS! (Phase: Unklar)
- 2026-12-05 · neues Projekt · Reichenberg (Bayern): Flachdach über dem ehemaligen Kuhstall (Phase: Unklar)
- 2026-12-05 · neues Projekt · Lohkirchen (Bayern): Landkreiswerk (Phase: Unklar)
- 2026-12-05 · neues Projekt · Mallersdorf-Pfaffenberg (Bayern): Sondergebiet PV Unterhausen-Süd (Phase: Frühphase)
- 2026-12-05 · neues Projekt · Vohburg an der Donau (Bayern): Solarpark Vohburg-Oberdolling (Phase: Frühphase)
- 2026-12-05 · neues Projekt · Monheim (Bayern): Wasserzählerkarte-Online (Phase: Unklar)
- 2026-12-05 · neues Projekt · Jetzendorf (Bayern): Angebot Grundstücksvergabe Habertshausen (Phase: Frühphase)
- 2026-12-05 · neues Projekt · Neubrunn (Bayern): Solarpark Werbach (Phase: Frühphase)

## Verlauf

| Datum | Projekte | mit Aufst.-Beschl. | Unklar | Beschlüsse | Quellen abgefragt | Gemeinden geprüft | MaStR im Register |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2026-12-05 | 3853 | 1627 | 1119 | 6460 | 15904 | 11471 | 659 |
| 2026-12-04 | 3753 | 1587 | 1088 | 6358 | 15621 | 11471 | 648 |
| 2026-12-03 | 3725 | 1576 | 1082 | 6320 | 15617 | 11471 | 645 |
| 2026-12-02 | 3685 | 1558 | 1074 | 6283 | 15617 | 11471 | 642 |
| 2026-12-01 | 3574 | 1521 | 1029 | 6113 | 15174 | 11471 | 622 |
| 2026-11-30 | 3286 | 1410 | 941 | 5766 | 14722 | 11471 | 558 |
| 2026-11-29 | 3267 | 1354 | 1028 | 5914 | 14037 | 11471 | 558 |
| 2026-11-28 | 2646 | 1165 | 803 | 4471 | 10349 | 11470 | 443 |
| 2026-11-27 | 2499 | 1100 | 770 | 4211 | 9983 | 11470 | 418 |
| 2026-11-26 | 1506 | 625 | 504 | 2549 | 5880 | 9552 | 244 |
| 2026-11-25 | 375 | 147 | 133 | 738 | 114 | 6480 | 46 |

## Offene Hebel (Zahlen von heute)

- 292 MaStR-Gemeinden haben ein angebundenes RIS, aber keinen Treffer: Filter, Zeitraum (ab 2022) und Adapter prüfen.
- 1332 MaStR-Gemeinden ohne erkanntes RIS: Homepage-Crawler (`quellen_homepage.csv`) und Amt-Zuordnung.
- 6 MaStR-Gemeinden noch nie geprüft: Quellensuche läuft täglich weiter.
- 23 Gemeinden insgesamt noch nie geprüft.
- 1119 Projekte mit unklarer Phase: Schritt „Phase nachklären“ (Detailseiten/PDFs).
