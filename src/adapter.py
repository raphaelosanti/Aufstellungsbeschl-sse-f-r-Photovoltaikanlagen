"""Adapter fuer Quellen ohne Standard-Ratsinformationssystem.

Zusammengefuehrt aus den frueheren Modulen pv_amtsblatt, pv_homepage, pv_ihk, pv_portale und pv_bremen.
Jeder Abschnitt unten entspricht einem frueheren Modul; die Einstiegsfunktionen heissen unveraendert
(amtsblatt_vorlagen, homepage_vorlagen, ihk_vorlagen, portal_vorlagen, bremen_vorlagen).
"""
from __future__ import annotations
import datetime as dt
import hashlib
import pv_beschluesse as pv
import re
from bs4 import BeautifulSoup
from urllib.parse import quote, urlencode, urljoin, urlparse

# ============================================================================
# Amtsblatt-PDFs (typ = amtsblatt)   (frueher pv_amtsblatt.py)
# ============================================================================
# Adapter 7: Amtsblätter und Mitteilungsblätter als PDF (typ = "amtsblatt")
# ========================================================================
#
# Viele Gemeinden bekommen Aufstellungsbeschlüsse nur als amtliche Bekanntmachung im Amtsblatt der Gemeinde, des
# Amts oder der Verbandsgemeinde. Die Ausgaben liegen meist als PDF auf einer Übersichtsseite. Der Adapter öffnet die
# Übersicht (und wenige Archivseiten), lädt die neuesten noch nicht gelesenen PDFs und schneidet aus dem Volltext die
# Stellen mit PV-Bezug und Planungsbezug heraus. Eine Ausgabe hat viele Bekanntmachungen, deshalb wird nicht der ganze Text
# bewertet, sondern je Fundstelle ein Textfenster.
#
# Grenzen
#   * Nur Amtsblätter, die ohne Anmeldung als PDF abrufbar sind. Gescannte PDFs ohne Textebene bleiben stumm.
#   * Pro Quelle und Lauf werden höchstens MAX_PDF neue Ausgaben gelesen (die neuesten zuerst); ältere folgen an den
#     nächsten Tagen. Jede gelesene Ausgabe wird gemerkt und nicht erneut geladen.
#   * Das Fenster kann mehrere Bekanntmachungen enthalten. Der Beschlusstyp wird heuristisch erkannt.

#!/usr/bin/env python3



PDF_LINK = re.compile(r"\.pdf(\?|$)|getfile|download|/media/|/file/|dokument", re.I)
AUSGABE = re.compile(r"amtsblatt|mitteilungsblatt|ausgabe|\bnr\b|kw\s?\d|20\d\d|bekanntmach|kurier|anzeiger|bote", re.I)
ARCHIV = re.compile(r"archiv|ausgaben|jahrgang|20\d\d|vorherige|weitere", re.I)
SKIP_AMTSBLATT = re.compile(r"\.(png|jpe?g|gif|svg|css|js|ico|woff2?|zip|mp4|docx?|xlsx?)(\?|$)|mailto:|tel:", re.I)
DATUM_URL = re.compile(r"(20\d\d)[-_./]?(0[1-9]|1[0-2])[-_./]?(0[1-9]|[12]\d|3[01])")
MAX_PDF = 20
MAX_ARCHIV = 6
MAX_MB = 40


def fenster(text: str, vor: int = 1500, nach: int = 2500, max_n: int = 6) -> list[str]:
    """Textfenster um PV-Fundstellen, die zugleich nach Planung/Bekanntmachung aussehen."""
    import pv_beschluesse as pv

    spannen: list[list[int]] = []
    for m in pv.PV_RE.finditer(text):
        a, b = max(0, m.start() - vor), min(len(text), m.end() + nach)
        if spannen and a <= spannen[-1][1]:
            spannen[-1][1] = max(spannen[-1][1], b)
        else:
            spannen.append([a, b])
    out = []
    for a, b in spannen:
        w = text[a:b]
        if pv.PLANUNG_RE.search(w) and re.search(r"bekanntmach|aufstellung|auslegung|beteiligung|beschluss", w, re.I):
            out.append(w)
        if len(out) >= max_n:
            break
    return out


def _titel_amtsblatt(fens: str) -> str:
    import pv_beschluesse as pv

    zeilen = [z.strip() for z in fens.splitlines() if 15 < len(z.strip()) < 220]
    for z in zeilen:
        if pv.PV_RE.search(z) and pv.PLANUNG_RE.search(z):
            return z
    for z in zeilen:
        if pv.PLANUNG_RE.search(z):
            return z
    return zeilen[0] if zeilen else fens[:150]


