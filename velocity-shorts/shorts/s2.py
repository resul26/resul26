"""Short 2: Open one front door (start bottom-up, then go top-down)."""

from math import cos, pi, sin, tau

from atlas.folio import (
    BLUSH,
    DEEP,
    GOLD,
    INK,
    LEMON,
    MILK,
    MINT,
    NAVY,
    NIGHT,
    NUT,
    ORANGE,
    PAPER,
    PINK,
    RUST,
    SKY,
    SLATE,
    STEEL,
    SUN,
    WHITE,
    WOOD,
    mix,
)
from atlas.gesture import S, bell, lerp, particles
from atlas.miniature import cog, person as tiny, sparkle
from shorts.common import SAFFRON, camera, chair, desk, laptop, person, screen_glow, smooth

TITLE = "Open one front door"
WARM = (255, 206, 120)
NOTE_COLS = [LEMON, BLUSH, (190, 222, 246), MINT]


def scene1(p, t):
    """A dim boardroom scores forty sticky-note ideas on the wall."""
    with camera(p, t, (0, (450, 700, 1.15)), (10, (450, 560, 1.55))):
        p.rect(-600, -600, 2100, 2800, (92, 96, 118), 0)
        p.rect(-600, 900, 2100, 1400, (70, 66, 80), 2)
        # Wall of forty ideas
        p.rect(110, 230, 680, 430, (120, 124, 146), 2)
        for i in range(40):
            r, c = divmod(i, 8)
            x, y = 140 + c * 82, 260 + r * 80
            score = S(t, 1.2 + 0.18 * i, 1.5 + 0.18 * i)
            with p.at(x + 30, y + 30, ((i * 37) % 9) - 4):
                p.rect(-30, -30, 60, 58, mix(NOTE_COLS[i % 4], (120, 120, 140), 0.35), 1.2)
                p.line([(-20, -14), (18, -14)], 1.4, INK, 0.5)
                p.line([(-20, -2), (10, -2)], 1.4, INK, 0.5)
                if score > 0:
                    n = (i * 7) % 5 + 1
                    for k in range(n):
                        p.line([(-20 + 7 * k, 10), (-18 + 7 * k, 22)], 1.6, (213, 61, 40), score)
        # Pendant lamp: a cone of cool light on the table
        p.line([(450, -600), (450, 640)], 1.5, INK)
        p.poly([(420, 640), (480, 640), (500, 668), (400, 668)], SLATE, 1.5)
        p.poly([(400, 668), (500, 668), (760, 980), (140, 980)], (220, 226, 240), 0, a=0.16)
        # Long table in perspective
        p.poly([(250, 880), (650, 880), (840, 1100), (60, 1100)], (120, 86, 60), 2)
        for k, (x, y, face) in enumerate([(170, 1010, 1), (300, 960, 1), (600, 960, -1), (730, 1010, -1)]):
            person(p, x, y, 1.6, t + k, shirt=[(70, 80, 110), (110, 70, 70), (80, 100, 90), (90, 90, 120)][k],
                   pants=NAVY, hair=[NUT, (40, 30, 30), (120, 90, 60), (60, 50, 40)][k], face=face, side=0.6,
                   hips=-30, feet=((12, 0), (18, 0)), hands=((20, -40), (24, -38 - 6 * bell(t, 3 + k, 0.4))),
                   look=(0.6, -2), smile=0.1, breathe=True)
        # Presenter scoring with a marker
        reach = 0.5 + 0.5 * sin(t * 3)
        person(p, 820, 760, 1.9, t, shirt=(60, 60, 80), pants=(40, 40, 50), hair=(50, 40, 40), face=-1, side=0.7,
               hands=((14, -50), (30 + 8 * reach, -90 - 10 * reach)), smile=0.0, glasses=True)
        p.rect(-600, -600, 2100, 2800, NIGHT, 0, a=0.12)


