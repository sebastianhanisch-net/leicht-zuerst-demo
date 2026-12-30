"""Kern der Demo: SplitMix64, Gitter-Labyrinth, tabellarisches Q-Learning mit wählbarer Startfeld-Regel (viele Läufe
gleichzeitig) und exakte Auswertung der gierigen Politik. Nur numpy.

Die Startfeld-Regeln sind der einzige Unterschied zwischen den verglichenen Arten zu üben:
'weg' / 'luft'  Band um einen Radius, der nach Erfolgen nach außen rückt; Nähe als kürzester Weg bzw. Luftlinie
'zufall'        gleichverteilt über alle Felder außer dem Ziel
'fern'          immer das Feld mit dem längsten Weg zum Ziel"""

import numpy as np

_GAMMA, _M1, _M2 = 0x9E3779B97F4A7C15, 0xBF58476D1CE4E5B9, 0x94D049BB133111EB
_MASK = (1 << 64) - 1
ZUEGE = ((-1, 0), (0, 1), (1, 0), (0, -1))  # hoch, rechts, runter, links
REGELN = ("weg", "zufall", "luft", "fern")
SPUREN = 30          # Spuren reichen über die letzten 30 Schritte
FENSTER, NOETIG = 10, 8   # nach je 10 Fahrten rückt das Band vor, wenn mindestens 8 angekommen sind


class Strom:
    """Die Gleichverteilten von SplitMix64(seed), blockweise und in fester Reihenfolge."""

    def __init__(self, seed):
        self.seed, self.zaehler = seed & _MASK, 0

    def u(self, n):
        k = np.arange(self.zaehler + 1, self.zaehler + n + 1, dtype=np.uint64)
        self.zaehler += n
        with np.errstate(over="ignore"):
            z = np.uint64(self.seed) + k * np.uint64(_GAMMA)
            z = (z ^ (z >> np.uint64(30))) * np.uint64(_M1)
            z = (z ^ (z >> np.uint64(27))) * np.uint64(_M2)
            z = z ^ (z >> np.uint64(31))
        return (z >> np.uint64(11)).astype(np.float64) * (1.0 / (1 << 53))


def bfs(frei, ziel):
    """Kürzeste Weglänge von jedem freien Feld zum Ziel; -1 für Wände und unerreichbare Felder."""
    n = frei.shape[0]
    d = np.full(frei.shape, -1)
    d[ziel] = 0
    rand = [ziel]
    while rand:
        neu = []
        for r, c in rand:
            for dr, dc in ZUEGE:
                a, b = r + dr, c + dc
                if 0 <= a < n and 0 <= b < n and frei[a, b] and d[a, b] < 0:
                    d[a, b] = d[r, c] + 1
                    neu.append((a, b))
        rand = neu
    return d