def pdf_kandidaten(http, start: str, host: str) -> list[tuple[str, str]]:
    """(URL, Beschriftung) der PDFs auf der Übersicht und auf wenigen Archivseiten, neueste zuerst."""
    kand: dict[str, str] = {}
    seiten = [start]
    gesehen: set[str] = set()
    archiv = 0
    while seiten:
        url = seiten.pop(0)
        if url in gesehen:
            continue
        gesehen.add(url)
        try:
            html = http.get(url, cache=False)
        except Exception:  # noqa: BLE001
            continue
        soup = BeautifulSoup(html, "html.parser")
        for a in soup.find_all("a", href=True):
            absu = urljoin(url, a["href"]).split("#")[0]
            label = a.get_text(" ", strip=True)
            if SKIP_AMTSBLATT.search(absu):
                continue
            if PDF_LINK.search(absu) and (AUSGABE.search(absu + " " + label) or absu.lower().endswith(".pdf")):
                kand.setdefault(absu, label)
            elif url == start and archiv < MAX_ARCHIV and urlparse(absu).netloc.removeprefix("www.") == host \
                    and ARCHIV.search(label + " " + absu) and not PDF_LINK.search(absu):
                archiv += 1
                seiten.append(absu)

    def sortschluessel(item):
        m = DATUM_URL.search(item[0] + " " + item[1])
        return m.group(0).replace("-", "").replace("_", "").replace(".", "").replace("/", "") if m else ""

    liste = list(kand.items())
    if any(sortschluessel(i) for i in liste):
        liste.sort(key=sortschluessel, reverse=True)       # mit erkennbarem Datum: neueste zuerst
    return liste                                            # sonst Reihenfolge der Seite (meist neueste oben)


def amtsblatt_vorlagen(http, q, seit: str | None, zustand=None):
    import pv_beschluesse as pv  # lazy, vermeidet Zirkelimport

    host = urlparse(q.url).netloc.removeprefix("www.")
    kandidaten = pdf_kandidaten(http, q.url, host)
    gelesen = 0
    treffer = 0
    for url, label in kandidaten:
        if gelesen >= MAX_PDF:
            break
        if zustand and zustand.hat(url):
            continue
        m = DATUM_URL.search(url + " " + label)
        ausgabe_datum = f"{m.group(1)}-{m.group(2)}-{m.group(3)}" if m else ""
        if seit and ausgabe_datum and ausgabe_datum < seit:
            continue
        try:
            data = http.get(url, binary=True)
        except PermissionError:
            continue
        except Exception:  # noqa: BLE001
            continue
        gelesen += 1
        if len(data) > MAX_MB * 1_000_000:
            text = ""
        elif data[:4] == b"%PDF":
            text = pv.pdf_text(data, max_seiten=80)
        else:
            text = pv.html_text(data.decode("utf-8", errors="replace"))
        if zustand:
            zustand.verwirf(url)             # Ausgabe ist gelesen: nicht noch einmal laden
        for i, w in enumerate(fenster(text)):
            datum = pv.erstes_datum(w) or ausgabe_datum
            if seit and datum and datum < seit:
                continue
            titel = _titel_amtsblatt(w)
            treffer += 1
            http.zaehle("Amtsblatt: Treffer")
            yield {"titel": titel[:300], "datum": datum, "text": f"{q.name}\n{w}", "link": url,
                   "dokument_link": url, "body_name": q.name, "schluessel": f"{url}#{i}"}
    http.zaehle(f"Amtsblatt: {gelesen} Ausgaben gelesen, {len(kandidaten)} gefunden")


# ============================================================================
# Gemeinde-Homepages ohne RIS (typ = homepage)   (frueher pv_homepage.py)
# ============================================================================
# Adapter 5: Gemeinde-Homepage ohne Ratsinformationssystem (typ = "homepage")
# ===========================================================================
#
# Für Gemeinden, bei denen kein RIS gefunden wurde. Der Crawler startet auf der Homepage und
# folgt nur Links zu Bekanntmachungen, Amtsblatt, Bauleitplanung und Beteiligung (maximal
# zwei Ebenen, wenige Seiten je Gemeinde). Seiten und PDFs mit PV-Bezug und Planungsbezug
# werden im selben Format wie bei den anderen Adaptern geliefert.
#
# Grenzen
#   * Best effort: Jede Gemeinde baut ihre Seite anders. Es gibt keinen Zugriff auf Beschlüsse
#     nicht öffentlicher Sitzungen, und viele Gemeinden veröffentlichen nur die Bekanntmachung
#     (Auslegung), nicht den Aufstellungsbeschluss selbst. Der Beschlusstyp wird heuristisch erkannt.
#   * robots.txt und die Pause pro Server gelten (Http aus pv_beschluesse).
#   * Amtsblätter als PDF werden gelesen, soweit sie ohne Anmeldung abrufbar sind.

#!/usr/bin/env python3




FOLGEN_HOMEPAGE = re.compile(
    r"bekanntmach|amtsblatt|mitteilungsblatt|bauleit|bebauungsplan|b-plan|bplan|flaechennutzung|"
    r"flächennutzung|oeffentliche-?bekannt|öffentliche|beteiligung|auslegung|planung|bauen|"
    r"bekanntgabe|aktuelles|neuigkeiten|nachrichten|solar|photovoltaik|fotovoltaik|energie|ortsrecht|satzung|"
    r"beschluss|beschlüsse|protokoll|niederschrift|sitzung|gemeinderat|gemeindevertretung|veroeffentlichung|veröffentlichung|"
    r"raumordnung|landesplan|regionalplan|stellungnahme|verfahren", re.I)
