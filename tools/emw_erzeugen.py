"""Erzeugt emw_daten.json. Aufruf im Ordner der Demo: python tools/emw_erzeugen.py (die Vorausschauen 7 und 8 brauchen am längsten).

karten:        Empowerment je Feld, n = 1 bis 5, vier Rutsch-Stufen (Abbruch bei Restlücke 1e-4 Bit).
tore_frei:     Mittel der vier Tore und der freien Felder, n = 1 bis 8 (bei n = 6 bis 8 nur diese 48 Felder, Abbruch bei 1e-3 Bit).
ohne_stehen:   Mittel je Feldklasse ohne den Befehl "stehen" (Rutschen nie und 1 von 3).
rueckmeldung:  Mittel je Feldklasse, wenn die Befehle auf das Rutschen reagieren dürfen (untere Schranke; 1 von 10 und 1 von 3)."""

import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np  # noqa: E402

import emw_algorithm as A  # noqa: E402
import emw_constants as C  # noqa: E402
from emw_evaluation import klassenmittel  # noqa: E402
from emw_welt import Welt  # noqa: E402

ZIEL_DATEI = Path(__file__).resolve().parent.parent / "emw_daten.json"
N_WEIT = (6, 7, 8)
N_GEGEN = (4, 5)


def ein_auftrag(auftrag):
    art, rutschen, n = auftrag
    t = time.time()
    w = Welt(C.RUTSCHEN[rutschen], stehen=art != "ohne_stehen")
    klassen = w.klassen()
    luecke = 0.0
    if art in ("karte", "ohne_stehen"):
        werte, luecke = A.karte(w, n)
        ergebnis = [round(float(x), 6) for x in werte] if art == "karte" else klassenmittel(werte, klassen)
    else:                                                  # "weit": nur Tore und freie Felder
        mittel = {}
        for name in ("Tor", "frei"):
            werte = []
            for s in np.flatnonzero(klassen[name]):
                wert, l, _ = A.empowerment(w, int(s), n, tol=1e-3, max_it=2000)
                werte.append(wert)
                luecke = max(luecke, l)
            mittel[name] = float(np.mean(werte))
        ergebnis = [mittel["Tor"], mittel["frei"]]
    print(f"{art:12} Rutschen {rutschen:2} n={n}: {time.time() - t:.0f} s, Lücke {luecke:.1e}", flush=True)
    return auftrag, ergebnis, luecke


def ein_feld(auftrag):
    rutschen, n, s = auftrag
    return A.mit_rueckmeldung(Welt(C.RUTSCHEN[rutschen]), s, n)


def auftraege():
    a = [("karte", r, n) for r in C.RUTSCHEN for n in C.N_WAHL]
    a += [("weit", r, n) for n in N_WEIT for r in C.RUTSCHEN]
    a += [("ohne_stehen", r, n) for r in ("0", "33") for n in N_GEGEN]
    return a


def main():
    """Ohne Argument alles; mit "rueckmeldung" nur diese Werte neu rechnen und in die vorhandene Datei eintragen."""
    nur = sys.argv[1] if len(sys.argv) > 1 else None
    if nur:
        daten = json.loads(ZIEL_DATEI.read_text(encoding="utf-8"))
    else:
        daten = {"karten": {}, "tore_frei": {r: {} for r in C.RUTSCHEN}, "ohne_stehen": {}, "rueckmeldung": {}, "luecke": {"karten": 0.0, "weit": 0.0}}
    klassen = Welt(0.0).klassen()
    liste = [a for a in auftraege() if nur is None]
    with ProcessPoolExecutor(max_workers=max(2, (os.cpu_count() or 4) - 2)) as pool:
        for (art, r, n), ergebnis, luecke in pool.map(ein_auftrag, liste):
            if art == "karte":
                daten["karten"].setdefault(r, {})[str(n)] = ergebnis
                m = klassenmittel(np.array(ergebnis), klassen)
                daten["tore_frei"][r][str(n)] = [m["Tor"], m["frei"]]
                daten["luecke"]["karten"] = max(daten["luecke"]["karten"], luecke)
            elif art == "weit":
                daten["tore_frei"][r][str(n)] = ergebnis
                daten["luecke"]["weit"] = max(daten["luecke"]["weit"], luecke)
            else:
                daten[art].setdefault(r, {})[str(n)] = ergebnis
        for r in ("10", "33"):                               # je Feld ein Auftrag: rund 20 s je Feld
            for n in N_GEGEN:
                t = time.time()
                werte = np.array(list(pool.map(ein_feld, [(r, n, s) for s in range(Welt().S)])))
                daten["rueckmeldung"].setdefault(r, {})[str(n)] = klassenmittel(werte, klassen)
                print(f"rueckmeldung Rutschen {r:2} n={n}: {time.time() - t:.0f} s", daten["rueckmeldung"][r][str(n)], flush=True)
    ZIEL_DATEI.write_text(json.dumps(daten, separators=(",", ":")), encoding="utf-8", newline="\n")
    print("gespeichert:", ZIEL_DATEI, ZIEL_DATEI.stat().st_size, "Byte")


if __name__ == "__main__":
    main()
