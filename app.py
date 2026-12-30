"""Von wo aus hat man die meisten Möglichkeiten? - interaktive Konzept-Demo
Sebastian Hanisch - Operations Research und Machine Learning

Ein Lagerroboter ohne Auftrag: Wie viele verschiedene Ziele lassen sich von einem Feld aus mit n Befehlen verlässlich ansteuern (Empowerment, in Bit)?
Alles ist numerisch gerechnet, nichts gewürfelt. Die Karten liegen in emw_daten.json (Neuberechnung: tools/emw_erzeugen.py), der gewählte Standort wird live gerechnet.

Lauffähig mit: streamlit run app.py
"""

# ruff: noqa: E402  (die Hilfsimporte stehen absichtlich hinter dem ersten Aufruf von modul_frisch)
import os

os.environ.setdefault("OMP_NUM_THREADS", "1")       # ein BLAS-Thread vor dem ersten numpy-Import: gleiche Rundung auf jedem Rechner
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

import modul_frisch

modul_frisch.aktualisieren(__file__)      # vor den Hilfsimporten: nach einem Update neu laden, bevor einzelne Namen importiert werden

import streamlit as st

import emw_algorithm as A
import emw_constants as C
import emw_evaluation as ev
from emw_layout import dunkles_design, kopf_css
from emw_pdf_export import bericht
from emw_presets import (
    init_session_state_defaults,
    load_permalink_settings,
    sidebar_presets,
    sync_query_params,
)
from emw_visualization import figur_karte, figur_vorsprung, figur_ziele
from emw_welt import Welt

modul_frisch.aktualisieren(__file__)      # zweiter Aufruf: Stand der eben erst geladenen Hilfsmodule merken

st.set_page_config(page_title="Von wo aus hat man die meisten Möglichkeiten? – Sebastian Hanisch", layout="wide")


@st.cache_data(show_spinner=False)
def _daten():
    return ev.lade_daten()


@st.cache_data(show_spinner=False, max_entries=80)
def _standort(rutschen, n, standort):
    """(Bit, Endfeld-Verteilung unter der besten Befehlsverteilung) für das gewählte Feld."""
    w = Welt(C.RUTSCHEN[rutschen])
    bit, _, verteilung = A.empowerment(w, w.index[C.STANDORTE[standort]], n)
    return bit, verteilung


@st.cache_data(show_spinner=False)
def _naehe():
    """Mittlerer Weg jedes Felds zu allen Feldern (Fahrschritte)."""
    w = Welt(0.0)
    return [float(w.abstaende(s).mean()) for s in range(w.S)]


# Fester Kopf: nur der Titel bleibt beim Scrollen oben (Stylesheet in emw_layout.py).
st.html(kopf_css(dunkles_design()))
with st.container(key="kopf"):
    st.title("🧭 Von wo aus hat man die meisten Möglichkeiten?")
st.markdown(
    """
Ein Lagerroboter hat **keinen Auftrag**. Trotzdem lässt sich fragen: Von welchem Feld aus kann er **am meisten bewirken**? Gezählt wird, wie viele verschiedene
Ziele er mit wenigen Befehlen **unterscheidbar** ansteuern kann. Die Fachwelt nennt das **Empowerment**. Rutschen die Befehle, ist das ein Maß der
Informationstheorie, keine Zusage für einen einzelnen Versuch.

Die naheliegende Vermutung: **in einem Tor**, denn von dort erreicht man zwei Räume. Stimmt das? Weiter unten: die **Kernfrage**, die Kurve über die Vorausschau,
**Wo die Annahmen enden** und die **Mathematische Formulierung**.
"""
)
st.caption("🔗 Die Adresszeile oben spiegelt Ihre aktuelle Konfiguration wider – einfach kopieren, um ein Szenario zu teilen.")

load_permalink_settings()
init_session_state_defaults()

