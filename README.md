# Leicht zuerst? – Streamlit-Demo

**[→ Demo live ausprobieren](https://sebastianhanisch-leicht-zuerst-demo.streamlit.app/)** · [GitHub](https://github.com/sebastianhanisch-net/leicht-zuerst-demo)

Ein Roboter soll durch Ausprobieren lernen, durch ein Labyrinth zum Ziel zu fahren; belohnt wird er nur beim Ankommen. **Kommt er mit weniger Übung aus, wenn
er zuerst nah am Ziel übt und dann immer weiter weg?** Verglichen wird nur, wo die Übungsfahrten beginnen:

* **Zuerst nah (Weg):** aus einem Startbereich nahe am Ziel; kommt er in 8 von 10 Fahrten an, rückt der Bereich nach außen.
* **Zufällig irgendwo:** auf irgendeinem Feld.
* **Zufällig, jeder Zug neu:** nach jedem Zug auf ein neues Zufallsfeld.
* Nur in der Tabelle: **zuerst nah nach Luftlinie** und **immer ganz hinten**.

Verwandt: [Die Münzwurf-Aufgabe](https://github.com/sebastianhanisch-net/muenzwurf-aufgabe-demo) (welche Aufgabe als Nächstes),
[SARSA(λ)](https://github.com/sebastianhanisch-net/sarsa-lambda-demo) (Spuren).

## Merksatz

> **Für diese Labyrinthe, diese Startregel und einen Lerner, der alte Züge nicht wiederholt:**
> Erst nah am Ziel üben und den Startbereich zügig nach außen schieben spart ohne Spuren Übung: Zufälliges Üben braucht dort mindestens das 1,3-Fache. Mit Spuren schrumpft der Vorsprung: in den großen Labyrinthen auf etwa das Anderthalbfache, in den kleinen ist er fast weg, bei kleinen Zufallswänden ist Zufall sogar öfter früher. Und jemand muss wissen, welche Felder nah sind.

## Modell

* Gitter 13 × 13 oder 21 × 21, Ziel links oben, vier Züge ohne Rutschen. „Querwände“: drei Wände mit je einer Lücke; „Zufallswände“: 25 % der Felder. Je 30 Labyrinthe.
* **Lernen:** Q-Learning, Schrittweite 0,5, γ = 0,95, 10 % zufällige Züge, Startwerte 0; mit Spuren Watkins-Q(λ = 0,9) über die letzten 30 Schritte.
* Fahrten enden am Ziel oder nach 100 Schritten.
* Verworfen wird ein Labyrinth, in dem weniger als 60 % aller Felder erreichbar sind oder das fernste Feld weniger als n + 4 Züge entfernt ist.
* **Kennzahl:** Übungsschritte, bis **mehr als die Hälfte der 10 Lernläufe** vom fernsten Feld ankommt und dabei bleibt (Median mindestens 0,95; „ankommen“
  heißt in höchstens dem doppelten kürzesten Weg, exakt gerechnet). Nicht jeder Lauf kommt dann an.
* Zufallsquelle SplitMix64.

## Befunde

**Übungsschritte, bis mehr als die Hälfte der Lernläufe vom fernsten Feld ankommt**, Median über 30 Labyrinthe (je Labyrinth Median über 10 Läufe). In Klammern die Labyrinthe, in denen es nicht gelingt; „nie“ heißt: in mindestens der Hälfte. 13 × 13: 40.000 Schritte, Messpunkt alle 1.000; 21 × 21: 80.000, alle 2.000.

| Fall | Zuerst nah (Weg) | Zufällig irgendwo | Zufällig, jeder Zug neu | Zuerst nah (Luftlinie) | Immer ganz hinten |
|---|---|---|---|---|---|
| Querwände 13 | 7.000 | 28.000 (2) | 11.500 | nie (15) | nie (30) |
| Zufallswände 13 | 6.000 | 16.000 | 8.000 | 7.000 (3) | nie (30) |
| Querwände 21 | 26.000 | nie (29) | 46.000 | nie (27) | nie (30) |
| Zufallswände 21 | 20.000 | 78.000 (13) | 30.000 | 22.000 (1) | nie (30) |
| Querwände 13, Spuren | 5.000 | 6.000 | 11.000 | 8.000 | nie (30) |
| Zufallswände 13, Spuren | 4.000 | 4.000 | 8.000 | 4.500 | nie (27) |
| Querwände 21, Spuren | 12.000 | 20.000 | 46.000 | 36.000 (4) | nie (30) |
| Zufallswände 21, Spuren | 10.000 | 16.000 | 31.000 | 10.000 (1) | nie (30) |

**Änderungen an der Startregel und am Lerner** (zum Vergleich: „jeder Zug neu“ braucht oben 11.500 bzw. 8.000):

| Änderung (13 × 13, ohne Spuren) | Wände | Zuerst nah (Weg) | Zufällig irgendwo | Immer ganz hinten |
|---|---|---|---|---|
| Startbereich rückt nur um 1 Feld | Querwände | 25.000 | – | – |
| Startbereich rückt nur um 1 Feld | Zufallswände | 19.000 | – | – |
| er rückt erst, wenn 10 von 10 Fahrten ankommen | Querwände | 9.000 | – | – |
| er rückt erst, wenn 10 von 10 Fahrten ankommen | Zufallswände | 7.000 | – | – |
| Startbereich doppelt so breit (ein Fünftel der Felder) | Querwände | 8.000 | – | – |
| Startbereich doppelt so breit (ein Fünftel der Felder) | Zufallswände | 7.000 | – | – |
| Startwerte 1 statt 0 | Querwände | 31.000 (3) | nie (25) | 25.500 (2) |
| Startwerte 1 statt 0 | Zufallswände | 19.000 | 33.000 | 16.500 |
| 5 alte Züge je Schritt noch einmal gelernt | Querwände | 5.000 | 4.000 | – |
| 5 alte Züge je Schritt noch einmal gelernt | Zufallswände | 4.000 | 3.000 | – |

### „Zuerst nah“ gegen Zufall, je Labyrinth (von 30)

| Fall | vor „zufällig irgendwo“ | vor „zufällig, jeder Zug neu“ |
|---|---|---|
| Querwände 13 | 30 früher, 0 gleich, 0 später | 30 früher, 0 gleich, 0 später |
| Zufallswände 13 | 30 früher, 0 gleich, 0 später | 24 früher, 6 gleich, 0 später |
| Querwände 21 | 30 früher, 0 gleich, 0 später | 30 früher, 0 gleich, 0 später |
| Zufallswände 21 | 30 früher, 0 gleich, 0 später | 30 früher, 0 gleich, 0 später |
| Querwände 13, Spuren | 18 früher, 8 gleich, 4 später | 30 früher, 0 gleich, 0 später |
| Zufallswände 13, Spuren | 5 früher, 9 gleich, 16 später | 30 früher, 0 gleich, 0 später |
| Querwände 21, Spuren | 28 früher, 0 gleich, 2 später | 30 früher, 0 gleich, 0 später |
| Zufallswände 21, Spuren | 30 früher, 0 gleich, 0 später | 30 früher, 0 gleich, 0 später |

### Was daraus folgt

* **Ohne Spuren** ist „zuerst nah“ in keinem der 120 Labyrinthe später als eine der beiden Zufallsarten.
* **Die Startregel zählt:** Rückt der Startbereich nur um ein Feld weiter, ist „zuerst nah“ mehr als doppelt so langsam wie „jeder Zug neu“.
* **Ohne Spuren** ist der Abstand zu langen Zufallsfahrten groß, zu „jeder Zug neu“ deutlich kleiner: Die Fahrtlänge ist Teil des Vergleichs.
* **Mit Spuren** bleibt in den kleinen Labyrinthen kaum ein Vorsprung. „Jeder Zug neu“ kann Spuren nicht nutzen und lernt mit und ohne sie gleich.
* **Luftlinie** reicht bei Querwänden 13 × 13 nicht: Sie ist dort später als zufälliges Üben.
* **Wiederholt** der Lerner alte Züge, ist zufälliges Üben bei 13 × 13 früher fertig als „zuerst nah“.
* **Startwerte 1** (Unbekanntes gilt als gut): „immer ganz hinten“ ist dann am besten.

## Ehrliche Grenzen

* **Der Trainer kennt die Weglängen** und darf den Roboter überall hinsetzen. Wer die Weglänge jedes Feldes kennt, könnte den Weg gleich ausrechnen; die Demo
  untersucht die Reihenfolge des Übens.
* Gilt für einen Lerner ohne Wiederholen mit Startwerten 0, Fahrten bis 100 Schritte und diese Startregel (8 von 10, Band ein Zehntel der Felder, Vorrücken
  um die halbe Breite + 1). Sie ist nicht abgestimmt, und der Vorsprung hängt an ihr.
* Alle Arten außer „immer ganz hinten“ setzen den Roboter um; das kostet hier nichts.
* Tabelle und kleine Gitter; jedes Labyrinth wird für sich gelernt. Neuronale Netze und Übertragen sind nicht gemessen.

## Literatur

Neu ist hier nichts. Starts vom Ziel aus auszuweiten steht bei Florensa, Held, Wulfmeier, Zhang und Abbeel (2017),
[Reverse Curriculum Generation for Reinforcement Learning](https://arxiv.org/abs/1707.05300): dort für Roboter mit stetiger Steuerung, und die Startzustände
kommen aus Zufallszügen, erst vom Ziel und dann von den Starts aus, die schon teilweise gelingen, also ohne dass jemand Entfernungen kennt. Diese Demo nimmt den einfacheren Fall mit bekanntem Weg.

## Verifikation

* **Handrechnung** an einem Gang (`tests/test_hand.py`).
* **Zweiter Rechenweg:** eine schlichte Fassung mit einem Lauf gegen den Kern; die exakte Bewertung gegen Simulation (`tests/test_oracle_leicht_zuerst.py`).
* **Eigenschaften:** Labyrinthe erreichbar und reproduzierbar, Weglängen, Startbereich (`tests/test_kern.py`).
* **Daten und Aussagen:** eine Zelle neu gerechnet; die Aussagen oben und die Tabellen (`tests/test_claims.py`).
* **Oberfläche:** AppTest (jeder Knopf, jeder Fall, Permalink), Layout, Footer.

## Dateistruktur

| Datei | Zweck |
|---|---|
| `app.py` | Streamlit-App |
| `lzu_kern.py` | Labyrinth, Lernen, exakte Bewertung |
| `lzu_erzeugen.py` | Vorrechnung → `daten/lzu_daten.npz` |
| `lzu_evaluation.py`, `lzu_texte.py` | Kennzahlen, Verdikt, Anzeigetexte |
| `lzu_constants.py`, `lzu_presets.py`, `lzu_layout.py`, `lzu_visualization.py` | Regler, Presets, Oberfläche |
| `tests/` | siehe Verifikation |

## Lokal ausführen

```bash
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

pip install -r requirements.txt
streamlit run app.py
```

Die Daten neu rechnen: `python lzu_erzeugen.py --prozesse 4` (vorher `daten/lzu_daten.npz` löschen; einige Prozessstunden).

## Tests ausführen

```bash
pip install -r requirements-dev.txt
pytest tests/ -v
```

Gebaut mit Streamlit, Plotly und NumPy.

---

Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). Mehr zu den Demos: [Interaktive Demos](https://sebastianhanisch.net/demos.html).
