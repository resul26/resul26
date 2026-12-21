"""Branch growth, divided roots and clusters which can also age through seasons."""

from functools import lru_cache
from math import cos, sin, sqrt, tau
from random import Random

import skia

from .ease import clamp
from .folio import (
    BARK,
    BLUSH,
    GREEN,
    INK,
    LEAF,
    LEMON,
    MILK,
    NAVY,
    PINE,
    PINK,
    RED,
    ROSE,
    SAND,
    SLATE,
    WHITE,
    Desk,
)
from .gesture import S, blend, lerp, polar, sample_path, strip


@lru_cache(maxsize=96)
def branch_line(points):
    count = 8 * (len(points) - 1)
    knots = [(j, *pt) for j, pt in enumerate(points)]
    return tuple(sample_path(i / 8, knots) for i in range(count + 1))


def branch(p, knots, r0, r1, progress, col=BARK, ink=1.8, grooves=0):
    """Grow by extending a tapered contour. Do not shrink the base of a branch."""
    k = clamp(progress)
    if k < 0.002:
        return
    pts = branch_line(tuple(knots))
    n = len(pts) - 1
    i = min(n - 1, int(k * n))
    pts = list(pts[: i + 1]) + [blend(pts[i], pts[i + 1], k * n - i)]
    widths = [lerp(r0, r1, (j / n) ** 0.75) for j in range(i + 1)] + [r1 * k]
    for j in range(len(pts) - 1):
        widths[j] *= S(k * n - j, 0, min(3, n * r0 / 80))
    q = strip(pts, widths)
    p.poly(q, col, ink)
    if grooves and i >= 3:
        with p.clip(q):
            for j in range(grooves):
                f = j / float(grooves)
                lines = [
                    blend(b, a, clamp(f + 0.04 * sin(h * 1.7 + j)))
                    for h, (a, b) in enumerate(zip(q, reversed(q)))
                    if h < len(pts)
                ]
                p.line(
                    lines,
                    max(0.82, widths[0] * 0.057),
                    SAND if j % 3 else INK,
                    0.64,
                    u=0.92 - 0.1 * sin(j),
                    v=0.12 + 0.1 * sin(j * 3),
                )
    return pts[-1]


def rosette(p, x, y, r, color=PINK, petals=5, stamen=True):
    with p.at(x, y):
        for i in range(petals):
            with p.at(rot=360 * i / petals):
                p.poly(
                    [
                        (0, 0),
                        (-0.63 * r, -0.5 * r, -0.39 * r, -1.16 * r, 0, -0.85 * r),
                        (0.4 * r, -1.14 * r, 0.65 * r, -0.43 * r, 0, 0),
                    ],
                    color,
                    0.065 * r,
                    ROSE,
                )
        p.dot(0, 0, r * 0.26, LEMON)
        if stamen:
            for i in range(7):
                a = tau * i / 7
                p.dot(0.217 * r * cos(a), 0.217 * r * sin(a), 0.052 * r, RED)


def leaf(p, x, y, r, angle, col=LEAF):
    with p.at(x, y, angle, r):
        p.poly([(0, 0), (0.4, -0.43, 0.83, -0.29, 1, 0), (0.62, 0.4, 0.14, 0.22, 0, 0)], col, 0.047)
        p.line([(0, 0), (0.5, 0.017, 0.83, -0.01)], 0.043, SAND)


def petal(p, x, y, s, angle, roll=0, color=PINK):
    with p.at(x, y, angle, s, s * (0.18 + 0.82 * abs(cos(roll)))):
        p.poly([(-9, 0), (-5, -6, 7, -7, 9, -2), (6, 0), (9, 2), (4, 8, -4, 6, -9, 0)], color, 0.82, ROSE)
        if s > 1:
            p.line([(-6, 0), (3, -1)], 1.12, WHITE)


