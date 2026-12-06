"""Diagnose-Sonden (archiviert): Befehle luecken, portale, rubin, xplan."""
from __future__ import annotations

import adapter as ph
import argparse
import csv
import datetime as dt
import os
import pv_beschluesse as pv
import random
import re
import requests
import sys
import time
import urllib.robotparser
from adapter import LINK_HINT, URL_IN_TEXT, _feed_urls
from bs4 import BeautifulSoup
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlencode, urljoin, urlparse


# Befehl luecken: Luecken-Sonde
# Lücken-Sonde: Warum findet der Crawler bei MaStR-Gemeinden mit Freiflächenpark nichts?
# ====================================================================================
#
# Nimmt je Land (Standard: Bayern, Rheinland-Pfalz) die größten und einige zufällige MaStR-Gemeinden ohne Projekt im Register sowie
# einige Gemeinden MIT Treffer als Kontrolle, lässt den echten Homepage-Crawler laufen und protokolliert für jede Gemeinde:
#
#   * Erreichbarkeit der Startseite (HTTP-Status, Weiterleitung, Server, Hinweise auf Bot-Schutz) und robots.txt für unseren User-Agent
#   * jede abgerufene Seite: geladen oder Fehler (Art), Seiten mit PV-Wörtern im Text
#   * was der Crawler daraus gemacht hat (Anzahl Vorlagen, Titel)
#
# Ergebnis: archiv/ergebnisse/luecken_sonde.csv und .md (Auswertung nach Ursache). Es wird nichts umgangen: Bot-Schutz und robots.txt
# werden nur festgestellt, nicht umgangen.
#
# Aufruf: PYTHONPATH=src python archiv/sonden/sonden.py luecken [--laender Bayern,Rheinland-Pfalz] [--top 25] [--zufall 25] [--kontrolle 10]

#!/usr/bin/env python3




WAF = re.compile(r"cloudflare|just a moment|access denied|captcha|akamai|incapsula|sucuri|request blocked|bot", re.I)


class LogHttp(pv.Http):
    """Protokolliert jeden Abruf des Crawlers (die Fehler schluckt der Crawler sonst still)."""

    def __init__(self, **kw):
        super().__init__(**kw)
        self.log: list[tuple[str, str, int, bool]] = []

    def get(self, url, binary=False, cache=True, **kw):
        try:
            r = super().get(url, binary=binary, cache=cache, **kw)
        except Exception as e:  # noqa: BLE001
            code = getattr(getattr(e, "response", None), "status_code", "")
            self.log.append((url, f"{e.__class__.__name__}{':' + str(code) if code else ''}", 0, False))
            raise
        pv_treffer = (not binary) and isinstance(r, str) and bool(pv.PV_RE.search(r))
        self.log.append((url, "ok", len(r), pv_treffer))
        return r


def probe(web: str) -> dict:
    """Startseite und robots.txt mit unserem User-Agent, ohne Umgehungsversuche."""
    out = {"status": "", "final": "", "server": "", "waf": "", "robots": "", "fehler": ""}
    try:
        r = requests.get(web, headers={"User-Agent": pv.USER_AGENT}, timeout=20, allow_redirects=True)
        out.update(status=str(r.status_code), final=r.url[:120], server=r.headers.get("server", "")[:40])
        if r.status_code >= 400 or WAF.search(r.text[:3000]) and len(r.text) < 6000:
            m = WAF.search(r.text[:3000])
            out["waf"] = m.group(0).lower() if m else ""
    except requests.RequestException as e:
        out["fehler"] = e.__class__.__name__
    try:
        p = urlparse(web)
        rr = requests.get(f"{p.scheme}://{p.netloc}/robots.txt", headers={"User-Agent": pv.USER_AGENT}, timeout=15)
        if rr.status_code == 200 and "html" not in rr.headers.get("content-type", "").lower():
            rp = urllib.robotparser.RobotFileParser()
            rp.parse(rr.text.splitlines())
            out["robots"] = "erlaubt" if rp.can_fetch(pv.USER_AGENT, web) else "verboten"
        else:
            out["robots"] = f"keine ({rr.status_code})"
    except requests.RequestException as e:
        out["robots"] = f"Fehler {e.__class__.__name__}"
    return out


