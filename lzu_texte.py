"""Alle Anzeigetexte. Zahlen, die aus der Vorberechnung stammen, werden hier aus den Daten eingesetzt."""

import numpy as np

import lzu_constants as C
import lzu_evaluation as E

EINLEITUNG = """
Ein Roboter soll durch Ausprobieren lernen, durch ein Labyrinth zum Ziel zu fahren. Gelobt wird er **nur, wenn er ankommt**. Wer weit weg startet,
irrt deshalb lange umher und lernt wenig. **Sollte er zuerst nah am Ziel üben und dann immer weiter weg?**

Unten: **✏️ Rechnen von Hand**, **🔬 Fachteil**, **🚧 Wo die Annahmen enden** und **📐 Mathematische Formulierung**.
"""

ABLAUF = """
Der Roboter führt eine Tabelle: für jedes Feld und jede der vier Richtungen eine Zahl, wie gut sie ist. Am Anfang sind alle Zahlen 0, er fährt also
zufällig. Kommt er am Ziel an, bekommt der letzte Schritt einen Wert. Beim nächsten Besuch davor bekommt ihn auch der Schritt davor. So **wandert das
Wissen Feld für Feld vom Ziel weg**. Eine Fahrt endet am Ziel oder nach 100 Schritten.

Der Lerner ist jedes Mal derselbe. Verschieden ist, **wo eine Fahrt beginnt** (bei der dritten Art auch, wie lang sie ist).

* **Zuerst nah (Weg):** Er startet aus den Feldern mit kurzem Weg zum Ziel. Kommt er von dort in 8 von 10 Fahrten an, rückt der Startbereich ein Stück
  nach außen.
* **Zufällig irgendwo:** Er startet auf irgendeinem Feld.
* **Zufällig, jeder Zug neu:** Er macht nur einen Schritt und wird dann wieder auf irgendein Feld gesetzt. Eine so kurze Fahrt kann Spuren nichts
  weiterreichen: Der Schalter „Spuren“ ändert an dieser Art nichts.

Alle drei **setzen den Roboter um**, „jeder Zug neu“ nach jedem Zug; das kostet in dieser Demo nichts. „Zuerst nah“ braucht zusätzlich jemanden, der weiß,
**welche Felder nah sind**.
"""

MERKSATZ = (
    "**Merksatz für diese Labyrinthe, diese Startregel und einen Lerner, der alte Züge nicht wiederholt:** Erst nah am Ziel üben und den Startbereich zügig "
    "nach außen schieben spart ohne Spuren Übung: Zufälliges Üben braucht dort mindestens das 1,3-Fache. Mit Spuren schrumpft der Vorsprung: in den großen "
    "Labyrinthen auf etwa das Anderthalbfache, in den kleinen ist er fast weg, bei kleinen Zufallswänden ist Zufall sogar öfter früher. Und jemand muss "
    "wissen, welche Felder nah sind."
)


def alle_labyrinthe(familie, n, spuren):
    teile = [f"„{C.ART_NAME[a]}“ {E.mittel_text(E.median_ab(familie, n, spuren, a), E.nie_anzahl(familie, n, spuren, a))}" for a in C.KARTEN_ARTEN]
    zaehl = []
    for a in E.ZUFALLSARTEN:
        frueher, gleich, spaeter = E.vergleich(familie, n, spuren, "weg", a)
        zaehl.append(f"als „{C.ART_NAME[a]}“ in **{frueher}** (gleich in {gleich}, später in {spaeter})")
    return (f"**Über alle 30 Labyrinthe** dieser Einstellung, Schritte bis zum Ankommen im mittleren Labyrinth: {', '.join(teile)}. "
            f"In Klammern die Labyrinthe, in denen es in der Messzeit nicht gelingt; „nie“ heißt: in mindestens der Hälfte. „Zuerst nah“ kommt früher an {' und '.join(zaehl)}.")


def karten_satz(L, werte):
    ohne_ziel = np.delete(werte, L["ziel"])
    anteil = int(round(100 * float((ohne_ziel >= C.SCHWELLE).mean())))
    return f"Von {anteil} % der Felder aus kommt er schon sicher an."