def tuft(p, x, y, r, seed, fill, edge=INK, n=15):
    g = Random(seed)

    def F(k, amp=1):
        return x + amp * r * cos(k), y + 0.71 * amp * r * sin(k)

    points = [F(0)]
    for j in range(n):
        a = tau * (j + 0.5) / n
        points.append(
            (*F(a, g.uniform(1.09, 1.29)), *F(tau * (j + 1) / n, 1 if j == n - 1 else g.uniform(0.89, 1.03)))
        )
    return p.poly(points, fill, 1.61, edge)


def canopy(p, x, y, r, seed, base=PINK, shade=ROSE, flowers=1, cover=0, ripe=0):
    """Cache settled branches as vector commands. Blossoms and fruit grow independently."""
    if r <= 0:
        return
    if p.alpha == 1 and all(v in (0, 1) for v in (flowers, ripe, cover)):
        tree = _settled(r, seed, tuple(base), tuple(shade), flowers, cover, ripe)
        with p.at(x, y):
            p.c.drawPicture(tree)
    else:
        _paint(p, x, y, r, seed, base, shade, flowers, cover, ripe)


@lru_cache(maxsize=384)
def _settled(r, seed, base, shade, flowers, cover, ripe):
    rec = skia.PictureRecorder()
    extent = 2 * r + 36
    canvas = rec.beginRecording(skia.Rect.MakeLTRB(-extent, -extent, extent, extent))
    _paint(Desk(canvas, 0), 0, 0, r, seed, base, shade, flowers, cover, ripe)
    return rec.finishRecordingAsPicture()


def _paint(p, x, y, r, seed, base, shade, flowers, cover, ripe):
    g = Random(seed * 127)
    tuft(p, x, y + 7, r * 0.99, seed, shade)
    tuft(p, x, y, r, seed, base)
    for j in range(17):
        k = g.random()
        u, v = polar(0, 0, r * sqrt(g.random()) * 0.91, g.random() * tau)
        v *= 0.67
        q = g.uniform(1.6, 3.7)
        colour = g.choice([BLUSH, WHITE, MILK]) if j < 4 else WHITE
        flower = S(flowers, k * 0.63, k * 0.63 + 0.37) if j < 4 else 0
        fruit = S(ripe, k * 0.68, k * 0.68 + 0.32) * (1 - flower) if j < 5 else 0
        if flower:
            rosette(p, x + u, y + v, (5 + 0.066 * r) * flower, colour, 5, False)
        if fruit:
            p.circle(x + u, y + v, 6 * fruit, RED, 1.1 * fruit)
            p.dot(x + u - fruit, y + v - 2 * fruit, 1.5 * fruit, LEMON)
        if flower + fruit < 1:
            p.line(
                [(x + u - q, y + v), (x + u, y + v - 2 * q, x + u + 2 * q, y + v - q * 0.61)],
                q * 0.84,
                WHITE if j % 3 else shade,
                0.63 * (1 - flower - fruit),
            )
    if cover:
        with p.at(x, y - r * 0.34, s=1, sy=cover):
            tuft(p, 0, 0, r * 0.89, seed, WHITE, SLATE)


def fir(p, x, y, h, snow=0, growth=1):
    if growth <= 0.005:
        return
    with p.at(x, y, s=h * growth / 100):
        p.rect(-4, -23, 8, 23, BARK, 1.5)
        for i in range(3):
            r = 31 - 6 * i
            k = -15 - 21 * i
            p.poly([(-r, k), (-5, k - 44 - i * 3), (r, k), (0, k + 6)], PINE if i == 0 else GREEN, 1.7)
            p.poly([(0, k + 5), (-5, k - 44 - i * 3), (r, k)], NAVY, 0, a=0.16)
            if snow > 0:
                d = 24 * snow
                p.poly(
                    [
                        (-5, k - 44 - i * 3),
                        (-5 - d, k - 44 - i * 3 + 1.7 * d),
                        (-1, k - 45 - i * 3 + d),
                        (d, k - 44 - i * 3 + 1.5 * d),
                    ],
                    WHITE,
                    0.9,
                )
