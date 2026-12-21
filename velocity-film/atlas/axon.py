"""Axonometric drafting and construction. Directions may have different slopes."""

from math import pi, sin

from .folio import BARK, BLUEPRINT, INK, NIGHT, mix
from .gesture import S, unit


class Plan:
    def __init__(self, p, origin=(800, 160), east=(1, 0.5), south=(-1, 0.5), vertical=1):
        self.p = p
        self.o = origin
        self.u = east
        self.v = south
        self.up = vertical

    def __call__(self, u, v, z=0):
        return self.o[0] + self.u[0] * u + self.v[0] * v, self.o[1] + self.u[1] * u + self.v[
            1
        ] * v - z * self.up

    def path(self, data):
        return [self(*q) for q in data]

    def line(self, data, w=1.6, c=INK, a=1, u=1, v=0):
        return self.p.line(self.path(data), w, c, a, u, v)

    def face(self, data, col, w=1.65, c=INK, a=1):
        return self.p.poly(self.path(data), col, w, c, a)

    def floor(self, u, v, z, du, dv, col, w=1.52, c=INK, a=1):
        return self.face([(u, v, z), (u + du, v, z), (u + du, v + dv, z), (u, v + dv, z)], col, w, c, a)

    def front(self, u, v, z, du, dz, col, w=1.6, c=INK, a=1):
        return self.face([(u, v, z), (u + du, v, z), (u + du, v, z + dz), (u, v, z + dz)], col, w, c, a)

    def side(self, u, v, z, dv, dz, col, w=1.6, c=INK, a=1):
        return self.face([(u, v, z), (u, v + dv, z), (u, v + dv, z + dz), (u, v, z + dz)], col, w, c, a)

    def block(self, u, v, z, du, dv, dz, col, w=1.38, edge=INK, shade=0.23):
        """Draw a solid box whose anchor is the rear bottom corner."""
        if min(du, dv, dz) < 0.001:
            return
        self.front(u, v + dv, z, du, dz, mix(col, BARK, 0.11), w, edge)
        self.side(u + du, v, z, dv, dz, mix(col, NIGHT, shade), w, edge)
        self.floor(u, v, z + dz, du, dv, col, w, edge)

    def guide(self, data, draw, erase=0, w=1.25):
        self.line(data, w, BLUEPRINT, 0.87, draw, erase)
        if draw > 0.18:
            pts = [(u + 1.67, v - 1, z + 0.44) for u, v, z in data]
            self.line(pts, w * 0.5, BLUEPRINT, 0.61, draw - 0.09, erase)

    def survey(self, u, v, du, dv, t, start=0, hold=1):
        """Blueprint hatching, axis overshoots and registration ticks."""
        for axis in (0, 1):
            for side in (0, 1):
                i = axis * 2 + side
                d0 = unit(t, start + i * 0.055, start + 0.45 + i * 0.055)
                d1 = unit(t, start + hold + i * 0.06, start + hold + 0.49 + i * 0.06)
                if d0 <= 0 or d1 >= 1:
                    continue

                def pt(k, over):
                    if not axis:
                        return u + k, v + side * dv + over, 0
                    return u + side * du + over, v + k, 0

                length = dv if axis else du
                self.guide([pt(-42, 0), pt(length + 42, 0)], d0, d1)
                self.guide([pt(-11, 21 * side - 10), pt(length + 11, 21 * side - 10)], d0, d1, 0.66)
                for j in range(21):
                    if d1 <= j / 20 <= d0:
                        r = 8 if j % 5 == 0 else 3.6
                        self.line([pt(j / 20 * length, -r), pt(j / 20 * length, r)], 1.14, BLUEPRINT)
        for i in (0, 1):
            self.guide(
                [(u, v + dv * i, 0), (u + du, v + dv * (1 - i), 0)],
                S(t, start + 0.21, start + 0.67),
                S(t, start + hold, start + hold + 0.56),
                0.94,
            )


def place(t, at, duration=0.42, height=82):
    """Altitude above an assembly reference. Compress by about 4% at contact."""
    if t <= at:
        return height
    u = unit(t, at, at + duration)
    return height * ((1 - u) ** 2 - 0.065 * sin(2 * pi * u) * sin(pi * u))