PV_URL = re.compile(r"solar|photovoltaik|fotovoltaik|pv-?park|freiflaech|freifläch", re.I)
SKIP_HOMEPAGE = re.compile(r"\.(png|jpe?g|gif|svg|css|js|ico|woff2?|zip|mp4|docx?|xlsx?)(\?|$)|mailto:|tel:", re.I)
MAX_SEITEN_HOMEPAGE = 20
MAX_TIEFE_HOMEPAGE = 2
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
    max_seiten = MAX_SEITEN_LUECKE if pv.luecke(q) else MAX_SEITEN_VERWALTUNG if q.liste == "verwaltung" else MAX_SEITEN_HOMEPAGE
    max_tiefe = MAX_TIEFE_HOMEPAGE + 1 if pv.luecke(q) else MAX_TIEFE_HOMEPAGE      # MaStR-Lücken tiefer durchsuchen
    suchseiten: set[str] = set()
    while queue and len(gesehen) < max_seiten:
        url, tiefe = queue.pop(0)
        url = url.split("#")[0]
        if url in gesehen or SKIP_HOMEPAGE.search(url):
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
                if absu in gesehen or SKIP_HOMEPAGE.search(absu) or h != host:
                    continue
                if PV_URL.search(absu + " " + a.get_text(" ", strip=True)) or pv.PV_RE.search(a.get_text(" ", strip=True)):
                    queue.insert(0, (absu, tiefe + 1))
            continue
        if soup is not None and tiefe < max_tiefe:
            for a in soup.find_all("a", href=True):
                absu = urljoin(url, a["href"]).split("#")[0]
                h = urlparse(absu).netloc.removeprefix("www.")
                if absu in gesehen or SKIP_HOMEPAGE.search(absu) or h != host:
                    continue
                label = a.get_text(" ", strip=True)
                if PV_URL.search(absu + " " + label):
                    queue.insert(0, (absu, tiefe + 1))      # PV-Links zuerst
                elif FOLGEN_HOMEPAGE.search(absu) or FOLGEN_HOMEPAGE.search(label):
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


# ============================================================================
# Planverfahrenslisten der IHKs (typ = ihk)   (frueher pv_ihk.py)
# ============================================================================
# Adapter 6: Planverfahrenslisten der Industrie- und Handelskammern (typ = "ihk")
# ==============================================================================
#
# Die IHKs werden bei Bauleitplanverfahren als Träger öffentlicher Belange beteiligt und veröffentlichen
# die laufenden Verfahren ihres Bezirks (z. B. "Aktuelle Planverfahren", "Beteiligungsportal"). Das ist eine
# Sammelquelle über viele Gemeinden hinweg, auch dort, wo es kein Ratsinformationssystem und kein Landesportal gibt
# (Thüringen, Mecklenburg-Vorpommern, Sachsen, Brandenburg).
#
# Jede IHK baut die Liste anders (Tabelle, Überschrift mit Absatz, Aufzählung, Detailseite mit Schlüssel/Wert-Tabelle).
# Der Adapter erkennt diese vier Formen und liefert jeden Eintrag mit PV-Bezug als eigenen Treffer.
#
# Grenzen
#   * Die Listen zeigen meist Verfahren in Beteiligung oder Auslegung, selten den Aufstellungsbeschluss selbst.
#     Der Beschlusstyp wird aus dem Text erkannt (z. B. "Aufstellung", "frühzeitige Beteiligung", "Entwurf").
#   * Das Datum ist die genannte Frist oder Auslegung, sonst der Tag des ersten Abrufs.
#   * Archivseiten alter Verfahren werden mit gelesen; `--seit` filtert nach dem erkannten Datum.
#   * robots.txt und Pause pro Server gelten (Http aus pv_beschluesse).

#!/usr/bin/env python3



FOLGEN_IHK = re.compile(r"bauleit|planverfahren|planung|beteiligung|bebauungsplan|flaechennutzung|flächennutzung|"
                    r"aktuell|landkreis|kreis|stadt|gemeinde|verfahren|archiv|raumordnung|standort", re.I)
SKIP_IHK = re.compile(r"\.(png|jpe?g|gif|svg|css|js|ico|woff2?|zip|mp4|docx?|xlsx?|pdf)(\?|$)|mailto:|tel:", re.I)
KV_KEYS = {"stadt/gemeinde", "gemeinde", "stadt", "bezeichnung", "inhalt", "plandokumente und informationen"}
GEMEINDE_KOPF = re.compile(r"gemeinde|kommune|stadt|planungstr|ort", re.I)
PRAEFIX = re.compile(r"^((?:Stadt|Gemeinde|Samtgemeinde|Verbandsgemeinde|Ortsgemeinde|Amt|Markt|Ortschaft)\s+"
                     r"[A-ZÄÖÜ][^:|]{1,40}?)\s*[:\-–]\s+\S")
MAX_SEITEN_IHK = 30
MAX_TIEFE_IHK = 2


def _txt(el) -> str:
    return re.sub(r"\s+", " ", el.get_text(" ", strip=True)) if hasattr(el, "get_text") else str(el).strip()


def _gemeinde_bereinigen(s: str) -> str:
    s = re.sub(r"\([^)]*\)", "", s)                       # "Frohndorf (SÖM)" -> "Frohndorf"
    return re.sub(r"\s+", " ", s).strip(" :-–|")[:80]


