# Stand des PV-Beschlussregisters (03.12.2026)

Diese Datei wird nach jedem Lauf automatisch erzeugt (`stand_bericht.py`). Konzept und Ablauf stehen in `KONZEPT.md`, der Verlauf in `daten/verlauf.csv`, das Protokoll in `daten/ereignisse.csv`.

## Kennzahlen

- **Projekte:** 3725 (+40 seit 2026-12-02)
- **davon mit Aufstellungsbeschluss:** 1576 (+18 seit 2026-12-02)
- **Phase noch unklar:** 1082 Projekte (+8 seit 2026-12-02); 1347 Beschlüsse mit unklarem Typ (+12 seit 2026-12-02)
- **Beschlüsse insgesamt:** 6320 (+37 seit 2026-12-02)
- **Quellen nach Art:** homepage 10165, amtsblatt 4730, sessionnet 630, auto 519, oparl 162, html 28, ihk 19, portal 10, bremen 1
- **Quellen:** 16264 angebunden, davon 15617 schon abgefragt, 6018 in den letzten 2 Tagen; letzter Abruf 2026-12-03
- **Gemeinden:** 11494 bekannt, 11471 geprüft (1651 mit RIS, 9237 ohne erkanntes RIS, 320 ohne Homepage, 263 gesperrt), 23 noch nie geprüft

## Trefferquote gegenüber der Erwartung (MaStR)

Erwartung: 2352 Gemeinden mit Freiflächen-PV ab 1 MW, im MaStR seit 2021 registriert (mindestens 2848 Parks). Wo ein Park gebaut oder geplant wird, gab es meist einen Bebauungsplan und damit einen Aufstellungsbeschluss. Das ist eine Näherung, kein Soll.

| Maß | Wert | Bedeutung |
|---|---|---|
| Gesamt-Trefferquote | 645 von 2352 = 27.4 % | Gemeinden mit MaStR-Freiflächenpark, für die das Register ein Projekt hat |
| Erreichbarkeit | 940 von 2352 = 40.0 % | Gemeinden, deren RIS angebunden ist (Treffer oder nicht) |
| Trefferquote bei erreichbarer Quelle | 645 von 940 = 68.6 % | Wo wir suchen können: wie oft finden wir etwas? |
| Register-Gemeinden außerhalb der MaStR-Liste | 1053 von 1698 | Gemeinden mit Projekt im Register, aber ohne MaStR-Freiflächenpark ab 1 MW: Frühphase, noch nicht registriert (der eigentliche Mehrwert) oder Namensabgleich |

Gesamt = Erreichbarkeit × Trefferquote bei Quelle (40.0 % × 68.6 %). Der Verlust liegt also vor allem bei der Erreichbarkeit, nicht beim Filter.

**Grobe Hochrechnung:** Wären alle 2352 Gemeinden erreichbar und die Trefferquote bliebe bei 68.6 %, ergäbe das etwa 1614 Gemeinden mit Projekt (heute 645). Die Quote ist vermutlich zu niedrig angesetzt: Aufstellungsbeschlüsse vor 2022 sind nicht erfasst, und privilegierte Anlagen haben keinen Beschluss. Andererseits sind Projekte, die noch nicht im MaStR stehen (genau die Frühphase), in der Erwartung gar nicht enthalten. Die wahre Zahl liegt also eher darüber.

Je Bundesland (MaStR-Gemeinden):