def labyrinth(familie, nummer, n=13):
    """familie 'zufall': 25 % Wände. familie 'quer': drei Querwände mit je einer Lücke, gleichmäßig über die Höhe.
    Ziel links oben; `fern` ist das erreichbare Feld mit dem längsten kürzesten Weg."""
    s = Strom(1_000_003 * nummer + (17 if familie == "zufall" else 29))
    while True:
        frei = np.ones((n, n), bool)
        if familie == "zufall":
            frei = s.u(n * n).reshape(n, n) >= 0.25
        else:
            for reihe in ((n - 1) // 4, (n - 1) // 2, 3 * (n - 1) // 4):
                frei[reihe, :] = False
                frei[reihe, int(s.u(1)[0] * n)] = True
        ziel = (0, 0)
        frei[ziel] = True
        d = bfs(frei, ziel)
        if (d >= 0).sum() >= 0.6 * n * n and d.max() >= n + 4:
            break
    zellen = np.argwhere(d >= 0)
    nr = {(int(r), int(c)): i for i, (r, c) in enumerate(zellen)}
    S = len(zellen)
    folge = np.zeros((S, 4), np.int64)
    for i, (r, c) in enumerate(zellen):
        for a, (dr, dc) in enumerate(ZUEGE):
            folge[i, a] = nr.get((int(r) + dr, int(c) + dc), i)
    weg = np.array([d[r, c] for r, c in zellen])
    luft = np.sqrt((zellen ** 2).sum(1))
    return dict(n=n, S=S, frei=d >= 0, zellen=zellen, folge=folge, ziel=nr[ziel], weg=weg, luft=luft, fern=int(weg.argmax()))


def stapel(Ls):
    """Mehrere Labyrinthe auf gemeinsame Größe auffüllen; unbenutzte Zustände werden nie betreten."""
    S = max(L["S"] for L in Ls)
    folge = np.tile(np.arange(S)[None, :, None], (len(Ls), 1, 4))
    weg, luft = np.full((len(Ls), S), np.inf), np.full((len(Ls), S), np.inf)
    gueltig = np.zeros((len(Ls), S), bool)
    for i, L in enumerate(Ls):
        folge[i, : L["S"]] = L["folge"]
        weg[i, : L["S"]], luft[i, : L["S"]] = L["weg"], L["luft"]
        gueltig[i, : L["S"]] = True
        gueltig[i, L["ziel"]] = False
    return dict(S=S, folge=folge, weg=weg, luft=luft, gueltig=gueltig, ziel=np.array([L["ziel"] for L in Ls]),
                fern=np.array([L["fern"] for L in Ls]))


def erfolg(Q, B, lab, horizonte):
    """Exakte Wahrscheinlichkeit je Lauf und Startfeld, mit der gierigen Politik (Gleichstände gleichverteilt) das Ziel in
    höchstens `horizonte[lauf]` Schritten zu erreichen. Q: (M, S, 4)."""
    best = Q >= Q.max(2, keepdims=True)
    w = best / best.sum(2, keepdims=True)
    M, S = Q.shape[:2]
    idx = np.arange(M)
    ziel = B["ziel"][lab]
    nach = (idx[:, None, None] * S + B["folge"][lab]).reshape(M, S, 4)
    v = np.zeros((M, S))
    v[idx, ziel] = 1.0
    fertig = np.zeros((M, S))
    for k in range(1, int(horizonte.max()) + 1):
        v = (w * v.ravel()[nach]).sum(2)
        v[idx, ziel] = 1.0
        fertig[horizonte == k] = v[horizonte == k]
    return fertig


def lernen(Ls, lab, regel, seed, T, H=100, lam=0.0, alpha=0.5, gamma=0.95, eps=0.1, punkte=40, beobachter=None,
           q0=0.0, wieder=0, vor=None, noetig=NOETIG, teil=10):
    """Q-Learning, ein Lauf je Eintrag von `lab` (Nummer seines Labyrinths in `Ls`), alle gleichzeitig, jeder genau T
    Schritte. `regel` wählt nur das Startfeld jeder Fahrt, eine Fahrt endet am Ziel oder nach H Schritten.
    `lam` > 0: Watkins-Q(lambda) mit ersetzenden Spuren über die letzten SPUREN Schritte.
    Für die Gegenproben im Fachteil: `q0` Startwert aller Werte; `wieder` > 0 (nur ohne Spuren) lernt nach jedem Schritt
    so viele früher erlebte Züge, gleichverteilt gezogen, noch einmal. Startregel: `noetig` von 10 Fahrten müssen ankommen, dann
    rückt das Band (Breite: ein `teil`-tel der Felder) um `vor` Felder nach außen (Voreinstellung: halbe Breite + 1).

    Gibt an `punkte` Messpunkten je Lauf den Erfolg vom fernsten Feld zurück. `beobachter(k, v, radius, rmax, breite)` bekommt
    dort zusätzlich den Erfolg von jedem Feld (ohne den Zufallsstrom zu verbrauchen)."""
    s = Strom(seed)
    B = stapel(Ls)
    lab = np.asarray(lab)
    M, S = len(lab), B["S"]
    idx = np.arange(M)
    folge, ziel, fern = B["folge"][lab], B["ziel"][lab], B["fern"][lab]
    nah = B["luft"] if regel == "luft" else B["weg"]
    rang = np.argsort(np.where(B["gueltig"], nah, np.inf), axis=1, kind="stable")[lab]
    rmax = B["gueltig"].sum(1)[lab]
    breite = np.maximum(4, rmax // teil)
    schritt = breite // 2 + 1 if vor is None else np.full(M, vor)
    radius = breite.copy()
    treffer, fahrten = np.zeros(M, np.int64), np.zeros(M, np.int64)
    Q = np.full((M, S, 4), float(q0))
    Q[idx, ziel] = 0.0
    if wieder:
        alt_s, alt_a = np.zeros((M, T), np.int16), np.zeros((M, T), np.int8)
    if lam:
        sp_s, sp_a = np.zeros((M, SPUREN), np.int64), np.zeros((M, SPUREN), np.int64)
        sp_w = np.zeros((M, SPUREN))
    horizonte = (2 * B["weg"][np.arange(len(Ls)), B["fern"]]).astype(int)[lab]

    def start(sel):
        u = s.u(len(sel))
        if regel == "fern":
            return fern[sel]
        if regel == "zufall":
            return rang[sel, (u * rmax[sel]).astype(int)]
        r, br = radius[sel], breite[sel]
        return rang[sel, r - 1 - (u * br).astype(int)]

    zustand = start(idx)
    alter = np.zeros(M, np.int64)
    kurve, schritte = [], []
    for t in range(T):
        q = Q[idx, zustand]
        u = s.u(4 * M).reshape(4, M)
        gleich = q >= q.max(1, keepdims=True)
        k = (u[0] * gleich.sum(1)).astype(int)
        a = np.argmax(gleich.cumsum(1) > k[:, None], axis=1)
        a = np.where(u[1] < eps, (u[2] * 4).astype(int), a)
        nxt = folge[idx, zustand, a]
        am_ziel = nxt == ziel
        delta = np.where(am_ziel, 1.0, gamma * Q[idx, nxt].max(1)) - q[idx, a]
        if not lam:
            Q[idx, zustand, a] = q[idx, a] + alpha * delta
        else:
            sp_w[q[idx, a] < q.max(1)] = 0.0  # nach einem nicht-gierigen Zug reicht die Spur nicht weiter zurück
            sp_w *= gamma * lam
            sp_w[(sp_s == zustand[:, None]) & (sp_a == a[:, None])] = 0.0
            sp_s[:, t % SPUREN], sp_a[:, t % SPUREN], sp_w[:, t % SPUREN] = zustand, a, 1.0
            flach = (idx[:, None] * S + sp_s) * 4 + sp_a
            aktiv = sp_w > 0
            Q.ravel()[flach[aktiv]] += alpha * (delta[:, None] * sp_w)[aktiv]
        if wieder:
            alt_s[:, t], alt_a[:, t] = zustand, a
            for w in s.u(wieder * M).reshape(wieder, M):
                wann = (w * (t + 1)).astype(int)
                x, b = alt_s[idx, wann].astype(int), alt_a[idx, wann].astype(int)
                y = folge[idx, x, b]
                neu = np.where(y == ziel, 1.0, gamma * Q[idx, y].max(1))
                Q[idx, x, b] += alpha * (neu - Q[idx, x, b])
        alter += 1
        ende = am_ziel | (alter >= H)
        zustand = nxt
        if ende.any():
            sel = np.flatnonzero(ende)
            if lam:
                sp_w[sel] = 0.0
            if regel in ("weg", "luft"):
                fahrten[sel] += 1
                treffer[sel] += am_ziel[sel]
                voll = fahrten >= FENSTER
                hoch = voll & (treffer >= noetig)
                radius = np.where(hoch, np.minimum(radius + schritt, rmax), radius)
                treffer[voll] = 0
                fahrten[voll] = 0
            zustand = nxt.copy()
            zustand[sel] = start(sel)
            alter[sel] = 0
        if (t + 1) % (T // punkte) == 0:
            v = erfolg(Q, B, lab, horizonte)
            kurve.append(v[idx, fern])
            schritte.append(t + 1)
            if beobachter is not None:
                beobachter(len(schritte) - 1, v, radius.copy(), rmax, breite)
    return dict(schritte=np.array(schritte), fern=np.array(kurve))
