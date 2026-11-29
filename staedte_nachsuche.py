#!/usr/bin/env python3
"""Gezielte Nachsuche nach dem Ratsinformationssystem (RIS) größerer Städte.

Die allgemeine Entdeckung findet bei Großstädten oft nichts (eigene Domains, Eigenentwicklungen), obwohl dort ein RIS
existiert: 66 von 107 kreisfreien Städten stehen auf 'kein_ris'. Dieses Skript
  1. holt die Einwohnerzahlen aus Wikidata (daten/einwohner.csv),
  2. prüft für alle kreisfreien Städte und alle Gemeinden ab --ab Einwohnern ohne erkanntes RIS zusätzlich
     stadtnamenbasierte Adressen (ratsinfo.<stadt>.de, <stadt>.more-rubin1.de, ratsinfomanagement.net, …),
  3. trägt Funde in quellen_alle.csv und daten/gemeinden.csv ein,
  4. schreibt entdeckung/staedte_bericht.md: was gefunden wurde und welche Städte weiter fehlen
     (mit Hinweis auf erreichbare, aber nicht erkannte Systeme zur manuellen Prüfung).
"""
from __future__ import annotations

import argparse
import datetime as dt
import os
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from urllib.parse import urlparse

import requests

import pv_beschluesse as pv
import quellen_entdecken as qe

PRAEFIXE = ["ratsinfo", "ris", "risi", "buergerinfo", "sitzung", "session", "sessionnet", "allris", "bi", "gremien",
            "ratsinformation", "sitzungsdienst", "politik", "rathaus", "ratsinformationssystem"]
ANBIETER = ["{s}.more-rubin1.de", "{s}.ratsinfomanagement.net", "{s}.sitzung-online.de", "{s}.ratsinfo-online.net",
            "ratsinfo-{s}.de", "www.ratsinfo-{s}.de", "ris-{s}.de", "buergerinfo-{s}.de", "sitzungsdienst-{s}.de"]
STADT_PRAEFIX = ["ratsinfo", "ris", "buergerinfo", "sessionnet", "session", "ratsinformation", "sitzungsdienst"]


def slugs(name: str) -> list[str]:
    """Mögliche Schreibweisen eines Ortsnamens in Domains."""
    n = name.lower().strip()
    n = re.sub(r"\s*\(.*?\)", "", n)
    ersatz = {"ä": "ae", "ö": "oe", "ü": "ue", "ß": "ss"}
    n = "".join(ersatz.get(c, c) for c in n)
    erste = re.split(r"\s+(am|an|in|im|bei|ob|vor|auf)\s+", n)[0]
    varianten = [n, erste]
    out: list[str] = []
    for v in varianten:
        v = re.sub(r"[^a-z0-9\- ]", "", v).strip()
        for s in (v.replace(" ", ""), v.replace(" ", "-")):
            if s and s not in out:
                out.append(s)
    return out[:4]


def adressen(name: str, web: str) -> list[str]:
    urls: list[str] = []
    if web:
        dom = urlparse(web).netloc
        urls += qe.raten(dom)
        basis = dom.removeprefix("www.")
        urls += [f"https://{p}.{basis}/" for p in ("risi", "politik", "rathaus") if f"https://{p}.{basis}/" not in urls]
    for s in slugs(name):
        urls += [f"https://{p}.{s}.de/" for p in PRAEFIXE]
        urls += [f"https://{a.format(s=s)}/" for a in ANBIETER]
        urls += [f"https://{p}.stadt-{s}.de/" for p in STADT_PRAEFIX]
    return list(dict.fromkeys(urls))