def tower(p, t, lit, door=0.0, night=0.0):
    """A big office tower. lit maps (col, row) to brightness 0..1."""
    x0, y0, cols, rows = 150, 120, 6, 11
    p.rect(x0 - 20, y0 - 20, 640, 980, mix((80, 84, 108), (52, 56, 80), night), 2.4)
    p.rect(x0 - 40, y0 - 40, 680, 26, mix(SLATE, NIGHT, night), 2)
    for r in range(rows):
        for c in range(cols):
            x, y = x0 + c * 100, y0 + r * 74
            k = lit.get((c, r), 0)
            col = mix(mix((60, 70, 100), (40, 46, 70), night), WARM, k)
            p.rect(x, y, 70, 50, col, 1.4)
            if k > 0:
                p.circle(x + 35, y + 25, 60, WARM, 0, a=0.12 * k)
    # Lobby and the front door
    p.rect(x0 - 20, 940, 640, 160, mix((70, 72, 96), (44, 48, 70), night), 2.4)
    p.rect(395, 960, 110, 140, mix((40, 44, 60), (30, 32, 46), night), 2)
    if door > 0:
        p.poly([(395, 1100), (505, 1100), (505 + 380 * door, 1500), (395 - 380 * door, 1500)], WARM, 0, a=0.45 * door)
        p.rect(395, 960, 110, 140, mix((40, 44, 60), WARM, door), 1.6)
        with p.at(395, 960, 0, 1 - 0.75 * door, 1):
            p.rect(0, 0, 110, 140, mix((70, 74, 96), (100, 80, 60), door), 2)
            p.dot(96, 74, 4, GOLD)


def dusk_sky(p, night=0.0, t=0):
    p.rect(-900, -900, 2700, 2000, mix((240, 176, 140), (40, 52, 92), night), 0)
    p.rect(-900, 200, 2700, 900, mix((250, 196, 150), (54, 66, 110), night), 0, a=0.6)
    for i in range(40):
        x, y = (i * 337) % 1800 - 450, (i * 191) % 700 - 300
        p.star(x, y, 3 + i % 4, MILK, night * (0.5 + 0.5 * sin(t * 2 + i)), 0, 4, 0)
    p.rect(-900, 1100, 2700, 1200, mix((150, 140, 130), (60, 60, 76), night), 2)


def scene2(p, t):
    """At dusk one safe front door swings open, warm light spills out and people walk in."""
    door = S(t, 3.6, 5.0)
    with camera(p, t, (0, (450, 620, 1.0)), (3, (450, 760, 1.12)), (10, (450, 980, 1.9))):
        dusk_sky(p, 0.45, t)
        tower(p, t, {}, door, 0.4)
        # People converge on the door.
        for i in range(10):
            start = 5.2 + i * 0.4
            u = S(t, start, start + 3.4)
            if t < start or u >= 1:
                continue
            side = -1 if i % 2 else 1
            x = lerp(450 + side * (420 + 40 * (i % 3)), 450 + side * 18, u)
            y = lerp(1420 - 30 * (i % 3), 1104, u)
            s = lerp(2.6, 1.3, u)
            tiny(p, x, y, s, t + i, [DEEP, RUST, (80, 140, 90), (150, 90, 150), ORANGE][i % 5], dir=-side, walk=1)


def invention(p, kind, x, y, t, k):
    if kind == 0:
        cog(p, x, y, 18 * k, 10, t * 1.5, GOLD, 4)
    elif kind == 1:
        with p.at(x, y - 10 * sin(t * 2), -8, k):
            p.poly([(-22, 0), (24, -4), (-10, 10)], MILK, 1.3)
            p.line([(-22, 0), (24, -4)], 1)
    elif kind == 2:
        p.circle(x, y - 10, 15 * k, LEMON, 1.4)
        p.rect(x - 7, y + 4, 14, 10 * k, SLATE, 1.2)
        for j in range(8):
            a = tau * j / 8 + t
            p.line([(x + 22 * cos(a), y - 10 + 22 * sin(a)), (x + 28 * cos(a), y - 10 + 28 * sin(a))], 1.4, ORANGE, k)
    else:
        with p.at(x, y, 0, k):
            p.rect(-16, -4, 32, 10, SLATE, 1.2)
            a = -40 + 30 * sin(t * 2)
            p.tube([(0, -4), (12 * cos(a / 57), -24), (22, -30 + 6 * sin(t * 3))], 4, ORANGE, 1.2)