def untersuche(r: dict, frist: float) -> dict:
    web = r["web"].strip()
    res = {"gruppe": r["gruppe"], "land": r["land"], "gemeinde": r["gemeinde"], "mw": r.get("mw", ""), "web": web}
    if not web:
        return {**res, "ergebnis": "keine_homepage"}
    res.update({f"probe_{k}": v for k, v in probe(web).items()})
    http = LogHttp(pause=0.7)
    q = pv.Quelle(r["gemeinde"], r.get("landkreis", ""), "homepage", web, r["land"], "homepage", "")
    http.frist_setzen(frist)
    items = []
    try:
        items = list(ph.homepage_vorlagen(http, q, None))
    except TimeoutError:
        res["zeitlimit"] = "ja"
    except Exception as e:  # noqa: BLE001
        res["crawler_fehler"] = e.__class__.__name__
    finally:
        http.frist_setzen(None)
    ok = [x for x in http.log if x[1] == "ok"]
    fehler = Counter(x[1] for x in http.log if x[1] != "ok")
    pv_seiten = [x[0] for x in ok if x[3]]
    res.update(seiten_ok=len(ok), seiten_fehler=sum(fehler.values()), fehlerarten="; ".join(f"{k}×{v}" for k, v in fehler.most_common(4)),
               pv_seiten=len(pv_seiten), pv_urls=" | ".join(pv_seiten[:4]), vorlagen=len(items),
               titel=" | ".join(i["titel"][:60] for i in items[:3]))
    if not ok:
        res["ergebnis"] = "robots_verboten" if res.get("probe_robots") == "verboten" else "nicht_erreichbar"
    elif items:
        res["ergebnis"] = "treffer"
    elif pv_seiten:
        res["ergebnis"] = "PV_gesehen_nichts_extrahiert"
    else:
        res["ergebnis"] = "kein_PV_auf_gecrawlten_seiten"
    return res


def auswahl(a) -> list[dict]:
    rng = random.Random(42)
    luecken = list(csv.DictReader(open(a.luecken, encoding="utf-8")))
    alle = list(csv.DictReader(open(a.gemeinden, encoding="utf-8")))
    lk = {(r["gemeinde"], r["land"]) for r in luecken}
    zeilen = []
    for land in a.laender.split(","):
        L = sorted([r for r in luecken if r["land"] == land and r["web"]], key=lambda r: -float(r["mw"] or 0))
        for r in L[:a.top]:
            zeilen.append({**r, "gruppe": "Lücke (groß)"})
        rest = L[a.top:]
        for r in rng.sample(rest, min(a.zufall, len(rest))):
            zeilen.append({**r, "gruppe": "Lücke (zufällig)"})
        K = [r for r in alle if r["land"] == land and r["web"] and (r["gemeinde"], land) not in lk]
        for r in rng.sample(K, min(a.kontrolle, len(K))):
            zeilen.append({**r, "gruppe": "Kontrolle (Treffer)"})
    return zeilen


