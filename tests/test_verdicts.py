"""Verdikte an von Hand gesetzten Werten: jede Schwelle und jede Zahl im Text."""

import pytest

import emw_constants as C
import emw_evaluation as ev


def test_tore_vorn_hinten_gleichauf():
    art, text = ev.verdict_tore(0.10, 4, "0")
    assert art == "success" and "4 Befehlen" in text and "**0,10 Bit vor**" in text and "„nie“" in text
    art, text = ev.verdict_tore(-0.40, 4, "33")
    assert art == "warning" and "**0,40 Bit hinter**" in text and "„1 von 3“" in text
    art, text = ev.verdict_tore(0.004, 5, "10")
    assert art == "info" and text.startswith("**Gleichauf:** Bei") and "+0,004 Bit" in text
    assert ev.verdict_tore(-0.5, 1, "0")[1].count("1 Befehl**") == 1


def test_bestes_feld_wird_genannt():
    assert ev.verdict_tore(0.1, 4, "0", False)[1].endswith("Das beste Feld der Halle ist dabei **kein** Tor.")
    assert ev.verdict_tore(0.2, 5, "0", True)[1].endswith("Das beste Feld der Halle ist dabei ein Tor.")
    assert "beste Feld" not in ev.verdict_tore(0.1, 4, "0")[1]


@pytest.mark.parametrize("wert,art", [(C.GLEICHAUF, "info"), (C.GLEICHAUF + 1e-9, "success"), (-C.GLEICHAUF, "info"), (-C.GLEICHAUF - 1e-9, "warning")])
def test_schwelle_ist_genau_die_gleichauf_grenze(wert, art):
    assert ev.verdict_tore(wert, 4, "0")[0] == art


def test_vorausschau_nennt_die_bereiche():
    je_n = {1: -0.7, 2: -0.4, 3: -0.09, 4: 0.1, 5: 0.2, 6: 0.2, 7: 0.1, 8: 0.001}
    art, text = ev.verdict_vorausschau(je_n, "0")
    assert art == "info"
    assert "gemessen mit 1 bis 8 Befehlen" in text and "**bei 4 bis 7 Befehlen vorn**" in text
    assert "bei 1 bis 3 hinten" in text and "bei 8 gleichauf" in text


def test_vorausschau_ohne_vorsprung():
    art, text = ev.verdict_vorausschau({1: -0.5, 2: -0.4}, "33")
    assert art == "warning" and "**bei keiner davon vorn**" in text and "1 und 2" in text


def test_bereich_und_zahlformate():
    assert ev.bereich([4]) == "4" and ev.bereich([4, 5]) == "4 und 5" and ev.bereich([1, 4, 5]) == "1, 4 und 5" and ev.bereich([7, 5, 6]) == "5 bis 7"
    assert ev.komma(-0.4) == "−0,40" and ev.vorzeichen(0.1) == "+0,10" and ev.vorzeichen(-0.001) == "0,00"