def einwohner_laden(pfad: str) -> dict[str, int]:
    pop: dict[str, int] = {}
    for land, praefix in qe.BUNDESLAENDER.items():
        query = f"""
        SELECT ?ags ?pop ?t WHERE {{
          ?item wdt:P439 ?ags . FILTER(STRSTARTS(?ags, "{praefix}") && STRLEN(?ags) = 8)
          ?item p:P1082 ?st . ?st ps:P1082 ?pop .
          OPTIONAL {{ ?st pq:P585 ?t }}
        }}"""
        for versuch in range(4):
            try:
                r = requests.post(qe.WIKIDATA, data={"query": query, "format": "json"},
                                  headers={"User-Agent": pv.USER_AGENT, "Accept": "application/sparql-results+json"},
                                  timeout=180)
                r.raise_for_status()
                break
            except requests.RequestException as e:
                print(f"   Wikidata-Fehler {land} ({e.__class__.__name__}), neuer Versuch")
                time.sleep(20 * (versuch + 1))
        else:
            continue
        neuest: dict[str, str] = {}
        for row in r.json()["results"]["bindings"]:
            ags = row["ags"]["value"]
            t = row.get("t", {}).get("value", "")
            if ags not in neuest or t > neuest[ags]:
                neuest[ags] = t
                pop[ags] = int(float(row["pop"]["value"]))
        print(f"   {land}: {sum(1 for a in pop if a.startswith(praefix))} Einwohnerzahlen")
    qe.schreibe_csv(pfad, ["ags", "einwohner"], [{"ags": a, "einwohner": p} for a, p in sorted(pop.items())])
    return pop


