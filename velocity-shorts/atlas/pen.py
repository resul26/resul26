"""Map-space brush for parts with moving joints, silhouettes or flexible edges.
All coordinates here are in paper units. A draw callback can use local coordinates.
"""

from contextlib import contextmanager
from math import exp, hypot, pi

import skia

from .ease import smooth
from .pal import ACCENT, INK, SNOW, vivid

TAU = 2 * pi


def path(points, closed=False):
    """Use (x,y) for a line, a 4-tuple for a quadratic, 6 for a cubic."""
    p = skia.Path()
    p.moveTo(*points[0])
    for q in points[1:]:
        if len(q) == 2:
            p.lineTo(*q)
        elif len(q) == 4:
            p.quadTo(*q)
        else:
            p.cubicTo(*q)
    if closed:
        p.close()
    return p


class Pen:
    def __init__(self, canvas, renderer, alpha=1.0):
        self.c = canvas
        self.r = renderer
        self.alpha = alpha

    @contextmanager
    def at(self, x, y, rot=0, s=1, sy=None, alpha=1):
        c = self.c
        c.save()
        old = self.alpha
        try:
            self.alpha *= alpha
            c.translate(float(x), float(y))
            if rot:
                c.rotate(float(rot))
            if s != 1 or sy is not None:
                c.scale(float(s), float(s if sy is None else sy))
            yield self
        finally:
            self.alpha = old
            c.restore()

    @contextmanager
    def clip(self, points):
        self.c.save()
        try:
            self.c.clipPath(path(points, True), skia.ClipOp.kIntersect, True)
            yield self
        finally:
            self.c.restore()

    def paint(self, p, fill, w, col, a):
        if fill is not None:
            self.r.fill(self.c, p, vivid(fill), a * self.alpha)
        if w > 0:
            self.r.stroke(self.c, p, vivid(col), w, a * self.alpha)
        return p

    def poly(self, points, fill=None, w=0.38, col=INK, a=1):
        return self.paint(path(points, True), fill, w, col, a)

    def line(self, points, w=0.35, col=INK, a=1):
        return self.paint(path(points), None, w, col, a)

    def oval(self, x, y, rx, ry, fill=None, w=0.32, col=INK, a=1):
        rect = skia.Rect.MakeLTRB(float(x - rx), float(y - ry), float(x + rx), float(y + ry))
        return self.paint(skia.Path.Oval(rect), fill, w, col, a)

    def dot(self, x, y, r, col=INK, a=1):
        self.oval(x, y, r, r, col, 0, a=a)

    def star(self, x, y, r, col=SNOW, a=1, w=0):
        self.poly(
            [
                (x, y - r),
                (x + 0.12 * r, y - 0.18 * r),
                (x + 0.7 * r, y),
                (x + 0.12 * r, y + 0.16 * r),
                (x, y + r),
                (x - 0.12 * r, y + 0.16 * r),
                (x - 0.7 * r, y),
                (x - 0.12 * r, y - 0.18 * r),
            ],
            col,
            w,
            INK,
            a,
        )


def live(
    tile, origin, fn, box=(-30, -40, 30, 12), sky=False, start=1.15, duration=0.32, mode="pop", motion=None
):
    """Attach fn(pen, global_seconds, local_seconds) to a stationary map anchor."""
    x, y = origin

    def draw(c, tau, t, a, r):
        pen = Pen(c, r, a)
        with pen.at(x, y):
            fn(pen, t, tau)

    x0, y0, x1, y1 = box
    with tile.grp(mode, t0=start, dur=duration, pivot=origin, motion=motion):
        tile.custom(draw, [(x + x0, y + y0), (x + x1, y + y1)], sky=sky)


def pulse(t, peak, width=0.7):
    return exp(-(((t - peak) / width) ** 2))


def span(t, a, b):
    return smooth((t - a) / (b - a))


def ribbon(p, points, width=1, c=ACCENT, w=0.18, a=1):
    """Tapering strip offset perpendicular to a sampled centreline."""
    left, right = [], []
    for i, (x, y) in enumerate(points):
        x0, y0 = points[max(i - 1, 0)]
        x1, y1 = points[min(i + 1, len(points) - 1)]
        sf = width * (1 - 0.62 * i / (len(points) - 1)) / (hypot(x1 - x0, y1 - y0) + 1e-7)
        dx, dy = (y1 - y0) * sf, (x0 - x1) * sf
        left.append((x + dx, y + dy))
        right.append((x - dx, y - dy))
    p.poly(left + right[::-1], c, w, INK, a)
