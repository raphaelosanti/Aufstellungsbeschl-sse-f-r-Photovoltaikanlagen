# Stand des PV-Beschlussregisters (30.11.2026)

Diese Datei wird nach jedem Lauf automatisch erzeugt (`stand_bericht.py`). Konzept und Ablauf stehen in `KONZEPT.md`, der Verlauf in `daten/verlauf.csv`, das Protokoll in `daten/ereignisse.csv`.

## Kennzahlen

- **Projekte:** 3286 (+19 seit 2026-11-29)
- **davon mit Aufstellungsbeschluss:** 1410 (+56 seit 2026-11-29)
- **Phase noch unklar:** 941 Projekte (-87 seit 2026-11-29); 1294 Beschlüsse mit unklarem Typ (-192 seit 2026-11-29)
- **Beschlüsse insgesamt:** 5766 (-148 seit 2026-11-29)
- **Quellen nach Art:** homepage 10294, amtsblatt 4338, sessionnet 630, auto 519, oparl 162, html 28, ihk 19, portal 10, bremen 1
- **Quellen:** 16001 angebunden, davon 14722 schon abgefragt, 5812 in den letzten 2 Tagen; letzter Abruf 2026-11-29
- **Gemeinden:** 11494 bekannt, 11471 geprüft (1651 mit RIS, 9237 ohne erkanntes RIS, 320 ohne Homepage, 263 gesperrt), 23 noch nie geprüft

## Trefferquote gegenüber der Erwartung (MaStR)

Erwartung: 2339 Gemeinden mit Freiflächen-PV ab 1 MW, im MaStR seit 2021 registriert (mindestens 2827 Parks). Wo ein Park gebaut oder geplant wird, gab es meist einen Bebauungsplan und damit einen Aufstellungsbeschluss. Das ist eine Näherung, kein Soll.

| Maß | Wert | Bedeutung |
|---|---|---|
| Gesamt-Trefferquote | 558 von 2339 = 23.9 % | Gemeinden mit MaStR-Freiflächenpark, für die das Register ein Projekt hat |
| Erreichbarkeit | 857 von 2339 = 36.6 % | Gemeinden, deren RIS angebunden ist (Treffer oder nicht) |
| Trefferquote bei erreichbarer Quelle | 558 von 857 = 65.1 % | Wo wir suchen können: wie oft finden wir etwas? |
| Register-Gemeinden außerhalb der MaStR-Liste | 955 von 1513 | Gemeinden mit Projekt im Register, aber ohne MaStR-Freiflächenpark ab 1 MW: Frühphase, noch nicht registriert (der eigentliche Mehrwert) oder Namensabgleich |

Gesamt = Erreichbarkeit × Trefferquote bei Quelle (36.6 % × 65.1 %). Der Verlust liegt also vor allem bei der Erreichbarkeit, nicht beim Filter.

**Grobe Hochrechnung:** Wären alle 2339 Gemeinden erreichbar und die Trefferquote bliebe bei 65.1 %, ergäbe das etwa 1523 Gemeinden mit Projekt (heute 558). Die Quote ist vermutlich zu niedrig angesetzt: Aufstellungsbeschlüsse vor 2022 sind nicht erfasst, und privilegierte Anlagen haben keinen Beschluss. Andererseits sind Projekte, die noch nicht im MaStR stehen (genau die Frühphase), in der Erwartung gar nicht enthalten. Die wahre Zahl liegt also eher darüber.

Je Bundesland (MaStR-Gemeinden):

| Land | MaStR-Gemeinden | im Register | Quelle ohne Treffer | kein RIS | ungeprüft | sonstige | Treffer | erreichbar |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Baden-Württemberg | 236 | 92 | 18 | 118 | 1 | 7 | 39.0 % | 46.6 % |
| Bayern | 830 | 185 | 92 | 527 | 5 | 21 | 22.3 % | 33.4 % |
| Berlin | 1 | 0 | 1 | 0 | 0 | 0 | 0.0 % | 100.0 % |
| Brandenburg | 132 | 47 | 6 | 77 | 0 | 2 | 35.6 % | 40.2 % |
| Hamburg | 1 | 0 | 1 | 0 | 0 | 0 | 0.0 % | 100.0 % |
| Hessen | 96 | 28 | 10 | 57 | 0 | 1 | 29.2 % | 39.6 % |
| Mecklenburg-Vorpommern | 147 | 29 | 13 | 104 | 0 | 1 | 19.7 % | 28.6 % |
| Niedersachsen | 152 | 40 | 26 | 75 | 0 | 11 | 26.3 % | 43.4 % |
| Nordrhein-Westfalen | 140 | 21 | 67 | 48 | 0 | 4 | 15.0 % | 62.9 % |
| Rheinland-Pfalz | 173 | 39 | 22 | 112 | 0 | 0 | 22.5 % | 35.3 % |
| Saarland | 24 | 4 | 5 | 13 | 0 | 2 | 16.7 % | 37.5 % |
| Sachsen | 89 | 20 | 10 | 59 | 0 | 0 | 22.5 % | 33.7 % |
| Sachsen-Anhalt | 97 | 13 | 7 | 77 | 0 | 0 | 13.4 % | 20.6 % |
| Schleswig-Holstein | 142 | 21 | 13 | 94 | 0 | 14 | 14.8 % | 23.9 % |
| Thüringen | 79 | 19 | 8 | 51 | 0 | 1 | 24.1 % | 34.2 % |

