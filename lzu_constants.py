"""Konstanten: Regler, Messgrößen, Namen und Farben. Die Presets stehen hier mit ihren Labyrinthen; dass diese der
Auswahlregel folgen, prüft tests/test_claims.py."""

FAMILIEN = ("quer", "zufall")
FAMILIE_NAME = {"quer": "Querwände", "zufall": "Zufallswände"}
GROESSEN = (13, 21)
LABYRINTHE = tuple(range(1, 31))       # in der App ab 1 gezählt; im Kern 0 bis 29
LAEUFE = 10                            # Läufe je Labyrinth für die Kurven

SCHRITTE = {13: 40_000, 21: 80_000}    # Übungsschritte je Lauf
PUNKTE = 40                            # Messpunkte je Lauf
FAHRT = 100                            # Höchstlänge einer Fahrt
LAM_SPUREN = 0.9
SCHWELLE = 0.95                        # "kommt an": Erfolg vom fernsten Feld, Median über die Läufe

# Kurven: (Schlüssel, Regel, Höchstlänge der Fahrt)
ARTEN = ("weg", "zufall", "zufall1", "luft", "fern")
ART_REGEL = {"weg": ("weg", FAHRT), "zufall": ("zufall", FAHRT), "zufall1": ("zufall", 1), "luft": ("luft", FAHRT),
             "fern": ("fern", FAHRT)}
IM_BILD = ("weg", "zufall", "zufall1", "luft")
ART_NAME = {
    "weg": "Zuerst nah (Weg)",
    "zufall": "Zufällig irgendwo",
    "zufall1": "Zufällig, jeder Zug neu",
    "luft": "Zuerst nah (Luftlinie)",
    "fern": "Immer ganz hinten",
}
ART_FARBE = {"weg": "#1b7f6b", "zufall": "#d1661c", "zufall1": "#8a5cc2", "luft": "#4c78a8", "fern": "#8c8c8c"}
ART_STRICH = {"weg": "solid", "zufall": "solid", "zufall1": "dash", "luft": "dot", "fern": "dot"}
KARTEN_ARTEN = ("weg", "zufall", "zufall1")

# Gegenproben im Fachteil (nur 13 x 13, ohne Spuren): Änderung am Lerner und die verglichenen Arten
VARIANTEN = {"optimistisch": {"q0": 1.0}, "wiederholt": {"wieder": 5}, "kleine_schritte": {"vor": 1}, "alle_ankommen": {"noetig": 10},
             "breites_band": {"teil": 5}}
VARIANTEN_ARTEN = {"optimistisch": ("weg", "zufall", "fern"), "wiederholt": ("weg", "zufall"), "kleine_schritte": ("weg",),
                   "alle_ankommen": ("weg",), "breites_band": ("weg",)}

DEFAULT_FAMILIE, DEFAULT_GROESSE, DEFAULT_SPUREN, DEFAULT_LAB = "quer", 13, False, 25

PRESETS = {
    "Um die Wände herum": {"familie": "quer", "groesse": 13, "spuren": False, "lab": 25},
    "Offenes Gelände": {"familie": "zufall", "groesse": 13, "spuren": False, "lab": 26},
    "Großes Labyrinth": {"familie": "quer", "groesse": 21, "spuren": False, "lab": 1},
    "Lerner mit Spuren": {"familie": "quer", "groesse": 13, "spuren": True, "lab": 4},
}
PRESET_HELP = {
    "Um die Wände herum": "Drei Querwände mit je einer Lücke, 13 × 13. Hier liegen nach Luftlinie nahe Felder oft weit weg.",
    "Offenes Gelände": "25 % verstreute Wände, 13 × 13. Luftlinie und Weg liegen hier näher beieinander.",
    "Großes Labyrinth": "Drei Querwände, 21 × 21: der Weg zum fernsten Feld ist deutlich länger.",
    "Lerner mit Spuren": "Wie das erste, aber der Lerner gibt eine Belohnung gleich an die letzten Schritte weiter.",
}
