"""A drawing desk for closeups on the same paper as the isometric map.
Colours are display RGB. Weights, curves and clipping use local coordinates.
"""

from contextlib import contextmanager
from functools import lru_cache
from math import cos, pi, sin, tau

import skia

from .gesture import blend, clamp
from .pen import path

PAPER = (241, 236, 224)
INK = (40, 35, 33)
BLUEPRINT = (64, 96, 146)
WHITE = (253, 252, 248)
MILK = (249, 245, 235)
BONE = (228, 222, 207)
DENIM = (41, 76, 133)
NAVY = (31, 51, 90)
NIGHT = (26, 37, 68)
SKY = (167, 220, 241)
SEA = (106, 189, 231)
DEEP = (38, 130, 199)
TEAL = (24, 153, 151)
JADE = (36, 122, 111)
MINT = (142, 214, 187)
GREEN = (47, 145, 73)
LEAF = (76, 166, 68)
GRASS = (157, 209, 98)
PINE = (33, 98, 71)
PINK = (244, 140, 161)
BLUSH = (255, 191, 192)
ROSE = (215, 77, 104)
RED = (213, 61, 40)
RUST = (172, 57, 35)
ORANGE = (250, 128, 1)
SUN = (255, 176, 26)
GOLD = (236, 171, 63)
LEMON = (255, 218, 100)
SAND = (239, 210, 139)
OCHRE = (194, 130, 59)
WOOD = (166, 101, 47)
BARK = (104, 63, 43)
NUT = (74, 43, 37)
PEACH = (247, 174, 116)
SLATE = (65, 79, 97)
STEEL = (132, 156, 178)
SILVER = (195, 210, 213)
SLIP = (117, 91, 58)


def mix(a, b, k):
    return tuple(int(v + 0.5) for v in blend(a, b, clamp(k)))


def box(x, y, w, h):
    return [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]


def ellipse(x, y, rx, ry=None):
    if ry is None:
        ry = rx
    return skia.Path.Oval(skia.Rect.MakeXYWH(x - rx, y - ry, 2 * rx, 2 * ry))


def rect(x, y, w, h, r=0):
    s = skia.Path()
    b = skia.Rect.MakeXYWH(x, y, w, h)
    return s.addRoundRect(b, r, r) if r else s.addRect(b)


def curve(points, close=True):
    if isinstance(points, skia.Path):
        return points
    return path(points, close)


def arcpts(x, y, rx, ry, a, b, n=32):
    return [(x + rx * cos(a + (b - a) * i / n), y + ry * sin(a + (b - a) * i / n)) for i in range(n + 1)]


def ring(x, y, ro, ri):
    s = ellipse(x, y, ro)
    s.addPath(ellipse(x, y, ri))
    s.setFillType(skia.PathFillType.kEvenOdd)
    return s


def wash(x, y, r, t=0, squash=1):
    """Pigment edge with three scales of raggedness."""
    pts = []
    for i in range(96):
        a = tau * i / 96
        d = r * (
            1 + 0.054 * sin(5 * a + 1.9 * t) + 0.035 * sin(9 * a - 1.6 * t) + 0.016 * sin(23 * a + 2.4 * t)
        )
        pts.append((x + d * cos(a), y + d * squash * sin(a)))
    return pts


def part(shape, u, v=0):
    q = skia.PathMeasure(shape, False, 1.5)
    L = q.getLength()
    out = skia.Path()
    q.getSegment(clamp(v) * L, clamp(u) * L, out, True)
    return out


def rgba(col, a=1):
    return skia.ColorSetARGB(int(255 * clamp(a) + 0.5), int(col[0]), int(col[1]), int(col[2]))


