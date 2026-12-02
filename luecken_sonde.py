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

Aufruf: python luecken_sonde.py [--laender Bayern,Rheinland-Pfalz] [--top 25] [--zufall 25] [--kontrolle 10]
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
from pv_amtsblatt import fenster

WAF = re.compile(r"cloudflare|just a moment|access denied|captcha|akamai|incapsula|sucuri|request blocked|bot", re.I)


class LogHttp(pv.Http):
    """Protokolliert jeden Abruf des Crawlers (die Fehler schluckt der Crawler sonst still)."""

    def __init__(self, **kw):
        super().__init__(**kw)
        self.log: list[tuple[str, str, int, bool]] = []
        self.seiten: list[tuple[str, str, bool]] = []   # (url, Inhalt, ist_pdf) für die Textanalyse, begrenzt
        self._pdfs = 0

    def get(self, url, binary=False, cache=True, **kw):
        try:
            r = super().get(url, binary=binary, cache=cache, **kw)
        except Exception as e:  # noqa: BLE001
            code = getattr(getattr(e, "response", None), "status_code", "")
            self.log.append((url, f"{e.__class__.__name__}{':' + str(code) if code else ''}", 0, False))
            raise
        pv_treffer = (not binary) and isinstance(r, str) and bool(pv.PV_RE.search(r))
        self.log.append((url, "ok", len(r), pv_treffer))
        if pv_treffer and sum(1 for x in self.seiten if not x[2]) < 12:
            self.seiten.append((url, r, False))
        elif binary and isinstance(r, bytes) and r[:4] == b"%PDF" and self._pdfs < 6:
            self._pdfs += 1
            self.seiten.append((url, r, True))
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


SUCHECHO = re.compile(r"photovoltaik\+bebauungsplan|photovoltaik%20bebauungsplan|searchterm=photovoltaik|[?&](s|q|query|searchword)=photovoltaik", re.I)


