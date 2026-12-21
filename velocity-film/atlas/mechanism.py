"""Rolling contact, a ratchet, dial divisions and mechanical linkages."""

from math import atan2, cos, degrees, hypot, radians, sin, sqrt, tau

from .folio import INK, arcpts, ring
from .gesture import arrive, lerp, mesh_angle, polar, transform


def ticks(p, x, y, r, n, major=5, tick=12, w=2, c=INK, a=1, offset=0, ratio=0.49, progress=1):
    for j in range(min(n, int(n * progress + 0.0001))):
        k = j % major == 0
        t = tau * j / n + offset
        p.line(
            [polar(x, y, r, t), polar(x, y, r - tick * (1 if k else ratio), t)], w if k else w * 0.56, c, a
        )


def stepped(t, rate, step, travel=0.25, snap=0.66):
    """Continuous angle between detents. Zero is a click, not a release."""
    k = t * rate
    i = k // 1
    return step * (i + arrive(k - i, 1 - travel, 1, snap))


def volute(x, y, r1, r2, turns, angle=0, n=144):
    return [polar(x, y, lerp(r1, r2, u / n), tau * turns * u / n + angle) for u in range(n + 1)]


def piston(crank, angle, length):
    """Pin and slider on a vertical line through the crank, in drawing coordinates."""
    x, y = polar(0, 0, crank, radians(angle))
    return (x, y), (0, y - sqrt(length * length - x * x))


def spring(a, b, r, turns):
    dx, dy = b[0] - a[0], b[1] - a[1]
    d = hypot(dx, dy)
    if d < 0.01:
        return [a, b]
    return [
        transform(
            (d * u / (turns * 12) + r * 0.29 * sin(tau * u / 12), r * cos(tau * u / 12)),
            *a,
            degrees(atan2(dy, dx)),
        )
        for u in range(turns * 12 + 1)
    ]


def train(xs, angles):
    """Propagate angle along an ordered list of (x,y,teeth) gears."""
    out = [angles]
    for (x, y, n), (u, v, m) in zip(xs, xs[1:]):
        out.append(mesh_angle(out[-1], n, m, degrees(atan2(v - y, u - x))))
    return out


def cut_ring(p, x, y, r, w, col, start, span, outline=1.4, line=INK, n=66):
    a, b = radians(start), radians(start + span)
    if abs(span) >= 359.999:
        return p.shape(ring(x, y, r, r - w), col, outline, line)
    pts = arcpts(x, y, r, r, a, b, n) + arcpts(x, y, r - w, r - w, b, a, n)
    return p.poly(pts, col, outline, line)
