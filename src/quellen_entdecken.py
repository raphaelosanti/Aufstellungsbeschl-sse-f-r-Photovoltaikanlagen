"""Quellen finden und pflegen: Befehle entdecken, merge, ris, hessen, amtsblatt, verwaltung."""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import os
import pv_beschluesse as pv
import re
import requests
import sys
import time
from bs4 import BeautifulSoup
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from urllib.parse import urljoin, urlparse


# Befehl entdecken: Gemeinden pruefen und Quellenliste fortschreiben
_DOC_entdecken = """
Quellen-Entdeckung für das PV-Beschlussregister (v2, inkrementell)
==================================================================

Was sich gegenüber v1 ändert:
 * Ergebnis wird direkt in die Master-Liste quellen_alle.csv eingemischt (kein Hand-Kopieren mehr);
   bestehende/manuelle Zeilen bleiben erhalten (auch auskommentierte "# ..."-Zeilen).
 * daten/gemeinden.csv = Gemeinde-Tabelle mit Koordinaten (Wikidata P625) UND Prüfstatus je Gemeinde.
   Daraus bezieht pv_hilfen.py die Koordinaten (kein Nominatim-Zwang mehr).
 * Inkrementell: schon geprüfte Gemeinden werden übersprungen (--recheck-tage), --budget begrenzt
   die Zahl neu geprüfter Gemeinden pro Lauf. Mehrere Läufe arbeiten das Land nach und nach ab.
 * OParl-Endpunktliste des OParl-Projekts wird zugeordnet (Wikidata-ID), ohne Homepage-Crawl.
 * Mehrere Bundesländer: --land alle (Reihenfolge: Brandenburg zuerst).

Aufruf:
    python src/quellen_entdecken.py entdecken --land Brandenburg --budget 50      # Test
    python src/quellen_entdecken.py entdecken --land alle --budget 300            # alle Länder, schrittweise
    python src/quellen_entdecken.py entdecken --nur-gemeinden                     # nur Tabelle/Koordinaten aktualisieren
"""

#!/usr/bin/env python3




WIKIDATA = "https://query.wikidata.org/sparql"
OPARL_ENDPOINTS = "https://raw.githubusercontent.com/OParl/resources/main/endpoints.yml"
# Präfix des amtlichen Gemeindeschlüssels (AGS) je Bundesland; Reihenfolge = Priorität bei "alle"
BUNDESLAENDER = {
    "Brandenburg": "12", "Sachsen-Anhalt": "15", "Mecklenburg-Vorpommern": "13", "Sachsen": "14",
    "Thüringen": "16", "Niedersachsen": "03", "Schleswig-Holstein": "01", "Nordrhein-Westfalen": "05",
    "Hessen": "06", "Rheinland-Pfalz": "07", "Baden-Württemberg": "08", "Bayern": "09",
    "Saarland": "10", "Berlin": "11", "Hamburg": "02", "Bremen": "04",
}
GEM_FELDER = ["qid", "ags", "name", "landkreis", "land", "amt", "web", "lat", "lon",
              "ris_url", "ris_typ", "ris_status", "geprueft_am"]
QUELLEN_FELDER = ["name", "landkreis", "typ", "url", "bundesland", "hinweis"]

RIS_HREF = re.compile(
    r"ratsinfo|buergerinfo|buerger-?info|sitzungsdienst|sessionnet|allris|si0040|si0046|gr0040|"
    r"oparl|mandatos|kommunalportal|sdnet|ratsinformation|/bi/|sitzungskalender|gremieninfo", re.I)
RIS_TEXT = re.compile(
    r"ratsinfo|bürgerinfo|buergerinfo|sitzungsdienst|sitzungskalender|gremieninfo|ratsinformation|"
    r"bürgerinformation|allris|sitzungen|gremien|sitzungstermine", re.I)
SUBDOMAINS = ["ratsinfo", "buergerinfo", "sessionnet", "sitzung", "bi", "ris", "sitzungsdienst",
              "ratsinformation", "session", "allris", "gremien", "sitzungen", "rats-info", "bis"]
PFADE = ["bi/", "buergerinfo/", "sessionnet/", "ratsinfo/", "allris/", "session/", "ratsinformationssystem/",
         "sitzungsdienst/", "gremien/"]
# Gehostete RIS-Anbieter: Links auf diese Hosts sind (fast) immer ein RIS der Gemeinde
ANBIETER_HOST = re.compile(
    r"(ratsinfo-online\.net|sitzung-online\.de|ratsinfomanagement\.net|more-rubin\d*\.de|"
    r"session\.[a-z0-9-]+\.de|sdnet\.|kommunalweb\.de|buergerinfoportal|ris-portal|ratsinfo\.|"
    r"sitzungsdienst\.|buergerinfo\.|allris\.|\bsessionnet\.|\bbi\.[a-z0-9-]+\.(de|net)|"
    r"gremieninfo|ratsinformation\.)", re.I)
# Anbieter, die wir (noch) nicht auslesen können – nur zur Statistik in 'hinweis'
ANBIETER_UNBEKANNT = re.compile(r"(kdz|komm\.one|gemeinde-?portal|vgem|amt-?portal|ratsinfo\.at)", re.I)


# --------------------------------------------------------------------------- #
# Gemeinden aus Wikidata (inkl. Koordinaten)
# --------------------------------------------------------------------------- #
def gemeinden(land: str, ags: str) -> list[dict]:
    query = f"""
    SELECT ?item ?name ?web ?parentName ?coord ?ags WHERE {{
      ?item wdt:P439 ?ags .
      FILTER(STRSTARTS(?ags, "{ags}") && STRLEN(?ags) = 8)
      ?item rdfs:label ?name . FILTER(LANG(?name) = "de")
      OPTIONAL {{ ?item wdt:P856 ?web }}
      OPTIONAL {{ ?item wdt:P625 ?coord }}
      OPTIONAL {{ ?item wdt:P131 ?parent . ?parent rdfs:label ?parentName . FILTER(LANG(?parentName) = "de") }}
    }}"""
    letzter_fehler = None
    for versuch in range(4):
        try:
            r = requests.post(WIKIDATA, data={"query": query, "format": "json"},
                              headers={"User-Agent": pv.USER_AGENT, "Accept": "application/sparql-results+json"},
                              timeout=180)
            r.raise_for_status()
            break
        except requests.RequestException as e:
            letzter_fehler = e
            print(f"   Wikidata-Fehler ({e.__class__.__name__}), neuer Versuch in {20 * (versuch + 1)} s")
            time.sleep(20 * (versuch + 1))
    else:
        raise SystemExit(f"Wikidata nicht erreichbar: {letzter_fehler}")
    out: dict[str, dict] = {}
    for row in r.json()["results"]["bindings"]:
        item = row["item"]["value"]
        g = out.setdefault(item, {"qid": item.rsplit("/", 1)[-1], "ags": row["ags"]["value"],
                                  "name": row["name"]["value"], "web": "", "eltern": set(),
                                  "land": land, "lat": "", "lon": ""})
        if "web" in row and not g["web"]:
            g["web"] = row["web"]["value"]
        if "coord" in row and not g["lat"]:
            m = re.match(r"Point\(([-\d.]+) ([-\d.]+)\)", row["coord"]["value"])
            if m:
                g["lon"], g["lat"] = m.group(1), m.group(2)
        if "parentName" in row:
            g["eltern"].add(row["parentName"]["value"])
    res = []
    for g in out.values():
        eltern = g.pop("eltern")
        g["amt"] = next((e for e in sorted(eltern) if e.startswith("Amt ")), "")
        g["landkreis"] = next((re.sub(r"^Landkreis\s+", "", e) for e in sorted(eltern)
                               if not e.startswith("Amt ") and e != land), "")
        res.append(g)
    return sorted(res, key=lambda g: g["name"])


