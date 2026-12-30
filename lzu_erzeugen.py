"""Rechnet daten/lzu_daten.npz aus: die Lernkurven (30 Labyrinthe je Fall, je 10 Läufe, je Labyrinth der Median) und die
Karten (ein Lauf je Labyrinth, Erfolg von jedem Feld an jedem Messpunkt).

Aufruf: python lzu_erzeugen.py [--prozesse 4]   (einige Prozessstunden; die Kurven dauern am längsten)"""

import argparse
from multiprocessing import Pool
from pathlib import Path

import numpy as np

import lzu_constants as C
from lzu_kern import lernen, labyrinth

DATEI = Path(__file__).resolve().parent / "daten" / "lzu_daten.npz"
_REGEL_NR = {"fern": 0, "zufall": 1, "weg": 2, "luft": 3}
ANZAHL = len(C.LABYRINTHE)


def seed_kurve(familie, n, spuren, art):
    """Zufalls-Seed eines Falls. Die Zahlen sind die der Messung vor dem Bau, damit sie bitgleich nachrechenbar bleibt."""
    regel, H = C.ART_REGEL[art]
    if art == "zufall1":
        return 11_000_000 + 1000 * n + 100 * (familie == "quer") + 10 * int(spuren) + H
    return 7_000_000 + 1000 * n + 100 * (familie == "quer") + _REGEL_NR[regel] + int(10 * C.LAM_SPUREN * spuren)


def labyrinthe(familie, n):
    return [labyrinth(familie, i, n) for i in range(ANZAHL)]


def kurve(familie, n, spuren, art):
    """(Messpunkte, Labyrinthe): je Labyrinth der Median über die Läufe."""
    regel, H = C.ART_REGEL[art]
    lab = np.repeat(np.arange(ANZAHL), C.LAEUFE)
    R = lernen(labyrinthe(familie, n), lab, regel, seed=seed_kurve(familie, n, spuren, art), T=C.SCHRITTE[n], H=H,
               lam=C.LAM_SPUREN if spuren else 0.0, punkte=C.PUNKTE)
    return np.stack([np.median(R["fern"][:, lab == i], 1) for i in range(ANZAHL)], 1)


def karte(familie, n, spuren, art):
    """Ein Lauf je Labyrinth: Erfolg von jedem Feld (0 bis 255) und bei 'weg' der äußere Rand des Start-Bands."""
    regel, H = C.ART_REGEL[art]
    Ls = labyrinthe(familie, n)
    S = max(L["S"] for L in Ls)
    werte = np.zeros((C.PUNKTE, ANZAHL, S), np.uint8)
    rand = np.zeros((C.PUNKTE, ANZAHL), np.int16)

    def merken(k, v, radius, rmax, breite):
        werte[k] = np.round(v * 255).astype(np.uint8)
        rand[k] = radius

    lernen(Ls, np.arange(ANZAHL), regel, seed=seed_kurve(familie, n, spuren, art) + 500_000, T=C.SCHRITTE[n], H=H,
           lam=C.LAM_SPUREN if spuren else 0.0, punkte=C.PUNKTE, beobachter=merken)
    return werte, rand


def variante(name, familie, art):
    """Wie `kurve` für 13 x 13 ohne Spuren, mit geändertem Lerner (C.VARIANTEN)."""
    regel, H = C.ART_REGEL[art]
    lab = np.repeat(np.arange(ANZAHL), C.LAEUFE)
    seed = 23_000_000 + 1000 * list(C.VARIANTEN).index(name) + 100 * (familie == "quer") + _REGEL_NR[regel]
    R = lernen(labyrinthe(familie, 13), lab, regel, seed=seed, T=C.SCHRITTE[13], H=H, punkte=C.PUNKTE, **C.VARIANTEN[name])
    return np.stack([np.median(R["fern"][:, lab == i], 1) for i in range(ANZAHL)], 1)


def schluessel(teil, familie, n, spuren, art):
    return f"{teil}_{familie}_{n}_{'spuren' if spuren else 'q'}_{art}"


def auftraege():
    faelle = [(f, n, sp) for f in C.FAMILIEN for n in C.GROESSEN for sp in (False, True)]
    extra = [("variante", f, v, a) for v in C.VARIANTEN for f in C.FAMILIEN for a in C.VARIANTEN_ARTEN[v]]
    return ([("kurve", *f, a) for f in faelle for a in C.ARTEN] + [("karte", *f, a) for f in faelle for a in C.KARTEN_ARTEN]
            + extra)


def name_von(auftrag):
    if auftrag[0] == "variante":
        return "_".join(auftrag)
    return schluessel(*auftrag)


def _rechne(auftrag):
    if auftrag[0] == "variante":
        _, familie, v, art = auftrag
        return auftrag, {name_von(auftrag): variante(v, familie, art).astype(np.float32)}
    teil, familie, n, spuren, art = auftrag
    if teil == "kurve":
        return auftrag, {schluessel("kurve", familie, n, spuren, art): kurve(familie, n, spuren, art).astype(np.float32)}
    werte, rand = karte(familie, n, spuren, art)
    return auftrag, {schluessel("karte", familie, n, spuren, art): werte, schluessel("rand", familie, n, spuren, art): rand}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--prozesse", type=int, default=4)
    args = p.parse_args()
    daten = dict(np.load(DATEI)) if DATEI.exists() else {}
    offen = [a for a in auftraege() if name_von(a) not in daten]
    print(f"{len(offen)} von {len(auftraege())} Aufträgen offen", flush=True)
    DATEI.parent.mkdir(exist_ok=True)
    with Pool(args.prozesse) as pool:
        for i, (auftrag, teile) in enumerate(pool.imap_unordered(_rechne, offen), 1):
            daten.update(teile)
            np.savez_compressed(DATEI, **daten)
            print(i, *auftrag, flush=True)
    print("FERTIG")


if __name__ == "__main__":
    main()
