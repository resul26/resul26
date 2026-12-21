"""Illustrated orbits, meshes of stars and a spiral unfurled out of pleats."""

from math import cos, sin, sqrt, tau
from random import Random

from .ease import clamp
from .folio import (
    DENIM,
    GOLD,
    GRASS,
    LEAF,
    LEMON,
    MILK,
    NAVY,
    NIGHT,
    ORANGE,
    RED,
    SEA,
    SKY,
    SUN,
    WHITE,
    arcpts,
    mix,
    wash,
)
from .gesture import polar, turn
from .miniature import cloud, rays


def orbit(cx, cy, r, theta, tilt=0.52, angle=0):
    x, y = turn(r * cos(theta), tilt * r * sin(theta), angle)
    return cx + x, cy + y


def cosmos(p, t, r=685, d=0.57):
    shell = wash(0, 0, r, t * 0.14, d)
    p.poly(shell, NAVY, 2.61, NAVY)
    g = Random(9011)
    with p.clip(shell):
        for j in range(5):
            p.poly(wash(0, 0, r * (0.95 - 0.15 * j), t * 0.19 - j, d), mix(DENIM, NIGHT, 0.24 + 0.17 * j), 0)
        for j in range(675):
            a = g.uniform(0, tau) - t * 0.032
            R = r * sqrt(g.random())
            x, y = R * cos(a), R * d * sin(a)
            radius = g.uniform(0.67, 2.6) + 0.57 * cos(t * 6 + j)
            c = g.choice([WHITE, SKY, STAR_GOLD])
            if j % 14 == 0:
                p.star(x, y, radius * 2.45, c, 1, 0, 4, j + t * 0.16)
            else:
                p.dot(x, y, radius, c, g.uniform(0.47, 0.96))
    for i in range(120):
        a = g.uniform(0, tau) - t * 0.041
        R = r * g.uniform(0.95, 1.13)
        x, y = R * cos(a), R * d * sin(a)
        if i % 4 == 0:
            p.star(x, y, g.uniform(2.2, 8.31), g.choice([GOLD, ORANGE, WHITE]), 0.94, 0.98, 5, t * 0.27)
        else:
            p.dot(x, y, g.uniform(0.81, 3.45), g.choice([DENIM, SEA, NAVY]))


STAR_GOLD = (250, 191, 96)


def world(p, x, y, r, angle, base, shade, kind=0):
    if r < 0.1:
        return
    with p.at(x, y, angle, s=r / 100):
        w = clamp(201 / r, 1.41, 8.16)
        q = p.circle(0, 0, 100, base, w)
        with p.clip(q):
            if kind == 1:
                for j in range(16):
                    g = Random(j + 579)
                    X, Y = g.uniform(-86, 86), g.uniform(-86, 86)
                    R = g.uniform(7, 19)
                    p.oval(X, Y, R, R * 0.78, shade, w * 0.49)
                    p.line(arcpts(X, Y, R * 0.8, R * 0.62, 3.51, 5.75, 11), w * 0.63, base)
            elif kind == 2:
                p.poly(
                    [
                        (-76, -83),
                        (-44, -99),
                        (-12, -77),
                        (29, -83),
                        (43, -66),
                        (14, -42),
                        (19, -18),
                        (-13, -27),
                        (-24, -12),
                        (-49, -4),
                        (-46, 8),
                        (-66, -2),
                        (-79, -38),
                    ],
                    GRASS,
                    w * 0.7,
                )
                p.poly(
                    [
                        (-37, 3),
                        (-9, 2),
                        (11, 14),
                        (-2, 42),
                        (-26, 54),
                        (-33, 88),
                        (-54, 57),
                        (-41, 30),
                        (-54, 16),
                    ],
                    LEAF,
                    w * 0.7,
                )
                p.poly(
                    [(35, -16), (81, -31), (119, 0), (112, 48), (74, 56), (63, 35), (38, 31), (24, 6)],
                    GRASS,
                    w * 0.7,
                )
                for i in (0, 1):
                    cloud(p, -36 + 79 * i, -36 + 49 * i, 0.51)
                p.line([(-88, 35), (-37, 43, 18, 26, 78, 48)], w * 1.61, MILK)
                p.line([(-53, 79), (0, 108, 59, 80)], w * 3, WHITE)
            else:
                g = Random(12 + kind)
                for j in range(11):
                    Y = -94 + j * 18.21
                    L = [(-120, Y), (-43, Y + 25, 71, Y + 18, 115, Y - 2)]
                    p.line(L, g.uniform(3, 21), [shade, base, LEMON, WHITE, shade][j % 5], 0.7)
                if kind == 3:
                    p.oval(27, 38, 26, 13, RED, w * 0.81)
                    p.oval(28, 39, 17, 7, ORANGE, w * 0.45)
            p.poly([(0, -106), (65, -65, 94, 63, -56, 95), (116, 124), (110, -116)], NIGHT, 0, a=0.23)
            p.line(arcpts(0, 0, 92, 92, 3.41, 4.62), w * 1.14, MILK)
        p.circle(0, 0, 100, None, w)


def solar(p, x, y, r, t):
    if r < 0.1:
        return
    with p.at(x, y, s=r / 100):
        rays(p, 0, 0, 135, 42, 0.47 * t, SUN, 1.46)
        q = []
        for i in range(165):
            a = tau * i / 165
            d = 111 + 10 * sin(a * 15 + t * 5) + 4 * sin(a * 30 + t * 8) + 7 * sin(a * 6 + t * 2)
            q.append(polar(0, 0, d, a))
        p.poly(q, ORANGE, 1.65)
        p.circle(0, 0, 99, SUN, 2.2)
        p.circle(0, 0, 93, LEMON, 1.69, RED)
        p.dot(-7, -6, 82, SUN)
        p.dot(-14, -19, 73, LEMON)
        g = Random(125)
        for j in range(31):
            R = g.uniform(16, 84)
            a = t * 0.43 + j * 42
            p.line(
                arcpts(0, 0, R, R, a, a + g.uniform(0.06, 0.54), 12),
                g.uniform(1.5, 3.67),
                g.choice([ORANGE, MILK, GOLD]),
                0.82,
            )
        p.star(-23, -31, 21, WHITE)
