"""Sun, shreds of cloud and articulated paper cranes around a map."""

import math

import numpy as np

from . import props as pr
from .pal import ACCENT, ACCENT_L, MARBLE, MARBLE_D, SNOW, vivid

TAU = 2 * math.pi
SUN = (252.0, -150.0, 54.0)


def to_ij(x, y):
    """map px centre -> the (i, j) a small tile needs so that its middle sits there"""
    X = (x / 100.0 + y / 50.0) / 2.0
    Y = (y / 50.0 - x / 100.0) / 2.0
    return (X - 0.5) / 1.1, (Y - 0.5) / 1.1


def to_uv(x, y):
    return (x / 100.0 + y / 50.0) / 2.0, (y / 50.0 - x / 100.0) / 2.0


# ------------------------------------------------------------------ sun ----
def sky_lo(T):
    x, y, r = SUN
    C = np.array([x, y])
    disc = [(r * math.cos(q), r * math.sin(q)) for q in np.linspace(0, TAU, 56)[:-1]]
    with T.st("flora"):
        with T.grp("grow", t0=0.15, dur=0.9, pivot=C, stage="flora"):
            T.poly2(C, disc, (255, 244, 214), 0.5, wob=0.25)
            T.poly2(C, [(0.82 * a, 0.82 * b) for a, b in disc], (255, 236, 190), 0, wob=0.2)
            T.poly2(C, [(0.6 * a, 0.6 * b) for a, b in disc], (255, 226, 166), 0, wob=0.2)
    AL = vivid(ACCENT_L)

    def rays(c, tau, t, a, R):
        g = (tau - 0.5) / 0.6
        if g <= 0:
            return
        g = min(1.0, g)
        R.ps.setStrokeWidth(0.5)
        for k in range(28):
            ang = k * TAU / 28 + t * 0.045
            L = (5.0 if k % 2 else 9.0) * g * (0.85 + 0.15 * math.sin(t * 1.3 + k))
            r0 = r + 3.5
            R.ps.setColor(skia_argb(AL, a * g))
            c.drawLine(
                float(x + r0 * math.cos(ang)),
                float(y + r0 * math.sin(ang)),
                float(x + (r0 + L) * math.cos(ang)),
                float(y + (r0 + L) * math.sin(ang)),
                R.ps,
            )

    T.custom(rays, [C + np.array([-r - 16, -r - 16]), C + np.array([r + 16, r + 16])], stage="flora")
    # birds crossing the disc
    u_, v_ = to_uv(x - 8, y - 6)
    for k in range(5):
        pr.bird(T, u_, v_, 0, 0.9, c=(120, 96, 80), orbit=(30, 10), speed=0.5, ph=1.0 - k * 0.22, t0=0.9)


def skia_argb(c, a):
    import skia

    return skia.ColorSetARGB(int(max(0.0, min(1.0, a)) * 255), int(c[0]), int(c[1]), int(c[2]))


# ------------------------------------------------- clouds between the tiles ----
def big_cloud(T, x, y, s=1.0, t0=None, drift=22.0, speed=0.35):
    C = np.array([x, y])
    r = T.rng
    puffs = [
        (-13, 1.5, 5.0),
        (-7, -2.2, 6.8),
        (1, -3.6, 8.0),
        (9, -1.6, 6.4),
        (15, 1.4, 4.6),
        (2, 2.0, 7.0),
        (-5, 2.4, 6.0),
        (-19, 2.8, 3.2),
    ]
    ph = r.uniform(0, 6.28)

    def mo(t, age, ph_):
        return (drift * math.sin(t * 0.21 * speed + ph), 1.4 * math.sin(t * 0.5 + ph * 2))

    mo.reach = drift + 30
    edge = (150, 172, 200)
    with T.st("sky"):
        with T.grp(
            "condense", t0=t0, dur=0.6, pivot=C, off=(r.uniform(-20, 20), -10), motion=mo, stage="sky"
        ):
            for px, py, rr in puffs:
                T.ell2(
                    C + np.array([px, py]) * s,
                    rr * s,
                    rr * 0.8 * s,
                    fill=None,
                    ink=0.8,
                    inkc=edge,
                    n=16,
                    wob=0,
                )
            for px, py, rr in puffs:
                T.ell2(C + np.array([px, py]) * s, rr * s, rr * 0.8 * s, fill=SNOW, ink=0, n=16, wob=0)
            T.lines2(
                C,
                [[(-9 * s, 3.0 * s), (-2 * s, 3.6 * s)], [(3 * s, 2.6 * s), (10 * s, 3.0 * s)]],
                0.3,
                edge,
                wob=0,
            )


def paper_crane(T, x, y, s=1.0, t0=0.4, flip=False, orbit=(16.0, 6.0)):
    """an origami crane, as big as a house, gliding in slow circles"""
    C = np.array([x, y])
    f = -1.0 if flip else 1.0
    r = T.rng
    ph = r.uniform(0, 6.28)

    def P_(pts):
        return [(a * s * f, b * s) for a, b in pts]

    def body(t, age, ph_):
        return (
            orbit[0] * math.sin(t * 0.19 + ph),
            orbit[1] * math.sin(t * 0.38 + ph),
            4.0 * f * math.sin(t * 0.38 + ph + 0.8),
            1.0,
            1.0,
        )

    body.reach = 40

    def wing(t, age, ph_):
        b = body(t, age, ph_)
        return (b[0], b[1], b[2], 1.0, 0.72 + 0.34 * math.sin(t * 1.9 + ph))

    wing.reach = 40
    fold = (196, 204, 220)
    with T.st("sky"):
        with T.grp("drift", t0=t0, dur=1.2, pivot=C, off=(60 * f, -20), motion=wing, stage="sky"):
            T.poly2(C, P_([(-1, 0), (-7, -11), (2, -3)]), MARBLE_D, 0.4, wob=0)  # far wing
        with T.grp("drift", t0=t0, dur=1.2, pivot=C, off=(60 * f, -20), motion=body, stage="sky"):
            T.poly2(
                C,
                P_([(-12, -3), (-3, 0), (4, 0), (13, -6), (10.4, -4.4), (5, 3), (-4, 3)]),
                MARBLE,
                0.42,
                wob=0,
            )  # tail - body - neck
            T.poly2(C, P_([(13, -6), (16.5, -4.6), (10.4, -4.4)]), ACCENT, 0.36, wob=0)  # beak
            T.lines2(
                C, [P_([(-3, 0), (-4, 3)]), P_([(4, 0), (5, 3)]), P_([(-3, 0), (5, 3)])], 0.24, fold, wob=0
            )
        with T.grp("drift", t0=t0, dur=1.2, pivot=C, off=(60 * f, -20), motion=wing, stage="sky"):
            T.poly2(C, P_([(-3, 0.5), (3, -13), (5, 0.5)]), MARBLE, 0.42, wob=0)  # near wing
            T.line2(C, P_([(1, 0.5), (3, -13)]), 0.24, fold, wob=0)
