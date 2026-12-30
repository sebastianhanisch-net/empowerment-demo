"""Jede Zahl der README, nachgeprüft an emw_daten.json; ein Teil der Daten wird neu gerechnet."""

import numpy as np
import pytest

import emw_algorithm as A
import emw_constants as C
import emw_evaluation as ev
from emw_welt import Welt

DATEN = ev.lade_daten()
KLASSEN = Welt().klassen()

TABELLE = {      # Rutschen -> Tore minus freie Felder bei 1 bis 8 Befehlen, auf zwei Stellen
    "0": (-0.74, -0.37, -0.09, 0.10, 0.22, 0.22, 0.12, 0.00),
    "10": (-0.63, -0.40, -0.22, -0.09, 0.00, 0.04, 0.04, 0.04),
    "33": (-0.56, -0.53, -0.48, -0.40, -0.31, -0.25, -0.21, -0.17),
    "60": (-0.61, -0.67, -0.63, -0.56, -0.50, -0.45, -0.42, -0.39),
}


def _gegen(art, r, n):
    m = DATEN[art][r][str(n)]
    return m["Tor"] - m["frei"]


@pytest.mark.parametrize("r", list(TABELLE))
def test_tabelle_tore_minus_freie(r):
    je_n = ev.vorsprung_je_n(DATEN, r)
    assert sorted(je_n) == list(range(1, 9))
    assert [round(je_n[n], 2) + 0.0 for n in range(1, 9)] == pytest.approx(list(TABELLE[r]), abs=1e-9)


def test_kernaussage():
    ohne, oft = ev.vorsprung_je_n(DATEN, "0"), ev.vorsprung_je_n(DATEN, "33")
    assert [n for n, v in ohne.items() if v > C.GLEICHAUF] == [4, 5, 6, 7]
    assert [n for n, v in ohne.items() if v < -C.GLEICHAUF] == [1, 2, 3]
    assert not [n for n, v in oft.items() if v > -C.GLEICHAUF]
    assert [n for n, v in ev.vorsprung_je_n(DATEN, "10").items() if v > C.GLEICHAUF] == [6, 7, 8]
    assert all(oft[n + 1] > oft[n] for n in range(1, 8))                    # der Rückstand wird mit jedem Befehl kleiner


@pytest.mark.parametrize("r,erwartet", [("33", (1.65, 2.05, 1.71, 1.49)), ("0", (4.81, 4.70, 4.35, 4.10))])
def test_klassenmittel_bei_vier_befehlen(r, erwartet):
    m = ev.klassenmittel(ev.karte(DATEN, r, 4), KLASSEN)
    assert [m[k] for k in ("Tor", "frei", "Wand", "Ecke")] == pytest.approx(erwartet, abs=0.0051)


def test_gegenproben():
    assert [_gegen("rueckmeldung", "10", n) for n in (4, 5)] == pytest.approx([-0.05, 0.07], abs=0.0051)
    assert [_gegen("rueckmeldung", "33", n) for n in (4, 5)] == pytest.approx([-0.18, -0.14], abs=0.0051)
    assert [_gegen("ohne_stehen", "0", n) for n in (4, 5)] == pytest.approx([0.22, 0.25], abs=0.0051)
    assert [_gegen("ohne_stehen", "33", n) for n in (4, 5)] == pytest.approx([-0.01, 0.01], abs=0.0051)


def test_naehe_zur_mitte():
    w = Welt()
    naehe = [w.abstaende(s).mean() for s in range(w.S)]
    ohne = [ev.zentralitaet(ev.karte(DATEN, "0", n), naehe) for n in C.N_WAHL]
    assert ohne == pytest.approx([0.48, 0.62, 0.73, 0.84, 0.90], abs=0.0051)
    oft = [ev.zentralitaet(ev.karte(DATEN, "33", n), naehe) for n in C.N_WAHL]
    assert min(oft) == pytest.approx(0.48, abs=0.0051) and max(oft) == pytest.approx(0.61, abs=0.0051)


def test_bestes_feld_ist_nur_manchmal_ein_tor():
    """Grundlage des Verdikts: Bei 4 Befehlen ohne Rutschen ist kein Tor das beste Feld, bei 5 schon."""
    for n, ist_tor in ((4, False), (5, True)):
        werte = ev.karte(DATEN, "0", n)
        assert bool(werte[KLASSEN["Tor"]].max() >= werte.max() - 1e-3) is ist_tor


def test_restluecke():
    assert DATEN["luecke"]["karten"] <= 0.0004 and DATEN["luecke"]["weit"] <= 0.001 + 1e-9


@pytest.mark.parametrize("r,n", [("0", 1), ("0", 4), ("0", 5), ("33", 4), ("10", 2), ("60", 3)])
def test_gespeicherte_karte_neu_gerechnet(r, n):
    werte, _ = A.karte(Welt(C.RUTSCHEN[r]), n)
    assert np.allclose(werte, ev.karte(DATEN, r, n), rtol=0, atol=2e-4)


def test_sechs_befehle_ohne_rutschen_neu_gerechnet():
    w = Welt()
    for name, i in (("Tor", 0), ("frei", 1)):
        werte = [A.empowerment(w, int(s), 6)[0] for s in np.flatnonzero(KLASSEN[name])]
        assert np.mean(werte) == pytest.approx(DATEN["tore_frei"]["0"]["6"][i], abs=1e-9)


def test_rueckmeldung_an_den_toren_neu_gerechnet():
    """Band statt Gleichheit: die Suche wählt Spalten nach Rangfolge, die auf anderen Rechnern in der letzten Stelle anders ausfallen kann."""
    w = Welt(1 / 3)
    werte = [A.mit_rueckmeldung(w, int(s), 4) for s in np.flatnonzero(KLASSEN["Tor"])]
    assert np.mean(werte) == pytest.approx(DATEN["rueckmeldung"]["33"]["4"]["Tor"], abs=0.01)
