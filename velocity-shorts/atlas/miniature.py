"""Reusable details for the stage. Many have a small animation of their own."""

from math import cos, pi, sin, tau
from random import Random

import skia

from .folio import (
    BARK,
    BLUEPRINT,
    BONE,
    GOLD,
    INK,
    LEMON,
    MILK,
    NAVY,
    NUT,
    ORANGE,
    PEACH,
    RED,
    SILVER,
    SKY,
    SLIP,
    STEEL,
    SUN,
    TEAL,
    WHITE,
    arcpts,
    curve,
    ellipse,
    mix,
)
from .gesture import polar


def sparkle(p, x, y, t, at, r=29, d=0.5):
    k = (t - at) / d
    if 0 < k < 1:
        q = sin(pi * k) ** 1.7
        p.dot(x, y, r * q * 0.46, WHITE, 0.36 * q)
        p.star(x, y, r * q, WHITE, 1, 0, 4, (k - 0.5) * 0.85)
        p.star(x + r * 0.43, y - r * 0.35, r * 0.35 * q, WHITE)


def rays(p, x, y, r, n=24, t=0, c=ORANGE, w=1.3, a=1):
    for i in range(n):
        phi = tau * i / n + t
        p.line([polar(x, y, r, phi), polar(x, y, r * (1.065 if i % 3 else 1.16), phi)], w, c, a)


def cloud(p, x, y, s=1, c=WHITE, a=1):
    with p.at(x, y, s=s, a=a):
        p.poly(
            [
                (-49, 8),
                (-60, 5, -54, -11, -38, -9),
                (-35, -22, -25, -27, -14, -24),
                (-5, -48, 22, -38, 23, -24),
                (38, -29, 43, -16, 41, -11),
                (59, -12, 68, 11, 47, 10),
                (29, 9),
                (22, 15, 9, 9),
                (-15, 10),
                (-25, 15, -35, 8),
            ],
            c,
            1.35,
            BLUEPRINT,
        )
        p.line([(-29, 1), (-14, 2), (-7, 1)], 1.2, SKY)
        p.line([(-8, -25), (2, -35, 13, -29)], 1, SKY)


def flag(p, x, y, w, h, t, c=RED, angle=0, trim=0):
    with p.at(x, y, angle):
        a = []
        b = []
        for i in range(13):
            k = i / 12
            dy = h * k * 0.14 + h * (0.14 + k * 0.23) * (sin(7 * k - 7 * t) - sin(-7 * t) * (1 - k))
            a.append((w * k, dy))
            b.append((w * k, dy + h * (1 - k * trim)))
        p.poly(a + b[::-1], c, max(0.65, min(2, h * 0.065)))
        if h > 8:
            p.line(
                [(x, y - (1 - i / 12 * trim) * h * 0.19) for i, (x, y) in enumerate(b)], h * 0.075, WHITE, 0.9
            )


def gull(p, x, y, s, t, c=WHITE):
    k = sin(t * 8)
    with p.at(x, y, 3 * sin(t * 4), s):
        p.poly([(-5, 1), (2, -6, 9, -2, 10, 0), (4, 4, -5, 5, -11, 1), (-16, -2), (-5, 0)], c, 1.2)
        p.poly([(9, 0), (14, 1), (9, 1.5)], GOLD, 0.75)
        p.dot(7, -0.7, 0.75)
        for side in [-1, 1]:
            end = side * 23 - 8
            u = -5 + k * 13
            p.poly(
                [
                    (-3, -0.4),
                    (-5 + side * 10, -10 + k * 6, end + 3, u - 6, end, u),
                    (end + 4, u - 3, side * 7 - 5, -6 + k * 5, 2, 2),
                ],
                c,
                1.25,
            )


def flock(p, x, y, t, n=5, s=1, seed=45):
    for i in range(n):
        g = Random(seed + i)
        step = (i + 1) // 2
        side = (-1) ** i
        gull(
            p,
            x - step * 56 * s + s * 5 * sin(t * 3 + i),
            y + s * (side * step * 22 + sin(t * 4 + i) * 4),
            s * g.uniform(0.63, 1.1),
            t * 0.89 + i * 2.4,
        )


