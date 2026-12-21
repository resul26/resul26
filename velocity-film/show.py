"""Velocity. A skill card folds into a paper dart, draws a rising curve and lands as the V.

Follow the saffron tick. It starts in the corner of the card, becomes the nose of the dart,
leads the flight and ends as the point of the V.
"""

from math import atan2, cos, degrees, hypot, pi, sin

from atlas.folio import (
    BLUEPRINT,
    DEEP,
    DENIM,
    GOLD,
    INK,
    LEMON,
    MILK,
    MINT,
    ORANGE,
    PAPER,
    SEA,
    SKY,
    SUN,
    WHITE,
    mix,
)
from atlas.gesture import S, Timing, arc, gate, key, lerp, morph, particles, sample_path
from atlas.lettering import imprint
from atlas.miniature import rays, sparkle
from atlas.reel import Sequence

seq = Sequence([("card", 2), ("fold", 2.5), ("flight", 3), ("mark", 2.5)], fps=60)
tempo = Timing((0, 0), (10, 10))
proof = [0.3, 1.6, 2.6, 3.4, 4.2, 4.75, 5.4, 6.1, 6.8, 7.5, 8.1, 8.8, 9.9]

FOLD = (2.0, 3.9)  # card -> dart
LAUNCH = 4.6
APEX = 7.0  # end of the rising curve
LAND = (7.35, 8.25)  # dart -> V
TITLE = 8.3

# Six matched points, starting at the nose and running clockwise (y is down).
# index 0: the tick corner / nose / point of the V
# index 3: the back edge / tail notch / inside of the V
CARD = [(118, 0), (118, 74), (-118, 74), (-118, 0), (-118, -74), (118, -74)]
DART = [(140, 0), (-64, 50), (-116, 80), (-78, 0), (-116, -80), (-64, -50)]
VEE = [(124, 0), (-36, 98), (-118, 98), (-14, 0), (-118, -98), (-36, -98)]

GROUND = 700
ORIGIN = (300, GROUND)


def pose(t):
    """Position, heading and size of the moving piece on one continuous curve."""
    return sample_path(
        t,
        [
            (0.0, 470, 590, -4, 1.25),
            (1.7, 470, 590, -4, 1.25),
            (2.2, 470, 570, -9, 1.3),
            (3.9, 470, 575, -12, 1.12),
            (4.35, 425, 605, 6, 1.06),  # pull back before the throw
            (LAUNCH, 470, 585, -16, 1.0),
            (5.3, 690, 520, -20, 0.86),
            (6.1, 930, 420, -27, 0.8),
            (APEX, 1215, 255, -36, 0.78),
            (7.5, 1290, 190, 20, 0.85),  # bank over the top
            (8.0, 1010, 220, 75, 1.05),
            (8.45, 800, 300, 96, 1.28),
            (8.8, 800, 312, 88, 1.22),  # overshoot and settle
            (10.0, 800, 310, 90, 1.22),
        ],
    )


# The flight samples that become the chart line, fixed once.
TRAIL = [(LAUNCH + (APEX - LAUNCH) * i / 160, *pose(LAUNCH + (APEX - LAUNCH) * i / 160)[:2]) for i in range(161)]
BARS = []
for i in range(8):
    bx = 520 + i * 92
    tp, _, by = next(s for s in TRAIL if s[1] >= bx)
    BARS.append((bx, by, tp))


def speed(t):
    a, b = pose(t - 0.02), pose(t + 0.02)
    return hypot(b[0] - a[0], b[1] - a[1]) / 0.04


def piece(p, t):
    fold = S(t, *FOLD)
    land = S(t, *LAND)
    outline = morph(morph(CARD, DART, fold, 0.3), VEE, land, 0.2)
    card = 1 - S(t, 1.9, 2.9)
    dart = fold * (1 - land)

    # Blue-pencil fold guides appear on the card before it folds along them.
    guides = S(t, 1.3, 2.1) * (1 - S(t, 3.4, 4.2))
    if guides > 0:
        for side in (-1, 1):
            p.line([(-118, side * 40), (118, 0)], 1.2, BLUEPRINT, 0.8 * guides, u=S(t, 1.3, 2.0))

    fill = mix(mix(WHITE, MILK, fold), SUN, land)
    body = p.poly(outline, fill, 2.4)
    with p.clip(body):
        if card > 0:
            with p.at(a=card):
                # A skill card: a blue header, three lines of notes and a tick in the corner.
                p.rect(-118, -74, 236, 40, DEEP, 0)
                imprint(p, "SKILL", -62, -46, 20, 1, WHITE, bold=True, mono=True)
                for j, w in enumerate((150, 120, 168)):
                    p.line([(-96, -10 + j * 22), (-96 + w, -10 + j * 22)], 2.2, mix(INK, PAPER, 0.45))
        if dart > 0:
            # The two wing folds and the keel crease, shaded on one side.
            with p.at(a=dart):
                p.poly([outline[0], outline[5], outline[4], outline[3]], mix(MILK, SKY, 0.55), 0)
                p.line([outline[3], outline[0]], 1.6)
                p.line([outline[0], (lerp(-70, outline[5][0], 0.4), -18)], 1.1, mix(INK, PAPER, 0.4))
        if land > 0:
            with p.at(a=land):
                p.poly([outline[0], outline[1], outline[2], outline[3]], ORANGE, 0)
                p.line(body, 10, LEMON, 0.55)
        p.line(body, 6, WHITE, 0.7 * (1 - land))
    p.shape(body, None, 2.4)

    # The saffron tick sits on the landmark every shape shares.
    nx, ny = outline[0]
    tick = 1 - land
    with p.at(nx - 34 * card - 6 * dart, ny + 40 * card, 0, 1 - 0.45 * dart):
        p.circle(0, 0, 17, ORANGE, 2, INK, tick)
        p.line([(-8, 0), (-2, 7), (9, -7)], 3, WHITE, tick)


