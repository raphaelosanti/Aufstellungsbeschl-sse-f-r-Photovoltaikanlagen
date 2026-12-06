"""Hilfsfunktionen des PV-Beschlussregisters: Koordinaten, gespeicherter Zustand, Nachklaeren der Phase."""
from __future__ import annotations

import csv
import datetime as dt
import glob
import io
import json
import math
import os
import re
import requests
import time
import zipfile
from bs4 import BeautifulSoup
from collections import Counter, defaultdict
from urllib.parse import urljoin, urlparse


# Koordinaten und Geocoding
# Koordinaten und Gemeindenamen für das PV-Beschlussregister
# ==========================================================
#
# Warum ein neues Modul?
#   * Nominatim allein ist für Läufe auf GitHub Actions unzuverlässig (Rate-Limit/Sperren,
#     der alte Code hat Fehler still verschluckt) und bekam oft Müll als "Gemeinde".
#   * Jetzt gilt: erst lokale Tabellen (kein Netz-Limit), Nominatim nur als Notnagel,
#     und jeder Fehlschlag wird mit Grund im Log ausgegeben.
#
# Reihenfolge je Projekt:
#   1. Gemeinde sauber bestimmen: bekannte Gemeindenamen (daten/gemeinden.csv, kommt aus
#      Wikidata via quellen_entdecken.py) im Vorlagentext suchen, nur im passenden Landkreis.
#   2. Ortsteil/Gemarkung -> GeoNames-Ortsliste (DE.zip, wird einmal geladen), nächster
#      Treffer zur Gemeinde (max. 30 km) => Genauigkeit "Ortsteil/Gemarkung".
#   3. sonst Mittelpunkt der Gemeinde aus gemeinden.csv => "Gemeinde".
#   4. sonst (nur mit nominatim=True) Nominatim, Fehler werden NICHT gecacht.

#!/usr/bin/env python3



GEMEINDEN_CSV = os.path.join("daten", "gemeinden.csv")
GEONAMES_URL = "https://download.geonames.org/export/dump/DE.zip"
NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"
MAX_KM_ORTSTEIL = 30.0

_BUCHST = "a-zäöüß0-9"
_ALIAS_SPLIT = re.compile(r"\s+(?:bei|an der|am|im|in der)\s+|/|\s*\(")
_PRAEFIX_VOR_NAME = re.compile(
    r"(gemeinde|stadt|amt|gemeindevertretung|stadtverordnetenversammlung)\s*$", re.I)


def norm(s: str) -> str:
    """Vergleichsform: klein, ohne Stadt/Gemeinde-Präfix, ohne Leer-/Sonderzeichen."""
    s = (s or "").lower().replace("ß", "ss")
    s = re.sub(r"^(?:stadt|gemeinde|ortsgemeinde|amt|ortsteil)\s+", "", s.strip())
    return re.sub(r"[^a-zäöü0-9]+", "", s)


def aliase(name: str) -> list[str]:
    """'Neuenhagen bei Berlin' -> ['Neuenhagen bei Berlin', 'Neuenhagen'] usw."""
    out = [name.strip()]
    kurz = _ALIAS_SPLIT.split(name.strip())[0].strip()
    if kurz and kurz not in out and len(kurz) >= 4:
        out.append(kurz)
    return out


def _muster(name: str) -> re.Pattern:
    teile = [re.escape(t) for t in re.split(r"[\s\-]+", name.strip()) if t]
    koerper = r"[\s\-]*".join(teile)
    return re.compile(rf"(?<![\wäöüÄÖÜß-]){koerper}(?![\wäöüÄÖÜß]|-\w)", re.I)


def km(lat1, lon1, lat2, lon2) -> float:
    p = math.pi / 180
    a = (math.sin((lat2 - lat1) * p / 2) ** 2
         + math.cos(lat1 * p) * math.cos(lat2 * p) * math.sin((lon2 - lon1) * p / 2) ** 2)
    return 12742 * math.asin(math.sqrt(a))


