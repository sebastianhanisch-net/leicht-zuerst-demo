"""Die zwei Bilder: Lernkurven und das Labyrinth als Karte („von wo kommt er schon an?“)."""

import numpy as np
import plotly.graph_objects as go

import lzu_constants as C


def bild_kurven(fall):
    fig = go.Figure()
    for art in C.IM_BILD:
        name = C.ART_NAME[art]
        fig.add_trace(go.Scatter(
            x=fall.schritte, y=fall.kurven[art], mode="lines", name=name,
            line=dict(color=C.ART_FARBE[art], dash=C.ART_STRICH[art], width=2.5),
            hovertemplate="Nach %{x} Schritten: %{y:.0%}<extra>" + name + "</extra>",
        ))
    fig.add_hline(y=C.SCHWELLE, line=dict(color="rgba(128,128,128,0.6)", dash="dot"), annotation_text="kommt an",
                  annotation_position="bottom right")
    fig.update_layout(
        height=420, margin=dict(l=10, r=10, t=10, b=10), showlegend=True,
        legend=dict(orientation="h", yanchor="top", y=-0.2, x=0),
        xaxis=dict(title="Übungsschritte des Roboters", fixedrange=True, range=[0, int(fall.schritte[-1])]),
        yaxis=dict(title="kommt vom fernsten Feld an", fixedrange=True, range=[-0.03, 1.05], tickformat=".0%"),
    )
    return fig


def bild_karte(L, werte, band=None):
    """`werte`: Erfolg je freiem Feld. Wände dunkel, Ziel Z, fernstes Feld S; `band`: Felder, aus denen gestartet wird."""
    n = L["n"]
    z = np.full((n, n), np.nan)
    for (r, c), v in zip(L["zellen"], werte):
        z[r, c] = v
    fig = go.Figure(go.Heatmap(
        z=z, zmin=0, zmax=1, xgap=1, ygap=1, hoverongaps=False,
        colorscale=[[0.0, "#f3e9d2"], [0.5, "#8fc7b5"], [1.0, "#14614f"]],
        showscale=False,
        hovertemplate="kommt von hier an: %{z:.0%}<extra></extra>",
    ))
    if band is not None and len(band):
        zellen = L["zellen"][band]
        fig.add_trace(go.Scatter(x=zellen[:, 1], y=zellen[:, 0], mode="markers", showlegend=False, hoverinfo="skip",
                                 marker=dict(symbol="square-open", size=10 if n == 13 else 7, color="#c0392b", line=dict(width=2))))
    for name, i in (("Z", L["ziel"]), ("S", L["fern"])):
        r, c = L["zellen"][i]
        fig.add_annotation(x=int(c), y=int(r), text=f"<b>{name}</b>", showarrow=False, bgcolor="rgba(255,255,255,0.88)",
                           font=dict(color="#111111", size=13))
    fig.update_xaxes(visible=False, fixedrange=True, constrain="domain")
    fig.update_yaxes(visible=False, fixedrange=True, autorange="reversed", scaleanchor="x", constrain="domain")
    fig.update_layout(height=300, margin=dict(l=4, r=4, t=4, b=4), plot_bgcolor="#3b3b3b")
    return fig
