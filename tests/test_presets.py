"""Presets: vollständig, gültige Werte, das erste gleich den Standardeinstellungen, Labyrinth nach Regel gewählt."""

import pytest

import lzu_constants as C
import lzu_evaluation as E
import lzu_presets as P


def test_jedes_preset_hat_hilfetext_und_alle_regler():
    assert set(C.PRESETS) == set(C.PRESET_HELP)
    for name, preset in C.PRESETS.items():
        assert set(preset) == set(P.PRESET_KEYS), name
        for key, value in preset.items():
            assert value in P.SETTING_SPECS[P.PRESET_KEYS[key]].options, (name, key)


def test_das_erste_preset_ist_die_standardeinstellung():
    assert E.Settings(**next(iter(C.PRESETS.values()))) == E.Settings()


@pytest.mark.parametrize("name", list(C.PRESETS))
def test_labyrinth_des_presets_ist_das_typische(name):
    p = C.PRESETS[name]
    assert p["lab"] == E.typisches_labyrinth(p["familie"], p["groesse"], p["spuren"])