def lade_csv(pfad: str) -> list[dict]:
    try:
        with open(pfad, encoding="utf-8", newline="") as f:
            return list(csv.DictReader(f))
    except OSError:
        return []


def schreibe_csv(pfad: str, felder: list[str], zeilen: list[dict]) -> None:
    os.makedirs(os.path.dirname(pfad) or ".", exist_ok=True)
    tmp = pfad + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=felder, extrasaction="ignore")
        w.writeheader()
        w.writerows(zeilen)
    os.replace(tmp, pfad)


# --------------------------------------------------------------------------- #
# RIS finden und prüfen (unverändert gegenüber v1)
# --------------------------------------------------------------------------- #
def norm_basis(url: str) -> str:
    p = urlparse(url)
    pfad = p.path
    if not pfad.endswith("/"):
        letzter = pfad.rsplit("/", 1)[-1]
        pfad = pfad.rsplit("/", 1)[0] + "/" if "." in letzter else pfad + "/"
    return f"{p.scheme}://{p.netloc}{pfad}"


def links_der_seite(http: pv.Http, url: str) -> list[tuple[int, str]]:
    try:
        soup = BeautifulSoup(http.get(url), "html.parser")
    except Exception:  # noqa: BLE001
        return []
    res = []
    for a in soup.find_all("a", href=True):
        href = urljoin(url, a["href"]).split("#")[0]
        if not href.startswith("http") or re.search(r"\.(pdf|docx?|xlsx?|jpe?g|png|zip)$", href, re.I):
            continue
        s = (2 if RIS_HREF.search(href) else 0) + (1 if RIS_TEXT.search(a.get_text(" ", strip=True)) else 0)
        if ANBIETER_HOST.search(urlparse(href).netloc):
            s += 3
        if s:
            res.append((s, href))
    return res


def kandidaten(http: pv.Http, home: str) -> list[str]:
    stufe1 = sorted(set(links_der_seite(http, home)), reverse=True)
    cands = [u for _, u in stufe1]
    host = urlparse(home).netloc
    # zweite Ebene: Unterseiten wie "Rathaus", "Politik", "Bürgerservice" (Sitzungsdienst steckt oft dort)
    for s, u in stufe1[:8]:
        if urlparse(u).netloc == host and s <= 2:
            cands += [x for sc, x in links_der_seite(http, u) if sc >= 2]
    for _, u in links_der_seite_menue(http, home)[:6]:
        cands += [x for sc, x in links_der_seite(http, u) if sc >= 2]
    return list(dict.fromkeys(cands))[:14]


MENUE_TEXT = re.compile(r"rathaus|politik|gemeindevertretung|stadtverordneten|gemeinderat|"
                        r"bürgerservice|buergerservice|verwaltung|politik\s*&|stadtrat|kreistag", re.I)


def links_der_seite_menue(http: pv.Http, url: str) -> list[tuple[int, str]]:
    """Links der Startseite auf Menüpunkte wie Rathaus/Politik (gleicher Host)."""
    try:
        soup = BeautifulSoup(http.get(url), "html.parser")
    except Exception:  # noqa: BLE001
        return []
    host = urlparse(url).netloc
    res = []
    for a in soup.find_all("a", href=True):
        href = urljoin(url, a["href"]).split("#")[0]
        if urlparse(href).netloc == host and MENUE_TEXT.search(a.get_text(" ", strip=True)) \
                and not re.search(r"\.(pdf|docx?|jpe?g|png)$", href, re.I):
            res.append((1, href))
    return list(dict.fromkeys(res))


def pruefe(http: pv.Http, url: str):
    base = norm_basis(url)
    if "ratsinfo-online.net" in base:
        return "auto", base
    if re.search(r"sitzung-online\.de|ratsinfomanagement\.net|more-rubin", base, re.I):
        return "auto", base
    try:
        o = pv.oparl_entdecken(http, base)
        if o:
            return "oparl", o
        if pv.ist_sessionnet(http, base):
            return "sessionnet", base
        for p in pv.UEBERSICHT_PFADE:
            u = urljoin(base, p)
            try:
                if pv.DETAIL_LINK_RE.search(http.get(u, cache=False)):
                    return "html", u
            except Exception:  # noqa: BLE001
                continue
    except Exception:  # noqa: BLE001
        pass
    return None


def raten(domain: str) -> list[str]:
    d = domain.removeprefix("www.")
    return [f"https://{s}.{d}/" for s in SUBDOMAINS] + [f"https://{domain}/{p}" for p in PFADE]


# --------------------------------------------------------------------------- #
# OParl-Endpunktliste (liefert vor allem größere Städte; Brandenburg ist dort kaum vertreten)
# --------------------------------------------------------------------------- #
def oparl_endpunkte(http: pv.Http) -> dict[str, tuple[str, str]]:
    """Wikidata-ID -> (Titel, System-URL)."""
    try:
        import yaml
        daten = yaml.safe_load(http.get(OPARL_ENDPOINTS, cache=False))
    except Exception as e:  # noqa: BLE001
        print(f"   ! OParl-Endpunktliste nicht geladen: {e}")
        return {}
    if isinstance(daten, dict):
        daten = next((v for v in daten.values() if isinstance(v, list)), [])
    return {str(x["wd"]): (x.get("title", ""), x["url"])
            for x in daten if isinstance(x, dict) and x.get("wd") and x.get("url")}


# --------------------------------------------------------------------------- #
def amt_zuordnen(tab: dict, laender: list[str], eintragen) -> None:
    """Gemeinden eines Amts/einer Verbandsgemeinde teilen sich das RIS des Amts. Hat eine Gemeinde
    eines Amts ein RIS gefunden, bekommen die übrigen Gemeinden mit demselben Amt dasselbe."""
    je_amt: dict[tuple[str, str], dict] = {}
    for g in tab.values():
        if g["land"] in laender and g["amt"] and g["ris_status"] == "gefunden" and g["ris_url"]:
            je_amt.setdefault((g["land"], g["amt"]), g)
    n = 0
    for g in tab.values():
        if g["land"] not in laender or not g["amt"] or g["ris_status"] in ("gefunden", "gesperrt"):
            continue
        quelle = je_amt.get((g["land"], g["amt"]))
        if quelle:
            eintragen(g, quelle["ris_typ"], quelle["ris_url"])
            n += 1
    if n:
        print(f"Amtsebene: {n} Gemeinden dem RIS ihres Amts zugeordnet")


