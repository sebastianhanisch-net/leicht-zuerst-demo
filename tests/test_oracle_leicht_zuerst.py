"""Zweiter Rechenweg: der Lernkern (viele Läufe gleichzeitig, numpy) gegen eine schlichte Fassung mit einem Lauf, Listen
und eigener Bewertung. Beide ziehen dieselben Zufallszahlen in derselben Reihenfolge; Labyrinth und Strom sind gemeinsam."""

import numpy as np
import pytest

from lzu_kern import Strom, labyrinth, lernen

T = 12_000


def bewertet(Q, L, horizont):
    folge, ziel, S = L["folge"].tolist(), L["ziel"], L["S"]
    wahl = []
    for z in range(S):
        hoch = max(Q[z])
        wahl.append([folge[z][a] for a in range(4) if Q[z][a] >= hoch])
    v = [1.0 if z == ziel else 0.0 for z in range(S)]
    for _ in range(horizont):
        v = [1.0 if z == ziel else sum(v[n] for n in wahl[z]) / len(wahl[z]) for z in range(S)]
    return v


def schlicht(L, regel, seed, lam=0.0, H=100, q0=0.0, punkte=6):
    s = Strom(seed)
    folge, ziel, S, fern = L["folge"].tolist(), L["ziel"], L["S"], L["fern"]
    nah = L["luft"] if regel == "luft" else L["weg"]
    rang = sorted((z for z in range(S) if z != ziel), key=lambda z: nah[z])
    breite = max(4, len(rang) // 10)
    radius, fahrten, treffer = breite, 0, 0
    Q = [[q0] * 4 for _ in range(S)]
    Q[ziel] = [0.0] * 4
    spur = [(0, 0, 0.0)] * 30

    def start():
        u = float(s.u(1)[0])
        if regel == "fern":
            return fern
        if regel == "zufall":
            return rang[int(u * len(rang))]
        return rang[radius - 1 - int(u * breite)]

    z, alter, kurve = start(), 0, []
    horizont = 2 * int(L["weg"][fern])
    for t in range(T):
        u_gleich, u_eps, u_zug, _ = (float(x) for x in s.u(4))
        q = list(Q[z])
        beste = [a for a in range(4) if q[a] >= max(q)]
        a = beste[int(u_gleich * len(beste))]
        if u_eps < 0.1:
            a = int(u_zug * 4)
        n = folge[z][a]
        delta = (1.0 if n == ziel else 0.95 * max(Q[n])) - q[a]
        if not lam:
            Q[z][a] = q[a] + 0.5 * delta
        else:
            if q[a] < max(q):
                spur = [(x, y, 0.0) for x, y, _ in spur]
            spur = [(x, y, 0.0 if (x, y) == (z, a) else w * (0.95 * lam)) for x, y, w in spur]
            spur[t % 30] = (z, a, 1.0)
            for x, y, w in spur:
                if w > 0:
                    Q[x][y] += 0.5 * (delta * w)
        alter += 1
        am_ziel = n == ziel
        z = n
        if am_ziel or alter >= H:
            spur = [(x, y, 0.0) for x, y, _ in spur]
            if regel in ("weg", "luft"):
                fahrten += 1
                treffer += am_ziel
                if fahrten >= 10:
                    if treffer >= 8:
                        radius = min(radius + breite // 2 + 1, len(rang))
                    fahrten = treffer = 0
            z, alter = start(), 0
        if (t + 1) % (T // punkte) == 0:
            kurve.append(bewertet(Q, L, horizont)[fern])
    return np.array(kurve)


@pytest.mark.parametrize("familie", ["quer", "zufall"])
@pytest.mark.parametrize("regel,H", [("weg", 100), ("luft", 100), ("zufall", 100), ("zufall", 1), ("fern", 100)])
@pytest.mark.parametrize("lam", [0.0, 0.9])
def test_kern_gleich_schlichter_fassung(familie, regel, H, lam):
    L = labyrinth(familie, 1, 13)
    a = schlicht(L, regel, seed=9_000_001, lam=lam, H=H)
    b = lernen([L], [0], regel, seed=9_000_001, T=T, H=H, lam=lam, punkte=6)["fern"][:, 0]
    assert np.abs(a - b).max() < 1e-9


def test_optimistische_startwerte_wie_schlicht():
    L = labyrinth("quer", 0, 13)
    a = schlicht(L, "weg", seed=5, q0=1.0)
    b = lernen([L], [0], "weg", seed=5, T=T, q0=1.0, punkte=6)["fern"][:, 0]
    assert np.abs(a - b).max() < 1e-9


@pytest.mark.parametrize("familie", ["quer", "zufall"])
def test_exakte_bewertung_gegen_simulation(familie):
    """Die exakte Erfolgswahrscheinlichkeit gegen 4.000 simulierte Fahrten mit derselben gierigen Politik."""
    L = labyrinth(familie, 2, 13)
    zufall = np.random.default_rng(3)
    Q = zufall.integers(0, 3, (L["S"], 4)).tolist()
    for z in range(L["S"]):  # zum Ziel hin verbessern, damit die Wahrscheinlichkeit nicht fast null ist
        naechste = min(range(4), key=lambda a: L["weg"][L["folge"][z, a]])
        if zufall.random() < 0.8:
            Q[z][naechste] = 5
    horizont = 2 * int(L["weg"][L["fern"]])
    exakt = bewertet(Q, L, horizont)[L["fern"]]
    ankunft = 0
    for _ in range(4000):
        z = L["fern"]
        for _ in range(horizont):
            beste = [a for a in range(4) if Q[z][a] >= max(Q[z])]
            z = int(L["folge"][z, beste[zufall.integers(len(beste))]])
            if z == L["ziel"]:
                ankunft += 1
                break
    assert abs(ankunft / 4000 - exakt) < 0.03