## Je Bundesland

| Land | Quellen | Gemeinden | RIS | kein RIS | ungeprüft | Projekte | mit Aufst.-Beschl. | Frühphase | Auslegung/Abwägung | Satzung | Unklar |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Baden-Württemberg | 1959 | 1101 | 179 | 894 | 5 | 534 | 230 | 209 | 124 | 57 | 144 |
| Bayern | 3469 | 2205 | 285 | 1723 | 9 | 773 | 361 | 375 | 112 | 62 | 224 |
| Berlin | 14 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Brandenburg | 624 | 419 | 35 | 367 | 0 | 236 | 90 | 77 | 70 | 28 | 61 |
| Bremen | 5 | 2 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Hamburg | 9 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Hessen | 1211 | 432 | 66 | 356 | 0 | 133 | 61 | 58 | 32 | 11 | 32 |
| Mecklenburg-Vorpommern | 877 | 814 | 91 | 688 | 0 | 136 | 76 | 76 | 31 | 16 | 13 |
| Niedersachsen | 1361 | 1039 | 188 | 733 | 0 | 406 | 198 | 189 | 55 | 44 | 118 |
| Nordrhein-Westfalen | 643 | 396 | 186 | 192 | 0 | 189 | 77 | 69 | 37 | 25 | 58 |
| Rheinland-Pfalz | 2385 | 2307 | 415 | 1869 | 5 | 504 | 174 | 177 | 85 | 47 | 195 |
| Saarland | 97 | 53 | 8 | 32 | 0 | 9 | 2 | 5 | 2 | 1 | 1 |
| Sachsen | 770 | 468 | 22 | 434 | 0 | 107 | 32 | 34 | 35 | 10 | 28 |
| Sachsen-Anhalt | 315 | 227 | 38 | 185 | 0 | 73 | 33 | 29 | 14 | 10 | 20 |
| Schleswig-Holstein | 1296 | 1121 | 101 | 917 | 3 | 110 | 37 | 40 | 34 | 5 | 31 |
| Thüringen | 966 | 908 | 33 | 847 | 1 | 76 | 39 | 40 | 13 | 7 | 16 |
| **Gesamt** | **16001** | **11494** | **1651** | **9237** | **23** | **3286** | **1410** | **1378** | **644** | **323** | **941** |

## Was zuletzt passiert ist

- 2026-11-30 · neues Projekt · Buttstädt (Thüringen): Solarpark Ellersleben (Phase: Frühphase)
- 2026-11-30 · neues Projekt · Nohra (Thüringen): Gewerbliche 
Freizeiteinrichtung (Phase: Frühphase)
- 2026-11-30 · neues Projekt · Bad Tabarz (Thüringen): Wind (Phase: Frühphase)
- 2026-11-30 · neues Projekt · Waltershausen (Thüringen): Volkspark­Stadion Gotha (Phase: Satzung/rechtskräftig)
- 2026-11-30 · neues Projekt · Andenhausen (Thüringen): Abenteuerland (Phase: Auslegung/Abwägung)
- 2026-11-30 · neues Projekt · Erfurt (Thüringen): Die neue 9 (Phase: Frühphase)
- 2026-11-30 · Phase geändert · Erfurt (Thüringen): Solarenergetische 
Wohnanlage Volkenroder Weg: Unklar → Auslegung/Abwägung
- 2026-11-30 · neues Projekt · Bördeland (Sachsen-Anhalt): Bauen, Wohnen und dörfliche 
Entwicklung (Phase: Auslegung/Abwägung)
- 2026-11-30 · neues Projekt · Oebisfelde-Weferlingen (Sachsen-Anhalt): Photovoltaikanlage Bösdorf (Phase: Auslegung/Abwägung)
- 2026-11-30 · neues Projekt · Kemberg (Sachsen-Anhalt): klassischen (Phase: Frühphase)
- 2026-11-30 · neues Projekt · Kemberg (Sachsen-Anhalt): - Berücksichtigung der besondere Bedeutung der erneuerbaren Energien 
gem. § 2 EEG 20238: (Phase: Frühphase)
- 2026-11-30 · neues Projekt · Kemberg (Sachsen-Anhalt): Freiflächen- Photovoltaik (Phase: Frühphase)
- 2026-11-30 · neues Projekt · Kemberg (Sachsen-Anhalt): Solarpark Schleesen II (Phase: Frühphase)
- 2026-11-30 · neues Projekt · Osterwieck (Sachsen-Anhalt): Wernigeröder Tor (Phase: Unklar)
- 2026-11-30 · neues Projekt · Osterwieck (Sachsen-Anhalt): Solarpark Osterwieck I (Phase: Frühphase)
- 2026-11-30 · neues Projekt · Osterwieck (Sachsen-Anhalt): Großer Graben  
 Gewässerschautermine UHV „Ilse/Holtemme (Phase: Frühphase)
