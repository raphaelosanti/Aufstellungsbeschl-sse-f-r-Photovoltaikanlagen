#!/usr/bin/env python3
"""
Adapter 5: Gemeinde-Homepage ohne Ratsinformationssystem (typ = "homepage")
===========================================================================

Für Gemeinden, bei denen kein RIS gefunden wurde. Der Crawler startet auf der Homepage und
folgt nur Links zu Bekanntmachungen, Amtsblatt, Bauleitplanung und Beteiligung (maximal
zwei Ebenen, wenige Seiten je Gemeinde). Seiten und PDFs mit PV-Bezug und Planungsbezug
werden im selben Format wie bei den anderen Adaptern geliefert.

Grenzen
  * Best effort: Jede Gemeinde baut ihre Seite anders. Es gibt keinen Zugriff auf Beschlüsse
    nicht öffentlicher Sitzungen, und viele Gemeinden veröffentlichen nur die Bekanntmachung
    (Auslegung), nicht den Aufstellungsbeschluss selbst. Der Beschlusstyp wird heuristisch erkannt.
  * robots.txt und die Pause pro Server gelten (Http aus pv_beschluesse).
  * Amtsblätter als PDF werden gelesen, soweit sie ohne Anmeldung abrufbar sind.
"""
from __future__ import annotations

import re
from urllib.parse import urlencode, urljoin, urlparse

from bs4 import BeautifulSoup

from pv_amtsblatt import fenster

FOLGEN = re.compile(
    r"bekanntmach|amtsblatt|mitteilungsblatt|bauleit|bebauungsplan|b-plan|bplan|flaechennutzung|"
    r"flächennutzung|oeffentliche-?bekannt|öffentliche|beteiligung|auslegung|planung|bauen|"
    r"bekanntgabe|aktuelles|neuigkeiten|nachrichten|solar|photovoltaik|fotovoltaik|energie|ortsrecht|satzung|"
    r"beschluss|beschlüsse|protokoll|niederschrift|sitzung|gemeinderat|gemeindevertretung|veroeffentlichung|veröffentlichung|"
    r"raumordnung|landesplan|regionalplan|stellungnahme|verfahren", re.I)
PV_URL = re.compile(r"solar|photovoltaik|fotovoltaik|pv-?park|freiflaech|freifläch", re.I)
SKIP = re.compile(r"\.(png|jpe?g|gif|svg|css|js|ico|woff2?|zip|mp4|docx?|xlsx?)(\?|$)|mailto:|tel:", re.I)
MAX_SEITEN = 20
MAX_TIEFE = 2
MAX_SEITEN_VERWALTUNG = 40   # Landkreise, Ämter, Regierungen, Planungsverbände: große Seiten, eigene Suche hilft
SUCHBEGRIFF = "Photovoltaik Bebauungsplan"
SUCH_FELD = re.compile(r"(^|[\[_])(q|s|query|search|suche|searchterm|searchword|sword|keywords?|term|text|volltext)(\]|$)", re.I)
MAX_SEITEN_LUECKE = 45   # für Gemeinden mit Freiflächenpark im MaStR, aber ohne Treffer im Register


def suchformular_url(soup, basis: str, begriff: str) -> str:
    """Such-URL aus dem Suchformular der Seite (GET-Formular mit Suchfeld auf demselben Host); leer, wenn keins da ist.
    Fast jede Behörden-Website hat eine Volltextsuche; sie findet PV-Seiten, die über keine Menüführung erreichbar sind."""
    host = urlparse(basis).netloc.removeprefix("www.")
    for form in soup.find_all("form"):
        if (form.get("method") or "get").lower() != "get":
            continue
        feld = ""
        for i in form.find_all("input"):
            n = i.get("name") or ""
            if n and (i.get("type") == "search" or (i.get("type") in (None, "text") and SUCH_FELD.search(n))):
                feld = n
                break
        if not feld:
            continue
        action = urljoin(basis, form.get("action") or basis)
        if urlparse(action).netloc.removeprefix("www.") != host:
            continue
        params = {i.get("name"): i.get("value") or "" for i in form.find_all("input", attrs={"type": "hidden"}) if i.get("name")}
        params[feld] = begriff
        return action + ("&" if "?" in action else "?") + urlencode(params)
    return ""


