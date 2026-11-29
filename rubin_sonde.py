#!/usr/bin/env python3
"""Sonde für more!rubin-Ratsinformationssysteme (more-rubin1.de u. a.).

Für 31 Quellen (rund 67 Gemeinden) haben wir ein RIS gefunden, aber keinen Adapter. Die Entwicklungsumgebung
erreicht die Seiten nicht; diese Sonde läuft auf dem GitHub-Runner und legt echte Seiten als Vorlage ab
(entdeckung/rubin_proben/<host>/…), damit der Adapter nach dem tatsächlichen HTML gebaut werden kann.
Sie respektiert robots.txt und die Pause pro Server.
"""
from __future__ import annotations

import argparse
import csv
import os
import re
import sys
from urllib.parse import urljoin, urlparse

from bs4 import BeautifulSoup

import pv_beschluesse as pv

HINT = re.compile(r"kalender|recherche|suche|vorlage|sitzung|gremi|beschl|tagesordnung|dokument|si0|vo0|to0", re.I)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--quellen", default="quellen_alle.csv")
    ap.add_argument("--aus", default=os.path.join("entdeckung", "rubin_proben"))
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


if __name__ == "__main__":
    sys.exit(main())