KARTEN_ERKLAERUNG = (
    "Die Farbe zeigt, wie sicher der Roboter **von diesem Feld** aus ankommt: hell gar nicht, dunkelgrün immer (in höchstens {weg} Schritten, dem "
    "Doppelten des längsten kürzesten Wegs). Grau sind Wände und Felder, die man nicht erreichen kann. "
    "Z ist das Ziel, S das fernste Feld; aus den roten Quadraten startet „zuerst nah“ gerade. Jede Karte zeigt **einen** Lauf, die Kurven oben "
    "den Median über zehn."
)

VON_HAND = """
Ein Gang aus fünf Feldern, links das Ziel, rechts eine Wand. Der Roboter kann nach links oder rechts. Vereinfacht gegenüber der App: Er übernimmt jeden
neuen Wert ganz, fährt nie absichtlich zufällig und wirft bei Gleichstand eine Münze. Gezählt werden die Schritte **bis zum Ende der Fahrt, nach der er in jedem Feld nach links will**.

| Feld | Ziel | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|---|
| Wert von „links“ am Ende | | 1 | 0,95 | 0,90 | 0,86 | 0,81 |

* **Zuerst nah** (erste Fahrt ab Feld 1, zweite ab Feld 2 und so weiter): im Mittel **40 Schritte**. Jede Fahrt irrt nur durch den Teil, den er noch nicht
  kennt, und der beginnt gleich beim Start.
* **Immer ganz hinten** (jede Fahrt ab Feld 5): im Mittel **80 Schritte**. Jede Fahrt bringt nur ein neues Feld, aber er irrt jedes Mal durch alle
  unbekannten.

Bei 20 Feldern sind es 610 gegen 3.270 Schritte. Allgemein: $n(n+1) + \\tfrac{n(n-1)}{2}$ gegen $\\tfrac{n(n+1)(n+2)}{3} + \\tfrac{n(n-1)}{2}$.

**Mit Spuren** sieht es anders aus: Sie reichen die Belohnung am Fahrtende gleich an die letzten Schritte weiter. Im Gang mit fünf Feldern lernt er so in
der Regel schon auf **einer** Fahrt von hinten den ganzen Weg (im Mittel 30 Schritte). Die Spuren der App reichen aber nur 30 Schritte zurück, und in der
App endet eine Fahrt nach 100 Schritten. Mit beiden Grenzen braucht er bei 20 Feldern von hinten im Mittel rund 1.350 Schritte; ohne Spuren wären es mit
derselben Fahrtgrenze rund 5.900 (statt 3.270 ohne Grenze).
"""


VARIANTEN_TEXT = (
    ("kleine_schritte", "Startbereich rückt nur um 1 Feld"),
    ("alle_ankommen", "er rückt erst, wenn 10 von 10 Fahrten ankommen"),
    ("breites_band", "Startbereich doppelt so breit (ein Fünftel der Felder)"),
    ("optimistisch", "Startwerte 1 statt 0"),
    ("wiederholt", "5 alte Züge je Schritt noch einmal gelernt"),
)