class Desk:
    def __init__(self, canvas, t):
        self.c = canvas
        self.time = t
        self.alpha = 1.0
        self.cam = (800.0, 450.0, 1.0)
        self.center = (800.0, 450.0)
        self.under = None
        self.pen = skia.Paint(
            AntiAlias=True,
            Style=skia.Paint.kStroke_Style,
            StrokeCap=skia.Paint.kRound_Cap,
            StrokeJoin=skia.Paint.kRound_Join,
        )
        self.brush = skia.Paint(AntiAlias=True)

    @contextmanager
    def at(self, x=0, y=0, rot=0, s=1, sy=None, a=1):
        c = self.c
        c.save()
        old = self.alpha
        try:
            self.alpha *= clamp(a)
            if x or y:
                c.translate(x, y)
            if rot:
                c.rotate(rot)
            if s != 1 or sy is not None:
                c.scale(s, s if sy is None else sy)
            yield self
        finally:
            c.restore()
            self.alpha = old

    @contextmanager
    def clip(self, pts, invert=False):
        self.c.save()
        try:
            self.c.clipPath(curve(pts), skia.ClipOp.kDifference if invert else skia.ClipOp.kIntersect, True)
            yield self
        finally:
            self.c.restore()

    @contextmanager
    def layer(self, a):
        if a >= 0.9999:
            yield self
            return
        self.c.saveLayerAlpha(None, int(255 * clamp(a) + 0.5))
        try:
            yield self
        finally:
            self.c.restore()

    @contextmanager
    def view(self, x=800, y=450, z=1, rot=0, anchor=None, paper=True):
        """Place a camera target at anchor. The root view registers grain in world space."""
        cx, cy = self.center
        anchor = anchor or (cx, cy)
        if paper:
            self.cam = x + (cx - anchor[0]) / z, y + (cy - anchor[1]) / z, z
        with self.at(*anchor, rot, z):
            self.c.translate(-x, -y)
            yield self

    def handoff(self, previous, progress):
        """Blend grain from two registered views without panning over unrelated paper."""
        if progress <= 0:
            self.cam = previous
            self.under = None
        elif progress < 1 and self.cam != previous:
            self.under = (previous, progress)
        else:
            self.under = None

    def shape(self, q, fill=None, w=2, c=INK, a=1):
        a *= self.alpha
        if a < 0.002:
            return q
        if fill is not None:
            self.brush.setColor(rgba(fill, a))
            self.c.drawPath(q, self.brush)
        if w > 0 and c is not None:
            self.pen.setColor(rgba(c, a))
            self.pen.setStrokeWidth(w)
            self.c.drawPath(q, self.pen)
        return q

    def poly(self, points, fill=None, w=2, c=INK, a=1):
        return self.shape(curve(points), fill, w, c, a)

    def line(self, points, w=1.8, c=INK, a=1, u=1, v=0):
        q = curve(points, False)
        if u < 1 or v > 0:
            q = part(q, u, v)
        return self.shape(q, None, w, c, a)

    def oval(self, x, y, rx, ry, fill=None, w=2, c=INK, a=1):
        return self.shape(ellipse(x, y, rx, ry), fill, w, c, a)

    def circle(self, x, y, r, fill=None, w=2, c=INK, a=1):
        return self.shape(ellipse(x, y, r), fill, w, c, a)

    def dot(self, x, y, r, c=INK, a=1):
        a *= self.alpha
        if r > 0 and a > 0.002:
            self.brush.setColor(rgba(c, a))
            self.c.drawCircle(x, y, r, self.brush)

    def rect(self, x, y, w, h, fill=None, weight=2, c=INK, r=0, a=1):
        return self.shape(rect(x, y, w, h, r), fill, weight, c, a)

    def star(self, x, y, r, c=WHITE, a=1, w=0, n=4, rot=0):
        pts = []
        for i in range(n * 2):
            d = r * (0.2 if i % 2 else 1)
            th = rot + pi * i / n
            pts.append((x + d * cos(th) * 0.78, y + d * sin(th)))
        self.poly(pts, c, w, INK, a)

    def tube(self, points, width, fill, w=1.6, c=INK, a=1):
        q = curve(points, False)
        self.line(q, width + 2 * w, c, a)
        self.line(q, width, fill, a)

    def hatch(self, shape, start, end, pitch, slant=14, c=INK, w=1, a=0.35):
        x0, y0 = start
        x1, y1 = end
        if pitch <= 0:
            raise ValueError("Hatch pitch must be positive")
        with self.clip(shape):
            x = x0 - abs(slant)
            while x <= x1 + abs(slant):
                self.line([(x, y1), (x + slant, y0)], w, c, a)
                x += pitch

    def develop(self, shape, col, draw, dye, origin, radius, w=2, c=INK):
        """Grow a contour, then let the paint creep up to it."""
        q = curve(shape)
        if dye >= 1:
            self.shape(q, col, 0)
        elif dye > 0:
            with self.clip(q):
                r = radius * 1.26 * dye
                self.poly(wash(*origin, r, self.time), mix(col, MILK, 0.44), 1.3, col)
                self.poly(wash(*origin, r * 0.85, self.time), col, 0)
        if draw > 0:
            self.line(q, w, c, u=draw)
        return q


@lru_cache(maxsize=256)
def samples(path_commands, count=65, closed=False):
    """Equal-distance samples. Split at landmarks before matching curves."""
    m = skia.PathMeasure(curve(path_commands, closed), False, 2.0)
    l = m.getLength()
    if l <= 0:
        return (path_commands[0],) * count
    return tuple(tuple(m.getPosTan(l * i / (count if closed else count - 1))[0]) for i in range(count))


def tween_path(a, b, k, count=65, closed=False):
    if count < 2:
        raise ValueError("Use two or more points to sample a curve")
    start = samples(tuple(tuple(seg) for seg in a), count, closed)
    end = samples(tuple(tuple(seg) for seg in b), count, closed)
    return [blend(p, q, k) for p, q in zip(start, end)]
