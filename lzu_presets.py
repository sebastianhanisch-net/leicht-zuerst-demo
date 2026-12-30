"""Permalink (nur gültige Werte), Presets und der Knopf für ein neues Labyrinth."""

import random
from dataclasses import dataclass

import streamlit as st

import lzu_constants as C


def _wahr(text):
    return {"1": True, "0": False}[text]


@dataclass(frozen=True)
class SettingSpec:
    url_param: str
    caster: object
    default: object
    options: tuple

    @property
    def lo(self):
        return self.options[0]

    @property
    def hi(self):
        return self.options[-1]


SETTING_SPECS = {
    "familie_radio": SettingSpec("waende", str, C.DEFAULT_FAMILIE, C.FAMILIEN),
    "groesse_radio": SettingSpec("groesse", int, C.DEFAULT_GROESSE, C.GROESSEN),
    "spuren_toggle": SettingSpec("spuren", _wahr, C.DEFAULT_SPUREN, (False, True)),
    "lab_slider": SettingSpec("lab", int, C.DEFAULT_LAB, C.LABYRINTHE),
}
PRESET_KEYS = {"familie": "familie_radio", "groesse": "groesse_radio", "spuren": "spuren_toggle", "lab": "lab_slider"}


def init_session_state_defaults():
    for state_key, spec in SETTING_SPECS.items():
        if state_key not in st.session_state:
            st.session_state[state_key] = spec.default


def load_permalink_settings():
    """Einmal je Sitzung: Werte aus der Adresszeile übernehmen; unbekannte Werte werden übergangen."""
    if "permalink_loaded" in st.session_state:
        return
    qp = st.query_params
    for state_key, spec in SETTING_SPECS.items():
        if spec.url_param in qp:
            try:
                value = spec.caster(qp[spec.url_param])
            except (ValueError, TypeError, KeyError):
                continue
            if value in spec.options:
                st.session_state[state_key] = value
    st.session_state["permalink_loaded"] = True


def sync_query_params(values):
    """`values`: {state_key: aktueller Wert}; die Adresszeile spiegelt die Konfiguration."""
    try:
        for state_key, value in values.items():
            st.query_params[SETTING_SPECS[state_key].url_param] = str(int(value)) if isinstance(value, bool) else str(value)
    except Exception:
        pass


def apply_preset(name):
    """Setzt JEDEN Regler: ein Preset ohne Eintrag für einen Regler meint dessen Standardwert."""
    for key, state_key in PRESET_KEYS.items():
        st.session_state[state_key] = C.PRESETS[name].get(key, SETTING_SPECS[state_key].default)


def aktives_preset():
    """Name des Presets, dessen Werte genau den aktuellen Einstellungen entsprechen, sonst None."""
    preset_key_of = {state_key: key for key, state_key in PRESET_KEYS.items()}
    for name, preset in C.PRESETS.items():
        if all(
            st.session_state.get(state_key, spec.default) == preset.get(preset_key_of.get(state_key), spec.default)
            for state_key, spec in SETTING_SPECS.items()
        ):
            return name
    return None


def sidebar_presets():
    """Schnellstart oben in der Seitenleiste; das aktive Preset ist hervorgehoben."""
    st.header("🎯 Schnellstart")
    st.caption("Ein Beispielszenario laden:")
    aktiv = aktives_preset()
    for name in C.PRESETS:
        st.button(name, width="stretch", on_click=apply_preset, args=(name,), help=C.PRESET_HELP.get(name, ""),
                  key=f"preset_{name}", type="primary" if aktiv == name else "secondary")


def neues_labyrinth():
    st.session_state["lab_slider"] = random.choice([x for x in C.LABYRINTHE if x != st.session_state["lab_slider"]])
