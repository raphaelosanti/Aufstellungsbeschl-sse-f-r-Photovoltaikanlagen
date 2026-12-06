#!/usr/bin/env python3
"""Amts-/Verbandsgemeinde-Zuordnung und gezielte Amtsblatt-Suche für die MaStR-Lücken.

Problem: 811 Gemeinden mit Freiflächenpark im Marktstammdatenregister (MaStR), ohne erkanntes RIS und ohne
Amtsblatt-Quelle, bleiben unsichtbar (Trefferquote 9 %). Meist sind es kleine Gemeinden, deren Bekanntmachungen
beim Amt / der Verbandsgemeinde / der Verwaltungsgemeinschaft stehen; die allgemeine Suche schaut aber nur auf die
Startseite der Gemeinde.

Dieses Skript
  1. holt aus Wikidata (P131) die übergeordnete Stelle jeder Gemeinde (ohne Landkreise) mit Homepage
     → daten/gemeinde_amt.csv (ags, gemeinde, land, amt, amt_web),
  2. sucht für die Lücken-Gemeinden (entdeckung/mastr_luecken.csv, Status kein_ris, noch keine Amtsblatt-Quelle)
     die Amtsblatt-/Bekanntmachungsseite auf der Gemeinde-Seite, deren Hauptseite UND der Seite des Amts,
     jeweils auch eine Ebene tiefer (Menüpunkte wie Rathaus/Bekanntmachungen/Aktuelles),
  3. trägt Funde in quellen_amtsblatt.csv ein (eine Amtsblatt-Seite gilt für alle Mitgliedsgemeinden; sie stehen im Hinweis,
     damit die Lücken-Priorität greift).
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import threading
import os
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup

import pv_beschluesse as pv
import quellen_entdecken as qe
from amtsblatt_entdecken import SKIP, beste_verlinkung

MENUE = re.compile(r"rathaus|bekanntmachung|amtlich|aktuelles|buergerservice|bürgerservice|verwaltung|politik|"
                   r"gemeinde(rat)?\b|bauen|planen|veröffentlichung|veroeffentlichung|mitteilung|nachrichten", re.I)
KREIS = re.compile(r"(?i)^(landkreis|kreis|region|städteregion)\b|kreis$|^regierungsbezirk|^bezirk")


def eltern_zuordnung(pfad: str) -> dict[str, dict]:
    zuordnung: dict[str, dict] = {}
    for land, pre in qe.BUNDESLAENDER.items():
        q = f"""
        SELECT ?ags ?name ?web WHERE {{
          ?kind wdt:P439 ?ags . FILTER(STRSTARTS(?ags, "{pre}") && STRLEN(?ags) = 8)
          ?kind wdt:P131 ?item .
          FILTER NOT EXISTS {{ ?item wdt:P439 ?a2 . FILTER(STRLEN(?a2) = 8) }}
          ?item rdfs:label ?name . FILTER(LANG(?name) = "de")
          OPTIONAL {{ ?item wdt:P856 ?web }}
        }}"""
        zeilen = None
        for versuch in range(4):
            try:
                r = requests.post(qe.WIKIDATA, data={"query": q, "format": "json"}, timeout=180,
                                  headers={"User-Agent": pv.USER_AGENT, "Accept": "application/sparql-results+json"})
                r.raise_for_status()
                zeilen = r.json()["results"]["bindings"]
                break
            except (requests.RequestException, ValueError) as e:
                print(f"   Wikidata-Fehler {land} ({e.__class__.__name__}), neuer Versuch")
                time.sleep(20 * (versuch + 1))
        for r in zeilen or []:
            name = r["name"]["value"]
            if KREIS.search(name):
                continue
            ags = r["ags"]["value"]
            web = r.get("web", {}).get("value", "")
            if ags not in zuordnung or (web and not zuordnung[ags]["amt_web"]):
                zuordnung[ags] = {"ags": ags, "land": land, "amt": name, "amt_web": web}
        print(f"   {land}: {sum(1 for z in zuordnung.values() if z['land'] == land)} Gemeinden mit Amt/Verband")
    return zuordnung


FINGERABDRUCK = [
    ("TYPO3", r"typo3"), ("WordPress", r"wp-content|wordpress"), ("Joomla", r"joomla"), ("Drupal", r"drupal"),
    ("Government Site Builder", r"government site builder|govsite|sitepark|infosite"),
    ("Amtsverzeichnis (objekt.php)", r"verzeichnis/objekt\.php"), ("komm.one/KDZ", r"komm\.one|kdz\."),
    ("Wittich", r"wittich"), ("Nussbaum", r"nussbaum"), ("kommunalweb/Gemeindeportal", r"kommunalweb|gemeindeportal"),
    ("regio-cms/IVENTIO/Contao", r"contao|iventio"), ("Kommune.de-Baukasten", r"kommune\.de|gemeinde-?cms"),
    ("Baukasten (jimdo/wix/wordpress.com)", r"jimdo|wixsite|wix\.com|squarespace"),
]


def fingerabdruck(html: str) -> str:
    kopf = html[:60000].lower()
    gefunden = [n for n, rx in FINGERABDRUCK if re.search(rx, kopf)]
    return "; ".join(gefunden) or "unbekannt"


def finde(http: pv.Http, start: str) -> tuple[str | None, str]:
    """Amtsblatt-/Bekanntmachungsseite auf einer Startseite oder eine Ebene darunter (Menüpunkte).
    Liefert (URL oder None, Ausgang): 'nicht_erreichbar' | 'direkt' | 'untermenue' | 'nichts_gefunden' | 'nichts_gefunden|<Fingerabdruck>'"""
    try:
        html = http.get(start, cache=False)
    except Exception:  # noqa: BLE001
        return None, "nicht_erreichbar"
    treffer = beste_verlinkung(html, start)
    if treffer:
        return treffer, "direkt"
    soup = BeautifulSoup(html, "html.parser")
    host = urlparse(start).netloc
    unter = []
    for a in soup.find_all("a", href=True):
        absu = urljoin(start, a["href"]).split("#")[0]
        if urlparse(absu).netloc == host and not SKIP.search(absu) and not re.search(r"\.pdf(\?|$)", absu, re.I) \
                and MENUE.search(a.get_text(" ", strip=True) + " " + urlparse(absu).path):
            unter.append(absu)
    for u in list(dict.fromkeys(unter))[:8]:
        try:
            t = beste_verlinkung(http.get(u, cache=False), u)
        except Exception:  # noqa: BLE001
            continue
        if t:
            return t, "untermenue"
    return None, "nichts_gefunden|" + fingerabdruck(html) + f"|menuepunkte={len(unter)}"


def ris_suche(http: pv.Http, start: str):
    """RIS (SessionNet, OParl, ALLRIS ...) auf der Seite eines Amts/einer Verbandsgemeinde: Links der Seite, danach typische Adressen.
    Viele kleine Gemeinden haben kein eigenes RIS, ihre Beschlüsse stehen im RIS des Amts (z. B. sitzung-mv.de)."""
    try:
        kandidaten = qe.kandidaten(http, start)
        gefunden = next((x for x in (qe.pruefe(http, u) for u in kandidaten) if x), None)
        if not gefunden:
            gefunden = next((x for x in (qe.pruefe(http, u) for u in qe.raten(urlparse(start).netloc)) if x), None)
        return gefunden
    except Exception:  # noqa: BLE001
        return None


speicher_sperre = threading.Lock()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--gemeinden", default=os.path.join("daten", "gemeinden.csv"))
    ap.add_argument("--luecken", default=os.path.join("entdeckung", "mastr_luecken.csv"))
    ap.add_argument("--zuordnung", default=os.path.join("daten", "gemeinde_amt.csv"))
    ap.add_argument("--out", default="quellen_amtsblatt.csv")
    ap.add_argument("--alle", default="quellen_alle.csv")
    ap.add_argument("--bereich", choices=["luecken", "alle"], default="alle",
                    help="luecken: nur MaStR-Lücken; alle: zusätzlich alle übrigen Gemeinden ohne RIS und Amtsblatt-Quelle")
    ap.add_argument("--geprueft", default=os.path.join("daten", "luecken_geprueft.json"))
    ap.add_argument("--parallel", type=int, default=8)
    ap.add_argument("--diagnose", default=os.path.join("entdeckung", "luecken_diagnose"))
    ap.add_argument("--max-minuten", type=float, default=80)
    ap.add_argument("--frist", type=float, default=150.0)
    ap.add_argument("--nachfrist", type=float, default=300.0, help="Sekunden nach Budgetende, dann Notausgang (speichern und beenden)")
    a = ap.parse_args()

    http = pv.Http(pause=0.7)
    print("Hole übergeordnete Stellen aus Wikidata …")
    z = eltern_zuordnung(a.zuordnung)
    gem = {r["ags"].zfill(8): r for r in qe.lade_csv(a.gemeinden)}
    qe.schreibe_csv(a.zuordnung, ["ags", "gemeinde", "land", "amt", "amt_web"],
                    [{**v, "gemeinde": gem.get(ags, {}).get("name", "")} for ags, v in sorted(z.items())])

    rows = {r["url"]: r for r in qe.lade_csv(a.out)}
    mit_amtsblatt = {(pv_norm(r["name"]), r["bundesland"]) for r in rows.values()}
    luecken = [r for r in qe.lade_csv(a.luecken) if r["ris_status"] in ("kein_ris", "gesperrt")
               and (pv_norm(r["gemeinde"]), r["land"]) not in mit_amtsblatt]
    if a.bereich == "alle":
        # Danach alle übrigen Gemeinden ohne RIS und ohne Amtsblatt-Quelle (die MaStR-Lücken bleiben vorn, nach MW sortiert)
        schon = {r["ags"].zfill(8) for r in luecken}
        for g in sorted(gem.values(), key=lambda x: (x["land"], x["name"])):
            if g["ris_status"] == "kein_ris" and g["ags"].zfill(8) not in schon and g["web"] \
                    and (pv_norm(g["name"]), g["land"]) not in mit_amtsblatt:
                luecken.append({"land": g["land"], "gemeinde": g["name"], "landkreis": g["landkreis"], "ags": g["ags"],
                                "web": g["web"], "ris_status": "kein_ris", "mw": ""})
    # Gemeinden, die in den letzten 30 Tagen schon ohne Erfolg geprüft wurden, überspringen (Fortsetzung beim nächsten Lauf)
    geprueft = {}
    try:
        with open(a.geprueft, encoding="utf-8") as f:
            geprueft = json.load(f)
    except (OSError, ValueError):
        pass
    grenze = (dt.date.today() - dt.timedelta(days=30)).isoformat()
    luecken = [r for r in luecken if geprueft.get(r["ags"].zfill(8), "") < grenze]
    print(f"{len(luecken)} Gemeinden ohne Amtsblatt-Quelle zu prüfen ({a.bereich}); "
          f"{sum(1 for r in luecken if r['ags'].zfill(8) in z)} mit Amt/Verband")

    def suche(r: dict):
        http.frist_setzen(a.frist)
        diag = {"land": r["land"], "landkreis": r["landkreis"], "gemeinde": r["gemeinde"], "ags": r["ags"],
                "mw": r["mw"], "amt": "", "web": "", "versuche": "", "ergebnis": "", "gefunden_bei": "", "baukasten": "", "details": ""}
        try:
            amt = z.get(r["ags"].zfill(8), {})
            diag["amt"] = amt.get("amt", "")
            starts = []
            web = r["web"] or gem.get(r["ags"].zfill(8), {}).get("web", "")
            diag["web"] = web
            if web:
                starts.append(("gemeinde", web))
                p = urlparse(web)
                wurzel = f"{p.scheme}://{p.netloc}/"
                if wurzel != web:
                    starts.append(("wurzel", wurzel))
            if amt.get("amt_web") and urlparse(amt["amt_web"]).netloc not in {urlparse(s).netloc for _, s in starts}:
                starts.append(("amt", amt["amt_web"]))
            if not starts:
                diag["ergebnis"] = "keine_homepage"
                return r, None, diag
            versuche, details = [], []
            for art, s_url in starts:
                t, ausgang = finde(http, s_url)
                versuche.append(f"{art}:{ausgang.split('|')[0]}")
                if t:
                    diag.update(ergebnis="gefunden", gefunden_bei=f"{art}/{ausgang}", versuche=" > ".join(versuche))
                    return r, t, diag
                details.append(ausgang)
                if ausgang.startswith("nichts_gefunden") and not diag["baukasten"]:
                    diag["baukasten"] = ausgang.split("|")[1]
            alle_unerreichbar = all(d == "nicht_erreichbar" for d in details)
            diag.update(ergebnis="nicht_erreichbar" if alle_unerreichbar else "nichts_gefunden",
                        versuche=" > ".join(versuche),
                        details=" | ".join(d.replace("|", "/") for d in details if d != "nicht_erreichbar")[:300])
            return r, None, diag
        except TimeoutError:
            diag["ergebnis"] = "zeitlimit"
            return r, None, diag
        finally:
            http.frist_setzen(None)

    start_zeit = time.time()
    ende = start_zeit + a.max_minuten * 60            # Gesamtbudget
    ende_gem = start_zeit + a.max_minuten * 60 * 0.6  # die Gemeinde-Suche darf nur 60 %, Rest für Amt-RIS und Landkreise
    neu = erg = 0
    diagnosen: list[dict] = []
    alle = {r["url"]: r for r in qe.lade_csv(a.alle)}

    def speichern() -> None:
        """Schreibt alle Ergebnisse. Wird nach jeder Phase und vom Notausgang aufgerufen; ein abgebrochener Lauf verliert nichts."""
        with speicher_sperre:
            qe.schreibe_csv(a.alle, qe.QUELLEN_FELDER, sorted(alle.values(), key=lambda x: (x["bundesland"], x["name"])))
            qe.schreibe_csv(a.out, qe.QUELLEN_FELDER, sorted(rows.values(), key=lambda x: (x["bundesland"], x["name"])))
            diagnose_schreiben(list(diagnosen), a.diagnose)
            with open(a.geprueft, "w", encoding="utf-8") as f:
                json.dump(geprueft, f, ensure_ascii=False, sort_keys=True)

    def notausgang() -> None:
        # Hängt ein Abruf (z. B. ein Server, der nie antwortet), wartet ThreadPoolExecutor ewig. Nach Ablauf des Budgets plus
        # Nachfrist (5 Minuten) wird gespeichert und beendet, damit Actions den Lauf nicht nach 100 Minuten ohne Ergebnis abbricht.
        time.sleep(max(0, ende + a.nachfrist - time.time()))
        print("Notausgang: Budget überschritten, Ergebnisse werden gespeichert und der Lauf beendet.", flush=True)
        try:
            speichern()
        finally:
            os._exit(0)
    threading.Thread(target=notausgang, daemon=True).start()
    with ThreadPoolExecutor(max_workers=a.parallel) as pool:
        for von in range(0, len(luecken), a.parallel * 4):
            if time.time() > ende_gem:
                print("Zeitbudget für die Gemeinde-Suche erreicht – Rest beim nächsten Lauf.")
                break
            for r, url, diag in pool.map(suche, luecken[von:von + a.parallel * 4]):
                erg += 1
                diagnosen.append(diag)
                if diag["ergebnis"] != "zeitlimit":
                    geprueft[diag["ags"].zfill(8)] = dt.date.today().isoformat()
                amt = diag["amt"]
                if not url:
                    continue
                zeile = rows.get(url)
                zusatz = "; ".join(x for x in (amt, r["gemeinde"]) if x)
                if zeile:
                    if r["gemeinde"] not in zeile["hinweis"]:
                        zeile["hinweis"] += "; " + zusatz
                else:
                    rows[url] = {"name": r["gemeinde"], "landkreis": r["landkreis"], "typ": "amtsblatt", "url": url,
                                 "bundesland": r["land"], "hinweis": "Amtsblatt/Bekanntmachungen als PDF; Lücken-Suche; " + zusatz}
                    neu += 1
                print(f"{r['land']} / {r['gemeinde']} → {url}", flush=True)
    speichern()
    # --- Amt-/VG-RIS: für jedes Amt, zu dem Lücken-Gemeinden gehören, nach einem RIS suchen --------------------
    amt_gemeinden: dict[str, dict] = {}
    for r in luecken:
        x = z.get(r["ags"].zfill(8), {})
        if x.get("amt_web"):
            e = amt_gemeinden.setdefault(x["amt_web"], {"amt": x["amt"], "land": r["land"], "landkreis": r["landkreis"], "gem": []})
            e["gem"].append(r["gemeinde"])
    bekannt = {qe.norm_basis(u) for u in alle}
    amt_ris = 0
    if time.time() < ende:
        def amt_pruefen(item):
            if time.time() > ende:
                return item, None
            http.frist_setzen(a.frist)
            try:
                return item, ris_suche(http, item[0])
            except TimeoutError:
                return item, None
            finally:
                http.frist_setzen(None)
        with ThreadPoolExecutor(max_workers=a.parallel) as pool:
            for (web, info), ris in pool.map(amt_pruefen, list(amt_gemeinden.items())):
                if not ris:
                    continue
                typ, url = ris
                if qe.norm_basis(url) in bekannt:
                    continue
                bekannt.add(qe.norm_basis(url))
                alle[url] = {"name": info["amt"], "landkreis": info["landkreis"], "typ": typ, "url": url,
                             "bundesland": info["land"],
                             "hinweis": "Amt-RIS (Lücken-Suche); " + "; ".join(info["gem"][:40])}
                amt_ris += 1
                print(f"Amt-RIS: {info['amt']} → {typ} {url}", flush=True)
    speichern()
    print(f"{amt_ris} neue RIS bei Ämtern/Verbandsgemeinden → {a.alle}")

    # --- Amtsblätter der Landkreise, in denen Lücken liegen (z. B. Baugenehmigungen im Kreisamtsblatt) ---------------
    lk_namen = {(norm_(r["landkreis"]), r["land"]) for r in luecken if r["landkreis"]}
    kreise = [v for v in qe.lade_csv("quellen_verwaltung.csv") if v["hinweis"].startswith("Landkreis")
              and any(k[1] == v["bundesland"] and k[0] and k[0] in norm_(v["name"]) for k in lk_namen)]
    lk_neu = 0
    if kreise and time.time() < ende:
        def kreis_pruefen(v):
            if time.time() > ende:
                return v, None
            http.frist_setzen(a.frist)
            try:
                return v, finde(http, v["url"])[0]
            except TimeoutError:
                return v, None
            finally:
                http.frist_setzen(None)
        with ThreadPoolExecutor(max_workers=a.parallel) as pool:
            for v, url in pool.map(kreis_pruefen, kreise):
                if url and url not in rows:
                    rows[url] = {"name": v["name"], "landkreis": v["name"], "typ": "amtsblatt", "url": url,
                                 "bundesland": v["bundesland"], "hinweis": "Landkreis-Amtsblatt (Lücken-Suche); " + v["name"]}
                    lk_neu += 1
                    print(f"Landkreis-Amtsblatt: {v['name']} → {url}", flush=True)
    print(f"{lk_neu} neue Landkreis-Amtsblätter")

    speichern()
    print(f"\n{erg} Gemeinden geprüft, {neu} neue Amtsblatt-Quellen → {a.out}")
    return 0


def diagnose_schreiben(d: list[dict], stamm: str) -> None:
    """CSV je Gemeinde plus Zusammenfassung: Woran scheitert die Suche, und was haben die Fehlschläge gemeinsam?"""
    from collections import Counter
    if not d:
        return
    os.makedirs(os.path.dirname(stamm) or ".", exist_ok=True)
    felder = list(d[0])
    with open(stamm + ".csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=felder)
        w.writeheader()
        w.writerows(d)
    n = len(d)
    erg = Counter(x["ergebnis"] for x in d)
    zeilen = [f"# Lücken-Diagnose ({n} Gemeinden)", "",
              "Ergebnis der Amtsblatt-Suche je Gemeinde. Zeigt, woran es liegt, damit die Lösung für die restlichen Gemeinden"
              " gezielt gebaut werden kann.", "", "## Ergebnis", "", "| Ergebnis | Gemeinden | Anteil |", "|---|---:|---:|"]
    zeilen += [f"| {k} | {v} | {100 * v // n} % |" for k, v in erg.most_common()]
    bei = Counter(x["gefunden_bei"] for x in d if x["ergebnis"] == "gefunden")
    if bei:
        zeilen += ["", "## Wo gefunden wurde (Startseite/Hauptseite/Amt × direkt/Untermenü)", "", "| Fund | Gemeinden |", "|---|---:|"]
        zeilen += [f"| {k} | {v} |" for k, v in bei.most_common()]
    fp = Counter(x["baukasten"] or "unbekannt" for x in d if x["ergebnis"] == "nichts_gefunden")
    if fp:
        zeilen += ["", "## Homepage-Baukasten der Gemeinden ohne Fund (Hauptansatz für gemeinsame Lösungen)", "",
                   "| Baukasten | Gemeinden |", "|---|---:|"]
        zeilen += [f"| {k} | {v} |" for k, v in fp.most_common(15)]
    nach_land = Counter((x["land"], x["ergebnis"]) for x in d)
    zeilen += ["", "## Je Land", "", "| Land | gefunden | nichts gefunden | nicht erreichbar | ohne Amt-Eintrag |", "|---|---:|---:|---:|---:|"]
    for land in sorted({x["land"] for x in d}):
        zeilen.append(f"| {land} | {nach_land[(land, 'gefunden')]} | {nach_land[(land, 'nichts_gefunden')]} | "
                      f"{nach_land[(land, 'nicht_erreichbar')]} | {sum(1 for x in d if x['land'] == land and not x['amt'])} |")
    with open(stamm + ".md", "w", encoding="utf-8") as f:
        f.write("\n".join(zeilen) + "\n")


def norm_(s: str) -> str:
    from mastr_abgleich import norm
    return norm(s)


def pv_norm(s: str) -> str:
    from mastr_abgleich import norm
    return norm(s)


if __name__ == "__main__":
    sys.exit(main())