def eintraege(soup: BeautifulSoup) -> list[tuple[str, str, str]]:
    """(Titel, Gemeinde-Vermutung, Text) je Eintrag der Seite."""
    for t in soup(["script", "style", "nav", "header", "footer", "aside", "form", "noscript"]):
        t.decompose()
    h1 = soup.find("h1")
    out: list[tuple[str, str, str]] = []

    # 1. Detailseite mit Schlüssel/Wert-Tabelle (IHK-Beteiligungsportal)
    kv: dict[str, str] = {}
    for tr in soup.find_all("tr"):
        z = [_txt(c) for c in tr.find_all(["th", "td"])]
        if len(z) == 2 and z[0].lower().rstrip(":") in KV_KEYS:
            kv[z[0].lower().rstrip(":")] = z[1]
    if kv.get("stadt/gemeinde"):
        titel = _txt(h1) if h1 else kv.get("bezeichnung", "")
        text = " | ".join(f"{k}: {v}" for k, v in kv.items())
        return [(titel, _gemeinde_bereinigen(kv["stadt/gemeinde"]), text)]

    # 2. Tabellen: eine Zeile = ein Verfahren
    for table in soup.find_all("table"):
        rows = table.find_all("tr")
        if len(rows) < 2:
            continue
        kopf = [_txt(c).lower() for c in rows[0].find_all(["th", "td"])]
        gcol = next((i for i, k in enumerate(kopf) if GEMEINDE_KOPF.search(k)), 0)
        for tr in rows[1:]:
            z = [_txt(c) for c in tr.find_all(["th", "td"])]
            if len(z) < 2:
                continue
            out.append((" ".join(z)[:200], _gemeinde_bereinigen(z[gcol] if gcol < len(z) else z[0]), " | ".join(z)))

    # 3. Überschrift + folgende Absätze (nur Blöcke ohne Liste/Tabelle; die sind unter 2 und 4 feiner erfasst)
    for h in soup.find_all(["h2", "h3", "h4"]):
        block, strukturiert = [], False
        for sib in h.next_siblings:
            if getattr(sib, "name", None) in ("h1", "h2", "h3", "h4"):
                break
            if getattr(sib, "name", None) in ("ul", "ol", "table") or (hasattr(sib, "find_all") and sib.find(["li", "tr"])):
                strukturiert = True
                break
            t = _txt(sib)
            if t:
                block.append(t)
        if strukturiert:
            continue
        kopf = _txt(h)
        rest = " ".join(block)
        text = (kopf + " " + rest).strip()
        if len(text) > 12:
            # Ist die Überschrift selbst das Verfahren (PV-Bezug), dient sie als Titel; sonst ist sie die Gemeinde
            ist_verfahren = bool(re.search(r"photovoltaik|fotovoltaik|solar|\bpv\b|bebauungsplan|b-plan|flächennutzungsplan", kopf, re.I))
            titel = kopf if ist_verfahren else (rest[:200] or kopf)
            out.append((titel, _gemeinde_bereinigen(kopf if not ist_verfahren else ""), text[:1800]))

    # 4. Aufzählungen; Gemeinde aus Präfix "Gemeinde X: ..." oder aus der vorherigen Überschrift
    for li in soup.find_all("li"):
        t = _txt(li)
        if not 20 < len(t) < 700:
            continue
        m = PRAEFIX.match(t)
        if m:
            g = _gemeinde_bereinigen(m.group(1))
        else:
            h = li.find_previous(["h2", "h3", "h4"])
            g = _gemeinde_bereinigen(_txt(h)) if h else ""
        out.append((t[:200], g, t))
    return out


def _schluessel(url: str, text: str) -> str:
    norm = re.sub(r"\W+", " ", text.lower()).strip()
    return f"{url}#{hashlib.sha1(norm.encode()).hexdigest()[:12]}"


def ihk_vorlagen(http, q, seit: str | None, zustand=None):
    import pv_beschluesse as pv  # lazy, vermeidet Zirkelimport

    p = urlparse(q.url)
    host = p.netloc.removeprefix("www.")
    segmente = [s for s in p.path.split("/") if s]
    praefix = "/" + segmente[0] if segmente else "/"      # eine IHK = erster Pfadabschnitt (/erfurt/, /pfalz/ ...)
    queue: list[tuple[str, int]] = [(q.url, 0)]
    gesehen: set[str] = set()
    gelesen: list[str] = []
    treffer = 0
    heute = dt.date.today().isoformat()
    while queue and len(gesehen) < MAX_SEITEN_IHK:
        url, tiefe = queue.pop(0)
        url = url.split("#")[0]
        if url in gesehen or SKIP_IHK.search(url):
            continue
        gesehen.add(url)
        try:
            html = http.get(url, cache=False)
        except PermissionError:
            continue
        except Exception:  # noqa: BLE001
            continue
        soup = BeautifulSoup(html, "html.parser")
        if tiefe < MAX_TIEFE_IHK:
            for a in soup.find_all("a", href=True):
                absu = urljoin(url, a["href"]).split("#")[0]
                pa = urlparse(absu)
                if absu in gesehen or SKIP_IHK.search(absu) or pa.netloc.removeprefix("www.") != host \
                        or not pa.path.startswith(praefix):
                    continue
                if FOLGEN_IHK.search(pa.path) or FOLGEN_IHK.search(a.get_text(" ", strip=True)):
                    queue.append((absu, tiefe + 1))
        h1 = soup.find("h1")
        seitentitel = _txt(h1) if h1 else ""
        planung_im_kopf = bool(pv.PLANUNG_RE.search(seitentitel + " " + urlparse(url).path))
        for titel, gemeinde, text in eintraege(soup):
            if not pv.PV_RE.search(titel + " " + text):
                continue
            if not (pv.PLANUNG_RE.search(text) or planung_im_kopf):
                continue
            if any(text[:80] in g or g[:80] in text for g in gelesen):     # Duplikate aus verschachtelten Blöcken
                continue
            gelesen.append(text)
            schluessel = _schluessel(url, text)
            if zustand and zustand.hat(schluessel):
                continue
            datum = pv.erstes_datum(text) or heute
            if seit and datum < seit:
                continue
            treffer += 1
            http.zaehle("IHK: Treffer")
            yield {"titel": titel[:300] or f"{q.name}: Planverfahren", "datum": datum,
                   "text": f"{gemeinde}\n{text}\nQuelle: Planverfahrensliste {q.name}\n{seitentitel}",
                   "link": url, "dokument_link": "", "body_name": gemeinde or q.name, "schluessel": schluessel}
    http.zaehle(f"IHK: {len(gesehen)} Seiten geprüft")


