"""Kennzahlen aus daten/lzu_daten.npz: ab wann ein Roboter ankommt, Zählungen über die 30 Labyrinthe, typisches Labyrinth
und das Verdikt. Reine Funktionen (außer dem Laden)."""

from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import numpy as np

import lzu_constants as C
from lzu_kern import labyrinth

DATEI = Path(__file__).resolve().parent / "daten" / "lzu_daten.npz"
ANZAHL = len(C.LABYRINTHE)
ZUFALLSARTEN = ("zufall", "zufall1")


@dataclass(frozen=True)
class Settings:
    familie: str = C.DEFAULT_FAMILIE
    groesse: int = C.DEFAULT_GROESSE
    spuren: bool = C.DEFAULT_SPUREN
    lab: int = C.DEFAULT_LAB  # 1 bis 30

    @property
    def fall(self):
        return self.familie, self.groesse, self.spuren


@lru_cache(maxsize=1)
def lade():
    with np.load(DATEI) as d:
        return {k: d[k] for k in d.files}


def schluessel(teil, familie, n, spuren, art):
    return f"{teil}_{familie}_{n}_{'spuren' if spuren else 'q'}_{art}"


def punkte(n):
    """Die Messpunkte (Übungsschritte)."""
    return np.arange(1, C.PUNKTE + 1) * (C.SCHRITTE[n] // C.PUNKTE)


def kurven(familie, n, spuren, art):
    """(Messpunkte, Labyrinthe): Erfolg vom fernsten Feld, je Labyrinth Median über die Läufe."""
    return lade()[schluessel("kurve", familie, n, spuren, art)]


def erreicht_ab(kurve, schritte, schwelle=C.SCHWELLE):
    """Je Spalte die erste Schrittzahl, ab der der Wert die Schwelle erreicht und bis zum Ende hält; inf = nie."""
    gut = np.flip(np.minimum.accumulate(np.flip(np.asarray(kurve) >= schwelle - 1e-6, 0), 0), 0).astype(bool)
    return np.where(gut.any(0), np.asarray(schritte)[np.argmax(gut, 0)], np.inf)


@lru_cache(maxsize=None)
def ab_aller(familie, n, spuren, art):
    """30 Werte: ab wann in jedem Labyrinth."""
    return erreicht_ab(kurven(familie, n, spuren, art), punkte(n))


def median_ab(familie, n, spuren, art):
    return float(np.median(ab_aller(familie, n, spuren, art)))


def nie_anzahl(familie, n, spuren, art):
    return int(np.isinf(ab_aller(familie, n, spuren, art)).sum())


def beste_zufallsart(familie, n, spuren):
    """Von den beiden Zufallsarten die mit dem früheren Median (dann weniger Labyrinthe ohne Ankunft)."""
    return min(ZUFALLSARTEN, key=lambda a: (median_ab(familie, n, spuren, a), nie_anzahl(familie, n, spuren, a)))


def vergleich(familie, n, spuren, a, b):
    """In wie vielen Labyrinthen ist a früher, gleich, später als b?"""
    x, y = ab_aller(familie, n, spuren, a), ab_aller(familie, n, spuren, b)
    return int((x < y).sum()), int((x == y).sum()), int((x > y).sum())


def typisches_labyrinth(familie, n, spuren):
    """Das Labyrinth (ab 1), dessen Werte für 'weg', 'zufall' und 'zufall1' dem Median der 30 am nächsten liegen; „nie“
    zählt wie ein Messpunkt nach dem Ende."""
    nie = C.SCHRITTE[n] + C.SCHRITTE[n] // C.PUNKTE
    abstand = np.zeros(ANZAHL)
    for art in ("weg", *ZUFALLSARTEN):
        x = np.where(np.isinf(ab_aller(familie, n, spuren, art)), nie, ab_aller(familie, n, spuren, art))
        m = np.median(x)
        abstand += np.abs(x - m) / m
    return int(np.argmin(abstand)) + 1


@dataclass(frozen=True)
class Fall:
    settings: Settings
    schritte: np.ndarray
    kurven: dict     # art -> (Messpunkte,) im gewählten Labyrinth
    ab: dict         # art -> Schritte im gewählten Labyrinth (inf = nie)


def fall(settings):
    f, n, sp = settings.fall
    i = settings.lab - 1
    k = {a: kurven(f, n, sp, a)[:, i] for a in C.ARTEN}
    return Fall(settings, punkte(n), k, {a: float(ab_aller(f, n, sp, a)[i]) for a in C.ARTEN})


def tausend(x):
    return f"{int(x):,}".replace(",", ".")


def schritte_text(x):
    return "nie" if np.isinf(x) else tausend(x)


def zahl(x, stellen=1):
    return f"{x:.{stellen}f}".replace(".", ",")


def verdict_fall(ab_weg, ab_zufall, name_zufall, ende):
    """(Art, Text) für das gezeigte Labyrinth: 'zuerst nah' gegen die bessere der beiden Zufallsarten."""
    if np.isinf(ab_weg) and np.isinf(ab_zufall):
        return "warning", f"In diesem Labyrinth kommt bis {tausend(ende)} Übungsschritte keine der beiden Arten an."
    if ab_weg < ab_zufall:
        rest = (f"erst nach {tausend(ab_zufall)}" if np.isfinite(ab_zufall) else f"bis {tausend(ende)} Schritte gar nicht")
        return "success", (f"In diesem Labyrinth kommt „zuerst nah“ nach **{tausend(ab_weg)}** Übungsschritten an, die bessere "
                           f"Zufallsart („{name_zufall}“) {rest}.")
    if ab_weg == ab_zufall:
        return "info", f"In diesem Labyrinth sind „zuerst nah“ und „{name_zufall}“ gleichauf: beide nach {tausend(ab_weg)} Übungsschritten."
    rest = (f"erst nach {tausend(ab_weg)}" if np.isfinite(ab_weg) else f"bis {tausend(ende)} Schritte gar nicht")
    return "warning", (f"In diesem Labyrinth ist Zufall früher: „{name_zufall}“ nach {tausend(ab_zufall)} Übungsschritten, "
                       f"„zuerst nah“ {rest}.")


def urteil(f: Fall):
    art = beste_zufallsart(*f.settings.fall)
    return verdict_fall(f.ab["weg"], f.ab[art], C.ART_NAME[art], C.SCHRITTE[f.settings.groesse])


@lru_cache(maxsize=None)
def labyrinth_objekt(familie, n, lab):
    return labyrinth(familie, lab - 1, n)


def karte(familie, n, spuren, art, lab, k):
    """Erfolg je Feld (0 bis 1) am Messpunkt k in diesem Labyrinth."""
    L = labyrinth_objekt(familie, n, lab)
    return lade()[schluessel("karte", familie, n, spuren, art)][k, lab - 1, : L["S"]].astype(float) / 255


def startband(familie, n, spuren, lab, k):
    """Die Felder, aus denen 'zuerst nah' am Messpunkt k startet (wie im Kern: die b nächsten bis zum Rand r)."""
    L = labyrinth_objekt(familie, n, lab)
    weg = np.where(np.arange(L["S"]) == L["ziel"], np.inf, L["weg"].astype(float))
    rang = np.argsort(weg, kind="stable")[: L["S"] - 1]
    r = int(lade()[schluessel("rand", familie, n, spuren, "weg")][k, lab - 1])
    b = max(4, (L["S"] - 1) // 10)
    return rang[r - b : r]


def variante_ab(name, familie, art):
    """Gegenproben bei 13 x 13 ohne Spuren: (Median „ab“, Labyrinthe ohne Ankunft)."""
    ab = erreicht_ab(lade()[f"variante_{familie}_{name}_{art}"], punkte(13))
    return float(np.median(ab)), int(np.isinf(ab).sum())


def mittel_text(median, nie):
    """„7.000“, „28.000 (2)“ oder „nie (30)“: Median der 30 Labyrinthe, in Klammern die ohne Ankunft."""
    return schritte_text(median) + (f" ({nie})" if nie else "")