class Gemeindetabelle:
    def __init__(self, pfad: str = GEMEINDEN_CSV):
        self.recs: list[dict] = []
        self.nach_land: dict[str, list[dict]] = defaultdict(list)
        self.nach_norm: dict[tuple[str, str], list[dict]] = defaultdict(list)
        try:
            with open(pfad, encoding="utf-8", newline="") as f:
                for row in csv.DictReader(f):
                    try:
                        row["lat"] = float(row["lat"]) if row.get("lat") else None
                        row["lon"] = float(row["lon"]) if row.get("lon") else None
                    except ValueError:
                        row["lat"] = row["lon"] = None
                    row["_pat"] = None
                    self.recs.append(row)
                    land = row.get("land", "")
                    self.nach_land[land].append(row)
                    for al in aliase(row["name"]):
                        self.nach_norm[(land, norm(al))].append(row)
        except OSError:
            pass

    def __bool__(self) -> bool:
        return bool(self.recs)

    def _kandidaten(self, land: str, landkreis: str) -> list[dict]:
        pool = self.nach_land.get(land, []) if land else self.recs
        if landkreis:
            lk = norm(landkreis)
            eng = [r for r in pool if norm(r.get("landkreis", "")) == lk]
            return eng
        return pool

    def im_text(self, text: str, landkreis: str = "", land: str = "") -> dict | None:
        """Bester Gemeinde-Treffer im Text (nur innerhalb des Landkreises, wenn bekannt)."""
        best, best_score, best_pos = None, 0, 10 ** 9
        for r in self._kandidaten(land, landkreis):
            if r["_pat"] is None:
                r["_pat"] = [_muster(a) for a in aliase(r["name"])]
            treffer = [m for p in r["_pat"] for m in p.finditer(text)]
            if not treffer:
                continue
            score = len(treffer)
            if any(_PRAEFIX_VOR_NAME.search(text[max(0, m.start() - 40):m.start()]) for m in treffer):
                score += 5
            pos = min(m.start() for m in treffer)
            if score > best_score or (score == best_score and pos < best_pos):
                best, best_score, best_pos = r, score, pos
        return best

    def exakt(self, name: str, land: str = "", landkreis: str = "") -> dict | None:
        """Eindeutiger Treffer per Namen (im Land, bevorzugt im Landkreis), sonst None."""
        n = norm(name)
        if land:
            c = list(self.nach_norm.get((land, n), []))
        else:
            c = [r for (_, nn), v in self.nach_norm.items() if nn == n for r in v]
        c = list({id(r): r for r in c}.values())
        if landkreis:
            eng = [r for r in c if norm(r.get("landkreis", "")) == norm(landkreis)]
            c = eng or c
        return c[0] if len(c) == 1 else None

    def bbox(self, land: str):
        pts = [(r["lat"], r["lon"]) for r in self.nach_land.get(land, []) if r["lat"] is not None]
        if not pts:
            return (47.2, 55.1, 5.8, 15.1)
        la, lo = [p[0] for p in pts], [p[1] for p in pts]
        return (min(la) - .3, max(la) + .3, min(lo) - .3, max(lo) + .3)


