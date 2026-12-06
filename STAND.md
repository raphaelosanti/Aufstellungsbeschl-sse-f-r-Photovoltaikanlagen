# Stand des PV-Beschlussregisters (06.12.2026)

Diese Datei wird nach jedem Lauf automatisch erzeugt (`ausgabe.py`). Konzept und Ablauf stehen in `archiv/KONZEPT.md`, der Verlauf in `daten/verlauf.csv`, das Protokoll in `daten/ereignisse.csv`.

## Kennzahlen

- **Projekte:** 3957 (+104 seit 2026-12-05)
- **davon mit Aufstellungsbeschluss:** 1674 (+47 seit 2026-12-05)
- **Phase noch unklar:** 1151 Projekte (+32 seit 2026-12-05); 1367 Beschlüsse mit unklarem Typ (-4 seit 2026-12-05)
- **Beschlüsse insgesamt:** 6518 (+58 seit 2026-12-05)
- **Quellen nach Art:** homepage 10165, amtsblatt 4738, sessionnet 630, auto 519, oparl 162, html 28, ihk 19, portal 10, bremen 1
- **Quellen:** 16272 angebunden, davon 16047 schon abgefragt, 7147 in den letzten 2 Tagen; letzter Abruf 2026-12-06
- **Gemeinden:** 11494 bekannt, 11471 geprüft (1651 mit RIS, 9237 ohne erkanntes RIS, 320 ohne Homepage, 263 gesperrt), 23 noch nie geprüft

## Trefferquote gegenüber der Erwartung (MaStR)

Erwartung: 2352 Gemeinden mit Freiflächen-PV ab 1 MW, im MaStR seit 2021 registriert (mindestens 2848 Parks). Wo ein Park gebaut oder geplant wird, gab es meist einen Bebauungsplan und damit einen Aufstellungsbeschluss. Das ist eine Näherung, kein Soll.

| Maß | Wert | Bedeutung |
|---|---|---|
| Gesamt-Trefferquote | 666 von 2352 = 28.3 % | Gemeinden mit MaStR-Freiflächenpark, für die das Register ein Projekt hat |
| Erreichbarkeit | 958 von 2352 = 40.7 % | Gemeinden, deren RIS angebunden ist (Treffer oder nicht) |
| Trefferquote bei erreichbarer Quelle | 666 von 958 = 69.5 % | Wo wir suchen können: wie oft finden wir etwas? |
| Register-Gemeinden außerhalb der MaStR-Liste | 1111 von 1777 | Gemeinden mit Projekt im Register, aber ohne MaStR-Freiflächenpark ab 1 MW: Frühphase, noch nicht registriert (der eigentliche Mehrwert) oder Namensabgleich |

Gesamt = Erreichbarkeit × Trefferquote bei Quelle (40.7 % × 69.5 %). Der Verlust liegt also vor allem bei der Erreichbarkeit, nicht beim Filter.

**Grobe Hochrechnung:** Wären alle 2352 Gemeinden erreichbar und die Trefferquote bliebe bei 69.5 %, ergäbe das etwa 1635 Gemeinden mit Projekt (heute 666). Die Quote ist vermutlich zu niedrig angesetzt: Aufstellungsbeschlüsse vor 2022 sind nicht erfasst, und privilegierte Anlagen haben keinen Beschluss. Andererseits sind Projekte, die noch nicht im MaStR stehen (genau die Frühphase), in der Erwartung gar nicht enthalten. Die wahre Zahl liegt also eher darüber.

Je Bundesland (MaStR-Gemeinden):

| Land | MaStR-Gemeinden | im Register | Quelle ohne Treffer | kein RIS | ungeprüft | sonstige | Treffer | erreichbar |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Baden-Württemberg | 237 | 105 | 18 | 107 | 1 | 6 | 44.3 % | 51.9 % |
| Bayern | 835 | 248 | 87 | 474 | 5 | 21 | 29.7 % | 40.1 % |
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
| Schleswig-Holstein | 143 | 23 | 13 | 93 | 0 | 14 | 16.1 % | 25.2 % |
| Thüringen | 79 | 23 | 8 | 47 | 0 | 1 | 29.1 % | 39.2 % |

