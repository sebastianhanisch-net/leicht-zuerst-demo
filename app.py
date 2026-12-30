"""Leicht zuerst? – Übungsstarts beim Reinforcement Learning
Sebastian Hanisch - Operations Research und Machine Learning

Ein Roboter lernt durch Ausprobieren, durch ein Labyrinth zum Ziel zu fahren. Verglichen wird nur, wo seine Übungsfahrten beginnen. Alle Kurven sind
vorgerechnet (lzu_erzeugen.py).

Lauffähig mit: streamlit run app.py
"""

import streamlit as st

import lzu_constants as C
import lzu_evaluation as E
import lzu_texte as T
from lzu_layout import dunkles_design, kopf_css
from lzu_presets import init_session_state_defaults, load_permalink_settings, neues_labyrinth, sidebar_presets, sync_query_params
from lzu_visualization import bild_karte, bild_kurven

st.set_page_config(page_title="Leicht zuerst? – Sebastian Hanisch", layout="wide")

st.html(kopf_css(dunkles_design()))
with st.container(key="kopf"):
    st.title("🪜 Leicht zuerst?")
st.markdown(T.EINLEITUNG)
st.caption("🔗 Die Adresszeile oben spiegelt Ihre aktuelle Konfiguration wider – einfach kopieren, um ein Beispiel zu teilen.")

load_permalink_settings()
init_session_state_defaults()

with st.sidebar:
    sidebar_presets()
    st.header("⚙️ Einstellungen")
    familie = st.radio("Wände", C.FAMILIEN, key="familie_radio", format_func=C.FAMILIE_NAME.get,
                       help="Querwände: drei Wände mit je einer Lücke, man muss Umwege fahren. Zufallswände: ein Viertel der Felder ist verstreut zugemauert.")
    groesse = st.radio("Größe", C.GROESSEN, key="groesse_radio", format_func=lambda n: f"{n} × {n} Felder", horizontal=True)
    spuren = st.toggle("Spuren: Belohnung gleich weiterreichen", key="spuren_toggle",
                       help="Ohne: Je Schritt lernt der Roboter nur etwas über das Feld, das er gerade verlassen hat. Mit: Erreicht er etwas, "
                            "werden die letzten bis zu 30 Schritte gleich mit angepasst.")
    lab = st.slider("Labyrinth", C.LABYRINTHE[0], C.LABYRINTHE[-1], key="lab_slider", help="30 feste Labyrinthe je Einstellung.")
    st.button("🎲 Neues Labyrinth", width="stretch", on_click=neues_labyrinth)

sync_query_params({"familie_radio": familie, "groesse_radio": int(groesse), "spuren_toggle": bool(spuren), "lab_slider": int(lab)})

s = E.Settings(familie, int(groesse), bool(spuren), int(lab))
fall = E.fall(s)
ende = C.SCHRITTE[s.groesse]

with st.expander("So funktioniert es", expanded=True):
    st.markdown(T.ABLAUF)

# --- Ergebnis ------------------------------------------------------------------------------------------------------------------------------

st.markdown("## 🎯 Ergebnis")
for spalte, art in zip(st.columns(3), C.KARTEN_ARTEN):
    spalte.metric(C.ART_NAME[art], E.schritte_text(fall.ab[art]))
st.caption(f"Übungsschritte, bis in Labyrinth {s.lab} **mehr als die Hälfte der {C.LAEUFE} Lernläufe** vom **fernsten Feld** aus ankommt und dabei bleibt "
           f"(mittlerer Lauf, Erfolg mindestens {int(C.SCHWELLE * 100)} %). Kleiner ist besser; „nie“ heißt: nicht innerhalb von {E.tausend(C.SCHRITTE[s.groesse])} Schritten.")
st.plotly_chart(bild_kurven(fall), width="stretch", key="kurven")
st.caption(f"Labyrinth {s.lab}; jede Linie zeigt den Median über {C.LAEUFE} Läufe, die sich nur in den Zufallswürfen unterscheiden.")
meldung, satz = E.urteil(fall)
getattr(st, meldung)(satz)
st.markdown(T.alle_labyrinthe(*s.fall))
st.markdown(T.MERKSATZ)

# --- Karten --------------------------------------------------------------------------------------------------------------------------------

st.markdown("## 🗺️ Von wo kommt er schon an?")
schritte = [int(x) for x in fall.schritte]
wann = st.select_slider("Nach wie vielen Übungsschritten?", schritte, value=schritte[len(schritte) // 5 - 1], format_func=E.tausend, key=f"wann_{s.groesse}")
k = schritte.index(wann)
L = E.labyrinth_objekt(s.familie, s.groesse, s.lab)
for spalte, art in zip(st.columns(3), C.KARTEN_ARTEN):
    werte = E.karte(*s.fall, art, s.lab, k)
    band = E.startband(*s.fall, s.lab, k) if art == "weg" else None
    with spalte:
        st.markdown(f"**{C.ART_NAME[art]}**")
        st.plotly_chart(bild_karte(L, werte, band), width="stretch", key=f"karte_{art}")
        st.caption(T.karten_satz(L, werte))
st.caption(T.KARTEN_ERKLAERUNG.format(weg=2 * int(L["weg"][L["fern"]])))

# --- Von Hand, Fachteil, Grenzen ------------------------------------------------------------------------------------------------------------

with st.expander("✏️ Rechnen von Hand: ein Gang mit fünf Feldern"):
    st.markdown(T.VON_HAND)

with st.expander("🔬 Fachteil: Messung, Voraussetzungen, Literatur"):
    st.markdown(T.tabelle_alle_faelle())
    st.markdown(T.FACHTEIL)

st.subheader("🚧 Wo die Annahmen enden")
st.markdown(T.GRENZEN)

with st.expander("📐 Mathematische Formulierung"):
    st.markdown(T.FORMELN)

st.markdown("---")
st.caption(
    "Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – "
    "Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). "
    "Mehr zu den Demos: [Interaktive Demos](https://sebastianhanisch.net/demos.html)."
)
