"""Gespeicherte Karten lesen, Kennzahlen je Feldklasse, Verdikte als reine Funktionen (Art, Text)."""

import json
from pathlib import Path

import numpy as np

import emw_constants as C

DATEI = Path(__file__).resolve().parent / "emw_daten.json"


def lade_daten():
    return json.loads(DATEI.read_text(encoding="utf-8"))


def komma(x, stellen=2):
    return f"{x:.{stellen}f}".replace(".", ",").replace("-", "−")


def vorzeichen(x, stellen=2):
    return ("+" if x > 0 else "") + komma(x, stellen) if round(x, stellen) != 0 else komma(0.0, stellen)


def bereich(zahlen):
    """[4, 5, 6, 7] -> '4 bis 7'; [1, 2] -> '1 und 2'; [1, 4, 5] -> '1, 4 und 5'."""
    zahlen = sorted(zahlen)
    if len(zahlen) > 2 and zahlen[-1] - zahlen[0] == len(zahlen) - 1:
        return f"{zahlen[0]} bis {zahlen[-1]}"
    if len(zahlen) > 1:
        return ", ".join(str(z) for z in zahlen[:-1]) + f" und {zahlen[-1]}"
    return str(zahlen[0])


def karte(daten, rutschen, n):
    return np.array(daten["karten"][rutschen][str(n)])


def klassenmittel(werte, klassen):
    return {name: float(werte[maske].mean()) for name, maske in klassen.items()}


def vorsprung_je_n(daten, rutschen):
    """{n: Tore minus freie Felder} über alle gemessenen Vorausschauen."""
    return {int(n): tor - frei for n, (tor, frei) in daten["tore_frei"][rutschen].items()}


def rang(x):
    """Ränge mit gemittelten Gleichständen (auf 6 Stellen)."""
    x = np.round(np.asarray(x, dtype=float), 6)
    r = np.empty(len(x))
    r[np.argsort(x, kind="stable")] = np.arange(len(x))
    for v in np.unique(x):
        r[x == v] = r[x == v].mean()
    return r


def zentralitaet(werte, mittlerer_weg):
    """Rangkorrelation zwischen Empowerment und Nähe (kleiner mittlerer Weg zu allen Feldern)."""
    return float(np.corrcoef(rang(werte), rang(-np.asarray(mittlerer_weg)))[0, 1])


def verdict_tore(vorsprung, n, rutschen, bestes_tor=None):
    """Liegen die Tore bei der gezeigten Einstellung im Mittel vorn? `bestes_tor`: ist das beste Feld der Halle ein Tor?"""
    wann = f"bei **{n} {'Befehl' if n == 1 else 'Befehlen'}** Vorausschau und Rutschen „{C.RUTSCHEN_NAMEN[rutschen]}“"
    feld = "" if bestes_tor is None else f" Das beste Feld der Halle ist dabei {'ein' if bestes_tor else '**kein**'} Tor."
    if vorsprung > C.GLEICHAUF:
        return "success", f"**Im Mittel ja:** Die Tore liegen {wann} im Mittel **{komma(vorsprung)} Bit vor** den freien Feldern.{feld}"
    if vorsprung < -C.GLEICHAUF:
        return "warning", f"**Im Mittel nein:** Die Tore liegen {wann} im Mittel **{komma(-vorsprung)} Bit hinter** den freien Feldern.{feld}"
    return "info", f"**Gleichauf:** {wann[0].upper()}{wann[1:]} trennen Tore und freie Felder im Mittel nur {vorzeichen(vorsprung, 3)} Bit.{feld}"


def verdict_vorausschau(je_n, rutschen):
    """Bei welchen gemessenen Vorausschauen liegen die Tore vorn?"""
    alle = sorted(je_n)
    vorn = [n for n in alle if je_n[n] > C.GLEICHAUF]
    kopf = f"Rutschen „{C.RUTSCHEN_NAMEN[rutschen]}“, gemessen mit {bereich(alle)} Befehlen: "
    if not vorn:
        return "warning", kopf + "Die Tore liegen **bei keiner davon vorn**."
    hinten = [n for n in alle if je_n[n] < -C.GLEICHAUF]
    gleich = [n for n in alle if n not in vorn and n not in hinten]
    text = kopf + f"Die Tore liegen **bei {bereich(vorn)} Befehlen vorn**"
    if hinten:
        text += f", bei {bereich(hinten)} hinten"
    if gleich:
        text += f", bei {bereich(gleich)} gleichauf"
    return "info", text + "."