# ============================================================================
# Landesportale (typ = portal)   (frueher pv_portale.py)
# ============================================================================
# Adapter 4: Landesportale für Bauleitplanung (typ = "portal")
# ============================================================
#
# Allgemeiner Crawler für zentrale Landesportale (DiPlanung `<land>.beteiligung.diplanung.de`,
# bauleitplanung.sachsen.de, Beteiligungsportale u. a.). Er geht serverseitig gerenderte Seiten
# eines Portals durch, erkennt Seiten mit PV-Bezug und liefert sie im selben Format wie die
# anderen Adapter (titel, datum, text, link, dokument_link, body_name).
#
# WICHTIG
#   * Best effort: Die Portale wurden noch nie mit echten Daten getestet (die Entwicklungsumgebung
#     erreicht sie nicht). Läuft ein Portal als reine JavaScript-App, findet der Crawler nichts
#     und meldet das als Diagnose ("Seite ohne Inhalt"). Dann zuerst `portale_sonde.py` laufen
#     lassen und den Bericht prüfen; für ein solches Portal braucht es einen eigenen Adapter.
#   * Respektiert robots.txt und die Pause pro Server (Http aus pv_beschluesse).
#   * Diese Portale zeigen vor allem Auslegungen und in Kraft getretene Pläne, nicht den
#     Aufstellungsbeschluss. Die Beschlusstypen werden trotzdem heuristisch erkannt.

#!/usr/bin/env python3



# Links, denen der Crawler folgt (Verfahrens- und Planungsseiten)
LINK_HINT = re.compile(
    r"verfahren|beteiligung|bauleit|bebauungsplan|b-plan|bplan|auslegung|offenlage|"
    r"planung|projekt|vorgang|detail|dokument|plan(?:id|nr)|page=|seite=|offset=", re.I)
SKIP_EXT = re.compile(r"\.(png|jpe?g|gif|svg|css|js|ico|woff2?|ttf|zip|mp4)(\?|$)", re.I)
URL_IN_TEXT = re.compile(r"https?://[^\s<>\"']+")


def _titel_portale(soup: BeautifulSoup) -> str:
    for tag in ("h1", "title"):
        t = soup.find(tag)
        if t and t.get_text(strip=True):
            return t.get_text(" ", strip=True)[:300]
    return ""


def _sitemap_urls(http, basis: str, limit: int = 300) -> list[str]:
    """URLs aus sitemap.xml (auch Sitemap-Index, eine Ebene tief), gefiltert nach LINK_HINT."""
    out: list[str] = []
    for start in (urljoin(basis, "/sitemap.xml"),):
        try:
            xml = http.get(start, cache=False)
        except Exception:  # noqa: BLE001
            continue
        locs = URL_IN_TEXT.findall(re.sub(r"</?loc>", " ", xml))
        for u in locs[:20]:
            if u.endswith(".xml"):
                try:
                    locs += URL_IN_TEXT.findall(re.sub(r"</?loc>", " ", http.get(u, cache=False)))
                except Exception:  # noqa: BLE001
                    pass
        out += [u for u in locs if not u.endswith(".xml") and LINK_HINT.search(u)]
    return list(dict.fromkeys(out))[:limit]


def _feed_urls(soup: BeautifulSoup, seite: str) -> list[str]:
    return [urljoin(seite, a["href"]) for a in soup.find_all("link", href=True)
            if "alternate" in (a.get("rel") or []) and
            re.search(r"rss|atom|json", a.get("type", ""), re.I)]


def _karten(soup: BeautifulSoup, seite: str):
    """Verfahrenskarten einer DiPlanung-Liste (<li class="c-procedurelist__item">).

    Die Detailseiten (…/public/detail) sind eine JavaScript-App und liefern ohne Browser keinen Text.
    Die Karten auf der Startseite/Verfahrensliste enthalten aber schon Titel, Gemeinde, Zeitraum und
    Phase – das reicht, um PV-Verfahren zu erkennen. Liefert (detail_url, kartentext, titel).
    """
    for li in soup.select("li.c-procedurelist__item"):
        a = li.find("a", href=re.compile(r"/verfahren/"))
        if not a:
            continue
        text = re.sub(r"\s+", " ", li.get_text(" ", strip=True))
        text = re.sub(r"^Zur Beteiligung:\s*", "", text)
        titel = re.sub(r"^Zur Beteiligung:\s*", "", a.get_text(" ", strip=True)) or text[:120]
        yield urljoin(seite, a["href"]).split("#")[0], text, titel


