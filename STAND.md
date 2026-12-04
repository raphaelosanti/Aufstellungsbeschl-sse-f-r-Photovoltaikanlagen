# Stand des PV-Beschlussregisters (04.12.2026)

Diese Datei wird nach jedem Lauf automatisch erzeugt (`stand_bericht.py`). Konzept und Ablauf stehen in `KONZEPT.md`, der Verlauf in `daten/verlauf.csv`, das Protokoll in `daten/ereignisse.csv`.

## Kennzahlen

- **Projekte:** 3753 (+28 seit 2026-12-03)
- **davon mit Aufstellungsbeschluss:** 1587 (+11 seit 2026-12-03)
- **Phase noch unklar:** 1088 Projekte (+6 seit 2026-12-03); 1356 Beschlüsse mit unklarem Typ (+9 seit 2026-12-03)
- **Beschlüsse insgesamt:** 6358 (+38 seit 2026-12-03)
- **Quellen nach Art:** homepage 10165, amtsblatt 4734, sessionnet 630, auto 519, oparl 162, html 28, ihk 19, portal 10, bremen 1
- **Quellen:** 16268 angebunden, davon 15621 schon abgefragt, 5483 in den letzten 2 Tagen; letzter Abruf 2026-12-04
- **Gemeinden:** 11494 bekannt, 11471 geprüft (1651 mit RIS, 9237 ohne erkanntes RIS, 320 ohne Homepage, 263 gesperrt), 23 noch nie geprüft

## Trefferquote gegenüber der Erwartung (MaStR)

Erwartung: 2352 Gemeinden mit Freiflächen-PV ab 1 MW, im MaStR seit 2021 registriert (mindestens 2848 Parks). Wo ein Park gebaut oder geplant wird, gab es meist einen Bebauungsplan und damit einen Aufstellungsbeschluss. Das ist eine Näherung, kein Soll.

| Maß | Wert | Bedeutung |
|---|---|---|
| Gesamt-Trefferquote | 648 von 2352 = 27.6 % | Gemeinden mit MaStR-Freiflächenpark, für die das Register ein Projekt hat |
| Erreichbarkeit | 943 von 2352 = 40.1 % | Gemeinden, deren RIS angebunden ist (Treffer oder nicht) |
| Trefferquote bei erreichbarer Quelle | 648 von 943 = 68.7 % | Wo wir suchen können: wie oft finden wir etwas? |
| Register-Gemeinden außerhalb der MaStR-Liste | 1062 von 1710 | Gemeinden mit Projekt im Register, aber ohne MaStR-Freiflächenpark ab 1 MW: Frühphase, noch nicht registriert (der eigentliche Mehrwert) oder Namensabgleich |

Gesamt = Erreichbarkeit × Trefferquote bei Quelle (40.1 % × 68.7 %). Der Verlust liegt also vor allem bei der Erreichbarkeit, nicht beim Filter.

**Grobe Hochrechnung:** Wären alle 2352 Gemeinden erreichbar und die Trefferquote bliebe bei 68.7 %, ergäbe das etwa 1616 Gemeinden mit Projekt (heute 648). Die Quote ist vermutlich zu niedrig angesetzt: Aufstellungsbeschlüsse vor 2022 sind nicht erfasst, und privilegierte Anlagen haben keinen Beschluss. Andererseits sind Projekte, die noch nicht im MaStR stehen (genau die Frühphase), in der Erwartung gar nicht enthalten. Die wahre Zahl liegt also eher darüber.

Je Bundesland (MaStR-Gemeinden):

| Land | MaStR-Gemeinden | im Register | Quelle ohne Treffer | kein RIS | ungeprüft | sonstige | Treffer | erreichbar |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Baden-Württemberg | 237 | 101 | 18 | 111 | 1 | 6 | 42.6 % | 50.2 % |
| Bayern | 835 | 239 | 89 | 481 | 5 | 21 | 28.6 % | 39.3 % |
| Berlin | 1 | 0 | 1 | 0 | 0 | 0 | 0.0 % | 100.0 % |
| Brandenburg | 132 | 47 | 6 | 77 | 0 | 2 | 35.6 % | 40.2 % |
| Hamburg | 1 | 0 | 1 | 0 | 0 | 0 | 0.0 % | 100.0 % |
| Hessen | 96 | 29 | 10 | 56 | 0 | 1 | 30.2 % | 40.6 % |
| Mecklenburg-Vorpommern | 147 | 29 | 13 | 104 | 0 | 1 | 19.7 % | 28.6 % |
| Niedersachsen | 153 | 44 | 26 | 72 | 0 | 11 | 28.8 % | 45.8 % |
| Nordrhein-Westfalen | 142 | 26 | 67 | 45 | 0 | 4 | 18.3 % | 65.5 % |
| Rheinland-Pfalz | 175 | 42 | 22 | 111 | 0 | 0 | 24.0 % | 36.6 % |
| Saarland | 24 | 4 | 5 | 13 | 0 | 2 | 16.7 % | 37.5 % |
| Sachsen | 89 | 22 | 9 | 58 | 0 | 0 | 24.7 % | 34.8 % |
| Sachsen-Anhalt | 98 | 20 | 7 | 71 | 0 | 0 | 20.4 % | 27.6 % |
| Schleswig-Holstein | 143 | 22 | 13 | 94 | 0 | 14 | 15.4 % | 24.5 % |
| Thüringen | 79 | 23 | 8 | 47 | 0 | 1 | 29.1 % | 39.2 % |

