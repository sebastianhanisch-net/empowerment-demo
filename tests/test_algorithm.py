"""Handrechnung und Eigenschaften des Kerns.

Gang aus zwei Feldern, ein Befehl, vom linken Feld: "stehen" bleibt sicher links, "rechts" kommt mit 1 - p an und bleibt sonst stehen (alle anderen
Richtungen sind Wand). Das ist ein Z-Kanal mit der Kapazität log2(1 + (1 - p) * p^(p / (1 - p)))."""

import numpy as np
import pytest

import emw_algorithm as A
from emw_welt import LAYOUT, TORE, Welt


def z_kanal(p):
    return np.log2(1 + (1 - p) * p ** (p / (1 - p)))


def test_gang_ohne_rutschen_ist_ein_bit(gang):
    bit, luecke, verteilung = A.empowerment(gang(0.0), 0, 1)
    assert bit == 1.0 and luecke == 0.0 and list(verteilung) == [0.5, 0.5]


@pytest.mark.parametrize("p", [0.1, 1 / 3, 0.6])
def test_gang_mit_rutschen_ist_der_z_kanal(gang, p):
    bit, _, _ = A.empowerment(gang(p), 0, 1)
    assert bit == pytest.approx(z_kanal(p), abs=2e-4)
    assert z_kanal(1 / 3) == pytest.approx(0.4698, abs=1e-4)


def test_halle_hat_104_felder_vier_tore_und_die_klassen():
    w = Welt()
    assert w.S == 104 and len(TORE) == 4 and len(LAYOUT) == 13
    klassen = w.klassen()
    assert {k: int(v.sum()) for k, v in klassen.items()} == {"Tor": 4, "frei": 44, "Wand": 40, "Ecke": 16}
    assert sum(int(v.sum()) for v in klassen.values()) == w.S                      # jedes Feld in genau einer Klasse


def test_uebergaenge_sind_wahrscheinlichkeiten_und_stehen_rutscht_nicht():
    w = Welt(1 / 3)
    assert np.allclose(w.P.sum(-1), 1.0) and np.array_equal(w.P[4], np.eye(w.S))
    s = w.index[(3, 3)]                                                           # mitten im Raum: alle vier Nachbarn frei
    assert w.P[0, s, w.index[(2, 3)]] == pytest.approx(2 / 3) and w.P[0, s, w.index[(4, 3)]] == pytest.approx(1 / 9)


def test_wand_haelt_den_roboter_fest():
    w = Welt()
    ecke = w.index[(1, 1)]
    assert w.nach[ecke, 0] == ecke and w.nach[ecke, 3] == ecke and w.nach[ecke, 1] == w.index[(1, 2)]


def test_ohne_stehen_hat_vier_befehle():
    assert Welt(0.0, stehen=False).A == 4 and Welt(0.0).A == 5


def test_rueckmeldung_ist_nie_schlechter_und_ohne_rutschen_wertlos():
    w0, w = Welt(0.0), Welt(1 / 3)
    s = w.index[(3, 3)]
    assert A.mit_rueckmeldung(w0, s, 3) == pytest.approx(A.empowerment(w0, s, 3)[0], abs=1e-3)
    assert A.mit_rueckmeldung(w, s, 3) >= A.empowerment(w, s, 3)[0] - 1e-3