def ripples(p, x, y, r, t, c=WHITE, spread=0.3, w=2):
    for j in range(3):
        k = (t + j / 3) % 1
        p.line(arcpts(x, y, r * k, spread * r * k, 0.3, 2.8, 20), w, c, (1 - k) ** 0.6)
        p.line(arcpts(x, y, r * k, spread * r * k, 3.5, 5.8, 20), w, c, (1 - k) * 0.68)


def smoke(p, x, y, t, s=1, wind=1, c=WHITE, n=8):
    for j in range(n):
        q = (j / n + t * 0.48) % 1
        u = x + s * wind * (q * q * 96 + sin(10 * q + 2.4 * t) * 10 * q)
        v = y - s * (95 * q + 5)
        p.oval(u, v, s * (6 + q * 12), s * (8 + q * 7), c, 0.9, STEEL, (1 - q) ** 0.72)


def person(p, x, y, s, t=0, col=RED, hat=None, dir=1, walk=0, wave=0, hair=NUT, skin=PEACH):
    """Feet at (x,y), about 45 units tall."""
    with p.at(x, y, 0, s * dir, s):
        p.oval(1, 0, 9.5, 2, INK, 0, a=0.16)
        b = -1.4 * abs(sin(t * 8)) * walk
        for i in (-1, 1):
            k = t * 8 + i * pi * 0.5
            X = i * 2.5 + walk * 7.1 * sin(k)
            Y = -1.5 - walk * max(0, cos(k)) * 5
            p.tube([(i * 2.4, -16 + b), (X * 0.42 + 2 * walk, -9 + b), (X, Y)], 3.4, NAVY, 0.7)
            p.oval(X + 0.9, Y, 3, 1.4, BARK, 0.7)
            v = (i + 1) / 2 * wave
            p.tube(
                [(i * 4.8, -25 + b), (i * (7 + 3 * v) + sin(k) * -walk * 5, -15 - 18 * v + b)],
                2.8,
                skin,
                0.75,
            )
            p.dot(i * (7 + 3 * v) + sin(k) * -walk * 5, -15 - 18 * v + b, 2.2, skin)
        with p.at(0, b):
            p.poly([(-6, -16), (-5, -27), (-3, -30), (4, -30), (6, -27), (6, -16)], col, 1.1)
            p.line([(-5, -19), (5, -19)], 1.65, WHITE)
            p.oval(0.8, -35, 6.5, 6.9, skin, 1.15)
            p.poly(
                [
                    (-6, -32),
                    (-10, -43, 0, -46, 6, -40),
                    (9, -39, 8, -37, 6, -36),
                    (0, -36, -0.5, -38, -3, -38),
                    (-3, -33),
                ],
                hair,
                0.95,
            )
            p.dot(4.5, -34.6, 0.91)
            if hat:
                p.poly([(-6, -39), (-5, -47, 6, -47, 7, -39)], hat, 0.9)
                p.oval(2, -39, 10, 1.45, hat, 0.9)


