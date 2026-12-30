"""Jede Aussage der Texte gegen die vorgerechneten Daten; dazu eine Zelle neu gerechnet (passen Daten und Kern noch zusammen?)."""

from pathlib import Path

import numpy as np
import pytest

import lzu_constants as C
import lzu_erzeugen as G
import lzu_evaluation as E
import lzu_texte as T

FAELLE = [(f, n, sp) for sp in (False, True) for n in C.GROESSEN for f in C.FAMILIEN]
OHNE = [(f, n) for n in C.GROESSEN for f in C.FAMILIEN]


def test_alle_daten_sind_da():
    daten = E.lade()
    for auftrag in G.auftraege():
        assert G.name_von(auftrag) in daten, auftrag
    for f, n, sp in FAELLE:
        for art in C.ARTEN:
            assert E.kurven(f, n, sp, art).shape == (C.PUNKTE, len(C.LABYRINTHE))


def test_eine_zelle_neu_gerechnet_gleicht_den_daten():
    werte, rand = G.karte("quer", 13, False, "weg")
    daten = E.lade()
    assert (werte == daten[E.schluessel("karte", "quer", 13, False, "weg")]).mean() > 0.999
    assert (rand == daten[E.schluessel("rand", "quer", 13, False, "weg")]).all()


@pytest.mark.parametrize("familie,n", OHNE)
def test_ohne_spuren_ist_zuerst_nah_frueher_als_beide_zufallsarten(familie, n):
    for art in E.ZUFALLSARTEN:
        frueher, _, spaeter = E.vergleich(familie, n, False, "weg", art)
        assert frueher >= 24 and spaeter == 0, art
        assert E.median_ab(familie, n, False, "weg") < E.median_ab(familie, n, False, art)


def _vorsprung(familie, n, spuren):
    """Median der besseren Zufallsart durch den Median von „zuerst nah“."""
    return min(E.median_ab(familie, n, spuren, a) for a in E.ZUFALLSARTEN) / E.median_ab(familie, n, spuren, "weg")


@pytest.mark.parametrize("familie,n", OHNE)
def test_merksatz(familie, n):
    assert _vorsprung(familie, n, False) >= 1.3
    if n == 13:
        assert _vorsprung(familie, n, True) <= 1.25   # "kaum mehr"
    else:
        assert _vorsprung(familie, n, True) >= 1.5    # "gut das Anderthalbfache"


def test_nur_die_luftlinie_zu_kennen_ist_bei_querwaenden_schlechter_als_zufall():
    assert E.median_ab("quer", 13, False, "luft") > E.median_ab("quer", 13, False, "zufall")
    assert E.nie_anzahl("quer", 13, False, "luft") > E.nie_anzahl("quer", 13, False, "zufall")


@pytest.mark.parametrize("familie,n", OHNE)
def test_ohne_spuren_steht_zufall_mit_kurzen_fahrten_viel_besser_da(familie, n):
    assert E.median_ab(familie, n, False, "zufall1") < 0.75 * E.median_ab(familie, n, False, "zufall")


@pytest.mark.parametrize("familie,n", OHNE)
def test_mit_spuren_stehen_kurze_fahrten_schlechter_da(familie, n):
    assert E.median_ab(familie, n, True, "zufall1") > E.median_ab(familie, n, True, "zufall")


@pytest.mark.parametrize("familie", C.FAMILIEN)
def test_optimistische_startwerte_immer_ganz_hinten_wird_am_besten(familie):
    fern, weg, zufall = (E.variante_ab("optimistisch", familie, a)[0] for a in ("fern", "weg", "zufall"))
    assert fern <= weg < zufall


@pytest.mark.parametrize("familie", C.FAMILIEN)
def test_mit_wiederholtem_lernen_ist_zufaelliges_ueben_frueher(familie):
    assert E.variante_ab("wiederholt", familie, "zufall")[0] < E.variante_ab("wiederholt", familie, "weg")[0]


def test_zuerst_nah_uebt_am_ende_auch_das_messfeld():
    for f, n, sp in FAELLE:
        for lab in C.LABYRINTHE:
            L = E.labyrinth_objekt(f, n, lab)
            rand = int(E.lade()[E.schluessel("rand", f, n, sp, "weg")][-1, lab - 1])
            if rand == L["S"] - 1:  # das Band ist ganz außen angekommen
                assert L["fern"] in E.startband(f, n, sp, lab, C.PUNKTE - 1)


def test_unter_100_prozent_bleibt_die_zahl_der_felder():
    for f, n, sp in FAELLE:
        for art in C.KARTEN_ARTEN:
            werte = E.karte(f, n, sp, art, 1, 0)
            assert ((0 <= werte) & (werte <= 1)).all() and np.isfinite(werte).all()


def test_die_tabellen_der_readme_stammen_aus_den_daten():
    readme = (Path(__file__).resolve().parent.parent / "README.md").read_text(encoding="utf-8")
    for zeile in T.tabelle_alle_faelle().splitlines():
        assert zeile in readme, zeile


@pytest.mark.parametrize("familie", C.FAMILIEN)
def test_die_startregel_traegt_den_vorsprung(familie):
    nah = E.median_ab(familie, 13, False, "weg")
    jeder_zug = E.median_ab(familie, 13, False, "zufall1")
    assert E.variante_ab("kleine_schritte", familie, "weg")[0] > 2 * jeder_zug
    for v in ("alle_ankommen", "breites_band"):
        anders = E.variante_ab(v, familie, "weg")[0]
        assert nah < anders < jeder_zug, v


def test_bei_kleinen_zufallswaenden_mit_spuren_ist_zufall_oefter_frueher():
    frueher, _, spaeter = E.vergleich("zufall", 13, True, "weg", "zufall")
    assert spaeter > frueher


def test_angekommen_heisst_nicht_jeder_lauf():
    """Die Schwelle gilt für den Median über die Läufe; der Text sagt „mehr als die Hälfte“, nicht „95 von 100 Fällen“."""
    assert "von 100 Fällen" not in (Path(__file__).resolve().parent.parent / "app.py").read_text(encoding="utf-8")