def bericht(rows: list[dict], pfad: str) -> None:
    felder = ["gruppe", "land", "gemeinde", "mw", "web", "ergebnis", "probe_status", "probe_final", "probe_server", "probe_waf",
              "probe_robots", "probe_fehler", "seiten_ok", "seiten_fehler", "fehlerarten", "pv_seiten", "pv_urls", "vorlagen",
              "titel", "zeitlimit", "crawler_fehler"]
    with open(pfad + ".csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=felder, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    z = [f"# Lücken-Sonde ({time.strftime('%d.%m.%Y')}, {len(rows)} Gemeinden)", "",
         "Echter Homepage-Crawler, Seite für Seite protokolliert. Zeigt, ob das Problem Erreichbarkeit, Crawl-Tiefe oder Auswertung ist.", ""]
    for land in sorted({r["land"] for r in rows}):
        sub = [r for r in rows if r["land"] == land]
        z += [f"## {land}", "", "| Gruppe | Gemeinden | treffer | PV gesehen, nichts extrahiert | kein PV auf Seiten | nicht erreichbar | robots verboten |",
              "|---|---:|---:|---:|---:|---:|---:|"]
        for g in ("Lücke (groß)", "Lücke (zufällig)", "Kontrolle (Treffer)"):
            s = [r for r in sub if r["gruppe"] == g]
            if s:
                c = Counter(r["ergebnis"] for r in s)
                z.append(f"| {g} | {len(s)} | {c['treffer']} | {c['PV_gesehen_nichts_extrahiert']} | {c['kein_PV_auf_gecrawlten_seiten']} | "
                         f"{c['nicht_erreichbar']} | {c['robots_verboten']} |")
        ne = [r for r in sub if r["ergebnis"] == "nicht_erreichbar"]
        if ne:
            z += ["", f"Nicht erreichbar ({len(ne)}): Ursachen", "", "| Befund | Gemeinden |", "|---|---:|"]
            ursache = Counter((r.get("probe_status") or r.get("probe_fehler") or "?") + (" / WAF " + r["probe_waf"] if r.get("probe_waf") else "")
                              + (" / robots " + r["probe_robots"] if r.get("probe_robots") not in ("erlaubt", "") else "") for r in ne)
            z += [f"| {k} | {v} |" for k, v in ursache.most_common()]
        gs = [r for r in sub if r["ergebnis"] == "PV_gesehen_nichts_extrahiert"]
        if gs:
            z += ["", f"PV-Wörter gesehen, aber nichts übernommen ({len(gs)}), Beispiele:", ""]
            z += [f"- {r['gemeinde']}: {r['pv_urls'].split(' | ')[0]}" for r in gs[:8]]
        z.append("")
    s = [r for r in rows if r.get("seiten_ok") not in (None, "")]
    for g in ("Lücke (groß)", "Lücke (zufällig)", "Kontrolle (Treffer)"):
        x = [int(r["seiten_ok"]) for r in s if r["gruppe"] == g]
        if x:
            z.append(f"- {g}: im Mittel {sum(x) / len(x):.1f} Seiten je Gemeinde geladen")
    with open(pfad + ".md", "w", encoding="utf-8") as f:
        f.write("\n".join(z) + "\n")


def main_luecken() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--laender", default="Bayern,Rheinland-Pfalz")
    ap.add_argument("--top", type=int, default=25)
    ap.add_argument("--zufall", type=int, default=25)
    ap.add_argument("--kontrolle", type=int, default=10)
    ap.add_argument("--luecken", default=os.path.join("entdeckung", "mastr_luecken.csv"))
    ap.add_argument("--gemeinden", default=os.path.join("entdeckung", "mastr_gemeinden.csv"))
    ap.add_argument("--out", default=os.path.join("archiv", "ergebnisse", "luecken_sonde"))
    ap.add_argument("--parallel", type=int, default=6)
    ap.add_argument("--frist", type=float, default=240.0)
    a = ap.parse_args()
    ziele = auswahl(a)
    print(f"{len(ziele)} Gemeinden", flush=True)
    rows = []
    with ThreadPoolExecutor(max_workers=a.parallel) as pool:
        for res in pool.map(lambda r: untersuche(r, a.frist), ziele):
            rows.append(res)
            print(f"{res['land']} / {res['gemeinde']} [{res['gruppe']}] → {res['ergebnis']} (Seiten {res.get('seiten_ok', '-')}, "
                  f"PV-Seiten {res.get('pv_seiten', '-')}, Vorlagen {res.get('vorlagen', '-')})", flush=True)
    bericht(rows, a.out)
    return 0