def axes(p, t, fade):
    draw = S(t, 0.15, 1.5)
    a = 0.85 * fade
    p.line([ORIGIN, (1380, GROUND)], 1.6, BLUEPRINT, a, u=draw)
    p.line([ORIGIN, (300, 150)], 1.6, BLUEPRINT, a, u=draw)
    for i in range(1, 12):
        x = 300 + i * 92
        k = S(draw, i / 12 - 0.05, i / 12 + 0.1)
        p.line([(x, GROUND), (x, GROUND + 10)], 1.2, BLUEPRINT, a * k)
    for j in range(1, 6):
        y = GROUND - j * 105
        k = S(draw, j / 6 - 0.05, j / 6 + 0.1)
        p.line([(300, y), (290, y)], 1.2, BLUEPRINT, a * k)
        p.line([(300, y), (1380, y)], 0.7, BLUEPRINT, 0.18 * a * k)


def chart(p, t, fade):
    # Value bars rise as the dart passes over them, lagging a beat like weighted things.
    for i, (bx, by, tp) in enumerate(BARS):
        k = S(t, tp + 0.05, tp + 0.7)
        if k <= 0:
            continue
        top = lerp(GROUND, by + 34, k) + 5 * sin(9 * (t - tp)) * (1 - S(t, tp + 0.4, tp + 1.4)) * k
        col = (SKY, MINT)[i % 2] if i < 7 else LEMON
        with p.at(a=fade):
            p.rect(bx - 26, top, 52, GROUND - top, col, 1.8)
            p.line([(bx - 18, top + 8), (bx - 18, GROUND - 6)], 4, WHITE, 0.6)
    # The flight path stays behind as a rising pencil curve.
    done = [s[1:] for s in TRAIL if s[0] <= t]
    if len(done) > 1:
        pts = [done[0]] + done[1:]
        p.line(pts, 2.6, DENIM, 0.9 * fade)
        for x, y in pts[::20]:
            p.dot(x, y, 3.2, DENIM, 0.9 * fade)


def draw(p, seconds):
    t = tempo(seconds)
    x, y, angle, size = pose(t)
    follow = gate(t, 4.3, 5.2, 6.6, 7.6)
    frame = key(
        t,
        (0, (500, 560, 1.42)),
        (2.6, (500, 565, 1.36)),
        (4.4, (600, 520, 1.12)),
        (6.0, (800, 440, 1.0)),
        (7.6, (820, 420, 0.98)),
        (9.0, (800, 440, 1.04)),
        (10, (800, 440, 1.05)),
    )
    with p.view(lerp(frame[0], x, 0.25 * follow), lerp(frame[1], y, 0.25 * follow), frame[2]):
        scene(p, t, x, y, angle, size)


def scene(p, t, x, y, angle, size):
    fade = 1 - 0.86 * S(t, 7.9, 9.2)
    axes(p, t, fade)
    chart(p, t, fade)

    # Contact shadow while the card rests on the page.
    rest = 1 - S(t, 4.3, 4.8)
    if rest > 0:
        p.oval(x + 10, y + 92 * size, 150 * size, 14, DENIM, 0, a=0.12 * rest)

    # Launch puff of pencil dust.
    for i, age, u, g in particles(t - LAUNCH + 0.08, 18, 31, 0.1, 0.8):
        pt = arc((440, 600), (440 + g.uniform(-160, 40), g.uniform(560, 690)), u, g.uniform(20, 90))
        p.circle(*pt, g.uniform(3, 9) * sin(pi * u), MILK, 1.2, BLUEPRINT, 1 - u)

    # Speed lines trail the dart in proportion to its velocity.
    v = speed(t) * (1 - S(t, 7.6, 8.3)) * S(t, LAUNCH - 0.1, LAUNCH + 0.2)
    if v > 60:
        heading = atan2(*reversed([c - d for c, d in zip(pose(t + 0.01)[:2], pose(t - 0.01)[:2])]))
        n = min(1, v / 600)
        with p.at(x, y, degrees(heading)):
            for j, off in enumerate((-46, -14, 22, 50)):
                L = (90 + 40 * (j % 2)) * n
                start = -150 * size - 12 * j
                p.line([(start, off * size), (start - L, off * size)], 2.4, INK, 0.9 * n)

    # The V's halo and sparkle when it lands.
    halo = S(t, 8.1, 9.0)
    if halo > 0:
        rays(p, 800, 318, 190 + 8 * sin(2 * t), 32, 0.1 * t, ORANGE, 1.6, halo)
        p.circle(800, 318, 172, None, 1.1, GOLD, 0.6 * halo)

    with p.at(x, y, angle, size):
        piece(p, t)

    sparkle(p, 868, 402, t, 8.35, 46, 0.7)
    sparkle(p, 712, 222, t, 8.55, 30, 0.6)

    # Title on the same paper.
    if t > TITLE:
        with p.at(800, 630, 0, 1, 0.3):
            p.circle(0, 0, 330 * S(t, TITLE - 0.3, TITLE + 0.6), PAPER, 0, a=0.85)
        imprint(p, "Velocity", 800, 600, 110, S(t, TITLE, TITLE + 0.9), INK, bold=True)
        imprint(p, "skills into momentum", 800, 668, 30, S(t, TITLE + 0.5, TITLE + 1.4), BLUEPRINT, mono=True)
        p.line([(640, 690), (960, 690)], 1.4, ORANGE, 0.9, u=S(t, TITLE + 0.9, TITLE + 1.6))