def homepage_vorlagen(http, q, seit: str | None, zustand=None):
    import pv_beschluesse as pv  # lazy, vermeidet Zirkelimport

    host = urlparse(q.url).netloc.removeprefix("www.")
    queue: list[tuple[str, int]] = [(q.url, 0)]
    gesehen: set[str] = set()
    treffer = 0
    mit_suche = q.liste == "verwaltung" or pv.luecke(q)
    max_seiten = MAX_SEITEN_LUECKE if pv.luecke(q) else MAX_SEITEN_VERWALTUNG if q.liste == "verwaltung" else MAX_SEITEN
    max_tiefe = MAX_TIEFE + 1 if pv.luecke(q) else MAX_TIEFE      # MaStR-Lücken tiefer durchsuchen
    suchseiten: set[str] = set()
    while queue and len(gesehen) < max_seiten:
        url, tiefe = queue.pop(0)
        url = url.split("#")[0]
        if url in gesehen or SKIP.search(url):
            continue
        gesehen.add(url)
        ist_pdf = bool(re.search(r"\.pdf(\?|$)", url, re.I))
        try:
            if ist_pdf:
                text = pv.dokument_text(http, url)
                soup = None
            else:
                html = http.get(url, cache=False)
                soup = BeautifulSoup(html, "html.parser")
                text = pv.html_text(html)
                if len(text) < 200 and soup.find("script"):
                    gerendert = http.render(url)
                    if gerendert:
                        html = gerendert
                        soup = BeautifulSoup(html, "html.parser")
                        text = pv.html_text(html)
        except PermissionError:
            continue
        except Exception:  # noqa: BLE001
            continue
        if soup is not None and url == q.url and mit_suche:
            su = suchformular_url(soup, url, SUCHBEGRIFF)
            if su and su not in gesehen:
                suchseiten.add(su)
                queue.insert(0, (su, 1))
                http.zaehle("Homepage: Suchformular genutzt")
        if soup is not None and url in suchseiten:
            # Trefferliste der Website-Suche: nur Links mit PV im Text oder in der Adresse weiterverfolgen; die Liste selbst ist keine Mitteilung
            for a in soup.find_all("a", href=True):
                absu = urljoin(url, a["href"]).split("#")[0]
                h = urlparse(absu).netloc.removeprefix("www.")
                if absu in gesehen or SKIP.search(absu) or h != host:
                    continue
                if PV_URL.search(absu + " " + a.get_text(" ", strip=True)) or pv.PV_RE.search(a.get_text(" ", strip=True)):
                    queue.insert(0, (absu, tiefe + 1))
            continue
        if soup is not None and tiefe < max_tiefe:
            for a in soup.find_all("a", href=True):
                absu = urljoin(url, a["href"]).split("#")[0]
                h = urlparse(absu).netloc.removeprefix("www.")
                if absu in gesehen or SKIP.search(absu) or h != host:
                    continue
                label = a.get_text(" ", strip=True)
                if PV_URL.search(absu + " " + label):
                    queue.insert(0, (absu, tiefe + 1))      # PV-Links zuerst
                elif FOLGEN.search(absu) or FOLGEN.search(label):
                    queue.append((absu, tiefe + 1))
        if url == q.url or (soup is not None and len(soup.find_all("a")) > 40):
            continue   # Startseite und Listen-/Übersichtsseiten sind keine Einzelmitteilung
        titel = ""
        if soup is not None:
            t = soup.find("h1") or soup.find("title")
            titel = t.get_text(" ", strip=True)[:300] if t else ""
        # PV und Planung müssen im selben Textfenster stehen (nicht irgendwo auf derselben Seite), sonst
        # reicht eine Solarförder-Meldung plus ein beliebiges "Satzung" weiter unten. Steht PV schon im Titel,
        # genügt Planungsbezug im Text.
        fens = fenster(text)
        if fens:
            text = "\n\n".join(fens)
        elif not (pv.PV_RE.search(titel) and pv.PLANUNG_RE.search(text[:20000])):
            http.zaehle("Homepage: PV und Planung nicht zusammen")
            continue
        if zustand and zustand.hat(url):
            continue
        datum = pv.erstes_datum(text)
        if seit and datum and datum < seit:
            continue
        treffer += 1
        http.zaehle("Homepage: Treffer")
        yield {"titel": titel or f"{q.name}: Bekanntmachung", "datum": datum,
               "text": f"{q.name}\n{text[:20000]}", "link": url,
               "dokument_link": url if ist_pdf else "", "body_name": q.name, "schluessel": url}
    http.zaehle(f"Homepage: {len(gesehen)} Seiten geprüft")