def schnipsel(text: str, n: int = 360) -> str:
    m = pv.PV_RE.search(text)
    if not m:
        return ""
    a = max(0, m.start() - n // 2)
    return re.sub(r"\s+", " ", text[a:a + n]).strip()


def seiten_analyse(http: "LogHttp", start: str, uebernommen: set[str] = frozenset()) -> list[dict]:
    """Warum wurde eine Seite mit PV-Wörtern nicht übernommen? Gleiche Regeln wie der Crawler, aber mit Begründung je Seite."""
    from bs4 import BeautifulSoup
    out = []
    for url, inhalt, ist_pdf in http.seiten:
        link_zahl = 0
        if ist_pdf:
            try:
                text = pv.pdf_text(inhalt)
            except Exception:  # noqa: BLE001
                text = ""
        else:
            text = pv.html_text(inhalt)
            link_zahl = len(BeautifulSoup(inhalt, "html.parser").find_all("a"))
        if url in uebernommen:
            grund = "übernommen (Treffer)"
        elif SUCHECHO.search(url):
            grund = "Suchergebnisliste (Suchwort steht selbst auf der Seite)"
        elif not pv.PV_RE.search(text):
            grund = "PV-Wort nur in Navigation/Markup, nicht im Text"
        elif url.rstrip("/") == start.rstrip("/"):
            grund = "Startseite (vom Crawler übersprungen)"
        elif link_zahl > 40:
            grund = f"Übersichtsseite mit {link_zahl} Links (vom Crawler übersprungen)"
        elif pv.PLANUNG_RE.search(text) is None:
            grund = "PV im Text, aber kein Planungsbezug (Bebauungsplan, Satzung, ...)"
        elif fenster(text):
            grund = "Textfenster erkannt: hätte ein Treffer sein müssen"
        else:
            grund = "PV und Planung im Text, aber nicht nah beieinander oder ohne Bekanntmachung/Beschluss-Wort"
        out.append({"url": url, "pdf": "ja" if ist_pdf else "", "grund": grund, "links": link_zahl, "text_laenge": len(text),
                    "schnipsel": schnipsel(text)})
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
    res["seiten_detail"] = seiten_analyse(http, web, {i["link"] for i in items}) if ok else []
    if not ok:
        res["ergebnis"] = "robots_verboten" if res.get("probe_robots") == "verboten" else "nicht_erreichbar"
    elif items:
        res["ergebnis"] = "treffer"
    elif pv_seiten or res["seiten_detail"]:
        echt = [d for d in res["seiten_detail"] if not d["grund"].startswith(("PV-Wort nur", "Suchergebnisliste", "übernommen"))]
        res["ergebnis"] = "PV_gesehen_nichts_extrahiert" if echt else "PV_nur_Navigation_oder_Suchecho"
        res["pv_echt"] = len(echt)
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
              "titel", "zeitlimit", "crawler_fehler", "pv_echt"]
    with open(pfad + ".csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=felder, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    seiten = [{"gruppe": r["gruppe"], "land": r["land"], "gemeinde": r["gemeinde"], **d} for r in rows for d in r.get("seiten_detail", [])]
    with open(pfad + "_seiten.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["gruppe", "land", "gemeinde", "url", "pdf", "grund", "links", "text_laenge", "schnipsel"],
                           extrasaction="ignore")
        w.writeheader()
        w.writerows(seiten)
    z = [f"# Lücken-Sonde ({time.strftime('%d.%m.%Y')}, {len(rows)} Gemeinden)", "",
         "Echter Homepage-Crawler, Seite für Seite protokolliert. Zeigt, ob das Problem Erreichbarkeit, Crawl-Tiefe oder Auswertung ist.", ""]
    for land in sorted({r["land"] for r in rows}):
        sub = [r for r in rows if r["land"] == land]
        z += [f"## {land}", "", "| Gruppe | Gemeinden | treffer | PV im Text, nichts übernommen | kein PV auf Seiten | nicht erreichbar | robots verboten |",
              "|---|---:|---:|---:|---:|---:|---:|"]
        for g in ("Lücke (groß)", "Lücke (zufällig)", "Kontrolle (Treffer)"):
            s = [r for r in sub if r["gruppe"] == g]
            if s:
                c = Counter(r["ergebnis"] for r in s)
                z.append(f"| {g} | {len(s)} | {c['treffer']} | {c['PV_gesehen_nichts_extrahiert']} | {c['kein_PV_auf_gecrawlten_seiten'] + c['PV_nur_Navigation_oder_Suchecho']} | "
                         f"{c['nicht_erreichbar']} | {c['robots_verboten']} |")
        ne = [r for r in sub if r["ergebnis"] == "nicht_erreichbar"]
        if ne:
            z += ["", f"Nicht erreichbar ({len(ne)}): Ursachen", "", "| Befund | Gemeinden |", "|---|---:|"]
            ursache = Counter((r.get("probe_status") or r.get("probe_fehler") or "?") + (" / WAF " + r["probe_waf"] if r.get("probe_waf") else "")
                              + (" / robots " + r["probe_robots"] if r.get("probe_robots") not in ("erlaubt", "") else "") for r in ne)
            z += [f"| {k} | {v} |" for k, v in ursache.most_common()]
        gs = [r for r in sub if r["ergebnis"] == "PV_gesehen_nichts_extrahiert"]
        nav = [r for r in sub if r["ergebnis"] == "PV_nur_Navigation_oder_Suchecho"]
        z += ["", f"- Gemeinden mit PV im echten Seitentext, aber ohne Treffer: {len(gs)}",
              f"- Gemeinden, bei denen das PV-Wort nur in Navigation oder im Suchecho stand (früher fälschlich als \"PV gesehen\" gezählt): {len(nav)}"]
        sd = [d for d in seiten if d["land"] == land]
        if sd:
            z += ["", "Warum Seiten mit PV-Wort nicht übernommen wurden (Seiten, nicht Gemeinden):", "", "| Grund | Seiten |", "|---|---:|"]
            z += [f"| {k} | {v} |" for k, v in Counter(d["grund"] for d in sd).most_common()]
            bsp = [d for d in sd if d["grund"].startswith(("Textfenster", "PV und Planung", "Übersichtsseite", "Startseite")) and d["schnipsel"]]
            z += ["", f"Textbeispiele (Gemeinde, Grund, Ausschnitt um das PV-Wort), {min(len(bsp), 12)} von {len(bsp)}:", ""]
            for d in bsp[:12]:
                z.append(f"- {d['gemeinde']} ({d['grund'][:40]}): {d['url'][:110]}\n  > {d['schnipsel']}")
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
