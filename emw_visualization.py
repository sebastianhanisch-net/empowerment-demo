"""Abbildungen: die Halle eingefärbt nach Empowerment bzw. Endfeld-Verteilung und der Vorsprung der Tore (alle Achsen fest)."""

import plotly.graph_objects as go

import emw_constants as C
from emw_welt import LAYOUT, TORE

_ACHSE = dict(fixedrange=True, showgrid=False, zeroline=False, showticklabels=False)


def _halle(fig):
    formen = []
    for r, zeile in enumerate(LAYOUT):
        for c, x in enumerate(zeile):
            farbe = "rgba(90,90,90,0.75)" if x == "w" else "rgba(150,150,150,0.10)"
            formen.append(dict(type="rect", x0=c - 0.5, x1=c + 0.5, y0=r - 0.5, y1=r + 0.5, fillcolor=farbe, line=dict(width=0.5, color="rgba(128,128,128,0.35)"), layer="below"))
    for r, c in TORE:
        formen.append(dict(type="rect", x0=c - 0.5, x1=c + 0.5, y0=r - 0.5, y1=r + 0.5, line=dict(width=3, color="#d6a028"), layer="above"))
    fig.update_layout(shapes=formen)


def _rahmen(fig, hoehe):
    zeilen, spalten = len(LAYOUT), len(LAYOUT[0])
    fig.add_trace(go.Scatter(x=[-0.6, spalten - 0.4], y=[-0.6, zeilen - 0.4], mode="markers", marker=dict(size=1, opacity=0), hoverinfo="skip", showlegend=False))
    fig.update_layout(height=hoehe, margin=dict(l=4, r=4, t=4, b=4), plot_bgcolor="rgba(0,0,0,0)", showlegend=False,
                      xaxis=dict(**_ACHSE), yaxis=dict(autorange="reversed", scaleanchor="x", **_ACHSE))
    return fig


def _felder(fig, zellen, werte, cmin, cmax, hover, leiste=None):
    marker = dict(symbol="square", size=21, color=[float(v) for v in werte], cmin=cmin, cmax=cmax,
                  colorscale=[[0, "rgba(47,107,101,0.04)"], [1, C.FARBE_KARTE]])
    if leiste:
        marker["colorbar"] = dict(title=dict(text=leiste, side="top"), thickness=12, len=0.8, nticks=4)
    fig.add_trace(go.Scatter(x=[c for _, c in zellen], y=[r for r, _ in zellen], mode="markers", marker=marker,
                             customdata=[float(v) for v in werte], hovertemplate=hover + "<extra></extra>"))


def _standort(fig, zelle):
    fig.add_annotation(x=zelle[1], y=zelle[0], text="<b>S</b>", showarrow=False, font=dict(size=14, color="#1f2937"), bgcolor="rgba(255,255,255,0.95)")


def figur_karte(zellen, werte, standort, hoehe=440):
    """Empowerment je Feld in Bit; die Farbskala reicht vom kleinsten zum größten Wert der Karte."""
    fig = go.Figure()
    _halle(fig)
    cmin, cmax = float(min(werte)), float(max(werte))
    if cmax - cmin < 1e-9:
        cmax = cmin + 1.0
    _felder(fig, zellen, werte, cmin, cmax, "%{customdata:.2f} Bit", leiste="Bit")
    _standort(fig, standort)
    return _rahmen(fig, hoehe)


def figur_ziele(zellen, verteilung, standort, hoehe=440):
    """Wohin man vom Standort unter der besten Befehlsverteilung kommt: Wahrscheinlichkeit je Endfeld."""
    fig = go.Figure()
    _halle(fig)
    paare = [(z, float(v)) for z, v in zip(zellen, verteilung) if v > 1e-6]
    hoechst = max(v for _, v in paare)
    _felder(fig, [z for z, _ in paare], [100 * v for _, v in paare], 0.0, 100 * hoechst, "%{customdata:.1f} %")
    _standort(fig, standort)
    return _rahmen(fig, hoehe)


def figur_vorsprung(reihen, n, rutschen, hoehe=340):
    """`reihen`: {Rutschen-Schlüssel: {n: Tore minus freie Felder}}."""
    fig = go.Figure()
    for schluessel, je_n in reihen.items():
        xs = sorted(je_n)
        fig.add_trace(go.Scatter(x=xs, y=[je_n[x] for x in xs], mode="lines+markers", name=f"Rutschen {C.RUTSCHEN_NAMEN[schluessel]}",
                                 line=dict(color=C.FARBEN_P[schluessel], width=4 if schluessel == rutschen else 1.8), marker=dict(size=7),
                                 hovertemplate="%{x} Befehle: %{y:.2f} Bit<extra></extra>"))
    fig.add_hline(y=0, line=dict(color="rgba(128,128,128,0.9)", width=1.5))
    fig.add_vline(x=n, line=dict(color="rgba(128,128,128,0.8)", width=1.5, dash="dash"))
    fig.update_layout(height=hoehe, margin=dict(l=10, r=10, t=10, b=10), legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0),
                      xaxis=dict(title="Vorausschau n (Befehle)", dtick=1, fixedrange=True),
                      yaxis=dict(title="Tore minus freie Felder (Bit)", fixedrange=True))
    return fig