## Je Bundesland

| Land | Quellen | Gemeinden | RIS | kein RIS | ungeprüft | Projekte | mit Aufst.-Beschl. | Frühphase | Auslegung/Abwägung | Satzung | Unklar |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Baden-Württemberg | 1994 | 1101 | 179 | 894 | 5 | 577 | 243 | 226 | 131 | 64 | 156 |
| Bayern | 3492 | 2205 | 285 | 1723 | 9 | 1162 | 514 | 527 | 168 | 113 | 354 |
| Berlin | 14 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Brandenburg | 622 | 419 | 35 | 367 | 0 | 277 | 109 | 91 | 83 | 31 | 72 |
| Bremen | 6 | 2 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Hamburg | 9 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Hessen | 1217 | 432 | 66 | 356 | 0 | 140 | 66 | 63 | 32 | 11 | 34 |
| Mecklenburg-Vorpommern | 888 | 814 | 91 | 688 | 0 | 147 | 80 | 80 | 34 | 16 | 17 |
| Niedersachsen | 1369 | 1039 | 188 | 733 | 0 | 421 | 203 | 196 | 57 | 47 | 121 |
| Nordrhein-Westfalen | 640 | 396 | 186 | 192 | 0 | 208 | 84 | 76 | 40 | 26 | 66 |
| Rheinland-Pfalz | 2378 | 2307 | 415 | 1869 | 5 | 526 | 177 | 181 | 89 | 48 | 208 |
| Saarland | 95 | 53 | 8 | 32 | 0 | 11 | 2 | 5 | 3 | 2 | 1 |
| Sachsen | 805 | 468 | 22 | 434 | 0 | 129 | 39 | 40 | 40 | 12 | 37 |
| Sachsen-Anhalt | 321 | 227 | 38 | 185 | 0 | 106 | 53 | 42 | 20 | 17 | 27 |
| Schleswig-Holstein | 1317 | 1121 | 101 | 917 | 3 | 122 | 44 | 48 | 38 | 6 | 30 |
| Thüringen | 1105 | 908 | 33 | 847 | 1 | 131 | 60 | 62 | 31 | 10 | 28 |
| **Gesamt** | **16272** | **11494** | **1651** | **9237** | **23** | **3957** | **1674** | **1637** | **766** | **403** | **1151** |

## Was zuletzt passiert ist