def homepage_liste(tab: dict, laender: list[str], pfad: str) -> None:
    """Gemeinden ohne RIS, aber mit Homepage -> Quellenliste für den Bekanntmachungs-Crawler (typ 'homepage')."""
    alt = {r["url"]: r for r in lade_csv(pfad)}
    neu = 0
    for g in tab.values():
        if g["land"] not in laender or g["ris_status"] != "kein_ris" or not g["web"]:
            continue
        if g["web"] not in alt:
            alt[g["web"]] = {"name": g["name"], "landkreis": g["landkreis"], "typ": "homepage",
                             "url": g["web"], "bundesland": g["land"], "hinweis": "kein RIS; Bekanntmachungen"}
            neu += 1
    zeilen = sorted(alt.values(), key=lambda r: (r["bundesland"], r["name"]))
    schreibe_csv(pfad, QUELLEN_FELDER, zeilen)
    print(f"Homepage-Quellen: {neu} neu, {len(zeilen)} gesamt → {pfad}")


def main_entdecken() -> int:
    ap = argparse.ArgumentParser(description=_DOC_entdecken, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--land", nargs="+", default=["Brandenburg"], choices=sorted(BUNDESLAENDER) + ["alle"])
    ap.add_argument("--quellen", default="quellen_alle.csv", help="Master-Liste (wird fortgeschrieben)")
    ap.add_argument("--seed", default="quellen_brandenburg.csv", help="wird einmalig übernommen, falls Master fehlt")
    ap.add_argument("--gemeinden", default=os.path.join("daten", "gemeinden.csv"))
    ap.add_argument("--budget", type=int, default=0, help="max. neu geprüfte Gemeinden pro Lauf (0 = alle)")
    ap.add_argument("--recheck-tage", type=int, default=90, help="ohne RIS gefundene Gemeinden erst nach X Tagen erneut")
    ap.add_argument("--raten", action="store_true", help="auch typische Subdomains/Pfade probieren")
    ap.add_argument("--kein-ris-erneut", action="store_true",
                    help="Gemeinden mit Status kein_ris unabhängig vom Alter erneut prüfen (nach Erkennungs-Verbesserung)")
    ap.add_argument("--homepage-quellen", default="quellen_homepage.csv",
                    help="Liste der Gemeinden ohne RIS, deren Homepage nach Bekanntmachungen durchsucht wird")
    ap.add_argument("--nur-gemeinden", action="store_true", help="nur Gemeindetabelle (Koordinaten) aktualisieren")
    ap.add_argument("--pause", type=float, default=0.7)
    ap.add_argument("--parallel", type=int, default=8, help="Gemeinden gleichzeitig prüfen (je Server weiter nacheinander)")
    ap.add_argument("--frist", type=float, default=120.0, help="harte Frist je Gemeinde in Sekunden")
    ap.add_argument("--max-minuten", type=float, default=0, help="danach sauber beenden und speichern (0 = unbegrenzt)")
    a = ap.parse_args()

    http = pv.Http(pause=a.pause)
    heute = dt.date.today()
    laender = list(BUNDESLAENDER) if "alle" in a.land else a.land

    # --- Master-Quellenliste laden (oder aus Seed starten)
    quellen = lade_csv(a.quellen) or lade_csv(a.seed)
    quellen = [{k: (r.get(k) or "") for k in QUELLEN_FELDER} for r in quellen]
    bekannt = {norm_basis(q["url"]): q for q in quellen if q["url"]}

    # --- Gemeindetabelle aktualisieren (Wikidata, 1 Abfrage je Land)
    tab = {r["ags"]: r for r in lade_csv(a.gemeinden)}
    for land in laender:
        print(f"Lade Gemeinden {land} aus Wikidata …")
        for g in gemeinden(land, BUNDESLAENDER[land]):
            alt = tab.get(g["ags"], {})
            tab[g["ags"]] = {**{k: alt.get(k, "") for k in GEM_FELDER}, **{k: g[k] for k in
                             ("qid", "ags", "name", "landkreis", "land", "amt", "web", "lat", "lon")}}
        schreibe_csv(a.gemeinden, GEM_FELDER, sorted(tab.values(), key=lambda r: (r["land"], r["name"])))
    print(f"   {sum(1 for r in tab.values() if r['land'] in laender)} Gemeinden in der Tabelle")
    if a.nur_gemeinden:
        return 0

    def sichern() -> None:
        schreibe_csv(a.quellen, QUELLEN_FELDER, quellen)
        schreibe_csv(a.gemeinden, GEM_FELDER, sorted(tab.values(), key=lambda r: (r["land"], r["name"])))

    def eintragen(g: dict, typ: str, url: str, erlaubt: bool = True) -> None:
        basis = norm_basis(url)
        g.update(ris_url=url, ris_typ=typ, ris_status="gefunden" if erlaubt else "gesperrt",
                 geprueft_am=heute.isoformat())
        if basis in bekannt:
            hin = bekannt[basis]
            if g["name"] not in hin["hinweis"]:
                hin["hinweis"] = (hin["hinweis"] + "; " if hin["hinweis"] else "") + g["name"]
            return
        name = g["amt"] or g["name"]
        zeile = {"name": name if erlaubt else f"# {name}", "landkreis": g["landkreis"], "typ": typ, "url": url,
                 "bundesland": g["land"], "hinweis": ("" if erlaubt else "robots.txt verbietet Bots; ") + g["name"]}
        quellen.append(zeile)
        bekannt[basis] = zeile

    # --- OParl-Endpunktliste per Wikidata-ID zuordnen (kein Crawl nötig)
    for qid, (titel, url) in oparl_endpunkte(http).items():
        g = next((r for r in tab.values() if r["qid"] == qid and r["land"] in laender), None)
        if g and g["ris_status"] != "gefunden":
            eintragen(g, "oparl", url)
            print(f"   OParl-Liste: {g['name']} → {url}")

    # --- Gemeinden prüfen
    offen = []
    for land in laender:
        for g in tab.values():
            if g["land"] != land or g["ris_status"] == "gefunden" or g["ris_status"] == "gesperrt":
                continue
            if g["geprueft_am"] and not (a.kein_ris_erneut and g["ris_status"] == "kein_ris"):
                alter = (heute - dt.date.fromisoformat(g["geprueft_am"])).days
                if alter < a.recheck_tage:
                    continue
            offen.append(g)
    if a.budget:
        offen = offen[:a.budget]
    print(f"\n{len(offen)} Gemeinden werden in diesem Lauf geprüft\n")

    def pruefe_gemeinde(g: dict):
        """Läuft im Arbeits-Thread: nur lesen, nichts an gemeinsamen Listen ändern. Harte Frist je Gemeinde."""
        if not g["web"]:
            return ("keine_homepage", None, None, True)
        http.frist_setzen(a.frist)
        try:
            try:
                http.get(g["web"])
            except requests.RequestException:       # Startseite nicht erreichbar: Raten wäre Zeitverschwendung
                return ("kein_ris", None, None, True)
            cands = kandidaten(http, g["web"])
            gefunden = next((x for x in (pruefe(http, u) for u in cands) if x), None)
            if not gefunden:   # Rückfall: typische Subdomains/Pfade raten
                gefunden = next((x for x in (pruefe(http, u) for u in raten(urlparse(g["web"]).netloc)) if x), None)
            if not gefunden:
                return ("kein_ris", None, None, True)
            typ, url = gefunden
            try:
                erlaubt = http._erlaubt(url)
            except Exception:  # noqa: BLE001
                erlaubt = True
            return ("gefunden", typ, url, erlaubt)
        except TimeoutError:
            return ("zeitlimit", None, None, True)
        finally:
            http.frist_setzen(None)

    ende = time.time() + a.max_minuten * 60 if a.max_minuten else None
    fertig = 0
    stueck = max(1, a.parallel) * 4
    with ThreadPoolExecutor(max_workers=max(1, a.parallel)) as pool:
        for von in range(0, len(offen), stueck):
            if ende and time.time() > ende:
                print(f"\nZeitbudget von {a.max_minuten} Minuten erreicht – Rest beim nächsten Lauf.")
                break
            teil = offen[von:von + stueck]
            futs = {pool.submit(pruefe_gemeinde, g): g for g in teil}
            for f in as_completed(futs):
                g = futs[f]
                fertig += 1
                try:
                    status, typ, url, erlaubt = f.result()
                except Exception as e:  # noqa: BLE001
                    print(f"[{fertig}/{len(offen)}] {g['land']} / {g['name']} ! Fehler: {e}")
                    continue
                if status == "keine_homepage":
                    g.update(ris_status="keine_homepage", geprueft_am=heute.isoformat())
                    msg = "– keine Homepage in Wikidata"
                elif status == "gefunden":
                    eintragen(g, typ, url, erlaubt)
                    msg = f"→ {typ} {url}{'' if erlaubt else '  (robots.txt gesperrt)'}"
                elif status == "zeitlimit":     # als geprüft markieren, sonst blockiert sie jeden Lauf; Wiederholung nach recheck-tage
                    g.update(ris_status="kein_ris", geprueft_am=heute.isoformat())
                    msg = f"– Zeitlimit ({a.frist:.0f}s), als kein RIS markiert"
                else:
                    g.update(ris_status="kein_ris", geprueft_am=heute.isoformat())
                    msg = "– kein RIS erkannt"
                print(f"[{fertig}/{len(offen)}] {g['land']} / {g['name']} {msg}", flush=True)
                if fertig % 25 == 0:
                    sichern()
    amt_zuordnen(tab, laender, eintragen)
    sichern()
    homepage_liste(tab, laender, a.homepage_quellen)

    zaehle = {}
    for g in tab.values():
        if g["land"] in laender:
            zaehle[g["ris_status"] or "ungeprüft"] = zaehle.get(g["ris_status"] or "ungeprüft", 0) + 1
    print("\nStatus der Gemeinden:", ", ".join(f"{k}: {v}" for k, v in sorted(zaehle.items())))
    print(f"Master-Liste: {len(quellen)} Zeilen → {a.quellen}")
    print(f"Gemeindetabelle → {a.gemeinden}  (Gemeinden ohne RIS: Status 'kein_ris' / 'keine_homepage')")
    return 0



# Befehl merge: Ergebnisse der Laender-Laeufe zusammenfuehren
# Führt die Ergebnisse der parallelen Länder-Läufe (quellen-entdecken.yml) zusammen.
#
# Jeder Länder-Job startet vom Stand im Repo, arbeitet NUR sein Bundesland ab und liefert seine
# beiden Dateien (quellen_alle.csv, daten/gemeinden.csv) als Artefakt ab:  <shards>/<slug>/...
# Dieses Skript übernimmt aus jedem Shard ausschließlich die Zeilen des eigenen Bundeslands
# und lässt alles andere (andere Länder, manuelle Zeilen) unverändert.
#
# Aufruf:
#     python src/quellen_entdecken.py merge --shards shards --laender "Brandenburg=brandenburg" "Bayern=bayern" ...

#!/usr/bin/env python3




def main_merge() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--shards", default="shards")
    ap.add_argument("--laender", nargs="+", required=True, help='"Bundesland=slug" je Land, das gelaufen ist')
    ap.add_argument("--quellen", default="quellen_alle.csv")
    ap.add_argument("--gemeinden", default=os.path.join("daten", "gemeinden.csv"))
    ap.add_argument("--homepage", default="quellen_homepage.csv")
    a = ap.parse_args()

    quellen = [{k: (r.get(k) or "") for k in QUELLEN_FELDER} for r in lade_csv(a.quellen)]
    gem = {r["ags"]: {k: (r.get(k) or "") for k in GEM_FELDER} for r in lade_csv(a.gemeinden)}

    homepage = [{k: (r.get(k) or "") for k in QUELLEN_FELDER} for r in lade_csv(a.homepage)]
    uebernommen = 0
    for eintrag in a.laender:
        land, _, slug = eintrag.partition("=")
        q_pfad = os.path.join(a.shards, slug, "quellen_alle.csv")
        g_pfad = os.path.join(a.shards, slug, "gemeinden.csv")
        if not (os.path.exists(q_pfad) and os.path.exists(g_pfad)):
            print(f"! {land}: kein Ergebnis (Job fehlgeschlagen/abgebrochen) – Stand bleibt unverändert")
            continue
        neu_q = [{k: (r.get(k) or "") for k in QUELLEN_FELDER} for r in lade_csv(q_pfad)
                 if (r.get("bundesland") or "") == land]
        quellen = [r for r in quellen if r["bundesland"] != land] + neu_q
        neu_g = [r for r in lade_csv(g_pfad) if r.get("land") == land]
        for r in neu_g:
            gem[r["ags"]] = {k: (r.get(k) or "") for k in GEM_FELDER}
        # Homepage-Quellen (Gemeinden ohne RIS, aber mit Homepage) aus der zusammengeführten Tabelle ableiten –
        # unabhängig davon, ob der Länder-Job bis zum Ende durchgelaufen ist
        homepage = [r for r in homepage if r["bundesland"] != land] + [
            {"name": g["name"], "landkreis": g["landkreis"], "typ": "homepage", "url": g["web"],
             "bundesland": land, "hinweis": "kein RIS; Bekanntmachungen"}
            for g in gem.values() if g["land"] == land and g["ris_status"] == "kein_ris" and g["web"]]
        uebernommen += 1
        print(f"{land}: {len(neu_q)} Quellen, {len(neu_g)} Gemeinden übernommen")

    if not uebernommen:
        print("Nichts zu mergen.")
        return 0
    schreibe_csv(a.quellen, QUELLEN_FELDER, quellen)
    schreibe_csv(a.homepage, QUELLEN_FELDER, sorted(homepage, key=lambda r: (r["bundesland"], r["name"])))
    schreibe_csv(a.gemeinden, GEM_FELDER, sorted(gem.values(), key=lambda r: (r["land"], r["name"])))
    return 0



# Befehl ris: Abdeckung und Plattform-Ranking
# RIS-Betreiber-Auswertung für das PV-Beschlussregister
# =====================================================
#
# Liest daten/gemeinden.csv (und quellen_alle.csv) und beantwortet:
#   * Welche Plattform (SessionNet, ALLRIS, ratsinfo-online.net, ...) steckt hinter dem RIS?
#   * Wie viele Gemeinden teilen sich denselben Betreiber (Amt, Verbandsgemeinde, Dienstleister)?
#   * Wo sind die Lücken (nicht geprüft / kein RIS / gesperrt) je Bundesland?
#   * Welcher Adapter würde die meisten zusätzlichen Gemeinden freischalten?
#
# Schreibt:
#   entdeckung/betreiber.csv   eine Zeile je RIS-Betreiber (Host+Pfad) mit Plattform und Gemeindeliste
#   entdeckung/abdeckung.md    Bericht (Länderübersicht, Plattformen, Adapter-Ranking)
#
# Aufruf:
#     python src/quellen_entdecken.py ris
#     python src/quellen_entdecken.py ris --gemeinden daten/gemeinden.csv --quellen quellen_alle.csv
# Nur Standardbibliothek, kein Netzwerkzugriff.

#!/usr/bin/env python3


# Plattform-Erkennung: (Name, Regex auf die URL, hat Adapter in pv_beschluesse.py?)
# Reihenfolge = Priorität. "Dienstleister-OParl" (gemeinsame OParl-Hosts) läuft über den OParl-Adapter.
PLATTFORMEN = [
    ("SessionNet (Somacos)", r"sessionnet|/bi/|buergerinfo|vo0040|si0040|to0040", "ja"),
    ("ALLRIS (CC e-gov)", r"allris|vo020\.asp|si010_e\.asp|/ri/", "teilweise (HTML)"),
    ("ratsinfo-online.net", r"ratsinfo-online\.net", "teilweise (auto)"),
    ("ratsinfomanagement.net (OParl)", r"ratsinfomanagement\.net", "ja (OParl)"),
    ("kdvz-frechen.de (OParl)", r"kdvz-frechen\.de", "ja (OParl)"),
    ("ekom21 (OParl)", r"ekom21\.de", "ja (OParl)"),
    ("gremien.info (OParl)", r"gremien\.info", "ja (OParl)"),
    ("sitzung-online.de", r"sitzung-online\.de", "nein"),
    ("Mandatos", r"mandatos", "nein"),
    ("sdnet / Sitzungsdienst", r"sdnet|sitzungsdienst", "nein"),
    ("Kommunalportal / more!rubin", r"kommunalportal|rubin|more-rubin", "nein"),
    ("OParl (sonstige)", r"oparl", "ja (OParl)"),
]


def plattform(url: str, typ: str) -> tuple[str, str]:
    for name, rx, adapter in PLATTFORMEN:
        if re.search(rx, url, re.I):
            return name, adapter
    if typ == "oparl":
        return "OParl (sonstige)", "ja (OParl)"
    if typ == "sessionnet":
        return "SessionNet (Somacos)", "ja"
    return "unbekannt", "nein"


def betreiber_schluessel(url: str) -> str:
    """Host + erster Pfadabschnitt: unterscheidet z. B. ratsinfo-online.net/<amt>-bi/ je Betreiber."""
    p = urlparse(url if "://" in url else "https://" + url)
    host = p.netloc.lower().removeprefix("www.")
    teile = [t for t in p.path.split("/") if t]
    if host in ("ratsinfo-online.net", "ratsinfomanagement.net", "gremien.info") and teile:
        return f"{host}/{teile[0]}"
    return host + ("/" + teile[0] if teile and teile[0].lower() in ("bi", "ris", "buergerinfo", "ratsinfo") else "")


def lade(pfad: str) -> list[dict]:
    with open(pfad, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def main_ris() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--gemeinden", default="daten/gemeinden.csv")
    ap.add_argument("--quellen", default="quellen_alle.csv")
    ap.add_argument("--out", default="entdeckung")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)

    gem = lade(a.gemeinden)
    quellen = {q["url"]: q for q in lade(a.quellen)} if os.path.exists(a.quellen) else {}

    # --- Lücken je Land -------------------------------------------------
    land = defaultdict(Counter)
    for g in gem:
        st = g["ris_status"] or ("ungeprueft" if not g["geprueft_am"] else "geprueft_ohne_status")
        land[g["land"]][st] += 1
        land[g["land"]]["gesamt"] += 1

    # --- Betreiber bilden -----------------------------------------------
    betr = {}
    for g in gem:
        if not g["ris_url"]:
            continue
        key = betreiber_schluessel(g["ris_url"])
        b = betr.setdefault(key, {
            "betreiber": key, "land": g["land"], "url": g["ris_url"], "typ": g["ris_typ"],
            "status": g["ris_status"], "gemeinden": [], "landkreise": set()})
        b["gemeinden"].append(g["name"])
        b["landkreise"].add(g["landkreis"])
    for b in betr.values():
        b["plattform"], b["adapter"] = plattform(b["url"], b["typ"])
        b["in_quellen"] = "ja" if b["url"] in quellen or any(
            betreiber_schluessel(u) == b["betreiber"] for u in quellen) else "nein"

    with open(os.path.join(a.out, "betreiber.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["betreiber", "bundesland", "plattform", "adapter", "status", "anzahl_gemeinden",
                    "in_quellen_alle", "url", "landkreise", "gemeinden"])
        for b in sorted(betr.values(), key=lambda x: -len(x["gemeinden"])):
            w.writerow([b["betreiber"], b["land"], b["plattform"], b["adapter"], b["status"],
                        len(b["gemeinden"]), b["in_quellen"], b["url"],
                        "; ".join(sorted(b["landkreise"])), "; ".join(sorted(b["gemeinden"]))])

    # --- Plattform-Ranking ----------------------------------------------
    pl = defaultdict(lambda: {"betreiber": 0, "gemeinden": 0, "adapter": ""})
    for b in betr.values():
        p = pl[b["plattform"]]
        p["betreiber"] += 1
        p["gemeinden"] += len(b["gemeinden"])
        p["adapter"] = b["adapter"]

    n = len(gem)
    ungeprueft = sum(c["ungeprueft"] for c in land.values())
    md = [f"# RIS-Abdeckung ({n} Gemeinden)\n",
          f"Geprüft: {n - ungeprueft} | noch nie geprüft: {ungeprueft} "
          f"| RIS-Betreiber bisher: {len(betr)}\n",
          "## Je Bundesland\n",
          "| Land | Gemeinden | RIS gefunden | gesperrt | kein RIS | ungeprüft |",
          "|---|---:|---:|---:|---:|---:|"]
    for l, c in sorted(land.items(), key=lambda kv: -kv[1]["gesamt"]):
        md.append(f"| {l} | {c['gesamt']} | {c['gefunden']} | {c['gesperrt']} | "
                  f"{c['kein_ris'] + c['keine_homepage']} | {c['ungeprueft']} |")
    md += ["\n## Plattformen (nur bereits gefundene RIS)\n",
           "| Plattform | Betreiber | Gemeinden | Adapter vorhanden |", "|---|---:|---:|---|"]
    for name, p in sorted(pl.items(), key=lambda kv: -kv[1]["gemeinden"]):
        md.append(f"| {name} | {p['betreiber']} | {p['gemeinden']} | {p['adapter']} |")
    offen = [(n_, p) for n_, p in pl.items() if p["adapter"] in ("nein", "teilweise (HTML)", "teilweise (auto)")]
    md += ["\n## Adapter-Ranking (fehlend oder nur teilweise)\n"]
    for n_, p in sorted(offen, key=lambda kv: -kv[1]["gemeinden"]):
        md.append(f"- {n_}: {p['gemeinden']} Gemeinden / {p['betreiber']} Betreiber ({p['adapter']})")
    gesperrt = [b for b in betr.values() if b["status"] == "gesperrt"]
    if gesperrt:
        md += ["\n## Per robots.txt gesperrt (Betreiber um Erlaubnis bitten)\n"]
        md += [f"- {b['betreiber']} ({len(b['gemeinden'])} Gemeinden)" for b in gesperrt]
    md.append("\nHinweis: Die Plattformzahlen beruhen nur auf den bisher geprüften Gemeinden. "
              "Sie werden belastbar, sobald quellen_entdecken.py alle Länder durchlaufen hat.\n")
    with open(os.path.join(a.out, "abdeckung.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(md))
    print("\n".join(md))
    return 0



# Befehl hessen: Verzeichnis Bebauungsplaene im Verfahren (Hessen)
_DOC_hessen = """
Hessen: Verzeichnis "Bebauungspläne im Verfahren"  ->  quellen_verzeichnis.csv  (typ = "homepage")
=================================================================================================

bauleitplanung.hessen.de führt je Gemeinde (alphabetisch, A bis Z) Links zu "Bebauungsplan im Verfahren" auf die Seiten
der Gemeinden. Das Land ist nach BauGB verpflichtet, in Aufstellung befindliche Pläne zugänglich zu machen. Das
Verzeichnis liefert für jede hessische Gemeinde die richtige Unterseite, auch ohne RIS. Die Seiten werden vom
Homepage-Crawler (adapter.py) gelesen.

Es wird nur das Verzeichnis abgerufen (wenige Seiten), nicht die Gemeinden selbst.
"""

#!/usr/bin/env python3




START = ["https://bauleitplanung.hessen.de/bebauungsplaene-in-hessen-a-z/a-c",
         "https://bauleitplanung.hessen.de/flaechennutzungsplaene-in-hessen-a-z/a-c"]
GRUPPE = re.compile(r"(bebauungsplaene|flaechennutzungsplaene)-in-hessen-a-z/", re.I)
IM_VERFAHREN = re.compile(r"im verfahren", re.I)


def parse_seite(html: str, basis: str) -> tuple[list[tuple[str, str]], list[str]]:
    """([(Gemeinde, URL)], weitere Verzeichnisseiten)"""
    soup = BeautifulSoup(html, "html.parser")
    funde, weitere = [], []
    for a in soup.find_all("a", href=True):
        absu = urljoin(basis, a["href"]).split("#")[0]
        text = a.get_text(" ", strip=True)
        if IM_VERFAHREN.search(text):
            h = a.find_previous(["h2", "h3", "h4"])
            name = h.get_text(" ", strip=True) if h else ""
            if name and urlparse(absu).scheme in ("http", "https"):
                funde.append((name, absu))
        elif GRUPPE.search(absu) and urlparse(absu).netloc.endswith("bauleitplanung.hessen.de"):
            weitere.append(absu)
    return funde, weitere


def main_hessen() -> int:
    ap = argparse.ArgumentParser(description=_DOC_hessen, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", default="quellen_verzeichnis.csv")
    ap.add_argument("--pause", type=float, default=1.0)
    a = ap.parse_args()
    import pv_beschluesse as pv
    http = pv.Http(pause=a.pause)
    rows = {r["url"]: r for r in lade_csv(a.out)}
    queue, gesehen, neu = list(START), set(), 0
    while queue and len(gesehen) < 60:
        url = queue.pop(0)
        if url in gesehen:
            continue
        gesehen.add(url)
        try:
            html = http.get(url, cache=False)
        except Exception as e:  # noqa: BLE001
            print(f"   ! {url}: {e}")
            continue
        funde, weitere = parse_seite(html, url)
        queue += [w for w in weitere if w not in gesehen]
        for name, link in funde:
            if link not in rows:
                rows[link] = {"name": name, "landkreis": "", "typ": "homepage", "url": link, "bundesland": "Hessen",
                              "hinweis": "Hessen-Verzeichnis: Bebauungsplan im Verfahren"}
                neu += 1
    zeilen = sorted(rows.values(), key=lambda r: r["name"])
    schreibe_csv(a.out, QUELLEN_FELDER, zeilen)
    print(f"Hessen-Verzeichnis: {len(gesehen)} Seiten, {neu} neue Links, {len(zeilen)} gesamt → {a.out}")
    return 0



# Befehl amtsblatt: Amtsblatt-Seiten der Gemeinden finden
_DOC_amtsblatt = """
Amtsblatt-Seiten der Gemeinden finden  ->  quellen_amtsblatt.csv  (typ = "amtsblatt")
=====================================================================================

Für Gemeinden ohne RIS (oder mit durch robots.txt gesperrtem RIS) wird die Startseite abgerufen und nach einem Link
zu Amtsblatt, Mitteilungsblatt oder amtlichen Bekanntmachungen gesucht. Die gefundene Übersichtsseite wird als Quelle
für den Adapter `adapter.py` eingetragen. Mehrere Gemeinden desselben Amts teilen sich eine Quelle.

Pro Lauf werden höchstens --budget Gemeinden geprüft (Standard 2000); geprüfte Gemeinden werden 120 Tage lang nicht
erneut abgerufen (daten/amtsblatt_geprueft.json).
"""

#!/usr/bin/env python3




# Reihenfolge = Priorität
AMTS = [re.compile(p, re.I) for p in (
    r"amtsblatt", r"mitteilungsblatt", r"amtliche[rn]? bekanntmachung", r"amtsbote|gemeindebote|gemeindeanzeiger",
    r"verbandsgemeinde-?kurier|gemeindekurier|amtsanzeiger|wochenblatt", r"bekanntmachungen")]
AUSSCHLUSS = re.compile(r"europ[äa]isch|bundesanzeiger|ministerial|staatsanzeiger|gesetz- und verordnungs|"
                        r"abo|bestell|anzeige aufgeben|werbung|impressum|datenschutz", re.I)
SKIP = re.compile(r"\.(png|jpe?g|gif|svg|css|js|ico|woff2?|zip|mp4|docx?|xlsx?)(\?|$)|mailto:|tel:|javascript:", re.I)
RECHECK_TAGE = 120


def beste_verlinkung(html: str, basis: str) -> str | None:
    soup = BeautifulSoup(html, "html.parser")
    host = urlparse(basis).netloc.removeprefix("www.")
    beste: tuple[int, int, str] | None = None
    for a in soup.find_all("a", href=True):
        absu = urljoin(basis, a["href"]).split("#")[0]
        if SKIP.search(absu):
            continue
        label = a.get_text(" ", strip=True)
        z = f"{label} {absu}"
        if AUSSCHLUSS.search(label) or len(label) > 80 and not AMTS[0].search(absu):
            continue
        for rang, rx in enumerate(AMTS):
            if rx.search(label) or rx.search(urlparse(absu).path):
                gleicher_host = 0 if urlparse(absu).netloc.removeprefix("www.") == host else 1
                kandidat = (rang, gleicher_host, absu)
                if beste is None or kandidat[:2] < beste[:2]:
                    beste = kandidat
                break
    return beste[2] if beste else None


def main_amtsblatt() -> int:
    ap = argparse.ArgumentParser(description=_DOC_amtsblatt, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--gemeinden", default=os.path.join("daten", "gemeinden.csv"))
    ap.add_argument("--out", default="quellen_amtsblatt.csv")
    ap.add_argument("--stand", default=os.path.join("daten", "amtsblatt_geprueft.json"))
    ap.add_argument("--land", nargs="+", default=["alle"])
    ap.add_argument("--budget", type=int, default=2000)
    ap.add_argument("--parallel", type=int, default=8)
    ap.add_argument("--status", nargs="+", default=["kein_ris", "gesperrt"])
    ap.add_argument("--pause", type=float, default=0.7)
    a = ap.parse_args()

    import pv_beschluesse as pv
    http = pv.Http(pause=a.pause)
    heute = dt.date.today()
    stand = json.load(open(a.stand, encoding="utf-8")) if os.path.exists(a.stand) else {}
    rows = {r["url"]: r for r in lade_csv(a.out)}
    gem = lade_csv(a.gemeinden)
    offen = []
    for g in gem:
        if g["ris_status"] not in a.status or not g["web"] or ("alle" not in a.land and g["land"] not in a.land):
            continue
        z = stand.get(g["web"])
        if z and (heute - dt.date.fromisoformat(z)).days < RECHECK_TAGE:
            continue
        offen.append(g)
    offen.sort(key=lambda g: stand.get(g["web"], ""))        # nie geprüfte zuerst
    offen = offen[:a.budget]
    print(f"Amtsblatt-Suche: {len(offen)} Gemeinden in diesem Lauf", flush=True)

    def pruefe(g):
        try:
            html = http.get(g["web"], cache=False)
        except Exception:  # noqa: BLE001
            return g, None, False
        return g, beste_verlinkung(html, g["web"]), True

    neu = 0
    with ThreadPoolExecutor(max_workers=a.parallel) as pool:
        for g, url, erreichbar in pool.map(pruefe, offen):
            if erreichbar:
                stand[g["web"]] = heute.isoformat()
            if url and url not in rows and url.rstrip("/") != g["web"].rstrip("/"):
                rows[url] = {"name": g["name"], "landkreis": g["landkreis"], "typ": "amtsblatt", "url": url,
                             "bundesland": g["land"], "hinweis": "Amtsblatt/Bekanntmachungen als PDF"}
                neu += 1
    os.makedirs(os.path.dirname(a.stand) or ".", exist_ok=True)
    with open(a.stand, "w", encoding="utf-8") as f:
        json.dump(stand, f, ensure_ascii=False, indent=0, sort_keys=True)
    zeilen = sorted(rows.values(), key=lambda r: (r["bundesland"], r["name"]))
    schreibe_csv(a.out, QUELLEN_FELDER, zeilen)
    print(f"Amtsblatt-Quellen: {neu} neu, {len(zeilen)} gesamt → {a.out}; geprüft insgesamt {len(stand)} Gemeinden")
    return 0



# Befehl verwaltung: Landkreise, Aemter und Planungsverbaende
# Landkreise, Ämter/Verbandsgemeinden und Planungsverbände als Quellen (typ = homepage)
# =====================================================================================
#
# Viele kleine Gemeinden veröffentlichen Bekanntmachungen nur über das Amt / die Verbandsgemeinde / die
# Verwaltungsgemeinschaft; Landkreise und Regionale Planungsverbände sind Träger öffentlicher Belange und
# führen oft Listen der Bauleitplanverfahren ihrer Gemeinden. Diese Stellen werden hier aus Wikidata geholt
# und für den Homepage-Crawler (adapter.py) als eigene Quellen angelegt.
#
# Ausgabe: quellen_verwaltung.csv (gleiches Format wie quellen_homepage.csv).
#   * Landkreise/kreisfreie Städte: über den Kreisschlüssel (P439 mit 5 Stellen), Land aus den ersten zwei Ziffern
#   * Gemeindeverbände und Planungsverbände: über die Klasse (P31) mit deutscher Bezeichnung, Land über P131+
#
# Aufruf:  python src/quellen_entdecken.py verwaltung
# Das Protokoll nennt die Zahl der Treffer je Art; liefert eine Abfrage nichts, steht das dort (kein Abbruch).

#!/usr/bin/env python3




LAND_NACH_AGS = {v: k for k, v in BUNDESLAENDER.items()}
KLASSEN = [
    "Verbandsgemeinde", "Verbandsgemeinde in Rheinland-Pfalz", "Verbandsgemeinde in Sachsen-Anhalt",
    "Samtgemeinde", "Samtgemeinde in Niedersachsen",
    "Verwaltungsgemeinschaft", "Verwaltungsgemeinschaft in Bayern", "Verwaltungsgemeinschaft in Sachsen",
    "Verwaltungsgemeinschaft in Thüringen", "Verwaltungsgemeinschaft in Sachsen-Anhalt",
    "vereinbarte Verwaltungsgemeinschaft", "Gemeindeverwaltungsverband", "Verwaltungsverband",
    "Amt in Brandenburg", "Amt in Mecklenburg-Vorpommern", "Amt in Schleswig-Holstein",
    "Regionaler Planungsverband", "Regionale Planungsgemeinschaft", "Planungsverband", "Planungsregion",
    "Regionalverband",
]
ANDERE_LISTEN = ("quellen_homepage.csv", "quellen_verzeichnis.csv", "quellen_ihk.csv", "quellen_amtsblatt.csv")


def sparql(query: str) -> list[dict]:
    for versuch in range(4):
        try:
            r = requests.post(WIKIDATA, data={"query": query, "format": "json"}, timeout=180,
                              headers={"User-Agent": pv.USER_AGENT, "Accept": "application/sparql-results+json"})
            r.raise_for_status()
            return r.json()["results"]["bindings"]
        except (requests.RequestException, ValueError) as e:
            print(f"   Wikidata-Fehler ({e.__class__.__name__}), neuer Versuch in {20 * (versuch + 1)} s")
            time.sleep(20 * (versuch + 1))
    return []


def eltern() -> list[dict]:
    """Übergeordnete Stellen aller Gemeinden (P131): Landkreise, Ämter, Verbandsgemeinden, Verwaltungsgemeinschaften ...
    Unabhängig von Klassenbezeichnungen: alles, was Gemeinde(n) enthält, selbst aber keinen 8-stelligen Gemeindeschlüssel hat.
    Eine Abfrage je Land (nach den ersten zwei Ziffern des Gemeindeschlüssels), damit sie nicht in die Zeitgrenze läuft."""
    out = []
    for land, pre in BUNDESLAENDER.items():
        q = f"""
        SELECT DISTINCT ?item ?name ?web WHERE {{
          ?kind wdt:P439 ?ags . FILTER(STRSTARTS(?ags, "{pre}") && STRLEN(?ags) = 8)
          ?kind wdt:P131 ?item .
          FILTER NOT EXISTS {{ ?item wdt:P439 ?a2 . FILTER(STRLEN(?a2) = 8) }}
          ?item wdt:P856 ?web .
          ?item rdfs:label ?name . FILTER(LANG(?name) = "de")
        }}"""
        zeilen = sparql(q)
        print(f"   {land}: {len(zeilen)} übergeordnete Stellen mit Homepage")
        for r in zeilen:
            n = r["name"]["value"]
            if ist_fremd(n):
                continue
            if re.search(r"(?i)^(landkreis|kreis|region|städteregion)\b|kreis$|^regierungsbezirk|^bezirk", n):
                art = "Landkreis"
            elif re.search(r"(?i)amt|verbandsgemeinde|samtgemeinde|verwaltungsgemeinschaft|verwaltungsverband|gemeindeverband", n):
                art = "Amt/Verbandsgemeinde"
            else:
                art = "Verband/Kreis"
            out.append({"name": n, "url": r["web"]["value"], "land": land, "art": art})
    return out


FREMD = re.compile(r"^(deutschland|frankreich|dänemark|polen|tschechien|niederlande|österreich|schweiz|belgien|luxemburg|"
                   r"département\b.*|woiwodschaft\b.*|provinz\b.*)$", re.I)


def ist_fremd(name: str) -> bool:
    """Bundesländer, Nachbarstaaten und ausländische Gebietskörperschaften sind keine Stellen für Bauleitplanung.
    (Grenzgemeinden haben in Wikidata teils ein Land oder einen Staat als P131-Eltern.)"""
    return bool(FREMD.match(name.strip())) or name.strip() in BUNDESLAENDER


LANDESPLANUNG_SUCHE = [
    "Regionaler Planungsverband", "Regionale Planungsgemeinschaft", "Planungsverband", "Planungsregion", "Regionalverband",
    "Regionalverbund", "Regierung von", "Regierung der", "Regierungspräsidium", "Bezirksregierung", "Landesdirektion",
    "Landesverwaltungsamt", "Amt für Raumordnung", "Landesplanung", "Regionale Planungsstelle", "Raumordnung",
]
LANDESPLANUNG_NAME = re.compile(r"(?i)planungs|regierung|landesdirektion|landesverwaltungsamt|raumordnung|landesplanung|"
                                r"regionalverband|regionalverbund|regionalplan")


def landesplanung() -> list[dict]:
    """Regierungen/Bezirksregierungen, Landesplanungsbehörden und Regionale Planungsverbände.
    Sie geben landesplanerische Beurteilungen und Stellungnahmen zu Freiflächen-PV-Bauleitplänen ab und veröffentlichen
    sie teils mit Gemeindename und Datum, auch wenn die kleine Gemeinde selbst nichts online stellt.
    Gesucht wird über die Wikidata-Namenssuche (EntitySearch), damit keine Klassenbezeichnung stimmen muss;
    das Land kommt aus P131 (Verwaltungsgliederung)."""
    laender = " ".join(f'"{k}"@de' for k in BUNDESLAENDER)
    out, gesehen = [], set()
    for term in LANDESPLANUNG_SUCHE:
        q = f"""
        SELECT DISTINCT ?item ?name ?web ?ln WHERE {{
          SERVICE wikibase:mwapi {{
            bd:serviceParam wikibase:endpoint "www.wikidata.org" ;
                            wikibase:api "EntitySearch" ;
                            mwapi:search "{term}" ;
                            mwapi:language "de" .
            ?item wikibase:apiOutputItem mwapi:item .
          }}
          ?item wdt:P856 ?web .
          ?item rdfs:label ?name . FILTER(LANG(?name) = "de")
          VALUES ?ln {{ {laender} }}
          ?l rdfs:label ?ln .
          ?item wdt:P131* ?l .
        }}"""
        zeilen = sparql(q)
        neu = 0
        for r in zeilen:
            n = r["name"]["value"]
            if r["item"]["value"] in gesehen or not LANDESPLANUNG_NAME.search(n) or ist_fremd(n):
                continue
            gesehen.add(r["item"]["value"])
            out.append({"name": n, "url": r["web"]["value"], "land": r["ln"]["value"], "art": "Landesplanung"})
            neu += 1
        print(f"   Landesplanung «{term}»: {len(zeilen)} Treffer, {neu} neu")
    return out


def verbaende() -> list[dict]:
    klassen = " ".join(f'"{k}"@de' for k in KLASSEN)
    laender = " ".join(f'"{k}"@de' for k in BUNDESLAENDER)
    q = f"""
    SELECT ?item ?name ?web ?klasse ?land WHERE {{
      VALUES ?kl {{ {klassen} }}
      ?k rdfs:label ?kl .
      ?item wdt:P31 ?k .
      ?item wdt:P856 ?web .
      ?item rdfs:label ?name . FILTER(LANG(?name) = "de")
      VALUES ?ln {{ {laender} }}
      ?l rdfs:label ?ln .
      ?item wdt:P131+ ?l .
    }}"""
    out = []
    for r in sparql(q.replace("?klasse ?land", "?kl ?ln")):
        art = "Planungsverband" if re.search("plan|region", r["kl"]["value"], re.I) else "Amt/Verbandsgemeinde"
        out.append({"name": r["name"]["value"], "url": r["web"]["value"], "land": r["ln"]["value"], "art": art})
    return out


def host(url: str) -> str:
    return urlparse(url).netloc.lower().removeprefix("www.")


def main_verwaltung() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="quellen_verwaltung.csv")
    a = ap.parse_args()

    bekannt = set()
    for f in ANDERE_LISTEN + ("quellen_alle.csv",):
        if os.path.exists(f):
            with open(f, encoding="utf-8", newline="") as fh:
                bekannt |= {host(r["url"]) for r in csv.DictReader(fh) if r.get("url")}

    gefunden = eltern()
    print(f"Übergeordnete Stellen (Landkreise, Ämter, Verbände) mit Homepage: {len(gefunden)}  ({dict(Counter(x['art'] for x in gefunden))})")
    v = verbaende()
    print(f"Gemeindeverbände/Planungsverbände mit Homepage: {len(v)}  ({dict(Counter(x['art'] for x in v))})")
    gefunden += v
    lp = landesplanung()
    print(f"Regierungen, Landesplanung, Regionale Planungsverbände mit Homepage: {len(lp)}  ({dict(Counter(x['land'] for x in lp))})")
    gefunden += lp

    zeilen, gesehen = [], set()
    for g in gefunden:
        h = host(g["url"])
        if not h or h in gesehen or h in bekannt:
            continue
        gesehen.add(h)
        hinweis = ("Landkreis: Bauleitplanung/Beteiligung der Träger öffentlicher Belange" if g["art"] in ("Landkreis", "Verband/Kreis")
                   else "Landesplanung: landesplanerische Beurteilungen, Raumordnung und Stellungnahmen zu Bauleitplänen"
                   if g["art"] == "Landesplanung"
                   else "Planungsverband: Verfahren und Stellungnahmen" if g["art"] == "Planungsverband"
                   else "Amt/Verbandsgemeinde: Bekanntmachungen der Mitgliedsgemeinden")
        zeilen.append({"name": g["name"], "landkreis": "",   # leer: die Gemeinde wird im Text gesucht, nicht über den Landkreis eingegrenzt
                        "typ": "homepage", "url": g["url"],
                       "bundesland": g["land"], "hinweis": hinweis})
    zeilen.sort(key=lambda r: (r["bundesland"], r["hinweis"], r["name"]))
    with open(a.out, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=QUELLEN_FELDER)
        w.writeheader()
        w.writerows(zeilen)
    print(f"{len(zeilen)} neue Quellen in {a.out} (schon bekannte Hosts übersprungen: {len(gefunden) - len(zeilen)})")
    print(dict(Counter(z["bundesland"] for z in zeilen)))



BEFEHLE = {
    "entdecken": main_entdecken,
    "merge": main_merge,
    "ris": main_ris,
    "hessen": main_hessen,
    "amtsblatt": main_amtsblatt,
    "verwaltung": main_verwaltung,
}


def main() -> int:
    if len(sys.argv) < 2 or sys.argv[1] not in BEFEHLE:
        print("Aufruf: python src/quellen_entdecken.py <befehl> [Optionen]\nBefehle: " + ", ".join(BEFEHLE))
        return 2
    befehl = sys.argv[1]
    sys.argv = ["python src/quellen_entdecken.py " + befehl] + sys.argv[2:]
    return BEFEHLE[befehl]() or 0


if __name__ == "__main__":
    sys.exit(main())
