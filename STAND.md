# Stand des PV-Beschlussregisters (02.12.2026)

Diese Datei wird nach jedem Lauf automatisch erzeugt (`stand_bericht.py`). Konzept und Ablauf stehen in `KONZEPT.md`, der Verlauf in `daten/verlauf.csv`, das Protokoll in `daten/ereignisse.csv`.

## Kennzahlen

- **Projekte:** 3685 (+111 seit 2026-12-01)
- **davon mit Aufstellungsbeschluss:** 1558 (+37 seit 2026-12-01)
- **Phase noch unklar:** 1074 Projekte (+45 seit 2026-12-01); 1335 Beschlüsse mit unklarem Typ (+26 seit 2026-12-01)
- **Beschlüsse insgesamt:** 6283 (+170 seit 2026-12-01)
- **Quellen nach Art:** homepage 10165, amtsblatt 4730, sessionnet 630, auto 519, oparl 162, html 28, ihk 19, portal 10, bremen 1
- **Quellen:** 16264 angebunden, davon 15617 schon abgefragt, 6466 in den letzten 2 Tagen; letzter Abruf 2026-12-02
- **Gemeinden:** 11494 bekannt, 11471 geprüft (1651 mit RIS, 9237 ohne erkanntes RIS, 320 ohne Homepage, 263 gesperrt), 23 noch nie geprüft

## Trefferquote gegenüber der Erwartung (MaStR)

Erwartung: 2352 Gemeinden mit Freiflächen-PV ab 1 MW, im MaStR seit 2021 registriert (mindestens 2848 Parks). Wo ein Park gebaut oder geplant wird, gab es meist einen Bebauungsplan und damit einen Aufstellungsbeschluss. Das ist eine Näherung, kein Soll.

| Maß | Wert | Bedeutung |
|---|---|---|
| Gesamt-Trefferquote | 642 von 2352 = 27.3 % | Gemeinden mit MaStR-Freiflächenpark, für die das Register ein Projekt hat |
| Erreichbarkeit | 938 von 2352 = 39.9 % | Gemeinden, deren RIS angebunden ist (Treffer oder nicht) |
| Trefferquote bei erreichbarer Quelle | 642 von 938 = 68.4 % | Wo wir suchen können: wie oft finden wir etwas? |
| Register-Gemeinden außerhalb der MaStR-Liste | 1044 von 1686 | Gemeinden mit Projekt im Register, aber ohne MaStR-Freiflächenpark ab 1 MW: Frühphase, noch nicht registriert (der eigentliche Mehrwert) oder Namensabgleich |

Gesamt = Erreichbarkeit × Trefferquote bei Quelle (39.9 % × 68.4 %). Der Verlust liegt also vor allem bei der Erreichbarkeit, nicht beim Filter.

**Grobe Hochrechnung:** Wären alle 2352 Gemeinden erreichbar und die Trefferquote bliebe bei 68.4 %, ergäbe das etwa 1610 Gemeinden mit Projekt (heute 642). Die Quote ist vermutlich zu niedrig angesetzt: Aufstellungsbeschlüsse vor 2022 sind nicht erfasst, und privilegierte Anlagen haben keinen Beschluss. Andererseits sind Projekte, die noch nicht im MaStR stehen (genau die Frühphase), in der Erwartung gar nicht enthalten. Die wahre Zahl liegt also eher darüber.

Je Bundesland (MaStR-Gemeinden):

