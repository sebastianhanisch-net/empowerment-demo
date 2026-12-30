# Von wo aus hat man die meisten Möglichkeiten? – Streamlit-Demo

**[→ Demo live ausprobieren](https://sebastianhanisch-empowerment-demo.streamlit.app/)**

Ein Lagerroboter **ohne Auftrag**: Von welchem Feld aus kann er mit wenigen Befehlen die meisten verschiedenen Ziele **unterscheidbar** ansteuern? Dieses Maß heißt
**Empowerment**. Gerechnet wird in einem Lager mit vier Räumen (104 Felder, vier Tore). Alles ist **simuliert** und numerisch berechnet (ohne Rutschen exakt), nichts gewürfelt. Teil der
Konzepte-Demos für die Website „Sebastian Hanisch – Operations Research und Machine Learning“.

## Warum dieses Problem

Wer ohne Belohnung lernen will, kann einen Maßstab dafür nutzen, welche Lagen günstig sind. Empowerment ist einer: Es zählt, was man von hier aus noch
alles bewirken könnte. Naheliegend wäre, dass Tore dabei weit vorn liegen, denn von dort erreicht man zwei Räume.

**Kernaussage:** In diesem Grundriss hängt es unter anderem daran, wie weit man vorausschaut und wie verlässlich die Befehle sind. Ohne Rutschen liegen sie im Mittel bei
4 bis 7 Befehlen vor den freien Feldern, bei 1 bis 3 dahinter (gemessen bis 8 Befehle). Rutscht jeder dritte Fahrbefehl, liegen sie bei keiner gemessenen Vorausschau (1 bis 8) vorn.

## Modell

- **Halle:** Grundriss mit vier Räumen und vier Toren nach Sutton, Precup, Singh (1999).
- **Befehle:** hoch, rechts, runter, links, stehen. Ein Fahrbefehl rutscht mit Wahrscheinlichkeit p in eine der drei anderen Richtungen (je p/3). „Stehen“ rutscht nie. Gegen eine Wand bleibt der Roboter stehen.
- **Empowerment:** größte wechselseitige Information zwischen einer Folge von n Befehlen (ohne Rückmeldung) und dem Endfeld, in Bit. Ohne Rutschen ist das der Zweierlogarithmus der Zahl erreichbarer Felder.
- **Feldklassen:** 4 Tore, 44 freie Felder (keine Wand), 40 an einer Wand, 16 Ecken (zwei oder mehr Wände, ohne die Tore).

## Methodik

Je Feld und Befehlsfolge wird die Verteilung des Endfelds gerechnet, dann die Kapazität dieses Kanals mit dem Verfahren von Blahut und Arimoto
(Abbruch bei 0,0001 Bit Abstand der Schranken, spätestens nach 4 000 Schritten; größte Restlücke der Karten 0,0004 Bit). Für 6 bis 8 Befehle nur die Tore und die
freien Felder, Abbruch bei 0,001 Bit.

**Mit Rückmeldung** (die Befehle dürfen auf den Standort reagieren) wird nach guten Befehlsregeln gesucht (Zufallsstarts, Gewichte wieder mit Blahut-Arimoto).
Jeder gefundene Wert ist erreichbar, also je Feld eine untere Schranke; dass es das Maximum ist, ist nicht bewiesen.

Die Ergebnisse liegen in `emw_daten.json`, neu erzeugt mit `python tools/emw_erzeugen.py`.

## Befunde

**Tore minus freie Felder, mittleres Empowerment in Bit:**

| Rutschen | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 Befehle |
|---|---|---|---|---|---|---|---|---|
| nie | −0,74 | −0,37 | −0,09 | +0,10 | +0,22 | +0,22 | +0,12 | 0,00 |
| 1 von 10 | −0,63 | −0,40 | −0,22 | −0,09 | 0,00 | +0,04 | +0,04 | +0,04 |
| 1 von 3 | −0,56 | −0,53 | −0,48 | −0,40 | −0,31 | −0,25 | −0,21 | −0,17 |
| 6 von 10 | −0,61 | −0,67 | −0,63 | −0,56 | −0,50 | −0,45 | −0,42 | −0,39 |

* Mit seltenem Rutschen (1 von 10) kommt der Vorsprung später und ist bis 8 Befehle klein (höchstens 0,04 Bit).
* Bei 1 von 3 und 4 Befehlen haben die Tore im Mittel 1,65 Bit, freie Felder 2,05, Felder an einer Wand 1,71, Ecken 1,49. Ohne Rutschen: 4,81 / 4,70 / 4,35 / 4,10.
* Der Rückstand bei 1 von 3 wird mit jedem Befehl kleiner. Ob er bei mehr als 8 Befehlen verschwindet, ist nicht gemessen.

**Gegenproben (Tore minus freie Felder, Bit, 4 / 5 Befehle):**

| Variante | Rutschen nie | 1 von 10 | 1 von 3 |
|---|---|---|---|
| Befehle ohne Rückmeldung (Grundform) | +0,10 / +0,22 | −0,09 / 0,00 | −0,40 / −0,31 |
| mit Rückmeldung (Näherung) | wie Grundform | −0,05 / +0,07 | −0,18 / −0,14 |
| ohne den Befehl „stehen“ | +0,22 / +0,25 | – | −0,01 / +0,01 |

Der Rückstand bei 1 von 3 hängt also auch an dem Befehl „stehen“, dem einzigen, der nie rutscht: Ohne ihn liegen Tore und freie Felder bei 4 und 5 Befehlen fast gleich.

**Nähe zur Mitte:** Die Rangkorrelation zwischen Empowerment und Nähe (kleiner mittlerer Weg zu allen Feldern) steigt ohne Rutschen von 1 bis 5 Befehlen:
0,48 / 0,62 / 0,73 / 0,84 / 0,90 bei 1 bis 5 Befehlen. Bei 1 von 3 liegt sie für 1 bis 5 Befehle zwischen 0,48 und 0,61.

## Ehrliche Grenzen

- Alle Zahlen gelten für diesen einen Grundriss. „Tore“ sind nur vier Felder.
- Empowerment sagt nicht, ob eines der erreichbaren Ziele etwas wert ist.
- Die Werte mit Rückmeldung sind je Feld erreichbare untere Schranken aus einer Suche mit Zufallsstarts; ihre Differenz Tore minus freie Felder ist selbst keine Schranke.
- Bei Rutschen ist Empowerment ein Maß der Informationstheorie (viele Wiederholungen), keine Zahl sicher ansteuerbarer Ziele in einem Versuch.
- Dass Empowerment mit der Lage im Raum zusammenhängt, ist bekannt; hier wird es an einem kleinen Fall nachgerechnet.

## Literatur

- C. Salge, C. Glackin, D. Polani: *Empowerment – An Introduction*, arXiv 1310.1863. Gelesen: die Teile zur Definition, zur Berechnung und zu Gitterwelten. Dort wird berichtet, dass Klyubin und Mitautoren in einem Irrgarten einen Zusammenhang mit der mittleren Entfernung fanden.
- R. S. Sutton, D. Precup, S. Singh: *Between MDPs and semi-MDPs*, Artificial Intelligence 112, 1999 (nur der Grundriss).

## Tests

`tests/test_claims.py` prüft die Zahlen dieser README gegen `emw_daten.json` und rechnet einen Teil neu. Dazu: Handrechnung am Gang aus zwei Feldern (`test_algorithm.py`),
ein zweiter Rechenweg durch Aufzählen aller Verläufe und mit `scipy` (`test_oracle_empowerment.py`), Verdikte, Randfälle, Presets, AppTest, Layout, Footer,
Laufzeit-Importe und `modul_frisch`.

## Dateistruktur

| Datei | Zweck |
|---|---|
| `app.py` | Streamlit-App |
| `emw_welt.py`, `emw_algorithm.py` | Halle, Kanal, Blahut-Arimoto, Rückmeldungs-Schranke |
| `emw_daten.json`, `tools/emw_erzeugen.py` | gespeicherte Karten und ihre Erzeugung |
| `emw_evaluation.py` | Mittel je Feldklasse, Verdikte |
| `emw_constants.py`, `emw_presets.py` | Regler-Werte, Presets, Permalink |
| `emw_visualization.py`, `emw_layout.py`, `emw_pdf_export.py` | Abbildungen, fester Kopf, PDF |
| `modul_frisch.py` | lädt geänderte Hilfsmodule nach einem Update neu |
| `requirements.txt`, `requirements-dev.txt` | Laufzeit- und Testbibliotheken |
| `.streamlit/config.toml`, `.github/workflows/tests.yml`, `.gitignore` | Einstellungen und CI |

## Bewusst nicht umgesetzt

- Kein Lernen und keine geschätzten Werte: hier geht es um das Maß selbst.
- Keine weiteren Grundrisse.

## Lokal ausführen

```bash
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

pip install -r requirements.txt
streamlit run app.py
```

## Tests ausführen

```bash
pip install -r requirements-dev.txt
pytest tests/ -v
```

Gebaut mit Streamlit, Plotly, NumPy und fpdf2.

---

Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). Mehr zu den Demos: [Interaktive Demos](https://sebastianhanisch.net/demos.html).