| Land | MaStR-Gemeinden | im Register | Quelle ohne Treffer | kein RIS | ungeprüft | sonstige | Treffer | erreichbar |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Baden-Württemberg | 237 | 101 | 18 | 111 | 1 | 6 | 42.6 % | 50.2 % |
| Bayern | 835 | 239 | 89 | 481 | 5 | 21 | 28.6 % | 39.3 % |
| Berlin | 1 | 0 | 1 | 0 | 0 | 0 | 0.0 % | 100.0 % |
| Brandenburg | 132 | 47 | 6 | 77 | 0 | 2 | 35.6 % | 40.2 % |
| Hamburg | 1 | 0 | 1 | 0 | 0 | 0 | 0.0 % | 100.0 % |
| Hessen | 96 | 28 | 10 | 57 | 0 | 1 | 29.2 % | 39.6 % |
| Mecklenburg-Vorpommern | 147 | 29 | 13 | 104 | 0 | 1 | 19.7 % | 28.6 % |
| Niedersachsen | 153 | 44 | 26 | 72 | 0 | 11 | 28.8 % | 45.8 % |
| Nordrhein-Westfalen | 142 | 26 | 67 | 45 | 0 | 4 | 18.3 % | 65.5 % |
| Rheinland-Pfalz | 175 | 42 | 22 | 111 | 0 | 0 | 24.0 % | 36.6 % |
| Saarland | 24 | 4 | 5 | 13 | 0 | 2 | 16.7 % | 37.5 % |
| Sachsen | 89 | 21 | 9 | 59 | 0 | 0 | 23.6 % | 33.7 % |
| Sachsen-Anhalt | 98 | 20 | 7 | 71 | 0 | 0 | 20.4 % | 27.6 % |
| Schleswig-Holstein | 143 | 22 | 13 | 94 | 0 | 14 | 15.4 % | 24.5 % |
| Thüringen | 79 | 22 | 8 | 48 | 0 | 1 | 27.8 % | 38.0 % |

## Je Bundesland

| Land | Quellen | Gemeinden | RIS | kein RIS | ungeprüft | Projekte | mit Aufst.-Beschl. | Frühphase | Auslegung/Abwägung | Satzung | Unklar |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Baden-Württemberg | 1994 | 1101 | 179 | 894 | 5 | 560 | 241 | 221 | 129 | 62 | 148 |
| Bayern | 3492 | 2205 | 285 | 1723 | 9 | 1004 | 442 | 453 | 149 | 95 | 307 |
| Berlin | 14 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Brandenburg | 622 | 419 | 35 | 367 | 0 | 262 | 103 | 85 | 79 | 29 | 69 |
| Bremen | 6 | 2 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Hamburg | 9 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Hessen | 1216 | 432 | 66 | 356 | 0 | 135 | 62 | 59 | 32 | 11 | 33 |
| Mecklenburg-Vorpommern | 888 | 814 | 91 | 688 | 0 | 143 | 78 | 78 | 32 | 16 | 17 |
| Niedersachsen | 1369 | 1039 | 188 | 733 | 0 | 419 | 202 | 195 | 56 | 47 | 121 |
| Nordrhein-Westfalen | 640 | 396 | 186 | 192 | 0 | 201 | 82 | 74 | 39 | 26 | 62 |
| Rheinland-Pfalz | 2378 | 2307 | 415 | 1869 | 5 | 517 | 175 | 179 | 88 | 48 | 202 |
| Saarland | 95 | 53 | 8 | 32 | 0 | 9 | 2 | 5 | 2 | 1 | 1 |
| Sachsen | 805 | 468 | 22 | 434 | 0 | 124 | 38 | 38 | 39 | 10 | 37 |
| Sachsen-Anhalt | 321 | 227 | 38 | 185 | 0 | 106 | 53 | 42 | 20 | 17 | 27 |
| Schleswig-Holstein | 1317 | 1121 | 101 | 917 | 3 | 119 | 41 | 45 | 38 | 6 | 30 |
| Thüringen | 1098 | 908 | 33 | 847 | 1 | 126 | 57 | 59 | 29 | 10 | 28 |
| **Gesamt** | **16264** | **11494** | **1651** | **9237** | **23** | **3725** | **1576** | **1533** | **732** | **378** | **1082** |

## Was zuletzt passiert ist