def lighthouse(p, x, y, s, t, power=1):
    """Red bands, cast shadow, Fresnel lens, railing, weathervane."""
    with p.at(x, y, s=s):
        p.oval(0, 0, 46, 11, SLIP, 0, a=0.24)
        p.rect(-35, -9, 70, 11, BONE, 1.5, r=3)
        p.oval(0, -8, 35, 7, MILK, 1.6)
        for j in range(5):
            d = j * 21
            r = 29 - j * 2.35
            u = r - 2.35
            p.poly(
                [(-r, -8 - d), (-u, -29 - d), (0, -24 - d, u, -29 - d), (r, -8 - d), (0, -1 - d, -r, -8 - d)],
                WHITE if j % 2 == 0 else RED,
                1.35,
            )
        p.poly([(-29, -8), (-17, -113), (-5, -113), (-12, -4)], NAVY, 0, a=0.2)
        p.poly([(1, -5), (1, -21), (1, -31, 14, -31, 14, -21), (14, -5)], TEAL, 1.5)
        p.dot(10, -14, 1.25, SUN)
        for j in (0, 1):
            p.rect(-7 + 4 * j, -61 - j * 42, 7, 10, NAVY, 1, r=3)
            p.line([(-5 + 4 * j, -59 - j * 42), (-5 + 4 * j, -55 - j * 42)], 1.4, WHITE)
        p.poly([(-17, -105), (-26, -116), (26, -116), (17, -105), (0, -101, -17, -105)], RED, 1.5)
        p.oval(0, -116, 26, 5, NAVY, 1.5)
        p.rect(-14, -144, 28, 28, mix(SKY, LEMON, power), 1.65)
        p.oval(0, -131, 8, 10, MILK, 0)
        for i in (-1, 1):
            p.line([(i * 8, -144), (i * 8, -116)], 1.35)
        for j in range(11):
            xx = 26 * cos(pi * j / 10)
            yy = -116 + 5 * sin(pi * j / 10)
            p.line([(xx, yy), (xx, yy - 10)], 1.25)
        p.oval(0, -126, 26, 5, None, 1.4)
        p.poly([(-20, -144), (0, -162), (20, -144), (0, -139, -20, -144)], RED, 1.5)
        p.line([(0, -143), (0, -161), (9, -143)], 1.05)
        p.line([(0, -160), (0, -188)], 1.5)
        flag(p, 0, -188, 28, 10, t, SUN, trim=1)
        p.dot(0, -162, 3.6, GOLD)
        p.dot(0, -131, 23, LEMON, 0.28 * power)
        if power > 0.02:
            p.star(0, -131, (12 + 12 * (0.5 + 0.5 * cos(5 * t))) * power, WHITE)
            for i in [-1, 1]:
                p.line([(i * 18, -132), (i * (32 + 22 * power), -137)], 2, SUN, power)


def gear_path(n, r):
    """Involute approximation, pitch radius r and tooth tip centred on the x-axis."""
    pts = []
    h = 2 * r / n
    for i in range(n):
        for offset, factor in (
            (-0.5, -1.19),
            (-0.36, -1.18),
            (-0.28, -0.52),
            (-0.15, 0.94),
            (-0.105, 1),
            (0.13, 1),
            (0.18, 0.88),
            (0.27, -0.37),
            (0.36, -1.18),
        ):
            pts.append(polar(0, 0, r + h * factor, tau * (i + offset) / n))
    return pts


def rivet(p, x, y, r, c=SILVER, ang=0):
    with p.at(x, y, ang):
        p.circle(0, 0, r, c, min(1.5, r * 0.18))
        p.line([(-r * 0.74, 0), (r * 0.74, 0)], r * 0.24, NAVY)
        p.line([(-r * 0.42, -r * 0.5), (r * 0.1, -r * 0.6)], r * 0.14, WHITE)


def cog(p, x, y, r, n, angle, col=GOLD, spokes=5, w=1.7, hub=True):
    with p.at(x, y, angle):
        g = curve(gear_path(n, r))
        outer = r - 3.45 * r / n
        if spokes:
            g.addPath(ellipse(0, 0, outer * 0.87))
            g.setFillType(skia.PathFillType.kEvenOdd)
            for i in range(spokes):
                with p.at(rot=360 * i / spokes):
                    p.poly(
                        [(0, -r * 0.08), (outer, -r * 0.055), (outer, r * 0.055), (0, r * 0.08)],
                        col,
                        w * 0.83,
                    )
                    p.line([(0, -r * 0.039), (outer, -r * 0.039)], w * 0.7, LEMON)
        p.shape(g, col, w)
        p.circle(0, 0, outer * 0.953, None, w * 0.76, mix(col, WHITE, 0.45))
        if hub:
            p.circle(0, 0, r * 0.25, col, w)
            rivet(p, 0, 0, r * 0.146, SILVER, -25)
