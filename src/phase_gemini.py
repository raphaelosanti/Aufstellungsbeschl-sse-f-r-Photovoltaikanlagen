#!/usr/bin/env python3
"""
Phase klären mit Gemini: bereits gespeicherte Einträge mit Beschlusstyp "Unklar" nachlesen
=====================================================================================

Die Mustersuche bestimmt bei vielen Einträgen keinen Verfahrensschritt (Bekanntmachung ohne Phase im Titel, knappe Vorlagen).
Dieses Skript öffnet für jeden solchen Eintrag Seite und PDFs wie pv_nachklaeren.py, lässt Gemini den Text lesen und trägt
Beschlusstyp, Plan, Fläche, Leistung, Entwickler und Konzept ein. Hält Gemini den Eintrag für kein PV-Bauleitplanverfahren,
wird er verworfen (und nicht erneut gesammelt). Ist Gemini unsicher, bleibt der Eintrag "Unklar".

Gratis-Kontingente sind knapp: Anfragen laufen mit fester Rate (--pro-minute), bei 429 wird gewartet, ist das Tageskontingent
erschöpft, endet der Lauf sauber. Jeder Eintrag wird nur einmal je 90 Tage bearbeitet; der nächste Start macht weiter.

Aufruf:  python src/phase_gemini.py [--land Bayern] [--max-minuten 150] [--pro-minute 8] [--parallel 4] [--probe]
Benötigt die Umgebungsvariable GEMINI_API_KEY.
"""
from __future__ import annotations

import argparse
import dataclasses
import datetime as dt
import json
import os
import re
import sys
import threading
import time

import requests

import pv_beschluesse as pv
import pv_nachklaeren as nk
from pv_amtsblatt import fenster
from pv_state import Zustand
from quellen_entdecken import BUNDESLAENDER

NEU_TAGE = 90
GUELTIG = {"Aufstellungsbeschluss", "Frühzeitige Beteiligung", "Entwurfs-/Auslegungsbeschluss", "Abwägungsbeschluss",
           "Satzungsbeschluss", "Inkrafttreten/Bekanntmachung"}


class Kontingent(Exception):
    """Tageskontingent der Gemini-API erschöpft: Lauf beenden."""


class Takt:
    """Gleichmäßige Rate über alle Threads (Anfragen je Minute)."""

    def __init__(self, pro_minute: float):
        self.abstand = 60.0 / max(pro_minute, 0.1)
        self.naechste = 0.0
        self.sperre = threading.Lock()

    def warte(self) -> None:
        with self.sperre:
            jetzt = time.monotonic()
            t = max(jetzt, self.naechste)
            self.naechste = t + self.abstand
        if t > jetzt:
            time.sleep(t - jetzt)


def gemini_json(text: str, takt: Takt) -> dict | None:
    """Antwort als dict; None bei dauerhaftem Fehler dieses Eintrags; Kontingent bei erschöpftem Tageslimit."""
    key = os.environ.get("GEMINI_API_KEY")
    if not key:
        raise SystemExit("GEMINI_API_KEY ist nicht gesetzt.")
    body = {"contents": [{"parts": [{"text": pv.GEMINI_PROMPT + text[:30000]}]}],
            "generationConfig": {"responseMimeType": "application/json", "temperature": 0}}
    for versuch in range(5):
        takt.warte()
        try:
            r = pv.gemini_antwort(body, key)
            if r.status_code == 429:
                if re.search(r"per ?day|daily|PerDay", r.text, re.I) and versuch >= 1:
                    raise Kontingent(r.text[:200])
                time.sleep(20 * (versuch + 1))
                continue
            r.raise_for_status()
            return json.loads(r.json()["candidates"][0]["content"]["parts"][0]["text"])
        except Kontingent:
            raise
        except RuntimeError as e:                       # kein Modell erreichbar: sinnlos weiterzumachen, nichts wird als erledigt markiert
            raise Kontingent(str(e)) from e
        except Exception as e:  # noqa: BLE001
            if versuch == 4:
                print(f"   ! Gemini-Fehler: {e}", file=sys.stderr)
                return None
            time.sleep(3 * (versuch + 1))
    raise Kontingent("429 nach mehreren Versuchen")


def eintrag_text(http, b) -> str:
    """Seite und bis zu 4 PDFs des Eintrags als Text (wie pv_nachklaeren.klaere_eintrag)."""
    texte, pdfs = [], []
    seiten = [u for u in (b.link, b.dokument_link) if u]
    for u in dict.fromkeys(seiten):
        try:
            t, p = nk._seitentext(http, pv, u)
        except Exception:  # noqa: BLE001
            continue
        texte.append(t)
        pdfs += p
    for u in list(dict.fromkeys(pdfs))[:nk.MAX_PDFS]:
        if u in seiten:
            continue
        try:
            texte.append(pv.dokument_text(http, u)[:20000])
        except Exception:  # noqa: BLE001
            continue
    text = "\n".join(texte)[:80000]
    fens = fenster(text) if text.strip() else []
    # PV-Textfenster zuerst: dort steht der Beschluss, der Rest der Seite ist meist Navigation und anderes
    return (b.titel + "\n" + "\n\n".join(fens) + "\n\n" + text)[:30000] if text.strip() else ""