def portal_vorlagen(http, q, seit: str | None, zustand=None,
                    max_seiten: int = 450, max_detail: int = 400):
    """Generator wie die anderen Adapter. q: Quelle (name, url, bundesland)."""
    import pv_beschluesse as pv  # lazy, vermeidet Zirkelimport

    host = urlparse(q.url).netloc
    queue = [q.url] + _sitemap_urls(http, q.url)
    gesehen: set[str] = set()
    detail_n = 0
    leer = 0
    karten_gesehen: set[str] = set()
    while queue and len(gesehen) < max_seiten:
        url = queue.pop(0).split("#")[0]
        if url in gesehen or SKIP_EXT.search(url):
            continue
        gesehen.add(url)
        try:
            html = http.get(url, cache=False)
        except PermissionError:
            continue
        except Exception:  # noqa: BLE001
            continue
        soup = BeautifulSoup(html, "html.parser")
        text = pv.html_text(html)
        if len(text) < 200 and soup.find("script"):
            gerendert = http.render(url)
            if gerendert:
                html = gerendert
                soup = BeautifulSoup(html, "html.parser")
                text = pv.html_text(html)
        if len(text) < 200 and soup.find("script"):
            leer += 1
            http.zaehle("Portal: Seite ohne Inhalt (JavaScript-App?)")
        # Feeds und Links einsammeln
        for f in _feed_urls(soup, url):
            http.zaehle("Portal: Feed gefunden")
            queue.append(f)
        for a in soup.find_all("a", href=True):
            absu = urljoin(url, a["href"]).split("#")[0]
            if urlparse(absu).netloc != host or absu in gesehen or SKIP_EXT.search(absu):
                continue
            if LINK_HINT.search(absu) or LINK_HINT.search(a.get_text(" ", strip=True)):
                queue.append(absu)
        # Beteiligungsportale (NRW, Sachsen ...): die Karte auf der Startseite/Liste enthält ALLE aktuellen Verfahren
        # als JSON ("href":"/portal/<kürzel>/beteiligung/themen/<id>"), sichtbar sind aber nur 10 Links
        for m in dict.fromkeys(re.findall(r'"href":"(/portal/[\w-]+/beteiligung/themen/\d+)"', html)):
            absu = urljoin(url, m)
            if absu not in gesehen and absu not in queue:
                queue.append(absu)
        # Verfahrenskarten (DiPlanung): PV-Verfahren direkt aus der Liste übernehmen
        for kurl, ktext, ktitel in _karten(soup, url):
            if kurl in karten_gesehen or detail_n >= max_detail:
                continue
            karten_gesehen.add(kurl)
            # PV-Bezug nur im Titel prüfen: im Kartentext steht auch der Absender (z. B. "BgA Photovoltaik")
            if not pv.PV_RE.search(ktitel or ktext):   # jede Karte ist ein Bauleitplan-Verfahren, PLANUNG_RE nicht nötig
                continue
            if zustand and zustand.hat(kurl):
                continue
            kdatum = pv.erstes_datum(ktext)
            if seit and kdatum and kdatum < seit:
                continue
            detail_n += 1
            http.zaehle("Portal: Treffer (Verfahrenskarte)")
            detail = ""
            if "/public/detail" in kurl or "/verfahren/" in kurl:   # JS-Detailseite: nur im Browser lesbar
                g = http.render(kurl)
                if g:
                    detail = pv.html_text(g)[:12000]
                    kdatum = kdatum or pv.erstes_datum(detail)
                    # Die Begründungen (PDF) nennen den Aufstellungsbeschluss mit Datum ("hat am ... beschlossen, den
                    # Bebauungsplan aufzustellen"); die Verfahrenskarte tut das nicht. Wenige Dateien je Verfahren lesen.
                    pdfs = list(dict.fromkeys(urljoin(kurl, x["href"]) for x in
                                              BeautifulSoup(g, "html.parser").find_all("a", href=re.compile(r"/file/"))))[:3]
                    for pdf in pdfs:
                        try:
                            detail += "\n" + pv.dokument_text(http, pdf)[:15000]
                        except Exception:  # noqa: BLE001
                            continue
                    if pdfs:
                        http.zaehle("Portal: Begründungen gelesen")
            ktext = ktext + ("\n" + detail if detail else "")
            yield {"titel": ktitel, "datum": kdatum, "text": f"{q.name}\n{ktext}",
                   "link": kurl, "dokument_link": "", "body_name": q.name, "schluessel": kurl}
        # Treffer: Seite mit PV-Bezug und Planungsbezug (nicht die Startseite)
        if url == q.url or detail_n >= max_detail or url in karten_gesehen:
            continue
        titel = _titel_portale(soup)
        if not pv.PV_RE.search(titel + "\n" + text[:3000]):
            continue
        if not pv.PLANUNG_RE.search(text[:20000]):
            continue
        if zustand and zustand.hat(url):
            continue
        datum = pv.erstes_datum(text)
        if seit and datum and datum < seit:
            continue
        detail_n += 1
        pdfs = [urljoin(url, x["href"]) for x in soup.find_all("a", href=True)
                if re.search(r"\.pdf(\?|$)|download|getfile|/file/", x["href"], re.I)][:2]
        anhang = "\n".join(pv.dokument_text(http, u)[:15000] for u in pdfs)
        http.zaehle("Portal: Treffer")
        yield {"titel": titel or q.name, "datum": datum, "text": text[:20000] + "\n" + anhang,
               "link": url, "dokument_link": pdfs[0] if pdfs else "", "body_name": q.name}
    if leer and not detail_n:
        http.zaehle("Portal: kein Treffer, Seiten leer -> portale_sonde.py auswerten")


