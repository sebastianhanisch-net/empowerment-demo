"""Presets: vollständig, gültig, Standard-Preset gleich Standardeinstellung, jedes liefert sein Verdikt."""

import pytest

import emw_constants as C
import emw_evaluation as ev
import emw_presets as P
from emw_welt import Welt


def test_jedes_preset_hat_hilfe_und_alle_schluessel():
    assert set(C.PRESETS) == set(C.PRESET_HELP)
    for name, preset in C.PRESETS.items():
        assert set(preset) == set(P.PRESET_KEYS), name


def test_preset_werte_sind_waehlbar():
    for preset in C.PRESETS.values():
        for key, state_key in P.PRESET_KEYS.items():
            assert preset[key] in P.SETTING_SPECS[state_key].wahl


def test_erstes_preset_ist_der_standard():
    erstes = next(iter(C.PRESETS.values()))
    assert erstes == {"n": C.DEFAULT_N, "rutschen": C.DEFAULT_RUTSCHEN, "standort": C.DEFAULT_STANDORT}


@pytest.mark.parametrize("name,art", [("Ohne Rutschen", "success"), ("Jeder dritte Befehl rutscht", "warning"), ("Zu kurz geschaut", "warning")])
def test_preset_und_verdikt_passen_zusammen(name, art):
    preset = C.PRESETS[name]
    daten = ev.lade_daten()
    mittel = ev.klassenmittel(ev.karte(daten, preset["rutschen"], preset["n"]), Welt().klassen())
    assert ev.verdict_tore(mittel["Tor"] - mittel["frei"], preset["n"], preset["rutschen"])[0] == art
