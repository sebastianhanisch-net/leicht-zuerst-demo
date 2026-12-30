"""Verdikt und Hilfsfunktionen an von Hand gesetzten Werten."""

import numpy as np
import pytest

import lzu_evaluation as E

NIE = float("inf")


@pytest.mark.parametrize("weg,zufall,art,teile", [
    (5_000, 12_000, "success", ["**5.000**", "erst nach 12.000"]),
    (5_000, NIE, "success", ["**5.000**", "bis 40.000 Schritte gar nicht"]),
    (6_000, 6_000, "info", ["gleichauf", "6.000"]),
    (9_000, 6_000, "warning", ["Zufall früher", "nach 6.000", "erst nach 9.000"]),
    (NIE, 6_000, "warning", ["Zufall früher", "bis 40.000 Schritte gar nicht"]),
    (NIE, NIE, "warning", ["keine der beiden", "40.000"]),
])
def test_verdikt_je_zweig(weg, zufall, art, teile):
    gefunden, satz = E.verdict_fall(weg, zufall, "Zufällig irgendwo", 40_000)
    assert gefunden == art
    for teil in teile:
        assert teil in satz


def test_erreicht_ab_verlangt_dass_die_schwelle_haelt():
    kurve = np.array([[0.0, 1.0, 0.0, 0.96], [0.96, 0.5, 0.0, 0.97], [0.99, 1.0, 0.94, 0.95]])
    assert E.erreicht_ab(kurve, [10, 20, 30]).tolist() == [20.0, 30.0, NIE, 10.0]


def test_zahlen_und_texte():
    assert E.tausend(1234567) == "1.234.567"
    assert E.schritte_text(NIE) == "nie"
    assert E.mittel_text(28000.0, 2) == "28.000 (2)"
    assert E.mittel_text(NIE, 30) == "nie (30)"
    assert E.mittel_text(7000.0, 0) == "7.000"
