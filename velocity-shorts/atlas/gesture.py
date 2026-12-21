"""Seekable motion in seconds and coordinates in paper units.

Every helper is a function of its inputs. Keep frame rendering order independent,
including when asking for several samples between two frames.
"""

from math import cos, exp, hypot, radians, sin, sqrt
from random import Random

from .ease import clamp, out_back, smooth


def unit(t, a, b):
    return clamp((t - a) / (b - a))


def S(t, a, b):
    """A smooth step. Swap a and b for a fall."""
    return smooth(unit(t, a, b))


def Q(t, a, b):
    x = unit(t, a, b)
    return x**3 * (x * (x * 6 - 15) + 10)


def bell(t, peak, width):
    return exp(-(((t - peak) / width) ** 2))


def arrive(t, a, b, over=1.5):
    return out_back(unit(t, a, b), over)


def gate(t, a, b, c, d):
    return S(t, a, b) * S(t, d, c)


def lerp(a, b, x):
    return a + (b - a) * x


def blend(a, b, x):
    return tuple(map(lambda u, v: lerp(u, v, x), a, b))


def key(t, *keys, curve=S):
    """Interpolate (second, value) knots. Values may be vectors."""
    if t <= keys[0][0]:
        return keys[0][1]
    for (a, v), (b, w) in zip(keys, keys[1:]):
        if t < b:
            return (blend if isinstance(v, (list, tuple)) else lerp)(v, w, curve(t, a, b))
    return keys[-1][1]


def sample_path(t, knots):
    """Non-uniform cubic Hermite motion with shared velocities at waypoints."""
    if t <= knots[0][0]:
        return tuple(knots[0][1:])
    if t >= knots[-1][0]:
        return tuple(knots[-1][1:])
    i = next(j for j, k in enumerate(knots) if k[0] > t) - 1
    p, a, b, q = knots[max(0, i - 1)], knots[i], knots[i + 1], knots[min(len(knots) - 1, i + 2)]
    dt = b[0] - a[0]
    x = (t - a[0]) / dt

    def ev(j):
        m = (b[j] - p[j]) * dt / (b[0] - p[0])
        n = (q[j] - a[j]) * dt / (q[0] - a[0])
        return lerp(a[j], b[j], smooth(x)) + x * (1 - x) * ((1 - x) * m - x * n)

    return tuple(ev(j) for j in range(1, len(a)))


def arc(a, b, u, height):
    x, y = blend(a, b, u)
    return x, y - 4 * height * u * (1 - u)


def cubic(a, b, c, d, u):
    v = 1 - u
    return tuple(
        v**3 * w + 3 * v * v * u * x + 3 * v * u * u * y + u**3 * z for w, x, y, z in zip(a, b, c, d)
    )


def turn(x, y, r):
    r = radians(r)
    return x * cos(r) - y * sin(r), y * cos(r) + x * sin(r)


def polar(x, y, r, theta):
    return x + r * cos(theta), y + r * sin(theta)


def transform(point, x, y, rot=0, s=1):
    u, v = turn(point[0] * s, point[1] * s, rot)
    return x + u, y + v