# Befehl portale: Portal-Sonde
# Portal-Sonde: untersucht die Landesportale aus archiv/sonden/portale.csv und schreibt einen Bericht.
#
# Pro Portal wird geprüft: robots.txt, Startseite (Inhalt oder reine JavaScript-App?), sitemap.xml,
# Feeds, Hinweise auf API-/JSON-Endpunkte und Beispiel-Links. Rohdaten (Startseite, robots.txt)
# liegen danach in archiv/ergebnisse/portale_proben/<portal>/, der Bericht in archiv/ergebnisse/portale_bericht.md.
#
# Aufruf:
#     PYTHONPATH=src python archiv/sonden/sonden.py portale                       # alle Portale aus archiv/sonden/portale.csv
#     PYTHONPATH=src python archiv/sonden/sonden.py portale --portale archiv/sonden/portale.csv --out archiv/ergebnisse
#
# Die Sonde ruft pro Portal nur wenige Seiten ab (robots.txt, Startseite, sitemap.xml) und
# beachtet robots.txt. Ist der Zugriff verboten, wird nur das vermerkt.

#!/usr/bin/env python3




SPA_HINWEISE = [
    (r'id="(?:app|root|__nuxt)"', "SPA-Container (app/root)"),
    (r"__NEXT_DATA__", "Next.js"),
    (r"ng-version|<app-root", "Angular"),
    (r"data-reactroot|react", "React"),
    (r"vue", "Vue"),
]
API_RE = re.compile(r"""(?:["'(=\s])(/(?:api|graphql|rest|ows|wfs|oparl)[\w\-/.?=&]*|[\w\-/.]+\.json)""", re.I)