with st.sidebar:
    sidebar_presets()  # Schnellstart oben, das aktive Preset ist hervorgehoben
    st.header("⚙️ Einstellungen")
    n = st.select_slider("Vorausschau: Zahl der Befehle", options=C.N_WAHL, key="n_wahl",
                         help="So viele Befehle plant der Roboter im Voraus. Befehle: hoch, runter, links, rechts, stehen.")
    rutschen = st.select_slider("Rutschen eines Fahrbefehls", options=list(C.RUTSCHEN), format_func=C.RUTSCHEN_NAMEN.get, key="rutschen_wahl",
                                help="Ein gerutschter Fahrbefehl führt in eine der drei anderen Richtungen. „Stehen“ rutscht nie.")
    standort = st.selectbox("Standort ansehen", list(C.STANDORTE), format_func=C.STANDORT_NAMEN.get, key="standort_wahl",
                            help="Für dieses Feld zeigt die rechte Karte, wohin man von dort kommt.")

n = int(n)
sync_query_params({"n_wahl": n, "rutschen_wahl": rutschen, "standort_wahl": standort})
daten = _daten()
w = Welt(C.RUTSCHEN[rutschen])
werte = ev.karte(daten, rutschen, n)
mittel = ev.klassenmittel(werte, w.klassen())
vorsprung = mittel["Tor"] - mittel["frei"]
feld = C.STANDORTE[standort]
bit_hier, verteilung = _standort(rutschen, n, standort)

with st.expander("So funktioniert das Zählen der Möglichkeiten", expanded=True):
    st.markdown(
        """
1. Der Roboter steht auf einem Feld und wählt eine **Folge von Befehlen**, ohne unterwegs nachzusehen.
2. Rutscht nichts, führt jede Folge auf genau ein Feld. Gezählt wird, **wie viele verschiedene Felder** so erreichbar sind.
3. Rutscht etwas, führt dieselbe Folge mal hierhin, mal dorthin. Dann zählt nur, was man **am Ziel noch auseinanderhalten** kann.
4. Das Ergebnis steht in **Bit**: 1 Bit entspricht 2 fehlerfrei unterscheidbaren Zielen, 2 Bit 4, 5 Bit 32.

Die gelb umrandeten Felder sind die vier Tore. **S** ist der gewählte Standort.
        """
    )

# --- Ergebnis ------------------------------------------------------------------------------------------------------------------------------

st.markdown("## 🎯 Ergebnis")
st.markdown(f"Mittleres Empowerment je Lage bei **{n} {'Befehl' if n == 1 else 'Befehlen'}**, Rutschen **{C.RUTSCHEN_NAMEN[rutschen]}**.")
spalten = st.columns(4)
for spalte, name in zip(spalten, ("Tor", "frei", "Wand", "Ecke")):
    anzahl = int(w.klassen()[name].sum())
    spalte.metric(f"{C.KLASSEN_NAMEN[name]} ({anzahl})", f"{ev.komma(mittel[name])} Bit",
                  delta=f"{ev.vorzeichen(vorsprung)} zu frei".replace("−", "-") if name == "Tor" else None,  # st.metric erkennt nur "-" als negativ
                  delta_color="normal" if abs(vorsprung) > C.GLEICHAUF else "off",
                  help="Freie Felder haben auf keiner Seite eine Wand, „an einer Wand“ auf einer, Ecken auf zwei oder mehr (ohne die Tore).")

links, rechts = st.columns(2)
with links:
    st.plotly_chart(figur_karte(w.zellen, [float(v) for v in werte], feld), width="stretch", key="bild_karte")
    st.caption("Empowerment je Feld: je dunkler, desto mehr Möglichkeiten (die Farbskala gilt für diese Karte).")
with rechts:
    st.plotly_chart(figur_ziele(w.zellen, verteilung, feld), width="stretch", key="bild_ziele")
    st.caption(f"Von hier ({C.STANDORT_NAMEN[standort]}) aus: **{ev.komma(bit_hier)} Bit**, so viel Information wie bei {ev.komma(2 ** bit_hier, 1)} fehlerfrei unterscheidbaren Zielen. "
               "Je dunkler ein Feld, desto öfter endet man dort, wenn die Befehlsfolgen bestmöglich gemischt werden.")