class Geocoder:
    def __init__(self, daten: str = "daten", cache_dir: str = ".cache_pv", user_agent: str = "pv-register",
                 nominatim: bool = False, pause: float = 1.1):
        self.daten, self.cache_dir, self.ua = daten, cache_dir, user_agent
        self.nominatim, self.pause, self.letzte = nominatim, pause, 0.0
        self.gemeinden = Gemeindetabelle(os.path.join(daten, "gemeinden.csv"))
        self._gn: dict[str, list[tuple[float, float]]] | None = None
        self.stat: Counter = Counter()
        self.fehl: list[str] = []
        self.pfad = os.path.join(daten, "geocache.json")
        try:
            with open(self.pfad, encoding="utf-8") as f:
                self.cache = json.load(f)
        except (OSError, ValueError):
            self.cache = {}
        if not self.gemeinden:
            print("   ! daten/gemeinden.csv fehlt/leer -> erst quellen_entdecken.py laufen lassen "
                  "(liefert Gemeinde-Koordinaten). Ohne Tabelle nur Nominatim.")

    # ---- Gemeindename säubern (vor Projekt-Zuordnung aufrufen) ------------------------
    def kanonisch(self, text: str, landkreis: str, land: str, vorschlag: str) -> str:
        r = self.gemeinden.im_text(text, landkreis, land)
        if r:
            return r["name"]
        r = self.gemeinden.exakt(vorschlag, land, landkreis)
        return r["name"] if r else vorschlag

    # ---- GeoNames ---------------------------------------------------------------------
    def _geonames(self) -> dict:
        if self._gn is not None:
            return self._gn
        self._gn = defaultdict(list)
        zpath = os.path.join(self.cache_dir, "geonames_DE.zip")
        os.makedirs(self.cache_dir, exist_ok=True)
        try:
            if not os.path.exists(zpath):
                r = requests.get(GEONAMES_URL, timeout=180, headers={"User-Agent": self.ua})
                r.raise_for_status()
                with open(zpath, "wb") as f:
                    f.write(r.content)
            with zipfile.ZipFile(zpath) as z, z.open("DE.txt") as f:
                for zeile in io.TextIOWrapper(f, encoding="utf-8"):
                    p = zeile.rstrip("\n").split("\t")
                    if len(p) < 8 or p[6] != "P":
                        continue
                    pos = (float(p[4]), float(p[5]))
                    namen = {p[1], p[2], *[x for x in p[3].split(",") if x]}
                    for n in {norm(x) for x in namen if x}:
                        if len(n) >= 3:
                            self._gn[n].append(pos)
            print(f"   GeoNames geladen: {len(self._gn)} Ortsnamen")
        except Exception as e:  # noqa: BLE001
            print(f"   ! GeoNames nicht verfügbar ({e.__class__.__name__}: {e}) – Ortsteile nur per Fallback")
        return self._gn

    def _ortsteil(self, ortsteil: str, ref: dict | None):
        kand = self._geonames().get(norm(ortsteil), [])
        if not kand:
            return None
        if ref and ref["lat"] is not None:
            d, pos = min((km(ref["lat"], ref["lon"], *p), p) for p in kand)
            return pos if d <= MAX_KM_ORTSTEIL else None
        return kand[0] if len(kand) == 1 else None      # ohne Referenz nur eindeutige Namen

    # ---- Nominatim-Notnagel ----------------------------------------------------------
    def _nominatim(self, query: str, bbox):
        if query in self.cache:
            c = self.cache[query]
            return tuple(c) if c else None
        wait = self.pause - (time.time() - self.letzte)
        if wait > 0:
            time.sleep(wait)
        try:
            r = requests.get(NOMINATIM_URL, timeout=20, headers={"User-Agent": self.ua},
                             params={"q": query, "format": "jsonv2", "limit": 1, "countrycodes": "de"})
            self.letzte = time.time()
            if r.status_code != 200:
                self.stat[f"nominatim_http_{r.status_code}"] += 1
                return None                      # Fehler NICHT cachen
            treffer = r.json()
        except (requests.RequestException, ValueError) as e:
            self.stat[f"nominatim_{e.__class__.__name__}"] += 1
            return None
        pos = None
        if treffer:
            lat, lon = float(treffer[0]["lat"]), float(treffer[0]["lon"])
            if bbox[0] <= lat <= bbox[1] and bbox[2] <= lon <= bbox[3]:
                pos = (lat, lon)
        self.cache[query] = list(pos) if pos else None     # echtes "nichts gefunden" darf gecacht werden
        return pos

    # ---- Hauptfunktion ---------------------------------------------------------------
    def finde(self, ortsteil: str, gemeinde: str, landkreis: str, bundesland: str, projekt: str = ""):
        """-> (lat, lon, genauigkeit); (None, None, "") wenn nichts gefunden."""
        ref = self.gemeinden.exakt(gemeinde, bundesland, landkreis) if self.gemeinden else None
        if ortsteil:
            pos = self._ortsteil(ortsteil, ref)
            if pos:
                self.stat["ortsteil_geonames"] += 1
                return pos[0], pos[1], "Ortsteil/Gemarkung"
        if ref and ref["lat"] is not None:
            self.stat["gemeinde_tabelle"] += 1
            return ref["lat"], ref["lon"], "Gemeinde"
        grund = "Gemeinde nicht in Tabelle" if self.gemeinden else "keine Gemeindetabelle"
        if self.nominatim and gemeinde:
            bbox = self.gemeinden.bbox(bundesland)
            for q in ([f"{ortsteil}, {gemeinde}, {bundesland}, Deutschland"] if ortsteil else []) + \
                     [f"{gemeinde}, {landkreis}, {bundesland}, Deutschland" if landkreis
                      else f"{gemeinde}, {bundesland}, Deutschland"]:
                pos = self._nominatim(q, bbox)
                if pos:
                    self.stat["nominatim_ok"] += 1
                    return pos[0], pos[1], "Ortsteil/Gemarkung" if q.startswith(ortsteil + ",") and ortsteil else "Gemeinde"
            grund += "; Nominatim ohne Treffer/Fehler"
        self.stat["nicht_gefunden"] += 1
        self.fehl.append(f"{projekt or '?'} | Gemeinde='{gemeinde[:40]}' Ortsteil='{ortsteil}' Landkreis='{landkreis}' -> {grund}")
        return None, None, ""

    def speichern(self) -> None:
        os.makedirs(os.path.dirname(self.pfad) or ".", exist_ok=True)
        with open(self.pfad, "w", encoding="utf-8") as f:
            json.dump(self.cache, f, ensure_ascii=False)

    def bericht(self) -> None:
        print("   Geocoding:", ", ".join(f"{k}: {v}" for k, v in sorted(self.stat.items())) or "nichts zu tun")
        for z in self.fehl[:25]:
            print("   ! ohne Koordinate:", z)
        if len(self.fehl) > 25:
            print(f"   ! … und {len(self.fehl) - 25} weitere")