- 2026-12-03 · neues Projekt · Uder (Thüringen): Errichtung einer Freiflächen-Photovoltaikanlage II (Phase: Frühphase)
- 2026-12-03 · neues Projekt · Weißensee (Thüringen): Weißensee (Phase: Frühphase)
- 2026-12-03 · neues Projekt · Bad Langensalza (Thüringen): Bad Langensalza (Phase: Auslegung/Abwägung)
- 2026-12-03 · neues Projekt · Schkeuditz (Sachsen): Ich stolpere nach wie vor über die 
40.000 Euro, die wir mehrheitlich für die 
Kirchensanierung beschlossen haben (Phase: Unklar)
- 2026-12-03 · neues Projekt · Markneukirchen (Sachsen): Markneukirchen (Phase: Unklar)
- 2026-12-03 · neues Projekt · Bad Düben (Sachsen): Altstadt Bad Düben (Phase: Unklar)
- 2026-12-03 · Phase geändert · Oberwiera (Sachsen): Früher – Heute: Unklar → Frühphase
- 2026-12-03 · Aufstellungsbeschluss erkannt · Oberwiera (Sachsen): Früher – Heute, Beschluss vom unbekanntem Datum
- 2026-12-03 · Phase geändert · Jahnsdorf/Erzgeb. (Sachsen): Agri-Photovoltaikanlage: Unklar → Frühphase
- 2026-12-03 · Aufstellungsbeschluss erkannt · Jahnsdorf/Erzgeb. (Sachsen): Agri-Photovoltaikanlage, Beschluss vom unbekanntem Datum
- 2026-12-03 · Phase geändert · Doberschau-Gaußig (Sachsen): Solarpark Zockauer Straße: Frühphase → Auslegung/Abwägung
- 2026-12-03 · neues Projekt · Wöllstein (Rheinland-Pfalz): Solarpark JUWÖ (Phase: Frühphase)
- 2026-12-03 · neues Projekt · Kaiserslautern (Rheinland-Pfalz): Sonnenscheine für KL (Phase: Unklar)
- 2026-12-03 · Phase geändert · Trier (Rheinland-Pfalz): Waldspielplatz auf dem Petrisberg: Unklar → Satzung/rechtskräftig
- 2026-12-03 · neues Projekt · Blankenheim (Nordrhein-Westfalen): Oberdorf (Phase: Frühphase)
- 2026-12-03 · neues Projekt · Bocholt (Nordrhein-Westfalen): Solarpark in Mussum Betreiber stellt konkretes Projekt 
Konzept und Zeitplan vor (Phase: Unklar)
- 2026-12-03 · neues Projekt · Rastede (Niedersachsen): Rastede (Phase: Satzung/rechtskräftig)
- 2026-12-03 · neues Projekt · Melle (Niedersachsen): Freiflächen PV-Anlage Vinckenaue (Phase: Frühphase)
- 2026-12-03 · neues Projekt · Niepars (Mecklenburg-Vorpommern): Anne Frank Botschafter (Phase: Unklar)
- 2026-12-03 · neues Projekt · Rastatt (Baden-Württemberg): die Entwicklung beobachten (Phase: Frühphase)
- 2026-12-03 · neues Projekt · Niederstotzingen (Baden-Württemberg): Gewer-
begebiet Asselfinger Weg (Phase: Auslegung/Abwägung)
- 2026-12-03 · neues Projekt · Notzingen (Baden-Württemberg): Gewerbegebiet Brühl II (Phase: Unklar)
- 2026-12-03 · neues Projekt · Konstanz (Baden-Württemberg): Photovoltaik (Phase: Frühphase)
- 2026-12-03 · neues Projekt · Konstanz (Baden-Württemberg): Klimaschutz in Wett-
bewerbsverfahren für die Stadt Kon-
stanz (Phase: Unklar)
- 2026-12-03 · neues Projekt · Hüttlingen (Baden-Württemberg): Seitsberg Süd II (Phase: Frühphase)
- 2026-12-03 · neues Projekt · Heilbronn (Baden-Württemberg): smartparking (Phase: Unklar)
- 2026-12-03 · neues Projekt · Heilbronn (Baden-Württemberg): hinter dem 
Konzept stehen (Phase: Frühphase)
- 2026-12-03 · neues Projekt · Gottmadingen (Baden-Württemberg): Gottmadingen (Phase: Frühphase)
- 2026-12-03 · neues Projekt · Gottmadingen (Baden-Württemberg): Gottmadingen (Phase: Frühphase)
- 2026-12-03 · neues Projekt · Essingen (Baden-Württemberg): In der Steine (Phase: Frühphase)

## Verlauf

| Datum | Projekte | mit Aufst.-Beschl. | Unklar | Beschlüsse | Quellen abgefragt | Gemeinden geprüft | MaStR im Register |
|---|---:|---:|---:|---:|---:|---:|---:|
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
- 1343 MaStR-Gemeinden ohne erkanntes RIS: Homepage-Crawler (`quellen_homepage.csv`) und Amt-Zuordnung.
- 6 MaStR-Gemeinden noch nie geprüft: Quellensuche läuft täglich weiter.
- 23 Gemeinden insgesamt noch nie geprüft.
- 1082 Projekte mit unklarer Phase: Schritt „Phase nachklären“ (Detailseiten/PDFs).