pdf_bereich = st.container()

st.markdown("---")

# --- Kernfrage -----------------------------------------------------------------------------------------------------------------------------

st.markdown("## ❓ Kernfrage: Hat man in den Toren die meisten Möglichkeiten?")
reihen = {r: ev.vorsprung_je_n(daten, r) for r in C.RUTSCHEN}
bestes_tor = bool(werte[w.klassen()["Tor"]].max() >= werte.max() - 1e-3)
verdikte = [ev.verdict_tore(vorsprung, n, rutschen, bestes_tor), ev.verdict_vorausschau(reihen[rutschen], rutschen)]
for art, text in verdikte:
    getattr(st, art)(text)
st.caption("Verglichen werden Mittelwerte: vier Tore gegen 44 freie Felder.")

st.markdown("---")

# --- Experiment ----------------------------------------------------------------------------------------------------------------------------

st.subheader("🔬 Wie weit vorausschauen?")
st.plotly_chart(figur_vorsprung(reihen, n, rutschen), width="stretch", key="bild_vorsprung")
alle_n = sorted(reihen["0"])
kopf = "| Rutschen | " + " | ".join(f"{x}" for x in alle_n) + " |\n|" + "---|" * (len(alle_n) + 1) + "\n"
zeilen = "\n".join(f"| {C.RUTSCHEN_NAMEN[r]} | " + " | ".join(ev.vorzeichen(reihen[r][x]) for x in alle_n) + " |" for r in C.RUTSCHEN)
st.markdown("Tore minus freie Felder in Bit, nach Zahl der Befehle:\n\n" + kopf + zeilen)
st.caption("Über der Nulllinie liegen die Tore vorn. Die Karte oben geht bis 5 Befehle; 6 bis 8 sind nur für die Tore und die freien Felder gerechnet.")

st.markdown("---")

# --- Grenzen -------------------------------------------------------------------------------------------------------------------------------

st.subheader("🚧 Wo die Annahmen enden")


def _gegen(art, r, x):
    m = daten[art][r][str(x)]
    return m["Tor"] - m["frei"]


st.markdown(
    f"""
| Annahme | Was das bedeutet |
|---|---|
| **Befehle ohne Nachsehen** | Darf der Roboter unterwegs auf das Rutschen reagieren, ist der Rückstand der Tore in unserer Näherung kleiner: bei 1 von 3 und 4 Befehlen {ev.vorzeichen(_gegen('rueckmeldung', '33', 4))} statt {ev.vorzeichen(reihen['33'][4])} Bit, bei 5 Befehlen {ev.vorzeichen(_gegen('rueckmeldung', '33', 5))} statt {ev.vorzeichen(reihen['33'][5])}. Je Feld sind das erreichbare untere Schranken; ihre Differenz ist selbst keine Schranke. |
| **„Stehen“ ist ein Befehl** | Ohne diesen Befehl liegen bei 1 von 3 Tore und freie Felder bei 4 und 5 Befehlen fast gleich ({ev.vorzeichen(_gegen('ohne_stehen', '33', 4))} und {ev.vorzeichen(_gegen('ohne_stehen', '33', 5))} Bit). Der Rückstand der Tore hängt also auch an diesem Befehl, dem einzigen, der nie rutscht. |
| **Eine Halle, vier Tore** | Alle Zahlen gelten für diesen Grundriss. Die Tore sind nur vier Felder. |
| **Viele Möglichkeiten sind nicht nützlich** | Empowerment fragt nicht, ob eines der erreichbaren Ziele etwas wert ist. |
"""
)

st.markdown("---")