- 2026-12-06 · neues Projekt · Weißensee (Thüringen): Photovoltaikanlage ehemalige Kiesgrube Weißensee (Phase: Frühphase)
- 2026-12-06 · neues Projekt · Schkeuditz (Sachsen): PV-Anlage Schkeitbar (Phase: Frühphase)
- 2026-12-06 · neues Projekt · Heiligenhafen (Schleswig-Holstein): Heiligenhafen (Phase: Frühphase)
- 2026-12-06 · neues Projekt · Heiligenhafen (Schleswig-Holstein): Heiligenhafen (Phase: Frühphase)
- 2026-12-06 · neues Projekt · Wöllstein (Rheinland-Pfalz): Neue Mitte Wöllstein (Phase: Unklar)
- 2026-12-06 · neues Projekt · Wöllstein (Rheinland-Pfalz): neue Kita Gesetz (Phase: Frühphase)
- 2026-12-06 · neues Projekt · Herne (Nordrhein-Westfalen): Herne (Phase: Unklar)
- 2026-12-06 · neues Projekt · Herne (Nordrhein-Westfalen): Herne (Phase: Unklar)
- 2026-12-06 · neues Projekt · Schotten (Hessen): Kindertagesstätte (Phase: Unklar)
- 2026-12-06 · neues Projekt · Waldershof (Bayern): rrr (
t.r r:.,r,. i,i (Phase: Frühphase)
- 2026-12-06 · neues Projekt · Stegaurach (Bayern): Stegaurach (Phase: Auslegung/Abwägung)
- 2026-12-06 · neues Projekt · Schwaigen (Bayern): Niedrigstenergiehäuser (Phase: Unklar)
- 2026-12-06 · neues Projekt · Schwaigen (Bayern): Leitfaden Energie-
nutzungsplan (Phase: Frühphase)
- 2026-12-06 · neues Projekt · Rötz (Bayern): Photovoltaik Rötz / Grub (Phase: Unklar)
- 2026-12-06 · neues Projekt · Albaching (Bayern): Freiland-PV-Anlage Hart (Phase: Unklar)
- 2026-12-06 · neues Projekt · Kulmbach (Bayern): Förstenreuth II (Phase: Unklar)
- 2026-12-06 · neues Projekt · Himmelkron (Bayern): Daten-
schutzrechtliche Informationen im Bauleitplanverfahren (Phase: Frühphase)
- 2026-12-06 · neues Projekt · Ködnitz (Bayern): Solarpark Marktschorgast (Phase: Unklar)
- 2026-12-06 · neues Projekt · Gallmersgarten (Bayern): PV-Freiflächenanlage Welbhausen (Phase: Frühphase)
- 2026-12-06 · neues Projekt · Oberhaid (Bayern): Sondergebiet Photovoltaik-
Anlage Staffelbach (Phase: Frühphase)
- 2026-12-06 · neues Projekt · Mühldorf am Inn (Bayern): Solarpark
Fuchshub (Phase: Frühphase)
- 2026-12-06 · neues Projekt · Marktleugast (Bayern): zum Teil liegen die Preise bereits darunter (Phase: Unklar)
- 2026-12-06 · neues Projekt · Marktleugast (Bayern): Photovoltaik-Anlage 
Ottengrün/Hildbrandsgrün (Phase: Frühphase)
- 2026-12-06 · neues Projekt · Irsee (Bayern): Neues (Phase: Satzung/rechtskräftig)
- 2026-12-06 · neues Projekt · Feuchtwangen (Bayern): Dabei kann der 
endgültige Kostenerstattungsbeitrag maximal 10 % über dem in 
Aussicht gestellten Förderbetrag liegen. (Phase: Unklar)
- 2026-12-06 · neues Projekt · Marktbergel (Bayern): Marktbergel (Phase: Unklar)
- 2026-12-06 · neues Projekt · Alzenau (Bayern): Energie (Phase: Unklar)
- 2026-12-06 · neues Projekt · Aholming (Bayern): Bahnverbindung zwischen 
Plattling & Osterhofen
Erschließung des Solarparks 
über die Kreisstraße (Phase: Frühphase)
- 2026-12-06 · neues Projekt · Winhöring (Bayern): Energiezentrale Landshuter Straße (Phase: Frühphase)
- 2026-12-06 · neues Projekt · Rennertshofen (Bayern): Nördlich des 
Ortskerns (Phase: Frühphase)

## Verlauf

| Datum | Projekte | mit Aufst.-Beschl. | Unklar | Beschlüsse | Quellen abgefragt | Gemeinden geprüft | MaStR im Register |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2026-12-06 | 3957 | 1674 | 1151 | 6518 | 16047 | 11471 | 666 |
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
- 1325 MaStR-Gemeinden ohne erkanntes RIS: Homepage-Crawler (`quellen/homepage.csv`) und Amt-Zuordnung.
- 6 MaStR-Gemeinden noch nie geprüft: Quellensuche läuft täglich weiter.
- 23 Gemeinden insgesamt noch nie geprüft.
- 1151 Projekte mit unklarer Phase: Schritt „Phase nachklären“ (Detailseiten/PDFs).