# Gespeicherter Zustand (Bestand und Marken je Bundesland)
# Persistenter Zustand für das PV-Beschlussregister
# =================================================
#
# Problem vorher: Jeder Lauf begann bei null (Ergebnis nur als Artifact, Actions-Cache kann nach
# 7 Tagen ohne Zugriff verfallen, Gemini wurde jedes Mal neu bezahlt, SessionNet wurde jedes Mal
# komplett rückwärts durchsucht).
#
# Jetzt: Der Bestand liegt im Repo (daten/beschluesse_<Bundesland>.jsonl, eine Zeile je Beschluss)
# plus Marken je Quelle (daten/marken_<Bundesland>.json, z. B. höchste gesehene Sitzungsnummer).
# Der Workflow committet beides nach jedem Lauf. Ein Lauf verarbeitet nur, was neu ist.

#!/usr/bin/env python3



def _slug(land: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", land.lower().replace("ä", "ae").replace("ö", "oe")
                  .replace("ü", "ue").replace("ß", "ss")).strip("_")


_MOJI = re.compile(r"[ÃÂ][^\x00-\x7f]|â€.")


def _byte(c: str) -> bytes:
    try:
        return c.encode("cp1252")
    except UnicodeEncodeError:
        return c.encode("latin-1")


def _moji_teil(m) -> str:
    try:
        return b"".join(_byte(c) for c in m.group()).decode("utf-8")
    except (UnicodeEncodeError, UnicodeDecodeError):
        return m.group()


def repariere_text(t):
    """Behebt UTF-8-Text, der als Latin-1 gelesen wurde ("FrÃ¼hzeitige" -> "Frühzeitige"). Harmlos für sauberen Text."""
    return _MOJI.sub(_moji_teil, t) if isinstance(t, str) else t