| Land | MaStR-Gemeinden | im Register | Quelle ohne Treffer | kein RIS | ungeprüft | sonstige | Treffer | erreichbar |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Baden-Württemberg | 237 | 99 | 18 | 112 | 1 | 7 | 41.8 % | 49.4 % |
| Bayern | 835 | 239 | 89 | 481 | 5 | 21 | 28.6 % | 39.3 % |
| Berlin | 1 | 0 | 1 | 0 | 0 | 0 | 0.0 % | 100.0 % |
| Brandenburg | 132 | 47 | 6 | 77 | 0 | 2 | 35.6 % | 40.2 % |
| Hamburg | 1 | 0 | 1 | 0 | 0 | 0 | 0.0 % | 100.0 % |
| Hessen | 96 | 28 | 10 | 57 | 0 | 1 | 29.2 % | 39.6 % |
| Mecklenburg-Vorpommern | 147 | 29 | 13 | 104 | 0 | 1 | 19.7 % | 28.6 % |
| Niedersachsen | 153 | 43 | 27 | 72 | 0 | 11 | 28.1 % | 45.8 % |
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
| Baden-Württemberg | 1994 | 1101 | 179 | 894 | 5 | 541 | 231 | 211 | 125 | 60 | 145 |
| Bayern | 3492 | 2205 | 285 | 1723 | 9 | 1004 | 442 | 453 | 149 | 95 | 307 |
| Berlin | 14 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Brandenburg | 622 | 419 | 35 | 367 | 0 | 254 | 100 | 82 | 76 | 29 | 67 |
| Bremen | 6 | 2 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Hamburg | 9 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Hessen | 1216 | 432 | 66 | 356 | 0 | 135 | 62 | 59 | 32 | 11 | 33 |
| Mecklenburg-Vorpommern | 888 | 814 | 91 | 688 | 0 | 142 | 78 | 78 | 32 | 16 | 16 |
| Niedersachsen | 1369 | 1039 | 188 | 733 | 0 | 417 | 202 | 194 | 56 | 46 | 121 |
| Nordrhein-Westfalen | 640 | 396 | 186 | 192 | 0 | 199 | 81 | 73 | 39 | 26 | 61 |
| Rheinland-Pfalz | 2378 | 2307 | 415 | 1869 | 5 | 515 | 175 | 178 | 88 | 47 | 202 |
| Saarland | 95 | 53 | 8 | 32 | 0 | 9 | 2 | 5 | 2 | 1 | 1 |
| Sachsen | 805 | 468 | 22 | 434 | 0 | 121 | 36 | 37 | 38 | 10 | 36 |
| Sachsen-Anhalt | 321 | 227 | 38 | 185 | 0 | 106 | 53 | 42 | 20 | 17 | 27 |
| Schleswig-Holstein | 1317 | 1121 | 101 | 917 | 3 | 119 | 41 | 45 | 38 | 6 | 30 |
| Thüringen | 1098 | 908 | 33 | 847 | 1 | 123 | 55 | 57 | 28 | 10 | 28 |
| **Gesamt** | **16264** | **11494** | **1651** | **9237** | **23** | **3685** | **1558** | **1514** | **723** | **374** | **1074** |

## Was zuletzt passiert ist

