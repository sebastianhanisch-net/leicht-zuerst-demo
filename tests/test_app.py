"""Rauchtest mit Streamlits AppTest: Start, jedes Preset und jeder Knopf, jeder Regler an beiden Rändern, Permalink."""

import os
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

import lzu_constants as C
import lzu_evaluation as E

APP = str(Path(__file__).resolve().parent.parent / "app.py")
TIMEOUT = int(os.environ.get("APPTEST_TIMEOUT", "300"))


def _app(**query) -> AppTest:
    at = AppTest.from_file(APP, default_timeout=TIMEOUT)
    for k, v in query.items():
        at.query_params[k] = v
    at.run()
    assert not at.exception, [str(e) for e in at.exception]
    return at


def test_start_zeigt_die_drei_kennzahlen_des_standardfalls():
    at = _app()
    fall = E.fall(E.Settings())
    assert [m.value for m in at.metric] == [E.schritte_text(fall.ab[a]) for a in C.KARTEN_ARTEN]


def test_jeder_knopf():
    labels = [b.label for b in _app().button]
    assert len(labels) == len(C.PRESETS) + 1
    for i, label in enumerate(labels):
        at = _app()
        at.button[i].click().run()
        assert not at.exception, label


def test_neues_labyrinth_wechselt_wirklich():
    at = _app()
    vorher = at.sidebar.slider(key="lab_slider").value
    at.sidebar.button[len(C.PRESETS)].click().run()
    assert at.sidebar.slider(key="lab_slider").value != vorher


@pytest.mark.parametrize("familie", C.FAMILIEN)
@pytest.mark.parametrize("groesse", C.GROESSEN)
@pytest.mark.parametrize("spuren", ["0", "1"])
def test_jeder_fall_per_permalink(familie, groesse, spuren):
    at = _app(waende=familie, groesse=str(groesse), spuren=spuren, lab="30")
    assert at.sidebar.radio(key="familie_radio").value == familie
    assert at.sidebar.radio(key="groesse_radio").value == groesse
    assert at.sidebar.toggle(key="spuren_toggle").value is (spuren == "1")
    assert at.sidebar.slider(key="lab_slider").value == 30


def test_unsinn_im_permalink_wird_uebergangen():
    at = _app(waende="rund", groesse="14", spuren="ja", lab="99")
    assert at.sidebar.radio(key="familie_radio").value == C.DEFAULT_FAMILIE
    assert at.sidebar.slider(key="lab_slider").value == C.DEFAULT_LAB


def test_kartenschieber_an_beiden_raendern():
    for i in (0, -1):
        at = _app()
        regler = at.main.select_slider[0]
        regler.set_value(int(E.punkte(C.DEFAULT_GROESSE)[i])).run()
        assert not at.exception