def tabelle_alle_faelle():
    kopf = "| Fall | " + " | ".join(C.ART_NAME[a] for a in C.ARTEN) + " |"
    zeilen = [kopf, "|---|" + "---|" * len(C.ARTEN)]
    for sp in (False, True):
        for n in C.GROESSEN:
            for f in C.FAMILIEN:
                name = f"{C.FAMILIE_NAME[f]} {n}{', Spuren' if sp else ''}"
                werte = [E.mittel_text(E.median_ab(f, n, sp, a), E.nie_anzahl(f, n, sp, a)) for a in C.ARTEN]
                zeilen.append(f"| {name} | " + " | ".join(werte) + " |")
    varianten = ["| Änderung (13 × 13, ohne Spuren) | Wände | " + " | ".join(C.ART_NAME[a] for a in ("weg", "zufall", "fern")) + " |",
                 "|---|---|---|---|---|"]
    for v, text in VARIANTEN_TEXT:
        for f in C.FAMILIEN:
            werte = [E.mittel_text(*E.variante_ab(v, f, a)) if a in C.VARIANTEN_ARTEN[v] else "–" for a in ("weg", "zufall", "fern")]
            varianten.append(f"| {text} | {C.FAMILIE_NAME[f]} | " + " | ".join(werte) + " |")
    return (
        "**Übungsschritte, bis mehr als die Hälfte der Lernläufe vom fernsten Feld ankommt**, Median über 30 Labyrinthe (je Labyrinth Median über 10 Läufe). "
        "In Klammern die Labyrinthe, in denen es nicht gelingt; „nie“ heißt: in mindestens der Hälfte. 13 × 13: 40.000 Schritte, Messpunkt alle 1.000; 21 × 21: 80.000, alle 2.000.\n\n" + "\n".join(zeilen)
        + "\n\n**Änderungen an der Startregel und am Lerner** (zum Vergleich: „jeder Zug neu“ braucht oben 11.500 bzw. 8.000):\n\n" + "\n".join(varianten)
    )


FACHTEIL = """
**Aufbau.** Gitter mit Wänden, Ziel links oben, vier Züge; ein Zug gegen die Wand lässt ihn stehen, gerutscht wird nicht. Belohnung 1 beim Ankommen, sonst 0.
Q-Learning mit Schrittweite 0,5, γ = 0,95, 10 % zufällige Züge, Startwerte 0; bei Gleichstand entscheidet der Zufall. Spuren: Q(λ) nach Watkins mit λ = 0,9,
ersetzende Spuren über die letzten 30 Schritte. „Querwände“: drei Wände mit je einer Lücke, bei einem Viertel, der Hälfte und drei Vierteln der Höhe. „Zufallswände“: jedes Feld mit 25 %.
Bewertet wird die gierige Politik **exakt**: die Wahrscheinlichkeit, vom fernsten Feld in höchstens dem doppelten kürzesten Weg anzukommen. „Angekommen“
heißt: Der Median der 10 Läufe liegt bei mindestens 0,95 und bleibt bis zum Ende der Messung. Je Lauf ist der Wert meist 0 oder 1, das heißt also: mehr als
die Hälfte der Läufe kommt an, nicht jeder. Verworfen wird ein Labyrinth, in dem weniger als 60 % aller Felder erreichbar sind oder das fernste Feld weniger
als n + 4 Züge entfernt ist (n = 13 oder 21).

**Der Startbereich** von „zuerst nah“: die Felder sind nach Weglänge geordnet, gestartet wird aus einem Band von einem Zehntel der Felder (mindestens vier).
Nach je 10 Fahrten mit mindestens 8 Ankünften rückt es um die halbe Bandbreite plus eins nach außen, nie zurück. Am Ende sind es die fernsten Felder samt
dem Messfeld. Vorrückweite, Schwelle und Breite sind nicht abgestimmt, und der Vorsprung hängt an ihnen (Tabelle oben).

**Zufällig, jeder Zug neu** ist eine Fahrtlänge von 1; Spuren haben dort nichts weiterzureichen. „Zuerst nah“ kann so kurze Fahrten nicht nutzen: Seine
Fahrten müssen länger sein als der Weg, sonst bleibt der Startbereich stehen.

**Literatur.** Neu ist daran nichts. Die Starts vom Ziel aus auszuweiten steht bei Florensa, Held, Wulfmeier, Zhang und Abbeel (2017),
[Reverse Curriculum Generation for Reinforcement Learning](https://arxiv.org/abs/1707.05300): dort für Roboter mit stetiger Steuerung, und neue Startzustände
kommen aus Zufallszügen, erst vom Ziel und dann von den Starts aus, die schon teilweise gelingen, also **ohne** dass jemand Entfernungen kennt. Diese Demo nimmt den einfacheren Fall mit bekanntem Weg.

Verwandt: [SARSA(λ)](https://github.com/sebastianhanisch-net/sarsa-lambda-demo) (die Spuren).
"""

