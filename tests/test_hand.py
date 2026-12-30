"""Das Beispiel „Rechnen von Hand“: ein Gang aus n Feldern, Ziel links, rechts eine Wand. Formeln und Simulation."""

import random

import pytest


def laeufe_im_gang(n, plan, spuren=None, grenze=None, laeufe=1500, seed=1):
    """Mittlere Schritte, bis in jedem Feld „links“ vorn liegt, und Anteil, der das nach einer Fahrt schafft.
    `spuren`: Länge der Spur (None = keine), `grenze`: Höchstlänge einer Fahrt."""
    zufall = random.Random(seed)
    schritte, nach_einer = 0, 0
    for _ in range(laeufe):
        q = [[0.0, 0.0] for _ in range(n + 1)]
        fahrt = 0
        while not all(q[x][0] > q[x][1] for x in range(1, n + 1)):
            x = min(fahrt + 1, n) if plan == "nah" else n
            spur, gegangen = [], 0
            while x and (grenze is None or gegangen < grenze):
                links, rechts = q[x]
                a = 0 if links > rechts else 1 if rechts > links else zufall.randrange(2)
                neu = x - 1 if a == 0 else min(x + 1, n)
                delta = (1.0 if neu == 0 else 0.95 * max(q[neu])) - q[x][a]
                if spuren is None:
                    q[x][a] += delta
                else:
                    spur = [(y, b, w * 0.95, alter + 1) for y, b, w, alter in spur if (y, b) != (x, a) and alter + 1 < spuren]
                    spur.append((x, a, 1.0, 0))
                    if delta:
                        for y, b, w, _ in spur:
                            q[y][b] += delta * w
                x, gegangen, schritte = neu, gegangen + 1, schritte + 1
            fahrt += 1
        nach_einer += fahrt == 1
    return schritte / laeufe, nach_einer / laeufe


@pytest.mark.parametrize("n,nah,hinten", [(5, 40, 80), (20, 610, 3270)])
def test_formeln(n, nah, hinten):
    assert nah == n * (n + 1) + n * (n - 1) // 2
    assert hinten == n * (n + 1) * (n + 2) // 3 + n * (n - 1) // 2
    assert laeufe_im_gang(n, "nah")[0] == pytest.approx(nah, rel=0.05)
    assert laeufe_im_gang(n, "hinten")[0] == pytest.approx(hinten, rel=0.05)


def test_werte_der_tabelle():
    assert [round(0.95 ** k, 2) for k in range(5)] == [1.0, 0.95, 0.9, 0.86, 0.81]


def test_mit_den_spuren_der_app():
    """Spur über 30 Schritte, Fahrtgrenze 100: bei 5 Feldern reicht fast immer eine Fahrt (rund 30 Schritte), bei 20 nicht."""
    schritte, eine = laeufe_im_gang(5, "hinten", spuren=30, grenze=100)
    assert eine > 0.95 and schritte == pytest.approx(30, rel=0.07)
    schritte, eine = laeufe_im_gang(20, "hinten", spuren=30, grenze=100, laeufe=600)
    assert eine < 0.05 and 1200 < schritte < 1500


def test_die_fahrtgrenze_macht_den_groesseren_teil_aus():
    ohne_spur, _ = laeufe_im_gang(20, "hinten", grenze=100, laeufe=1500)
    mit_spur, _ = laeufe_im_gang(20, "hinten", spuren=30, grenze=100, laeufe=1500)
    assert ohne_spur == pytest.approx(5900, rel=0.05) and mit_spur == pytest.approx(1350, rel=0.05)