REGEX_VERSION = 2   # erhöhen, wenn PV_RE/PLANUNG_RE geändert werden: verworfene Seiten werden dann erneut geprüft


def unplausibel(d: dict) -> bool:
    """Heuristisch erfasster Eintrag ohne jeden PV-Hinweis: weder im Titel/Plannamen noch als erkanntes Konzept
    (Freifläche, Agri-PV …). Das sind meist Mischausgaben (Amtsblatt, Homepage), in denen PV irgendwo anders vorkommt:
    'Zimmerei mit Wohngebäude', 'Fahrradabstellanlagen', 'Milieuschutz-Satzung'. 9 % der Projekte hingen nur an solchen."""
    if d.get("extraktion") != "heuristik" or d.get("konzept"):
        return False
    import pv_beschluesse as pv  # lazy, vermeidet Zirkelimport
    return not pv.PV_RE.search(f"{d.get('titel') or ''} {d.get('planname') or ''}")


class Zustand:
    def __init__(self, verzeichnis: str, land: str):
        os.makedirs(verzeichnis, exist_ok=True)
        s = _slug(land)
        self.pfad = os.path.join(verzeichnis, "beschluesse", f"{s}.jsonl")
        self.marken_pfad = os.path.join(verzeichnis, "marken", f"{s}.json")
        os.makedirs(os.path.dirname(self.pfad), exist_ok=True)
        os.makedirs(os.path.dirname(self.marken_pfad), exist_ok=True)
        self.eintraege: dict[str, dict] = {}
        self.marken: dict[str, dict] = {}
        self.neu = 0
        self.verworfen: set[str] = set()
        if os.path.exists(self.pfad):
            with open(self.pfad, encoding="utf-8") as f:
                for zeile in f:
                    if zeile.strip():
                        d = json.loads(zeile)
                        d = {k: repariere_text(v) for k, v in d.items()}   # alte Einträge mit kaputten Umlauten heilen
                        if unplausibel(d):
                            self.verworfen.add(self.key(d))
                            continue
                        self.eintraege[self.key(d)] = d
        if os.path.exists(self.marken_pfad):
            with open(self.marken_pfad, encoding="utf-8") as f:
                self.marken = json.load(f)
        self.verworfen |= set(self.marken.pop("_verworfen", []))
        if self.marken.get("_regex", {}).get("version") != REGEX_VERSION:
            # Der PV-Suchausdruck hat sich geändert (z. B. "Fotovoltaik"): früher verworfene Seiten neu prüfen lassen
            self.verworfen = set()
            self.marken["_regex"] = {"version": REGEX_VERSION}

    @staticmethod
    def key(d: dict) -> str:
        return d.get("schluessel") or d.get("link") or f"{d.get('datum')}|{d.get('gemeinde')}|{d.get('titel')}"

    # ---- Beschlüsse -------------------------------------------------------------
    def hat(self, schluessel: str) -> bool:
        """Schon verarbeitet (als Treffer ODER als 'kein PV-Bauleitplan' verworfen)?"""
        return bool(schluessel) and (schluessel in self.eintraege or schluessel in self.verworfen)

    def verwirf(self, schluessel: str) -> None:
        if schluessel:
            self.verworfen.add(schluessel)

    def add(self, d: dict) -> None:
        k = self.key(d)
        if unplausibel(d):
            self.verworfen.add(k)
            return
        if k not in self.eintraege:
            self.neu += 1
        self.eintraege[k] = d

    def alle(self) -> list[dict]:
        return list(self.eintraege.values())

    def ersetze(self, dicts: list[dict]) -> None:
        """Nach Projekt-Zuordnung/Geocoding den angereicherten Bestand zurückschreiben."""
        self.eintraege = {self.key(d): d for d in dicts}

    # ---- Marken je Quelle -------------------------------------------------------
    def marke(self, quelle: str, name: str, default=None):
        return self.marken.get(quelle, {}).get(name, default)

    def setze(self, quelle: str, name: str, wert) -> None:
        self.marken.setdefault(quelle, {})[name] = wert

    # ---- Speichern --------------------------------------------------------------
    def speichern(self) -> None:
        tmp = self.pfad + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            for d in sorted(self.eintraege.values(), key=lambda x: (x.get("projekt_id", ""), x.get("datum", ""))):
                f.write(json.dumps(d, ensure_ascii=False, sort_keys=True) + "\n")
        os.replace(tmp, self.pfad)
        with open(self.marken_pfad, "w", encoding="utf-8") as f:
            json.dump({**self.marken, "_verworfen": sorted(self.verworfen)}, f, ensure_ascii=False, indent=1,
                      sort_keys=True)

    @staticmethod
    def alle_laender(verzeichnis: str) -> list[dict]:
        out = []
        for p in sorted(glob.glob(os.path.join(verzeichnis, "beschluesse", "*.jsonl"))):
            with open(p, encoding="utf-8") as f:
                out += [json.loads(z) for z in f if z.strip()]
        return out