GRENZEN = """
| Annahme | Was passiert, wenn sie nicht gilt |
|---|---|
| **Der Startbereich wandert zügig** | Rückt er nach je 10 Fahrten nur um ein Feld weiter, braucht „zuerst nah“ mehr als doppelt so lange wie „jeder Zug neu“. Auch mit strengerer Schwelle oder breiterem Band schrumpft der Vorsprung (Tabelle im Fachteil). |
| **Jemand kennt die Weglängen** | Wer nur die Luftlinie kennt, hält ein Feld hinter der Wand für nah. Bei Querwänden 13 × 13 kommt er so später an als mit zufälligem Üben (Tabelle im Fachteil). |
| **Er darf den Roboter umsetzen** | Das tun „zuerst nah“ und beide Zufallsarten, „jeder Zug neu“ nach jedem Zug; hier kostet es nichts. In echten Anlagen kostet es oder geht gar nicht. Und wer die Weglänge jedes Feldes kennt, könnte den Weg gleich ausrechnen: Die Demo untersucht die Reihenfolge des Übens. |
| **Der Lerner wiederholt nichts** | Lernt er nach jedem Schritt fünf alte Züge noch einmal, ist zufälliges Üben bei 13 × 13 sogar früher fertig als „zuerst nah“ (Tabelle im Fachteil). |
| **Er lernt je Schritt nur ein Feld dazu** | Mit Spuren bleibt in den kleinen Labyrinthen kaum ein Vorsprung. |
| **Startwerte 0** | Hält der Lerner Unbekanntes für gut (Startwerte 1), ist „immer ganz hinten“ am besten; „zuerst nah“ bleibt vor dem Zufall (13 × 13). |
| **Fahrten bis 100 Schritte** | Die Fahrtlänge ist Teil des Vergleichs: Mit nur einem Zug je Fahrt steht zufälliges Üben ohne Spuren viel besser da. Mit Spuren steht es so schlechter, weil eine Fahrt aus einem Zug die Spuren nicht nutzen kann. |
| **Tabelle, kleine Gitter, jedes Labyrinth für sich** | Neuronale Netze, große Räume und das Übertragen auf neue Labyrinthe sind nicht gemessen. |
"""

FORMELN = r"""
| Symbol | Bedeutung |
|---|---|
| $s$, $a$ | Feld, Richtung |
| $Q(s,a)$ | geschätzter Wert, am Anfang 0 |
| $\alpha = 0{,}5$, $\gamma = 0{,}95$, $\varepsilon = 0{,}1$ | Schrittweite, Gewicht der Zukunft, Anteil zufälliger Züge |

**Lernschritt** nach dem Zug $s \xrightarrow{a} s'$:

$$Q(s,a) \leftarrow Q(s,a) + \alpha\,\bigl(y - Q(s,a)\bigr), \qquad y = \begin{cases} 1 & s' = \text{Ziel} \\ \gamma \max_{a'} Q(s',a') & \text{sonst} \end{cases}$$

**Mit Spuren** wirkt derselbe Fehler $y - Q(s,a)$ auch auf die früheren Paare, mit Gewicht $(\gamma\lambda)^{\text{Alter}}$, bis zum Alter 29. Nach einem
Zug, der nicht der beste war, beginnt die Spur neu.

**Startbereich** („zuerst nah“): Felder ohne Ziel nach Weglänge geordnet, $N$ Stück, Breite $b = \max(4, \lfloor N/10 \rfloor)$. Start gleichverteilt aus den
Rängen $r-b+1, \dots, r$; anfangs $r = b$. Nach je 10 Fahrten mit mindestens 8 Ankünften $r \leftarrow \min(N,\, r + \lfloor b/2 \rfloor + 1)$.

**Bewertung.** $\pi$ wählt gleichverteilt unter den besten Richtungen. $p_0(s) = 1$ am Ziel, sonst 0, und
$p_k(s) = \sum_a \pi(a \mid s)\, p_{k-1}(s'(s,a))$. Gemessen wird $p_H$ am fernsten Feld mit $H = 2 \cdot$ kürzester Weg von dort.
"""
