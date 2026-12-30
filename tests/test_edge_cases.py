"""Randfälle: ein Feld ohne Ausweg, ein Befehl, Gleichstände, größtes Rutschen."""

import numpy as np
import pytest

import emw_algorithm as A
import emw_constants as C
import emw_evaluation as ev
from emw_welt import Welt

ZELLE = ("www", "w w", "www")


@pytest.mark.parametrize("p", [0.0, 0.6])
def test_ein_einzelnes_feld_bietet_nichts(p):
    bit, _, verteilung = A.empowerment(Welt(p, layout=ZELLE), 0, 5)
    assert bit == pytest.approx(0.0, abs=1e-9) and list(verteilung) == pytest.approx([1.0])


def test_drei_viertel_rutschen_macht_fahrbefehle_ununterscheidbar():
    """Bei p = 3/4 führt jeder Fahrbefehl mit je 1/4 in jede Richtung: alle vier Zeilen sind gleich."""
    w = Welt(0.75)
    M = A.kanal(w, w.index[(3, 3)], 1)
    assert len(M) == 2                                  # "irgendein Fahrbefehl" und "stehen"


def test_gleiche_werte_bekommen_gleiche_raenge():
    assert list(ev.rang([2.0, 1.0, 2.0, 3.0])) == [1.5, 0.0, 1.5, 3.0]


@pytest.mark.parametrize("rutschen", list(C.RUTSCHEN))
def test_groesste_vorausschau_rechnet_an_jedem_standort(rutschen):
    w = Welt(C.RUTSCHEN[rutschen])
    for zelle in C.STANDORTE.values():
        bit, luecke, verteilung = A.empowerment(w, w.index[zelle], max(C.N_WAHL))
        assert 0 < bit < np.log2(w.S) and luecke < 1e-2 and verteilung.sum() == pytest.approx(1.0)