def joint(a, b, L, M, side=1):
    """Two-link IK. Return the elbow and reachable hand, with a fixed bend sign."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    d = hypot(dx, dy)
    if min(L, M) <= 0:
        raise ValueError("Both limb lengths must be positive")
    if d < 1e-8:
        if L == M:
            return (a[0], a[1] + side * L), tuple(a)
        dx, dy, d = 1e-8, 0, 1e-8
    ux, uy = dx / d, dy / d
    D = clamp(d, abs(L - M) + 1e-6, L + M - 1e-6)
    l = (L * L - M * M + D * D) / (2 * D)
    h = side * sqrt(max(0, L * L - l * l))
    return (a[0] + ux * l - uy * h, a[1] + uy * l + ux * h), (a[0] + D * ux, a[1] + D * uy)


def resample(contour, count):
    """Match vertex counts by arc length. Choose the same landmark and winding at index 0."""
    if len(contour) < 2 or count < 2:
        raise ValueError("A contour needs at least two points")
    ring = list(contour) + [contour[0]]
    distances = [0.0]
    for a, b in zip(ring, ring[1:]):
        distances.append(distances[-1] + hypot(b[0] - a[0], b[1] - a[1]))
    out = []
    i = 0
    for j in range(count):
        d = distances[-1] * j / count
        while i < len(ring) - 2 and distances[i + 1] <= d:
            i += 1
        out.append(
            blend(ring[i], ring[i + 1], (d - distances[i]) / max(1e-9, distances[i + 1] - distances[i]))
        )
    return out


def morph(a, b, k, delay=0):
    """Interpolate corresponding contours or matched path commands with optional travelling delay."""
    if len(a) != len(b):
        raise ValueError("Use resample or supply corresponding points")
    if delay < 0:
        raise ValueError("Delay must be nonnegative")
    out = []
    for i, (p, q) in enumerate(zip(a, b)):
        if len(p) != len(q):
            raise ValueError("A matching path command is required")
        u = S(k * (1 + delay) - delay * i / len(a), 0, 1) if delay else clamp(k)
        out.append(blend(p, q, u))
    return out


def particles(t, n, seed, span, duration):
    """Yield stable birth index, age, normalized age and a per-particle RNG."""
    for i in range(n):
        age = t - span * (i + 0.5) / n
        if 0 <= age < duration:
            yield i, age, age / duration, Random(seed * 10007 + i)


def breeze(x, t, phase=0):
    return sin(2.3 * t + x * 0.015 + phase) + 0.34 * sin(5.5 * t - x * 0.023 + phase * 2.3)


def mesh_angle(driver, teeth_a, teeth_b, line=0):
    """External spur gears, both with a tooth centred along +X. Angles in degrees."""
    return line + 180 + (180 - teeth_a * (driver - line)) / teeth_b


def strip(points, widths):
    """Outline a centreline using variable half widths, e.g. branches or a ribbon."""
    A, B = [], []
    for i, (x, y) in enumerate(points):
        x0, y0 = points[max(0, i - 1)]
        x1, y1 = points[min(i + 1, len(points) - 1)]
        k = widths[i] / max(0.001, hypot(x1 - x0, y1 - y0))
        u, v = (y1 - y0) * k, (x0 - x1) * k
        A.append((x + u, y + v))
        B.append((x - u, y - v))
    return A + B[::-1]


class Timing:
    """Continuous, invertible retiming for drawings, performances and sound cues.

    Supply (screen second, animation time) pairs. Slopes are limited so that
    stretches of slow motion have no turnarounds or dead stops at the knots.
    Re-evaluate the original drawing at the mapped time, including subframes.
    """

    def __init__(self, *points):
        if len(points) < 2:
            raise ValueError("Give at least two timing points")
        self.xy = tuple(points)
        slopes = []
        for (a, b), (c, d) in zip(points, points[1:]):
            if c <= a or d <= b:
                raise ValueError("Both time axes must advance")
            slopes.append((d - b) / (c - a))
        self.deriv = [slopes[0]] + [2 * u * v / (u + v) for u, v in zip(slopes, slopes[1:])] + [slopes[-1]]

    def __call__(self, s):
        if s <= self.xy[0][0]:
            return self.xy[0][1]
        for i, ((a, b), (c, d)) in enumerate(zip(self.xy, self.xy[1:])):
            if s <= c:
                u = (s - a) / (c - a)
                return lerp(b, d, u * u * (3 - 2 * u)) + (c - a) * u * (1 - u) * (
                    (1 - u) * self.deriv[i] - u * self.deriv[i + 1]
                )
        return self.xy[-1][1]

    def cue(self, t):
        """Find the exact score time that matches an animated event."""
        lo, hi = self.xy[0][0], self.xy[-1][0]
        for _ in range(42):
            mid = (lo + hi) * 0.5
            if self(mid) < t:
                lo = mid
            else:
                hi = mid
        return (lo + hi) * 0.5
