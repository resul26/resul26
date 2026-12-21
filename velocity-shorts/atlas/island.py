"""Individual outlying rocks for a floating map."""

import math

import numpy as np

from .pal import shade
from .props import water


def _keel(T, outline, depth, seed):
    import random as _r

    r = _r.Random(seed * 31 + 7)
    P = [np.array(T.P(u, v)) for u, v in outline]
    il = min(range(len(P)), key=lambda k: P[k][0])
    ir = max(range(len(P)), key=lambda k: P[k][0])
    n = len(P)
    # walk from the leftmost to the rightmost point both ways; keep the chain that passes underneath
    ch1 = [P[(il + k) % n] for k in range(((ir - il) % n) + 1)]
    ch2 = [P[(il - k) % n] for k in range(((il - ir) % n) + 1)]
    low = ch1 if np.mean([p[1] for p in ch1]) > np.mean([p[1] for p in ch2]) else ch2
    low = low[:: max(1, len(low) // 18)] + [low[-1]]
    x0, x1 = low[0][0], low[-1][0]
    UR = (150, 136, 126)
    hang = []
    for k, p in enumerate(low):
        f = (p[0] - x0) / (x1 - x0 + 1e-9)
        d = (
            depth
            * math.sin(math.pi * min(1.0, max(0.0, f))) ** 0.6
            * (r.uniform(0.7, 1.05) if k % 2 else r.uniform(0.45, 0.75))
        )
        hang.append(
            p
            + np.array(
                [r.uniform(-1, 1) if 0 < k < len(low) - 1 else 0.0, d if 0 < k < len(low) - 1 else 0.0]
            )
        )
    mid = len(low) // 2
    with T.at("start"), T.st("slab"):
        T._add([low + hang[::-1]], True, UR, 0.5, wob=0.2)
        T._add([low[mid:] + hang[mid:][::-1]], True, shade(UR, 0.85), 0.0, wob=0.2)
        T._add(
            [
                [low[k] + np.array([0, 1.5]), (low[k] + hang[k]) / 2 + np.array([r.uniform(-1.2, 1.2), 0])]
                for k in range(2, len(low) - 2, 2)
            ],
            False,
            None,
            0.26,
            shade(UR, 0.62),
            stage="detail",
        )
        T._add(
            [
                [hang[k], hang[k] + np.array([r.uniform(-1.5, 1.5), r.uniform(3, 7)])]
                for k in range(1, len(low) - 1, 3)
            ],
            False,
            None,
            0.26,
            (120, 92, 66),
            stage="detail",
        )


def island(T, cu, cv, ru, rv, c, seed, ink=0.5, sea=None, sea_grow=1.5, t_sea=0.2, keel=18.0):
    """Organic base for a satellite: a patch of ground (and, optionally, sea) floating free of the map,
    with a keel of rock and roots hanging beneath it."""
    T.foot = (cu, cv, ru * 1.05, rv * 1.05)
    outer = None
    with T.st("slab"):
        if sea is not None:
            T.blob(cu + sea[0], cv + sea[1], ru * sea_grow, rv * sea_grow, None, 0.0, seed=seed + 7, irr=0.16)
            reg = list(T._last_blob)
            T.shapes.pop()
            outer = reg
            water(
                T,
                reg,
                src=(cu, cv),
                marks=int(26 * ru * sea_grow),
                t0=t_sea,
                dur=0.4,
                shore=0.42,
                stage="slab",
            )
        T.blob(cu, cv, ru, rv, c, ink, seed=seed, irr=0.2)
    ground = list(T._last_blob)
    if keel:
        _keel(T, outer or ground, keel, seed)
    return ground