- 2026-12-02 · neues Projekt · Südeichsfeld (Thüringen): PV Freiflächenanlage Katharinenberg (Phase: Frühphase)
- 2026-12-02 · neues Projekt · Uder (Thüringen): Errichtung Anlage für Pferdesport (Phase: Frühphase)
- 2026-12-02 · neues Projekt · Großneuhausen (Thüringen): Am Stadtpark (Phase: Unklar)
- 2026-12-02 · neues Projekt · Kölleda (Thüringen): Am Stadtpark (Phase: Frühphase)
- 2026-12-02 · neues Projekt · Brunnhartshausen (Thüringen): Diedorfer Hauptstraße (Phase: Unklar)
- 2026-12-02 · neues Projekt · Langenwetzendorf (Thüringen): Wertbau (Phase: Auslegung/Abwägung)
- 2026-12-02 · Phase geändert · Leinefelde-Worbis (Thüringen): Sachlichen Teilplans Energie: Unklar → Frühphase
- 2026-12-02 · Phase geändert · Kölleda (Thüringen): Bahnhofsviertel: Unklar → Auslegung/Abwägung
- 2026-12-02 · Phase geändert · Hohenfelden (Thüringen): Um-
bau und Nutzungsänderung eines Wohnhauses zur Freien Talschule 
Tonndorf hier: Tektur zum Bauantrag AZ 20210491: Unklar → Satzung/rechtskräftig
- 2026-12-02 · Phase geändert · Kölleda (Thüringen): geerntet: Unklar → Satzung/rechtskräftig
- 2026-12-02 · Phase geändert · Rastenberg (Thüringen): Meiselblick: Unklar → Frühphase
- 2026-12-02 · Aufstellungsbeschluss erkannt · Rastenberg (Thüringen): Meiselblick, Beschluss vom 2024-12-24
- 2026-12-02 · Phase geändert · Neuhaus-Schierschnitz (Thüringen): Solarpark Zedersdorf: Unklar → Frühphase
- 2026-12-02 · Aufstellungsbeschluss erkannt · Neuhaus-Schierschnitz (Thüringen): Solarpark Zedersdorf, Beschluss vom 2024-04-22
- 2026-12-02 · Phase geändert · Kölleda (Thüringen): An der Eisenbahn, Flur 5: Auslegung/Abwägung → Satzung/rechtskräftig
- 2026-12-02 · neues Projekt · Bernburg (Sachsen-Anhalt): Sondergebiet für Photovoltaikanlagen, Alte Ziegelei an 
der Grönaer Landstraße (Phase: Unklar)
- 2026-12-02 · neues Projekt · Wilsdruff (Sachsen): Lebendige Zentren (Phase: Unklar)
- 2026-12-02 · neues Projekt · Pirna (Sachsen): Der Fall Wag-
ner (Phase: Unklar)
- 2026-12-02 · neues Projekt · Oberwiera (Sachsen): Solarpark	
Oberwiera (Phase: Auslegung/Abwägung)
- 2026-12-02 · neues Projekt · Oberwiera (Sachsen): Hauptstraße	16	a (Phase: Unklar)
- 2026-12-02 · neues Projekt · Oberwiera (Sachsen): Oberwiera (Phase: Unklar)
- 2026-12-02 · neues Projekt · Jahnsdorf/Erzgeb. (Sachsen): Agri-Photovoltaikanlage (Phase: Unklar)
- 2026-12-02 · neues Projekt · Bad Düben (Sachsen): Pumptrack- und Dirtanlage Bad Düben (Phase: Unklar)
- 2026-12-02 · neues Projekt · Doberschau-Gaußig (Sachsen): Solarpark Zockauer Straße (Phase: Frühphase)
- 2026-12-02 · Aufstellungsbeschluss erkannt · Bad Düben (Sachsen): PV-Freiflächenanlage Brösen, Beschluss vom unbekanntem Datum
- 2026-12-02 · Aufstellungsbeschluss erkannt · Raschau-Markersbach (Sachsen): Sondergebiet Photovoltaik Raschau-Markers-
bach, Beschluss vom unbekanntem Datum
- 2026-12-02 · neues Projekt · Delve (Schleswig-Holstein): Nordergeest (Phase: Frühphase)
- 2026-12-02 · neues Projekt · Fedderingen (Schleswig-Holstein): Eiderschleife (Phase: Auslegung/Abwägung)
- 2026-12-02 · neues Projekt · Neversdorf (Schleswig-Holstein): Neversdorf (Phase: Unklar)
- 2026-12-02 · neues Projekt · Linden (Schleswig-Holstein): Soll die Gemeinde 
Linden das Vorhaben von zusätzlich bis zu vier Windkraftanla-
gen weiter verfolgen? (Phase: Frühphase)

## Verlauf

| Datum | Projekte | mit Aufst.-Beschl. | Unklar | Beschlüsse | Quellen abgefragt | Gemeinden geprüft | MaStR im Register |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2026-12-02 | 3685 | 1558 | 1074 | 6283 | 15617 | 11471 | 642 |
| 2026-12-01 | 3574 | 1521 | 1029 | 6113 | 15174 | 11471 | 622 |
| 2026-11-30 | 3286 | 1410 | 941 | 5766 | 14722 | 11471 | 558 |
| 2026-11-29 | 3267 | 1354 | 1028 | 5914 | 14037 | 11471 | 558 |
| 2026-11-28 | 2646 | 1165 | 803 | 4471 | 10349 | 11470 | 443 |
| 2026-11-27 | 2499 | 1100 | 770 | 4211 | 9983 | 11470 | 418 |
| 2026-11-26 | 1506 | 625 | 504 | 2549 | 5880 | 9552 | 244 |
| 2026-11-25 | 375 | 147 | 133 | 738 | 114 | 6480 | 46 |

## Offene Hebel (Zahlen von heute)

- 296 MaStR-Gemeinden haben ein angebundenes RIS, aber keinen Treffer: Filter, Zeitraum (ab 2022) und Adapter prüfen.
- 1344 MaStR-Gemeinden ohne erkanntes RIS: Homepage-Crawler (`quellen_homepage.csv`) und Amt-Zuordnung.
- 6 MaStR-Gemeinden noch nie geprüft: Quellensuche läuft täglich weiter.
- 23 Gemeinden insgesamt noch nie geprüft.
- 1074 Projekte mit unklarer Phase: Schritt „Phase nachklären“ (Detailseiten/PDFs).
