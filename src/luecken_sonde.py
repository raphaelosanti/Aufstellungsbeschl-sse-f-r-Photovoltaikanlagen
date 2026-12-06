#!/usr/bin/env python3
"""
Lücken-Sonde: Warum findet der Crawler bei MaStR-Gemeinden mit Freiflächenpark nichts?
====================================================================================

Nimmt je Land (Standard: Bayern, Rheinland-Pfalz) die größten und einige zufällige MaStR-Gemeinden ohne Projekt im Register sowie
einige Gemeinden MIT Treffer als Kontrolle, lässt den echten Homepage-Crawler laufen und protokolliert für jede Gemeinde:

  * Erreichbarkeit der Startseite (HTTP-Status, Weiterleitung, Server, Hinweise auf Bot-Schutz) und robots.txt für unseren User-Agent
  * jede abgerufene Seite: geladen oder Fehler (Art), Seiten mit PV-Wörtern im Text
  * was der Crawler daraus gemacht hat (Anzahl Vorlagen, Titel)

Ergebnis: entdeckung/luecken_sonde.csv und .md (Auswertung nach Ursache). Es wird nichts umgangen: Bot-Schutz und robots.txt
werden nur festgestellt, nicht umgangen.

Aufruf: python src/luecken_sonde.py [--laender Bayern,Rheinland-Pfalz] [--top 25] [--zufall 25] [--kontrolle 10]
"""
from __future__ import annotations

import argparse
import csv
import os
import random
import re
import sys
import time
import urllib.robotparser
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlparse

import requests

import pv_beschluesse as pv
import pv_homepage as ph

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


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--laender", default="Bayern,Rheinland-Pfalz")
    ap.add_argument("--top", type=int, default=25)
    ap.add_argument("--zufall", type=int, default=25)
    ap.add_argument("--kontrolle", type=int, default=10)
    ap.add_argument("--luecken", default=os.path.join("entdeckung", "mastr_luecken.csv"))
    ap.add_argument("--gemeinden", default=os.path.join("entdeckung", "mastr_gemeinden.csv"))
    ap.add_argument("--out", default=os.path.join("entdeckung", "luecken_sonde"))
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


if __name__ == "__main__":
    sys.exit(main())