# ============================================================================
# Stadt Bremen: Deputation Bau/Mobilitaet (typ = bremen)   (frueher pv_bremen.py)
# ============================================================================
# Adapter 5: Stadt Bremen – Deputation für Mobilität, Bau und Stadtentwicklung (typ = "bremen")
# ==========================================================================================
#
# Warum ein eigener Adapter?
#   In der Stadt Bremen fassen nicht Rat oder Bezirk die Aufstellungsbeschlüsse für Bebauungspläne,
#   sondern die städtische Deputation für Mobilität, Bau und Stadtentwicklung. Ihre Unterlagen liegen
#   nicht in ALLRIS/SessionNet, sondern
#     * als "Abstimmungsergebnisse"-PDF je Sitzung auf bau.bremen.de
#       (…/sixcms/media.php/13/Abstimmungsergebnisse_städtisch_MoBS_TT.MM.JJJJ.pdf) und
#     * im Sitzungsdienst der Bremischen Bürgerschaft (sd.bremische-buergerschaft.de, SD.NET).
#
# Vorgehen
#   1. Auf der Deputationsseite (und im Archiv) alle Links auf Abstimmungsergebnisse-PDFs sammeln.
#      Fehlt ein PDF in den Links, wird der Dateiname aus dem Sitzungsdatum der Seite gebildet.
#   2. Jedes PDF in Tagesordnungspunkte (TOP) zerlegen; nur TOPs mit PV-Bezug werden weitergegeben.
#   3. Zusätzlich: Links der Seite auf sd.bremische-buergerschaft.de/tops/ durchsehen
#      (best effort – dieser Teil konnte bisher nicht gegen die echte Seite getestet werden).
#
# Die Ausgabe hat dasselbe Format wie die anderen Adapter (titel, datum, text, link, dokument_link,
# body_name, schluessel). Robots.txt und Pausen übernimmt die Http-Klasse aus pv_beschluesse.

#!/usr/bin/env python3




START_URL = "https://bau.bremen.de/ressort/deputation-3443"
ARCHIV_URL = "https://bau.bremen.de/ressort/deputation/deputation-archiv-4693?max=100&skip=0"
PDF_BASIS = "https://bau.bremen.de/sixcms/media.php/13/"
GREMIUM = "Städtische Deputation für Mobilität, Bau und Stadtentwicklung"

MONATE = {"januar": 1, "februar": 2, "märz": 3, "maerz": 3, "april": 4, "mai": 5, "juni": 6, "juli": 7,
          "august": 8, "september": 9, "oktober": 10, "november": 11, "dezember": 12}
DATUM_TEXT_RE = re.compile(
    r"\b(\d{1,2})\.\s*(Januar|Februar|März|Maerz|April|Mai|Juni|Juli|August|September|Oktober|November|Dezember)\s+(20\d{2})\b",
    re.I)
DATUM_NUM_RE = re.compile(r"\b(\d{1,2})\.(\d{1,2})\.(20\d{2})\b")
PDF_LINK_RE = re.compile(r"Abstimmungsergebnisse.*\.pdf", re.I)
TOP_RE = re.compile(r"(?ms)^[ \t]*TOP[ \t]+(\d+)[ \t]+(.*?)(?=^[ \t]*TOP[ \t]+\d+[ \t]|\Z)")


def _datum_iso(tag: int, monat: int, jahr: int) -> str:
    try:
        return dt.date(jahr, monat, tag).isoformat()
    except ValueError:
        return ""


def sitzungsdaten(text: str) -> list[str]:
    """Alle Sitzungsdaten ("10. September 2026") einer Seite als ISO-Daten, neueste zuerst."""
    out = {_datum_iso(int(t), MONATE[m.lower()], int(j)) for t, m, j in DATUM_TEXT_RE.findall(text)}
    return sorted((d for d in out if d), reverse=True)


def pdf_url(datum_iso: str, art: str) -> str:
    """art: 'städtisch' oder 'staatlich'."""
    j, m, t = datum_iso.split("-")
    return f"{PDF_BASIS}{quote(f'Abstimmungsergebnisse_{art}_MoBS_{t}.{m}.{j}.pdf')}"


def datum_aus_pdf(text: str, url: str) -> str:
    kopf = text[:600]
    m = re.search(r"\bam\s+(\d{1,2})\.(\d{1,2})\.(20\d{2})", kopf) or DATUM_NUM_RE.search(url) \
        or DATUM_NUM_RE.search(kopf)
    return _datum_iso(int(m.group(1)), int(m.group(2)), int(m.group(3))) if m else ""


def tops_aus_text(text: str) -> list[tuple[str, str]]:
    return [(n, re.sub(r"\s+", " ", body).strip()) for n, body in TOP_RE.findall(text)]