- 2026-11-30 · neues Projekt · Osterwieck (Sachsen-Anhalt): Energiepark Druiberg (Phase: Auslegung/Abwägung)
- 2026-11-30 · neues Projekt · Bitterfeld-Wolfen (Sachsen-Anhalt): Photovoltaik an der B 184 (Phase: Unklar)
- 2026-11-30 · neues Projekt · Bitterfeld-Wolfen (Sachsen-Anhalt): Photovoltaik Areal E (Phase: Satzung/rechtskräftig)
- 2026-11-30 · neues Projekt · Bitterfeld-Wolfen (Sachsen-Anhalt): FF-PVA (Phase: Unklar)
- 2026-11-30 · neues Projekt · Bitterfeld-Wolfen (Sachsen-Anhalt): Bitterfeld-Wolfen (Phase: Auslegung/Abwägung)
- 2026-11-30 · neues Projekt · Bitterfeld-Wolfen (Sachsen-Anhalt): Osterpaket (Phase: Satzung/rechtskräftig)
- 2026-11-30 · Phase geändert · Bitterfeld-Wolfen (Sachsen-Anhalt): Photovoltaik BRIFA: Unklar → Satzung/rechtskräftig
- 2026-11-30 · Phase geändert · Oschersleben (Sachsen-Anhalt): PV-Park Deponie Hornhausen: Auslegung/Abwägung → Satzung/rechtskräftig
- 2026-11-30 · Phase geändert · Bördeland (Sachsen-Anhalt): Photovoltaikfreiflächenanlage - Bahnhofstraße: Frühphase → Auslegung/Abwägung
- 2026-11-30 · neues Projekt · Thiendorf (Sachsen): Wind-an-Land (Phase: Satzung/rechtskräftig)
- 2026-11-30 · neues Projekt · Schkeuditz (Sachsen): goldenen Steinen (Phase: Unklar)
- 2026-11-30 · neues Projekt · Königstein (Sachsen): Leupoldishain 
Gewerbe II, Bauabschnitt A (Gewerbepark) (Phase: Auslegung/Abwägung)
- 2026-11-30 · neues Projekt · Schkeuditz (Sachsen): Neubau Nahversorger – Am Bornthal (Phase: Frühphase)
- 2026-11-30 · neues Projekt · Schkeuditz (Sachsen): Tannewald mit Stämmerweg (Phase: Auslegung/Abwägung)

## Verlauf

| Datum | Projekte | mit Aufst.-Beschl. | Unklar | Beschlüsse | Quellen abgefragt | Gemeinden geprüft | MaStR im Register |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2026-11-30 | 3286 | 1410 | 941 | 5766 | 14722 | 11471 | 558 |
| 2026-11-29 | 3267 | 1354 | 1028 | 5914 | 14037 | 11471 | 558 |
| 2026-11-28 | 2646 | 1165 | 803 | 4471 | 10349 | 11470 | 443 |
| 2026-11-27 | 2499 | 1100 | 770 | 4211 | 9983 | 11470 | 418 |
| 2026-11-26 | 1506 | 625 | 504 | 2549 | 5880 | 9552 | 244 |
| 2026-11-25 | 375 | 147 | 133 | 738 | 114 | 6480 | 46 |

## Offene Hebel (Zahlen von heute)

- 299 MaStR-Gemeinden haben ein angebundenes RIS, aber keinen Treffer: Filter, Zeitraum (ab 2022) und Adapter prüfen.
- 1412 MaStR-Gemeinden ohne erkanntes RIS: Homepage-Crawler (`quellen_homepage.csv`) und Amt-Zuordnung.
- 6 MaStR-Gemeinden noch nie geprüft: Quellensuche läuft täglich weiter.
- 23 Gemeinden insgesamt noch nie geprüft.
- 941 Projekte mit unklarer Phase: Schritt „Phase nachklären“ (Detailseiten/PDFs).