# Beschlusstyp nachklaeren
# Phase nachklären: Detailseite und PDFs öffnen, wenn der Beschlusstyp "Unklar" ist
# ===============================================================================
#
# Viele Treffer (Gemeinde-Homepages, Landesportale, Vorlagen mit knappem Titel) nennen im Titel keine Phase.
# Dieses Modul öffnet für solche Einträge die Detailseite (bei JavaScript-Seiten im Browser) sowie bis zu
# 4 verlinkte PDFs (Beschlussvorlage, Bekanntmachung, Begründung), liest den Beschlussvorschlag und bestimmt
# daraus den Verfahrensschritt (Aufstellungsbeschluss, frühzeitige Beteiligung, Auslegung, Abwägung, Satzung ...).
# Fehlende Angaben (Plan-Name, Fläche, Leistung, Entwickler) werden aus dem größeren Text ergänzt.
#
# Vorsicht statt Raten: Bleibt der Schritt unklar, bleibt er "Unklar". Jeder Eintrag wird höchstens alle
# 60 Tage erneut geprüft.

#!/usr/bin/env python3



ABSCHNITT_RE = re.compile(r"beschlussvorschlag|beschlussempfehlung|beschlussentwurf|beschlusstext|beschließt|"
                          r"wird beschlossen|beschlossen wird|der (gemeinde|stadt|ortsgemeinde|verbandsgemeinde)?rat .{0,40}beschließt",
                          re.I)
PDF_RE = re.compile(r"\.pdf|getfile|download|dokument|anlage|bekanntmachung|begr[üu]ndung|vorlage", re.I)
NEU_PRUEFEN_TAGE = 60
MAX_PDFS = 4
BEZUG = re.compile(r"beschl|bekannt|ausleg|beteilig|satzung|aufstell|abw[äa]g", re.I)


def beschlussabschnitt(text: str) -> str:
    m = ABSCHNITT_RE.search(text)
    return text[m.start():m.start() + 1800] if m else ""


def typ_aus_text(pv, titel: str, text: str) -> str | None:
    """Verfahrensschritt aus Titel, Beschlussvorschlag oder – nur bei Beschluss-/Bekanntmachungsbezug – dem übrigen Text."""
    for quelle in (titel, beschlussabschnitt(text)):
        low = quelle.lower()
        for name, pat in reversed(pv.BESCHLUSS_TYPEN):          # späterer Schritt gewinnt
            if re.search(pat, low):
                return name
    low = text[:12000].lower()
    for name, pat in reversed(pv.BESCHLUSS_TYPEN):
        for m in re.finditer(pat, low):
            if BEZUG.search(low[max(0, m.start() - 150):m.end() + 150]):
                return name
    return None