def sieht_nach_ris_aus(http: pv.Http, url: str) -> bool:
    try:
        text = http.get(url)
    except Exception:  # noqa: BLE001
        return False
    return bool(re.search(r"sitzungskalender|gremien|sitzungen|ratsinfo|bürgerinfo|beschlussvorlage|vorlagen", text, re.I)) \
        and bool(re.search(r"sitzung|vorlage|gremium|ausschuss", text, re.I))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ab", type=int, default=20000, help="Mindestgröße (Einwohner); kreisfreie Städte immer")
    ap.add_argument("--gemeinden", default=os.path.join("daten", "gemeinden.csv"))
    ap.add_argument("--quellen", default="quellen_alle.csv")
    ap.add_argument("--einwohner", default=os.path.join("daten", "einwohner.csv"))
    ap.add_argument("--bericht", default=os.path.join("entdeckung", "staedte_bericht.md"))
    ap.add_argument("--parallel", type=int, default=8)
    ap.add_argument("--frist", type=float, default=240.0)
    ap.add_argument("--max-minuten", type=float, default=90)
    ap.add_argument("--pause", type=float, default=0.5)
    a = ap.parse_args()

    heute = dt.date.today()
    http = pv.Http(pause=a.pause)
    print("Lade Einwohnerzahlen aus Wikidata …")
    pop = einwohner_laden(a.einwohner)
    tab = {r["ags"]: r for r in qe.lade_csv(a.gemeinden)}
    quellen = [{k: (r.get(k) or "") for k in qe.QUELLEN_FELDER} for r in qe.lade_csv(a.quellen)]
    bekannt = {qe.norm_basis(q["url"]): q for q in quellen if q["url"]}

    def gross(g: dict) -> bool:
        ags = g["ags"].zfill(8)
        return ags[5:] == "000" or pop.get(ags, 0) >= a.ab

    ziel = [g for g in tab.values() if gross(g) and g["ris_status"] in ("kein_ris", "") and g["land"]]
    ziel.sort(key=lambda g: -pop.get(g["ags"].zfill(8), 0))
    print(f"{len(ziel)} größere Städte ohne erkanntes RIS werden gezielt nachgesucht")

    def suche(g: dict):
        http.frist_setzen(a.frist)
        try:
            gefunden = None
            if g["web"]:
                gefunden = next((x for x in (qe.pruefe(http, u) for u in qe.kandidaten(http, g["web"])) if x), None)
            ahnlich = []
            if not gefunden:
                for u in adressen(g["name"], g["web"]):
                    r = qe.pruefe(http, u)
                    if r:
                        gefunden = r
                        break
                    if len(ahnlich) < 3 and urlparse(u).netloc not in {urlparse(x).netloc for x in ahnlich} \
                            and sieht_nach_ris_aus(http, u):
                        ahnlich.append(u)
            if gefunden:
                typ, url = gefunden
                try:
                    erlaubt = http._erlaubt(url)
                except Exception:  # noqa: BLE001
                    erlaubt = True
                return ("gefunden", typ, url, erlaubt, ahnlich)
            return ("nichts", None, None, True, ahnlich)
        except TimeoutError:
            return ("zeitlimit", None, None, True, [])
        finally:
            http.frist_setzen(None)

    ergebnis: dict[str, tuple] = {}
    ende = time.time() + a.max_minuten * 60
    with ThreadPoolExecutor(max_workers=max(1, a.parallel)) as pool:
        for von in range(0, len(ziel), a.parallel * 3):
            if time.time() > ende:
                print("Zeitbudget erreicht – Rest beim nächsten Lauf.")
                break
            futs = {pool.submit(suche, g): g for g in ziel[von:von + a.parallel * 3]}
            for f in as_completed(futs):
                g = futs[f]
                try:
                    res = f.result()
                except Exception as e:  # noqa: BLE001
                    print(f"{g['name']} ! Fehler: {e}")
                    continue
                ergebnis[g["ags"]] = res
                status, typ, url, erlaubt, ahnlich = res
                print(f"{g['land']} / {g['name']} ({pop.get(g['ags'].zfill(8), '?')}) → "
                      f"{typ + ' ' + url if status == 'gefunden' else status}"
                      f"{'  ähnlich: ' + ', '.join(ahnlich) if ahnlich else ''}", flush=True)

    neu = 0
    for ags, (status, typ, url, erlaubt, _) in ergebnis.items():
        g = tab[ags]
        if status != "gefunden":
            continue
        basis = qe.norm_basis(url)
        g.update(ris_url=url, ris_typ=typ, ris_status="gefunden" if erlaubt else "gesperrt",
                 geprueft_am=heute.isoformat())
        neu += 1
        if basis in bekannt:
            continue
        name = g["amt"] or g["name"]
        zeile = {"name": name if erlaubt else f"# {name}", "landkreis": g["landkreis"], "typ": typ, "url": url,
                 "bundesland": g["land"],
                 "hinweis": ("" if erlaubt else "robots.txt verbietet Bots; ") + g["name"] + "; Städte-Nachsuche"}
        quellen.append(zeile)
        bekannt[basis] = zeile
    qe.schreibe_csv(a.quellen, qe.QUELLEN_FELDER, quellen)
    qe.schreibe_csv(a.gemeinden, qe.GEM_FELDER, sorted(tab.values(), key=lambda r: (r["land"], r["name"])))

    # --- Bericht ---------------------------------------------------------------------------------------
    alle_gross = [g for g in tab.values() if gross(g)]
    zaehl: dict[str, int] = {}
    for g in alle_gross:
        zaehl[g["ris_status"] or "ungeprüft"] = zaehl.get(g["ris_status"] or "ungeprüft", 0) + 1
    zeilen = [f"# Städte-Nachsuche ({heute.isoformat()})", "",
              f"Betrachtet: kreisfreie Städte und Gemeinden ab {a.ab:,} Einwohnern ({len(alle_gross)}).".replace(",", "."),
              f"Davon neu mit RIS gefunden: **{neu}**. Stand jetzt: "
              + ", ".join(f"{k} {v}" for k, v in sorted(zaehl.items())), "",
              "## Weiter ohne RIS (größte zuerst)", "",
              "| Stadt | Land | Einwohner | Homepage | erreichbar, aber nicht erkannt (manuell prüfen) |", "|---|---|---|---|---|"]
    offen = [g for g in alle_gross if g["ris_status"] != "gefunden"]
    offen.sort(key=lambda g: -pop.get(g["ags"].zfill(8), 0))
    for g in offen:
        ahn = ergebnis.get(g["ags"], (None, None, None, None, []))[4]
        zeilen.append(f"| {g['name']} | {g['land']} | {pop.get(g['ags'].zfill(8), '')} | {g['web']} | "
                      f"{' '.join(ahn)} |")
    os.makedirs(os.path.dirname(a.bericht), exist_ok=True)
    with open(a.bericht, "w", encoding="utf-8") as f:
        f.write("\n".join(zeilen) + "\n")
    print(f"\n{neu} neu gefunden; Bericht → {a.bericht}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