def _seiten(http, start: str) -> list[tuple[str, str]]:
    seiten = []
    for url in dict.fromkeys([start, ARCHIV_URL]):
        try:
            seiten.append((url, http.get(url, cache=False)))
        except PermissionError:
            raise
        except Exception:  # noqa: BLE001
            continue
    return seiten


def bremen_vorlagen(http, q, seit: str | None, zustand=None, max_pdfs: int = 80):
    start = q.url or START_URL
    seiten = _seiten(http, start)
    if not seiten:
        raise RuntimeError("Deputationsseite nicht erreichbar")

    # 1. PDF-Links und Sitzungsdaten sammeln
    pdfs: dict[str, str] = {}          # url -> Datum (ISO oder "")
    sdnet: list[str] = []
    daten: set[str] = set()
    for url, html in seiten:
        soup = BeautifulSoup(html, "html.parser")
        daten.update(sitzungsdaten(soup.get_text(" ", strip=True)))
        for a in soup.find_all("a", href=True):
            ziel = urljoin(url, a["href"])
            if PDF_LINK_RE.search(ziel) or PDF_LINK_RE.search(a.get_text(" ", strip=True)) and ziel.lower().endswith(".pdf"):
                m = DATUM_NUM_RE.search(ziel)
                pdfs[ziel] = _datum_iso(int(m.group(1)), int(m.group(2)), int(m.group(3))) if m else ""
            elif "sd.bremische-buergerschaft.de" in urlparse(ziel).netloc:
                sdnet.append(ziel)
    # fehlende PDFs aus den Sitzungsdaten bilden (städtisch + staatlich)
    bekannte_daten = {d for d in pdfs.values() if d}
    for d in sorted(daten, reverse=True):
        if d in bekannte_daten or (seit and d < seit) or d > dt.date.today().isoformat():
            continue
        for art in ("städtisch", "staatlich"):
            pdfs.setdefault(pdf_url(d, art), d)
    print(f"   Bremen: {len(pdfs)} Abstimmungsergebnis-PDFs, {len(set(sdnet))} Links zum Sitzungsdienst")

    gesehen = set()
    # 2. Abstimmungsergebnisse-PDFs
    for url, datum in sorted(pdfs.items(), key=lambda x: x[1], reverse=True)[:max_pdfs]:
        if seit and datum and datum < seit:
            continue
        try:
            data = http.get(url, binary=True)
        except PermissionError:
            raise
        except Exception:  # noqa: BLE001
            continue            # nicht jedes gebildete PDF existiert (404) – ist ok
        if data[:4] != b"%PDF":
            continue
        http.zaehle("Sitzungs-PDFs gelesen")
        text = pv.pdf_text(data, max_seiten=40)
        datum = datum_aus_pdf(text, url) or datum
        art = "staatliche" if "staatlich" in url.lower() else "städtische"
        for nr, body in tops_aus_text(text):
            if not pv.PV_RE.search(body):
                continue
            key = f"{url}#TOP{nr}"
            if key in gesehen or (zustand and zustand.hat(key)):
                continue
            gesehen.add(key)
            http.zaehle("PV-Tagesordnungspunkte")
            gremium = GREMIUM if art == "städtische" else GREMIUM.replace("Städtische", "Staatliche")
            ueberschrift = re.split(r"\s+-\s+", body, maxsplit=1)[0]
            if re.search(r"aufstellungsbeschluss", body, re.I):
                ueberschrift += " – Planaufstellungsbeschluss"   # gleichzeitig beschlossene "Veröffentlichung im Internet" soll den Typ nicht überlagern
            yield {"titel": f"TOP {nr} {ueberschrift}"[:300], "datum": datum,
                   "text": f"{gremium}, Bremen\nAbstimmungsergebnisse der Sitzung am {datum}\nTOP {nr} {body}",
                   "link": url, "dokument_link": url, "body_name": "Bremen", "schluessel": key}

    # 3. Sitzungsdienst der Bürgerschaft (SD.NET) – best effort
    for url in list(dict.fromkeys(sdnet))[:40]:
        if "/tops" not in url:
            continue
        try:
            html = http.get(url)
        except PermissionError:
            raise
        except Exception:  # noqa: BLE001
            continue
        soup = BeautifulSoup(html, "html.parser")
        seite = soup.get_text(" ", strip=True)
        m = DATUM_NUM_RE.search(seite)
        datum = _datum_iso(int(m.group(1)), int(m.group(2)), int(m.group(3))) if m else ""
        if seit and datum and datum < seit:
            continue
        for zeile in soup.find_all(["tr", "li"]):
            kontext = zeile.get_text(" ", strip=True)
            if not (pv.PV_RE.search(kontext) and pv.PLANUNG_RE.search(kontext)):
                continue
            key = f"{url}#{kontext[:80]}"
            if key in gesehen or (zustand and zustand.hat(key)):
                continue
            gesehen.add(key)
            links = [urljoin(url, a["href"]) for a in zeile.find_all("a", href=True)]
            doc = next((u for u in links if not u.rstrip("/").endswith(urlparse(url).path.rstrip("/"))), "")
            anhang = pv.dokument_text(http, doc)[:15000] if doc else ""
            http.zaehle("PV-Tagesordnungspunkte")
            yield {"titel": kontext[:300], "datum": datum,
                   "text": f"{GREMIUM}, Bremen\n{kontext}\n{anhang}",
                   "link": url, "dokument_link": doc, "body_name": "Bremen", "schluessel": key}