with st.expander("📐 Mathematische Formulierung"):
    st.markdown(
        r"""
**Lesehilfe.** Gegeben ist die Halle mit den Rutschwahrscheinlichkeiten. Gesucht ist je Feld, wie viel Information eine Folge von $n$ Befehlen höchstens in das Endfeld bringen kann.

| Symbol | Bedeutung |
|---|---|
| $s$ | Startfeld |
| $a^n$ | Folge von $n$ Befehlen, ohne Rückmeldung |
| $S_n$ | Feld nach den $n$ Befehlen |
| $\omega(a^n)$ | Wahrscheinlichkeit, mit der die Folge gewählt wird |
| $p$ | Wahrscheinlichkeit, dass ein Fahrbefehl rutscht |

$$\mathfrak{E}_n(s) = \max_{\omega} I(A^n; S_n \mid s) = \max_{\omega} \sum_{a^n, s'} \omega(a^n)\, P(s' \mid s, a^n) \log_2 \frac{P(s' \mid s, a^n)}{\sum_{b^n} \omega(b^n)\, P(s' \mid s, b^n)}$$

Ohne Rutschen ($p = 0$) ist $\mathfrak{E}_n(s) = \log_2$ der Zahl erreichbarer Felder. Sonst wird das Maximum mit dem Verfahren von **Blahut und Arimoto** bestimmt
(Abbruch, wenn obere und untere Schranke 0,0001 Bit auseinander liegen, bei 6 bis 8 Befehlen 0,001 Bit, sonst nach 4 000 bzw. 2 000 Schritten).

Darf der Roboter unterwegs reagieren (nur für die Gegenprobe), wird mit Zufallsstarts nach guten Befehlsregeln gesucht. Jeder gefundene Wert ist erreichbar; dass es das Maximum ist, ist nicht bewiesen.
        """
    )
    naehe = _naehe()
    zeilen_z = "\n".join(f"| {C.RUTSCHEN_NAMEN[r]} | " + " | ".join(ev.komma(ev.zentralitaet(ev.karte(daten, r, x), naehe)) for x in C.N_WAHL) + " |" for r in C.RUTSCHEN)
    st.markdown(
        "**Nähe zur Mitte.** Rangkorrelation zwischen Empowerment und Nähe (kleiner mittlerer Weg zu allen Feldern), nach Zahl der Befehle:\n\n"
        + "| Rutschen | " + " | ".join(str(x) for x in C.N_WAHL) + " |\n|" + "---|" * (len(C.N_WAHL) + 1) + "\n" + zeilen_z
    )
    st.markdown(
        """
**Literatur.** C. Salge, C. Glackin, D. Polani: *Empowerment – An Introduction*, arXiv 1310.1863 (gelesen: die Teile zur Definition, zur Berechnung und zu Gitterwelten).
Dort wird auch berichtet, dass Klyubin und Mitautoren in einem Irrgarten einen Zusammenhang zwischen Empowerment und mittlerer Entfernung fanden.
        """
    )

with pdf_bereich:
    zeilen_pdf = [("Vorausschau (Befehle)", n), ("Rutschen", C.RUTSCHEN_NAMEN[rutschen]), ("Standort", C.STANDORT_NAMEN[standort]),
                  ("Empowerment am Standort (Bit)", ev.komma(bit_hier))] + [(f"Mittel {C.KLASSEN_NAMEN[k]} (Bit)", ev.komma(v)) for k, v in mittel.items()]
    stand = (n, rutschen, standort)
    if st.button("📄 PDF erstellen", key="pdf_knopf"):
        st.session_state["pdf"] = (bericht("Von wo aus hat man die meisten Möglichkeiten?", zeilen_pdf, [t for _, t in verdikte]), stand)
    if st.session_state.get("pdf", (None, None))[1] == stand:
        st.download_button("📥 PDF herunterladen", st.session_state["pdf"][0], file_name="empowerment.pdf", mime="application/pdf", key="pdf_laden")

st.markdown("---")
st.caption(
    "Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – "
    "Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). "
    "Mehr zu den Demos: [Interaktive Demos](https://sebastianhanisch.net/demos.html)."
)