def scene3(p, t):
    """Inside, a few people light up and build things nobody in the boardroom thought of."""
    on = {0: 3.2, 4: 4.0, 6: 5.0, 2: 6.2}
    with camera(p, t, (0, (170, 900, 2.3)), (3.6, (300, 1000, 2.0)), (7.0, (560, 980, 1.9)), (10, (450, 1080, 1.45))):
        p.rect(-900, -900, 2700, 1700, (62, 66, 92), 0)
        p.rect(-900, 780, 2700, 1500, (84, 84, 104), 2)
        for i in range(8):
            p.rect(-300 + i * 220, 150, 140, 380, (52, 58, 86), 1.6)
            p.rect(-290 + i * 220, 160, 120, 360, (76, 92, 140), 0, a=0.6)
        spots = [(120, 900), (450, 880), (780, 900), (230, 1110), (620, 1110), (60, 1330), (450, 1330), (840, 1330)]
        for i, (x, y) in enumerate(spots):
            k = S(t, on[i], on[i] + 0.5) if i in on else 0
            if k > 0:
                p.circle(x, y - 60, 130, WARM, 0, a=0.12 * k)
                p.circle(x, y - 60, 80, WARM, 0, a=0.16 * k)
            desk(p, x, y, 150, mix((90, 80, 90), (196, 152, 104), k), legs=True)
            # Lamp
            p.line([(x - 60, y), (x - 50, y - 70), (x - 20, y - 86)], 2.2, INK)
            p.poly([(x - 30, y - 92), (x - 6, y - 92), (x, y - 78), (x - 36, y - 78)], mix(SLATE, LEMON, k), 1.3)
            if i in on:
                person(p, x + 70, y + 40, 1.45, t + i, shirt=[DEEP, RUST, (80, 140, 90), (150, 90, 150)][i % 4],
                       pants=NAVY, hair=[NUT, (40, 30, 30), (150, 110, 70), (60, 50, 40)][i % 4], face=-1, side=0.7,
                       hips=-34, feet=((6, 0), (12, 0)), hands=((26, -42), (30 + 6 * sin(t * 4 + i), -46)),
                       smile=-0.1 + 1.0 * k, look=(1, 0))
                invention(p, list(on).index(i), x + 10, y - 26, t, k)
                sparkle(p, x + 10, y - 60, t, on[i] + 0.3, 30, 0.6)
            else:
                laptop(p, x + 20, y, 46, 0.1, 0)


def scene4(p, t):
    """At night a handful of lit windows form a path; a figure on the roof points to the brightest cluster."""
    lit = {(0, 9): 0.8, (1, 8): 0.8, (1, 6): 0.9, (2, 5): 0.9, (3, 4): 1, (3, 3): 1, (4, 2): 1, (4, 1): 1, (5, 1): 1, (4, 0): 1}
    path = [(185, 120 + 9 * 74 + 25), (285, 120 + 8 * 74 + 25), (285, 120 + 6 * 74 + 25), (385, 120 + 5 * 74 + 25),
            (485, 120 + 4 * 74 + 25), (485, 120 + 3 * 74 + 25), (585, 120 + 2 * 74 + 25), (585, 120 + 74 + 25)]
    with camera(p, t, (0, (560, 120, 2.2)), (4, (480, 380, 1.3)), (10, (450, 560, 0.95))):
        dusk_sky(p, 1, t)
        tower(p, t, lit, 1, 1)
        draw = S(t, 3.5, 8.5)
        p.line(path, 3, SAFFRON, 0.9, u=draw)
        for i, q in enumerate(path):
            if draw * (len(path) - 1) >= i:
                p.circle(*q, 7, SAFFRON, 1.2)
        p.circle(620, 145, 90 + 6 * sin(t * 3), WARM, 0, a=0.18)
        # Figure on the roof, pointing at the brightest cluster
        point = S(t, 1.0, 2.2)
        person(p, 250, 80, 1.6, t, shirt=(160, 60, 50), pants=NAVY, hair=NUT, face=1, side=0.5,
               hands=((-14, -46), (lerp(14, 34, point), lerp(-46, -70, point))), smile=0.8, look=(1, 0))


SCENES = [
    ("Most companies choose their AI projects in a boardroom. They score forty ideas before anyone has touched the real work.", scene1),
    ("There is a better first move. Open one safe front door to the tools, and let every single person walk inside.", scene2),
    ("Then simply watch. A few desks light up, and those people build things nobody in the boardroom would ever have imagined.", scene3),
    ("Those glowing windows become your map. Begin from the bottom, and only then go top-down, wherever the work will not get stuck.", scene4),
]
