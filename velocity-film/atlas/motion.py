"""Camera and time in map coordinates. All keys are evaluated at fractional frames."""

from math import exp, hypot, log, pi, sin

from .ease import clamp, smooth

FPS = 30
BAR = 100
HOLD = 80
MOVE = BAR - HOLD


def lerp(a, b, f):
    return a + (b - a) * f


def quint(f):
    f = clamp(f)
    return f**3 * (10 + f * (6 * f - 15))


def blend(a, b, f, dip=0):
    x, y, z = a
    u, v, w = b
    return (lerp(x, u, f), lerp(y, v, f), exp(lerp(log(z), log(w), f) - dip * sin(pi * f) ** 2))


def flight(a, b, f):
    # Longer trips show more of the ground beneath us halfway across.
    d = hypot(a[0] - b[0], a[1] - b[1])
    return blend(a, b, quint(f), log(2.5 / 1.72) * min(1, d / 150) if min(a[2], b[2]) > 4 else 0)


class Tour:
    def __init__(self, build, shots, opening, end, tail=150):
        self.build = build
        self.shots = shots
        self.cuts = [build + i * BAR for i in range(len(shots) + 1)]
        self.events = {shot[0]: (self.cuts[i] + 50) / FPS for i, shot in enumerate(shots)}
        self.opening = opening
        self.end = end
        self.frames = self.cuts[-1] + tail
        self.seconds = self.frames / FPS

    def hold(self, k, f):
        _, x, y, z = self.shots[k]
        s = smooth(f)
        sign = (-1) ** k
        return x + sign * 3 * (s - 0.5), y - sign * 1.5 * (s - 0.5), z * (1 + 0.035 * s)

    def camera(self, f):
        if f <= self.build - MOVE:
            return self.opening(f)
        k = int((f - self.build + MOVE) // BAR)
        if k >= len(self.shots) and f >= self.cuts[-1]:
            return self.end(f - self.cuts[-1])
        if f < self.cuts[k]:
            a = self.hold(k - 1, 1) if k else self.opening(self.build - MOVE)
            b = self.hold(k, 0) if k < len(self.shots) else self.end(0)
            return flight(a, b, (f - self.cuts[k] + MOVE) / MOVE)
        return self.hold(k, (f - self.cuts[k]) / HOLD)

    def moving(self, f):
        return self.build - MOVE < f < self.cuts[-1] and (f - self.build) % BAR > HOLD