def _seitentext(http, pv, url: str):
    """(Text, PDF-Links) einer Seite; JavaScript-Seiten im Browser nachladen."""
    if re.search(r"\.pdf(\?|$)", url, re.I):
        return pv.dokument_text(http, url), []
    html = http.get(url, cache=False)
    soup = BeautifulSoup(html, "html.parser")
    text = pv.html_text(html)
    if len(text) < 400 and soup.find("script"):
        g = http.render(url)
        if g:
            html = g
            soup = BeautifulSoup(html, "html.parser")
            text = pv.html_text(html)
    pdfs = []
    for a in soup.find_all("a", href=True):
        absu = urljoin(url, a["href"]).split("#")[0]
        if PDF_RE.search(absu + " " + a.get_text(" ", strip=True)) and not re.search(r"\.(png|jpe?g|gif|zip|docx?|xlsx?)$", absu, re.I):
            pdfs.append(absu)
    return text, list(dict.fromkeys(pdfs))


def klaere_eintrag(http, pv, b) -> bool:
    """Versucht, den Schritt eines unklaren Beschlusses zu bestimmen. True, wenn geändert."""
    texte, pdfs = [], []
    seiten = [u for u in (b.link, b.dokument_link) if u]
    for u in dict.fromkeys(seiten):
        try:
            t, p = _seitentext(http, pv, u)
        except Exception:  # noqa: BLE001
            continue
        texte.append(t)
        pdfs += p
    for u in list(dict.fromkeys(pdfs))[:MAX_PDFS]:
        if u in seiten:
            continue
        try:
            texte.append(pv.dokument_text(http, u)[:20000])
        except Exception:  # noqa: BLE001
            continue
    text = "\n".join(texte)[:80000]
    if not text.strip():
        return False
    typ = typ_aus_text(pv, b.titel, text)
    if not typ:
        return False
    b.beschlusstyp = typ
    # Fehlende Angaben aus dem größeren Text ergänzen
    q = pv.Quelle(b.quelle or b.gemeinde, b.landkreis, "html", b.link or "", b.bundesland)
    n = pv.extrahiere_heuristisch({"titel": b.titel, "datum": b.datum, "text": text, "link": b.link,
                                   "dokument_link": b.dokument_link, "body_name": b.gemeinde}, q)
    for feld in ("planname", "plannr", "flaeche_ha", "leistung_mw", "entwickler", "konzept"):
        if not getattr(b, feld, "") and getattr(n, feld, ""):
            setattr(b, feld, getattr(n, feld))
    return True


def nachklaeren(http, z, beschluesse: list, max_n: int = 200, parallel: int = 1) -> None:
    import pv_beschluesse as pv
    heute = dt.date.today()
    todo = []
    for b in beschluesse:
        if b.beschlusstyp != "Unklar" or not (b.link or b.dokument_link):
            continue
        zuletzt = z.marke("_nachklaeren", b.schluessel or b.link)
        if zuletzt and (heute - dt.date.fromisoformat(zuletzt)).days < NEU_PRUEFEN_TAGE:
            continue
        todo.append(b)
    todo = todo[:max_n]
    if not todo:
        return
    print(f"Phase nachklären: {len(todo)} unklare Einträge …", flush=True)

    def arbeit(b):
        try:
            return klaere_eintrag(http, pv, b)
        except Exception as e:  # noqa: BLE001
            print(f"   ! Nachklären fehlgeschlagen ({b.gemeinde}): {e}")
            return False

    if parallel > 1:
        from concurrent.futures import ThreadPoolExecutor
        with ThreadPoolExecutor(max_workers=parallel) as pool:
            ergebnis = list(pool.map(arbeit, todo))
    else:
        ergebnis = [arbeit(b) for b in todo]
    for b in todo:
        z.setze("_nachklaeren", b.schluessel or b.link, heute.isoformat())
    geklaert = sum(ergebnis)
    print(f"   Phase geklärt: {geklaert} von {len(todo)}", flush=True)
    for b, ok in zip(todo, ergebnis):
        if ok:
            print(f"   ✓ {b.gemeinde} | {b.beschlusstyp} | {b.titel[:70]}")