## Je Bundesland

| Land | Quellen | Gemeinden | RIS | kein RIS | ungeprüft | Projekte | mit Aufst.-Beschl. | Frühphase | Auslegung/Abwägung | Satzung | Unklar |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Baden-Württemberg | 1994 | 1101 | 179 | 894 | 5 | 560 | 241 | 221 | 129 | 62 | 148 |
| Bayern | 3492 | 2205 | 285 | 1723 | 9 | 1004 | 442 | 453 | 149 | 95 | 307 |
| Berlin | 14 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Brandenburg | 622 | 419 | 35 | 367 | 0 | 269 | 106 | 88 | 82 | 31 | 68 |
| Bremen | 6 | 2 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Hamburg | 9 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Hessen | 1216 | 432 | 66 | 356 | 0 | 137 | 64 | 61 | 32 | 11 | 33 |
| Mecklenburg-Vorpommern | 888 | 814 | 91 | 688 | 0 | 144 | 78 | 78 | 32 | 16 | 18 |
| Niedersachsen | 1369 | 1039 | 188 | 733 | 0 | 421 | 203 | 196 | 57 | 47 | 121 |
| Nordrhein-Westfalen | 640 | 396 | 186 | 192 | 0 | 203 | 83 | 75 | 39 | 26 | 63 |
| Rheinland-Pfalz | 2378 | 2307 | 415 | 1869 | 5 | 523 | 176 | 180 | 88 | 48 | 207 |
| Saarland | 95 | 53 | 8 | 32 | 0 | 10 | 2 | 5 | 2 | 2 | 1 |
| Sachsen | 805 | 468 | 22 | 434 | 0 | 127 | 39 | 39 | 40 | 11 | 37 |
| Sachsen-Anhalt | 321 | 227 | 38 | 185 | 0 | 106 | 53 | 42 | 20 | 17 | 27 |
| Schleswig-Holstein | 1317 | 1121 | 101 | 917 | 3 | 120 | 42 | 46 | 38 | 6 | 30 |
| Thüringen | 1102 | 908 | 33 | 847 | 1 | 129 | 58 | 60 | 31 | 10 | 28 |
| **Gesamt** | **16268** | **11494** | **1651** | **9237** | **23** | **3753** | **1587** | **1544** | **739** | **382** | **1088** |

## Was zuletzt passiert ist

