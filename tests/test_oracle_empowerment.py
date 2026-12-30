"""Orakel: ein zweiter Rechenweg für Kanal und Kapazität.

1. Der Kanal entsteht hier durch Aufzählen jeder Befehlsfolge und jedes Rutsch-Verlaufs auf den Koordinaten (kein Matrixprodukt, keine Welt-Klasse).
2. Die Kapazität bestimmt scipy.optimize.minimize (SLSQP) statt Blahut-Arimoto.
3. Ohne Rutschen zählt eine Mengen-Vorwärtssuche die erreichbaren Felder."""

from itertools import product

import numpy as np
import pytest

import emw_algorithm as A
from emw_welt import LAYOUT, Welt

scipy_optimize = pytest.importorskip("scipy.optimize")

SCHRITT = {0: (-1, 0), 1: (0, 1), 2: (1, 0), 3: (0, -1)}


def _zug(zelle, d):
    r, c = zelle[0] + SCHRITT[d][0], zelle[1] + SCHRITT[d][1]
    return zelle if LAYOUT[r][c] == "w" else (r, c)


def _verteilung(start, folge, p):
    """{Endfeld: Wahrscheinlichkeit} einer Befehlsfolge, Verlauf für Verlauf."""
    stand = {start: 1.0}
    for befehl in folge:
        neu = {}
        for zelle, anteil in stand.items():
            richtungen = [(None, 1.0)] if befehl == 4 else [(d, (1 - p) if d == befehl else p / 3) for d in range(4)]
            for d, q in richtungen:
                ziel = zelle if d is None else _zug(zelle, d)
                neu[ziel] = neu.get(ziel, 0.0) + anteil * q
        stand = neu
    return stand


def _kanal(start, n, p):
    zeilen = [_verteilung(start, folge, p) for folge in product(range(5), repeat=n)]
    zellen = sorted({z for zeile in zeilen for z, q in zeile.items() if q > 0})
    M = np.array([[zeile.get(z, 0.0) for z in zellen] for zeile in zeilen])
    return np.unique(np.round(M, 12), axis=0)


def _kapazitaet_slsqp(M):
    def minus_information(q):
        r = q @ M
        log = np.log2(np.where(M > 0, M, 1.0)) - np.log2(np.where(r > 1e-300, r, 1.0))
        d = (M * log).sum(1)
        return -float(q @ d), -(d - 1 / np.log(2))

    n = len(M)
    ergebnis = scipy_optimize.minimize(minus_information, np.full(n, 1 / n), jac=True, method="SLSQP", bounds=[(0, 1)] * n,
                                       constraints={"type": "eq", "fun": lambda q: q.sum() - 1, "jac": lambda q: np.ones(n)}, options={"ftol": 1e-12, "maxiter": 1000})
    assert ergebnis.success, ergebnis.message
    return -ergebnis.fun


@pytest.mark.parametrize("zelle", [(3, 6), (3, 3), (1, 1), (7, 9)])
@pytest.mark.parametrize("p", [0.1, 1 / 3, 0.6])
def test_kapazitaet_stimmt_mit_aufzaehlen_und_slsqp(zelle, p):
    w = Welt(p)
    bit, _, _ = A.empowerment(w, w.index[zelle], 2)
    assert bit == pytest.approx(_kapazitaet_slsqp(_kanal(zelle, 2, p)), abs=3e-4)


@pytest.mark.parametrize("n", [1, 2, 3])
def test_kanal_hat_dieselben_zeilen_wie_das_aufzaehlen(n):
    p = 1 / 3
    w = Welt(p)
    for zelle in [(3, 6), (6, 2), (5, 5)]:
        a = {tuple(np.round(sorted(z[z > 0]), 9)) for z in A.kanal(w, w.index[zelle], n)}
        b = {tuple(np.round(sorted(z[z > 0]), 9)) for z in _kanal(zelle, n, p)}
        assert a == b


def test_ohne_rutschen_zaehlt_die_mengensuche_dasselbe():
    w = Welt(0.0)
    for n in (1, 3, 5):
        for s, zelle in enumerate(w.zellen):
            stand = {zelle}
            for _ in range(n):
                stand = stand | {_zug(z, d) for z in stand for d in range(4)}
            assert A.empowerment(w, s, n)[0] == pytest.approx(np.log2(len(stand)), abs=1e-12), (zelle, n)