def uebernehme(b, j: dict) -> bool:
    """Trägt Gemini-Angaben ein. True, wenn der Beschlusstyp jetzt geklärt ist."""
    for feld in ("planname", "plannr", "konzept", "entwickler"):
        if j.get(feld) and not getattr(b, feld, ""):
            setattr(b, feld, str(j[feld]))
    for feld in ("flaeche_ha", "leistung_mw"):
        if isinstance(j.get(feld), (int, float)) and not getattr(b, feld, None):
            setattr(b, feld, float(j[feld]))
    if not b.ortsteil and j.get("ortsteil"):
        b.ortsteil = str(j["ortsteil"])
    if isinstance(j.get("negativ"), bool):
        b.negativ = j["negativ"]
    b.extraktion = "gemini"
    if j.get("beschlusstyp") in GUELTIG:
        b.beschlusstyp = j["beschlusstyp"]
        return True
    return False


def bearbeite_land(land: str, a, http, takt, ende: float, zaehler: dict) -> None:
    z = Zustand(a.daten, land)
    beschluesse = [pv.von_dict(d) for d in z.alle()]
    uniq: dict = {}
    for b in beschluesse:
        uniq.setdefault((b.datum, b.gemeinde, b.titel), b)
    beschluesse = list(uniq.values())
    heute = dt.date.today()
    todo = []
    for b in beschluesse:
        if b.beschlusstyp != "Unklar" or not (b.link or b.dokument_link):
            continue
        zuletzt = z.marke("_gemini2", b.schluessel or b.link)
        if zuletzt and (heute - dt.date.fromisoformat(zuletzt)).days < NEU_TAGE:
            continue
        todo.append(b)
    if not todo:
        print(f"{land}: nichts zu klären")
        return
    # Einträge mit PV im Titel oder erkanntem Konzept zuerst: dort lohnt jeder Aufruf am meisten
    todo.sort(key=lambda b: (not pv.PV_RE.search(b.titel + " " + b.planname), not b.konzept))
    if a.probe:
        todo = todo[:a.probe]
    print(f"{land}: {len(todo)} unklare Einträge", flush=True)
    verworfen: list = []
    stop = threading.Event()

    def arbeit(b) -> str:
        if stop.is_set() or time.monotonic() > ende:
            return "zeit"
        text = eintrag_text(http, b)
        if not text:
            return "kein_text"
        try:
            j = gemini_json(text, takt)
        except Kontingent as e:
            print(f"   Tageskontingent erschöpft: {e}")
            stop.set()
            return "zeit"
        if j is None:
            return "fehler"
        if j.get("relevant") is False:
            return "irrelevant"
        return "geklaert" if uebernehme(b, j) else "unklar"

    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(max_workers=a.parallel) as pool:
        ergebnis = list(pool.map(arbeit, todo))
    for b, e in zip(todo, ergebnis):
        zaehler[e] = zaehler.get(e, 0) + 1
        if e in ("zeit", "fehler"):
            continue                                    # nicht bearbeitet bzw. Aufruf gescheitert: beim nächsten Start wieder dran
        z.setze("_gemini2", b.schluessel or b.link, heute.isoformat())
        if e == "irrelevant":
            verworfen.append(b)
            z.verwirf(b.schluessel or b.link)
        elif e == "geklaert":
            print(f"   ✓ {b.gemeinde} | {b.beschlusstyp} | {b.titel[:70]}")
    if verworfen:
        ids = {id(b) for b in verworfen}
        beschluesse = [b for b in beschluesse if id(b) not in ids]
        print(f"   {len(verworfen)} Einträge verworfen (kein PV-Bauleitplanverfahren), z. B.:")
        for b in verworfen[:15]:
            print(f"     – {b.gemeinde} | {b.titel[:80]}")
    z.ersetze([dataclasses.asdict(b) for b in beschluesse])
    z.speichern()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--daten", default="daten")
    ap.add_argument("--land", default="")
    ap.add_argument("--max-minuten", type=float, default=150)
    ap.add_argument("--pro-minute", type=float, default=8, help="Gemini-Anfragen je Minute (Gratis-Zugang: ~10)")
    ap.add_argument("--parallel", type=int, default=4)
    ap.add_argument("--probe", type=int, default=0, help="nur die ersten N Einträge je Land (Test)")
    a = ap.parse_args()
    if not os.environ.get("GEMINI_API_KEY"):
        print("GEMINI_API_KEY ist nicht gesetzt (Repo → Settings → Secrets and variables → Actions).")
        return 1
    ende = time.monotonic() + a.max_minuten * 60
    http, takt, zaehler = pv.Http(pause=0.7), Takt(a.pro_minute), {}
    laender = [a.land] if a.land else list(BUNDESLAENDER)
    for land in laender:
        if time.monotonic() > ende:
            break
        bearbeite_land(land, a, http, takt, ende, zaehler)
    print("\nErgebnis:", zaehler)
    return 0


if __name__ == "__main__":
    sys.exit(main())
