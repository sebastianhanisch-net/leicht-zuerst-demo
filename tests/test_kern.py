"""Zufallsstrom, Labyrinth, Weglängen und Startbereich."""

import numpy as np
import pytest

import lzu_constants as C
from lzu_kern import Strom, labyrinth, lernen


def test_splitmix64_bekannte_werte():
    """Erste Ausgaben von SplitMix64 zum Seed 0 (Referenzfassung), auf 53 Bit als Gleichverteilte."""
    roh = [0xE220A8397B1DCDAF, 0x6E789E6AA1B965F4, 0x06C45D188009454F]
    assert Strom(0).u(3).tolist() == [(x >> 11) / (1 << 53) for x in roh]


def test_strom_ist_von_der_blockgroesse_unabhaengig():
    s = Strom(7)
    assert np.concatenate([s.u(3), s.u(5)]).tolist() == Strom(7).u(8).tolist()


@pytest.mark.parametrize("familie", C.FAMILIEN)
@pytest.mark.parametrize("n", C.GROESSEN)
def test_labyrinthe_sind_erreichbar_und_reproduzierbar(familie, n):
    for i in range(len(C.LABYRINTHE)):
        L, M = labyrinth(familie, i, n), labyrinth(familie, i, n)
        assert (L["frei"] == M["frei"]).all()
        assert L["weg"][L["ziel"]] == 0 and L["weg"].max() == L["weg"][L["fern"]] >= n + 4
        assert L["S"] >= 0.6 * n * n
        # Weglängen erfüllen die Bellman-Bedingung: jedes Feld außer dem Ziel hat einen Nachbarn, der um 1 näher ist
        for z in range(L["S"]):
            if z != L["ziel"]:
                assert L["weg"][L["folge"][z]].min() == L["weg"][z] - 1


def test_querwaende_liegen_gleichmaessig():
    for n, reihen in ((13, (3, 6, 9)), (21, (5, 10, 15))):
        frei = labyrinth("quer", 0, n)["frei"]
        assert [r for r in range(n) if frei[r].sum() == 1] == list(reihen)


def test_startbereich_rueckt_nur_nach_aussen_und_nie_ueber_alle_felder():
    L = labyrinth("zufall", 0, 13)
    raender = []

    def merken(k, v, radius, rmax, breite):
        raender.append((int(radius[0]), int(rmax[0]), int(breite[0])))

    lernen([L], [0], "weg", seed=1, T=20_000, punkte=20, beobachter=merken)
    r = [x[0] for x in raender]
    assert r == sorted(r)
    assert r[-1] == raender[0][1] == L["S"] - 1
    assert raender[0][2] == max(4, (L["S"] - 1) // 10)


def test_beobachter_aendert_das_ergebnis_nicht():
    L = labyrinth("quer", 3, 13)
    a = lernen([L], [0], "weg", seed=4, T=4_000, punkte=4)["fern"]
    b = lernen([L], [0], "weg", seed=4, T=4_000, punkte=4, beobachter=lambda *_: None)["fern"]
    assert (a == b).all()


def test_wiederholen_hilft_beim_lernen():
    L = labyrinth("zufall", 1, 13)
    ohne = lernen([L] , [0] * 4, "zufall", seed=2, T=12_000, punkte=4)["fern"].mean()
    mit = lernen([L], [0] * 4, "zufall", seed=2, T=12_000, punkte=4, wieder=5)["fern"].mean()
    assert mit > ohne
