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


def finde(http: pv.Http, start: str) -> str | None:
    """Amtsblatt-/Bekanntmachungsseite auf einer Startseite oder eine Ebene darunter (Menüpunkte)."""
    try:
        html = http.get(start, cache=False)
    except Exception:  # noqa: BLE001
        return None
    treffer = beste_verlinkung(html, start)
    if treffer:
        return treffer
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
            return t
    return None


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--gemeinden", default=os.path.join("daten", "gemeinden.csv"))
    ap.add_argument("--luecken", default=os.path.join("entdeckung", "mastr_luecken.csv"))
    ap.add_argument("--zuordnung", default=os.path.join("daten", "gemeinde_amt.csv"))
    ap.add_argument("--out", default="quellen_amtsblatt.csv")
    ap.add_argument("--parallel", type=int, default=8)
    ap.add_argument("--max-minuten", type=float, default=80)
    ap.add_argument("--frist", type=float, default=150.0)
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
    print(f"{len(luecken)} Lücken-Gemeinden ohne Amtsblatt-Quelle; {sum(1 for r in luecken if r['ags'].zfill(8) in z)} mit Amt/Verband")

    def suche(r: dict):
        http.frist_setzen(a.frist)
        try:
            amt = z.get(r["ags"].zfill(8), {})
            starts = []
            web = r["web"] or gem.get(r["ags"].zfill(8), {}).get("web", "")
            if web:
                starts.append(web)
                p = urlparse(web)
                wurzel = f"{p.scheme}://{p.netloc}/"
                if wurzel != web:
                    starts.append(wurzel)
            if amt.get("amt_web") and urlparse(amt["amt_web"]).netloc not in {urlparse(s).netloc for s in starts}:
                starts.append(amt["amt_web"])
            for s in starts:
                t = finde(http, s)
                if t:
                    return r, t, amt.get("amt", "")
            return r, None, amt.get("amt", "")
        except TimeoutError:
            return r, None, ""
        finally:
            http.frist_setzen(None)

    ende = time.time() + a.max_minuten * 60
    neu = erg = 0
    with ThreadPoolExecutor(max_workers=a.parallel) as pool:
        for von in range(0, len(luecken), a.parallel * 4):
            if time.time() > ende:
                print("Zeitbudget erreicht – Rest beim nächsten Lauf.")
                break
            for r, url, amt in pool.map(suche, luecken[von:von + a.parallel * 4]):
                erg += 1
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
    qe.schreibe_csv(a.out, qe.QUELLEN_FELDER, sorted(rows.values(), key=lambda x: (x["bundesland"], x["name"])))
    print(f"\n{erg} Gemeinden geprüft, {neu} neue Amtsblatt-Quellen → {a.out}")
    return 0


def pv_norm(s: str) -> str:
    from mastr_abgleich import norm
    return norm(s)


if __name__ == "__main__":
    sys.exit(main())