def slug(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", s.lower()).strip("_")[:60]


def sonde(http: pv.Http, name: str, url: str, outdir: str) -> list[str]:
    p = urlparse(url)
    root = f"{p.scheme}://{p.netloc}"
    d = os.path.join(outdir, "portale_proben", slug(name))
    os.makedirs(d, exist_ok=True)
    z = [f"### {name}", f"- URL: {url}"]

    # robots.txt
    try:
        r = http.s.get(root + "/robots.txt", timeout=15)
        z.append(f"- robots.txt: HTTP {r.status_code}")
        if r.status_code == 200:
            open(os.path.join(d, "robots.txt"), "w", encoding="utf-8").write(r.text[:5000])
            z.append(f"- robots.txt Auszug: `{' | '.join(r.text.splitlines()[:6])[:300]}`")
    except Exception as e:  # noqa: BLE001
        z.append(f"- robots.txt: nicht erreichbar ({type(e).__name__}) -> Portal vermutlich vom Runner aus nicht abrufbar")
    erlaubt = http._erlaubt(url)
    z.append(f"- Abruf für unseren User-Agent erlaubt: {'ja' if erlaubt else '**NEIN (robots.txt verbietet)**'}")
    if not erlaubt:
        z.append("- **Ergebnis: gesperrt.** Betreiber um Erlaubnis bitten oder anderen Weg wählen.\n")
        return z

    # Startseite
    try:
        html = http.get(url, cache=False)
    except Exception as e:  # noqa: BLE001
        z.append(f"- Startseite: Fehler ({type(e).__name__}: {str(e)[:120]})\n")
        return z
    open(os.path.join(d, "start.html"), "w", encoding="utf-8").write(html[:300000])
    soup = BeautifulSoup(html, "html.parser")
    text = pv.html_text(html)
    links = [urljoin(url, a["href"]) for a in soup.find_all("a", href=True)]
    gleich = [u for u in links if urlparse(u).netloc == p.netloc]
    treffer = [u for u in dict.fromkeys(gleich) if LINK_HINT.search(u)]
    skripte = len(soup.find_all("script"))
    spa = [txt for rx, txt in SPA_HINWEISE if re.search(rx, html, re.I)]
    z += [f"- Startseite: {len(html)} Zeichen HTML, {len(text)} Zeichen sichtbarer Text, {skripte} Skripte, "
          f"{len(gleich)} Links auf dem Host, {len(treffer)} davon verfahrensähnlich",
          f"- Hinweise auf JavaScript-Framework: {', '.join(spa) or 'keine'}"]

    # sitemap, Feeds, API-Hinweise
    try:
        sm = http.get(urljoin(root, "/sitemap.xml"), cache=False)
        locs = URL_IN_TEXT.findall(re.sub(r"</?loc>", " ", sm))
        z.append(f"- sitemap.xml: vorhanden, {len(locs)} URLs, Beispiele: " + ", ".join(locs[:3]))
    except Exception:  # noqa: BLE001
        z.append("- sitemap.xml: nicht vorhanden oder nicht abrufbar")
    feeds = _feed_urls(soup, url)
    z.append(f"- Feeds (RSS/Atom/JSON): {', '.join(feeds) if feeds else 'keine'}")
    api = sorted(set(m.group(1) for m in API_RE.finditer(html)))[:10]
    z.append(f"- Hinweise auf API/JSON-Pfade im HTML: {', '.join(api) if api else 'keine'}")
    if treffer:
        z.append("- Beispiel-Links: " + ", ".join(treffer[:5]))

    # Tiefere Proben: Listenseite, Detailseite, ggf. im Browser gerendert (zeigt, ob JavaScript-Details lesbar werden)
    kandidaten = []
    for u in dict.fromkeys(links):
        if urlparse(u).netloc != p.netloc:
            continue
        if re.search(r"/beteiligung/themen(\?format=Bauleit\w*)?$", u, re.I):
            kandidaten.append(("liste", u + ("" if "format=" in u or "bplan" in u else "?format=Bauleitplan")))
        elif re.search(r"/themen/\d+|/verfahren/[\w-]+", u, re.I) and not any(k == "detail" for k, _ in kandidaten):
            kandidaten.append(("detail", u))
    for art, u in kandidaten[:3]:
        try:
            h = http.get(u, cache=False)
        except Exception as e:  # noqa: BLE001
            z.append(f"- Probe {art} {u}: Fehler ({type(e).__name__})")
            continue
        open(os.path.join(d, f"{art}.html"), "w", encoding="utf-8").write(h[:300000])
        t = pv.html_text(h)
        weiter = re.findall(r"(?:page|seite|offset)=\d+", h, re.I)[:3]
        z.append(f"- Probe {art} {u}: {len(h)} Zeichen HTML, {len(t)} Zeichen Text, Blätter-Hinweise: {', '.join(weiter) or 'keine'}")
        if art == "liste":
            ids0 = set(re.findall(r"/themen/(\d+)", h))
            for var in ("page=2", "seite=2", "p=2", "offset=10", "start=10"):
                u2 = u + ("&" if "?" in u else "?") + var
                try:
                    ids2 = set(re.findall(r"/themen/(\d+)", http.get(u2, cache=False)))
                except Exception:  # noqa: BLE001
                    continue
                z.append(f"  - Blättertest {var}: {len(ids2 - ids0)} neue Einträge (Seite 1 hat {len(ids0)})")
            g = http.render(u)
            if g:
                z.append(f"  - Liste im Browser: {len(set(re.findall(r'/themen/(\\d+)', g)))} Einträge")
        if art == "detail":
            g = http.render(u)
            if g:
                open(os.path.join(d, "detail_gerendert.html"), "w", encoding="utf-8").write(g[:300000])
                z.append(f"  - im Browser gerendert: {len(pv.html_text(g))} Zeichen Text (statisch: {len(t)})")
            else:
                z.append("  - Browser nicht verfügbar oder Seite nicht geladen")

    # Urteil
    if len(text) >= 300 and len(treffer) >= 2:
        urteil = "serverseitig gerendert -> allgemeiner Crawler (typ=portal) sollte Treffer finden"
    elif spa or len(text) < 300:
        urteil = "vermutlich JavaScript-App -> eigener Adapter über deren API nötig (API-Hinweise prüfen)"
    else:
        urteil = "unklar -> start.html ansehen"
    z.append(f"- **Ergebnis: {urteil}**\n")
    return z


def main_portale() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--portale", default=os.path.join("archiv", "sonden", "portale.csv"))
    ap.add_argument("--out", default=os.path.join("archiv", "ergebnisse"))
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    http = pv.Http()
    with open(a.portale, encoding="utf-8", newline="") as f:
        zeilen = [r for r in csv.DictReader(f) if r.get("url") and not r["name"].startswith("#")]
    md = [f"# Portal-Sonde ({dt.date.today().isoformat()})\n",
          "Prüft pro Portal robots.txt, Startseite, sitemap.xml, Feeds und API-Hinweise. "
          "Basis für die Entscheidung, ob der allgemeine Portal-Crawler reicht.\n"]
    for r in zeilen:
        print(f"→ {r['name']}")
        md += sonde(http, r["name"], r["url"], a.out)
    pfad = os.path.join(a.out, "portale_bericht.md")
    open(pfad, "w", encoding="utf-8").write("\n".join(md))
    print(f"\nBericht: {pfad}")
    return 0



# Befehl rubin: Rubin-Sonde
# Sonde für more!rubin-Ratsinformationssysteme (more-rubin1.de u. a.).
#
# Für 31 Quellen (rund 67 Gemeinden) haben wir ein RIS gefunden, aber keinen Adapter. Die Entwicklungsumgebung
# erreicht die Seiten nicht; diese Sonde läuft auf dem GitHub-Runner und legt echte Seiten als Vorlage ab
# (archiv/ergebnisse/rubin_proben/<host>/…), damit der Adapter nach dem tatsächlichen HTML gebaut werden kann.
# Sie respektiert robots.txt und die Pause pro Server.

#!/usr/bin/env python3




HINT = re.compile(r"kalender|recherche|suche|vorlage|sitzung|gremi|beschl|tagesordnung|dokument|si0|vo0|to0", re.I)


def main_rubin() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--quellen", default="quellen/alle.csv")
    ap.add_argument("--aus", default=os.path.join("archiv", "ergebnisse", "rubin_proben"))
    ap.add_argument("--anzahl", type=int, default=5)
    ap.add_argument("--seiten", type=int, default=10)
    a = ap.parse_args()

    http = pv.Http(pause=1.0)
    with open(a.quellen, encoding="utf-8") as f:
        ziele = [r for r in csv.DictReader(f) if "more-rubin" in r["url"] and not r["name"].startswith("#")]
    hosts: dict[str, dict] = {}
    for r in ziele:
        hosts.setdefault(urlparse(r["url"]).netloc, r)
    bericht = [f"# more!rubin-Sonde\n\n{len(ziele)} Quellen, {len(hosts)} Hosts; geprüft: {min(a.anzahl, len(hosts))}\n"]
    for host, r in list(hosts.items())[:a.anzahl]:
        ordner = os.path.join(a.aus, host)
        os.makedirs(ordner, exist_ok=True)
        bericht.append(f"## {host} ({r['name']}, {r['bundesland']})\n")
        queue, gesehen, n = [r["url"]], set(), 0
        while queue and n < a.seiten:
            url = queue.pop(0).split("#")[0]
            if url in gesehen:
                continue
            gesehen.add(url)
            try:
                html = http.get(url, cache=False)
            except Exception as e:  # noqa: BLE001
                bericht.append(f"- {url}: FEHLER {e.__class__.__name__}")
                continue
            n += 1
            name = re.sub(r"[^\w.-]+", "_", urlparse(url).path.strip("/") + "_" + urlparse(url).query)[:80] or "start"
            with open(os.path.join(ordner, f"{n:02d}_{name}.html"), "w", encoding="utf-8") as f:
                f.write(html[:400_000])
            soup = BeautifulSoup(html, "html.parser")
            titel = soup.title.get_text(strip=True) if soup.title else ""
            bericht.append(f"- {url}: {len(html)} Zeichen, Titel „{titel}“")
            for x in soup.find_all("a", href=True):
                absu = urljoin(url, x["href"]).split("#")[0]
                if urlparse(absu).netloc == host and HINT.search(absu + " " + x.get_text(" ", strip=True)) \
                        and not re.search(r"\.(pdf|png|jpe?g|css|js|ico)(\?|$)", absu, re.I):
                    queue.append(absu)
        bericht.append("")
    os.makedirs(a.aus, exist_ok=True)
    with open(os.path.join(a.aus, "BERICHT.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(bericht) + "\n")
    print("\n".join(bericht))
    return 0



# Befehl xplan: XPlanung-Sonde
_DOC_xplan = """
XPlanung-Sonde: Welche Geodienste liefern das Datum des Aufstellungsbeschlusses?  ->  archiv/ergebnisse/xplan_bericht.md
===============================================================================================================

Der Standard XPlanung kennt am Bebauungsplan (xplan:BP_Plan) die Felder aufstellungsbeschlussDatum,
auslegungsStartDatum, satzungsbeschlussDatum und inkrafttretensDatum. Ein Dienst, der diese Felder füllt, wäre eine
strukturierte Quelle ohne Textauswertung. Die Sonde prüft je Dienst aus archiv/sonden/xplan_dienste.csv:

  * GetCapabilities erreichbar? Welche Feature-Typen?
  * Anzahl Objekte je Typ (resultType=hits)
  * Stichprobe (bis 50 Objekte): kommen die Felder name, aufstellungsbeschlussDatum, rechtsstand vor und sind sie gefüllt?
  * Treffer mit PV-Bezug in Name/Beschreibung in der Stichprobe
  * OGC-API-Features (z. B. NRW): Sammlungen und Stichprobe

Das Ergebnis entscheidet, ob sich ein Adapter lohnt. Die Sonde ruft je Dienst nur wenige Anfragen ab, beachtet robots.txt
und den Abstand pro Server.
"""

#!/usr/bin/env python3



FELDER = ["aufstellungsbeschlussDatum", "auslegungsStartDatum", "satzungsbeschlussDatum", "inkrafttretensDatum",
          "rechtsstand", "planArt", "name", "beschreibung"]


def _tags(xml: str, tag: str) -> list[str]:
    return re.findall(rf"<(?:[\w\-]+:)?{tag}(?:\s[^>]*)?>([^<]*)</(?:[\w\-]+:)?{tag}>", xml)


def sonde_wfs(http, name: str, url: str, max_typen: int = 4) -> list[str]:
    out: list[str] = []
    basis = url.split("?")[0]
    try:
        cap = http.get(basis + "?" + urlencode({"SERVICE": "WFS", "REQUEST": "GetCapabilities", "VERSION": "2.0.0"}),
                       cache=False)
    except Exception as e:  # noqa: BLE001
        return [f"- GetCapabilities nicht abrufbar: {e}"]
    typen = re.findall(r"<(?:\w+:)?FeatureType>\s*<(?:\w+:)?Name>([^<]+)</", cap)
    out.append(f"- GetCapabilities ok, {len(typen)} Feature-Typen: " + ", ".join(typen[:12]) + (" …" if len(typen) > 12 else ""))
    kandidaten = [t for t in typen if re.search(r"bp_plan|b_plan|bplan|bebauungsplan|bauleit|plan$", t, re.I)] or typen
    for t in kandidaten[:max_typen]:
        try:
            hits = http.get(basis + "?" + urlencode({"SERVICE": "WFS", "REQUEST": "GetFeature", "VERSION": "2.0.0",
                                                     "TYPENAMES": t, "RESULTTYPE": "hits"}), cache=False)
            m = re.search(r'numberMatched="(\d+)"', hits)
            anzahl = m.group(1) if m else "?"
            probe = http.get(basis + "?" + urlencode({"SERVICE": "WFS", "REQUEST": "GetFeature", "VERSION": "2.0.0",
                                                      "TYPENAMES": t, "COUNT": "50"}), cache=False)
        except Exception as e:  # noqa: BLE001
            out.append(f"- Typ {t}: Abruf fehlgeschlagen ({e})")
            continue
        n_obj = len(re.findall(r"<(?:\w+:)?(?:member|featureMember)\b", probe)) or len(re.findall(r"gml:id=", probe))
        zeile = [f"- Typ **{t}**: {anzahl} Objekte, Stichprobe {n_obj}"]
        for f in FELDER:
            werte = [w.strip() for w in _tags(probe, f) if w.strip()]
            if werte:
                zeile.append(f"{f} gefüllt {len(werte)}× (z. B. {werte[0][:40]})")
        pvn = sum(1 for w in _tags(probe, "name") + _tags(probe, "beschreibung") if pv.PV_RE.search(w))
        zeile.append(f"PV-Bezug in Name/Beschreibung: {pvn}")
        out.append("; ".join(zeile))
    return out


def sonde_ogc_api(http, name: str, url: str) -> list[str]:
    out: list[str] = []
    basis = url.split("?")[0].rstrip("/")
    if basis.endswith("/api"):
        basis = basis[:-4]
    try:
        landing = http.json(basis + "/api?f=json", cache=False) if "/api" in url else http.json(basis + "?f=json", cache=False)
        cols = http.json(basis + "/collections?f=json", cache=False)
    except Exception as e:  # noqa: BLE001
        return [f"- OGC API nicht abrufbar: {e}"]
    namen = [c.get("id") for c in cols.get("collections", [])]
    out.append(f"- OGC API ok ({landing.get('title', '')}), Sammlungen: " + ", ".join(map(str, namen[:12])))
    for c in namen[:3]:
        try:
            items = http.json(f"{basis}/collections/{c}/items?f=json&limit=50", cache=False)
        except Exception as e:  # noqa: BLE001
            out.append(f"- Sammlung {c}: Abruf fehlgeschlagen ({e})")
            continue
        feats = items.get("features", [])
        keys = sorted({k for f in feats for k in (f.get("properties") or {})})
        pvn = sum(1 for f in feats if pv.PV_RE.search(" ".join(str(v) for v in (f.get("properties") or {}).values())))
        out.append(f"- Sammlung **{c}**: {items.get('numberMatched', '?')} Objekte, Stichprobe {len(feats)}, "
                   f"Felder: {', '.join(keys[:25])}; PV-Bezug in Stichprobe: {pvn}")
    return out


def main_xplan() -> int:
    ap = argparse.ArgumentParser(description=_DOC_xplan, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dienste", default=os.path.join("archiv", "sonden", "xplan_dienste.csv"))
    ap.add_argument("--out", default=os.path.join("archiv", "ergebnisse"))
    ap.add_argument("--pause", type=float, default=1.0)
    a = ap.parse_args()
    http = pv.Http(pause=a.pause)
    md = [f"# XPlanung-Sonde ({dt.date.today().isoformat()})", "",
          "Prüft, ob die Dienste das Datum des Aufstellungsbeschlusses und PV-Bezug liefern. Gefüllte Felder und Treffer "
          "stammen aus einer Stichprobe von höchstens 50 Objekten je Typ.", ""]
    with open(a.dienste, encoding="utf-8", newline="") as f:
        dienste = [r for r in csv.DictReader(f) if r.get("url")]
    for d in dienste:
        md += [f"## {d['name']} ({d['bundesland']})", f"- URL: {d['url']}", f"- Art: {d['art']}; {d.get('hinweis', '')}"]
        try:
            md += sonde_ogc_api(http, d["name"], d["url"]) if d["art"] == "ogcapi" else sonde_wfs(http, d["name"], d["url"])
        except Exception as e:  # noqa: BLE001
            md.append(f"- Sonde abgebrochen: {e}")
        md.append("")
    os.makedirs(a.out, exist_ok=True)
    with open(os.path.join(a.out, "xplan_bericht.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(md) + "\n")
    print("\n".join(md))
    return 0



BEFEHLE = {
    "luecken": main_luecken,
    "portale": main_portale,
    "rubin": main_rubin,
    "xplan": main_xplan,
}


def main() -> int:
    if len(sys.argv) < 2 or sys.argv[1] not in BEFEHLE:
        print("Aufruf: PYTHONPATH=src python archiv/sonden/sonden.py <befehl> [Optionen]\nBefehle: " + ", ".join(BEFEHLE))
        return 2
    befehl = sys.argv[1]
    sys.argv = ["PYTHONPATH=src python archiv/sonden/sonden.py " + befehl] + sys.argv[2:]
    return BEFEHLE[befehl]() or 0


if __name__ == "__main__":
    sys.exit(main())