- 2026-12-04 · neues Projekt · Sondershausen (Thüringen): Sondergebiet Solarenergie – Auf dem Schwichensberge (Phase: Auslegung/Abwägung)
- 2026-12-04 · neues Projekt · Ködderitzsch (Thüringen): Am Stiebritzer Weg (Phase: Auslegung/Abwägung)
- 2026-12-04 · neues Projekt · Drei Gleichen (Thüringen): Photovoltaikfreiflächenanlage 
Seebergen (Phase: Frühphase)
- 2026-12-04 · neues Projekt · Klipphausen (Sachsen): Solarpark
Hirschfeld, südlich der A4 (Phase: Unklar)
- 2026-12-04 · neues Projekt · Neukirchen/Erzgeb. (Sachsen): Agri-PV Adorf (Phase: Auslegung/Abwägung)
- 2026-12-04 · neues Projekt · Bad Düben (Sachsen): Schöne (Phase: Frühphase)
- 2026-12-04 · Phase geändert · Bad Düben (Sachsen): Altstadt Bad Düben: Unklar → Frühphase
- 2026-12-04 · Phase geändert · Bad Düben (Sachsen): Heide-Druck: Frühphase → Satzung/rechtskräftig
- 2026-12-04 · neues Projekt · Perl (Saarland): Ein Herz für Kinder (Phase: Satzung/rechtskräftig)
- 2026-12-04 · neues Projekt · Barmstedt (Schleswig-Holstein): Einfügens (Phase: Frühphase)
- 2026-12-04 · neues Projekt · Gumbsheim (Rheinland-Pfalz): Wohnmobilstellplatz (Phase: Unklar)
- 2026-12-04 · neues Projekt · Wöllstein (Rheinland-Pfalz): Sonderbauflächen großflächiger Einzelhandel (Phase: Unklar)
- 2026-12-04 · neues Projekt · Böbingen (Rheinland-Pfalz): Sondergebiet Freiflächen-Photovoltaikanlage Im Bremig (Phase: Frühphase)
- 2026-12-04 · neues Projekt · Nassau (Rheinland-Pfalz): Nassau (Phase: Unklar)
- 2026-12-04 · neues Projekt · Ortsgemeinderat Dausenau - 15.12.2026 - 18:00 Uhr - im Rathaus in Dausenau (Rheinland-Pfalz): Ortsgemeinderat Dausenau - 15.12.2026 - 18:00 Uhr - im Rathaus in Dausenau (Phase: Unklar)
- 2026-12-04 · neues Projekt · Horrweiler (Rheinland-Pfalz): Kunterbunt (Phase: Unklar)
- 2026-12-04 · neues Projekt · Herne (Nordrhein-Westfalen): Herne (Phase: Frühphase)
- 2026-12-04 · neues Projekt · Leverkusen (Nordrhein-Westfalen): Sanierung kommunaler Sportstätten 2026 - Schwimmbäder (Phase: Unklar)
- 2026-12-04 · neues Projekt · Schladen-Werla (Niedersachsen): Schladen-Werla (Phase: Auslegung/Abwägung)
- 2026-12-04 · neues Projekt · Laar (Niedersachsen): Freiflächen-PV Legehennenstall Welink Laar (Phase: Frühphase)
- 2026-12-04 · neues Projekt · Landkreis Vorpommern-Greifswald (Mecklenburg-Vorpommern): Landkreis Vorpommern-Greifswald (Phase: Unklar)
- 2026-12-04 · neues Projekt · Reichelsheim (Hessen): Mergbach II (Phase: Frühphase)
- 2026-12-04 · neues Projekt · Diemelstadt (Hessen): Drachenholl und Diemelaue (Phase: Frühphase)
- 2026-12-04 · neues Projekt · Zeuthen (Brandenburg): Zeuthener 
Woche (Phase: Unklar)
- 2026-12-04 · neues Projekt · Seddiner See (Brandenburg): SolarLokal (Phase: Frühphase)
- 2026-12-04 · neues Projekt · Niedergörsdorf (Brandenburg): Dorfgemeinschaftshaus 
Schönefeld (Phase: Auslegung/Abwägung)
- 2026-12-04 · neues Projekt · Oranienburg (Brandenburg): Ehemaliges Sägewerkgelände/Dr.-Kurt-Schuma-
cher-Str./Am Wolfsbusch Süd/Friedensstraße Ost (Phase: Frühphase)
- 2026-12-04 · neues Projekt · Neuruppin (Brandenburg): Neuruppin (Phase: Satzung/rechtskräftig)
- 2026-12-04 · neues Projekt · Ziesar (Brandenburg): Solarpark ehemalige Schweineanlage Ziesar (Phase: Auslegung/Abwägung)
- 2026-12-04 · neues Projekt · Rangsdorf (Brandenburg): Solarpark Kienitzer Weg / An den zwei Teichen (Phase: Frühphase)

## Verlauf

| Datum | Projekte | mit Aufst.-Beschl. | Unklar | Beschlüsse | Quellen abgefragt | Gemeinden geprüft | MaStR im Register |
|---|---:|---:|---:|---:|---:|---:|---:|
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

- 295 MaStR-Gemeinden haben ein angebundenes RIS, aber keinen Treffer: Filter, Zeitraum (ab 2022) und Adapter prüfen.
- 1340 MaStR-Gemeinden ohne erkanntes RIS: Homepage-Crawler (`quellen_homepage.csv`) und Amt-Zuordnung.
- 6 MaStR-Gemeinden noch nie geprüft: Quellensuche läuft täglich weiter.
- 23 Gemeinden insgesamt noch nie geprüft.
- 1088 Projekte mit unklarer Phase: Schritt „Phase nachklären“ (Detailseiten/PDFs).
