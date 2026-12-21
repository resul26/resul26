"""Short 3: TRADS, the tortoise rollover alarm (connect AI to what kids already care about)."""

from math import cos, pi, sin, tau

from atlas.folio import (
    BARK,
    DEEP,
    GOLD,
    GRASS,
    GREEN,
    INK,
    LEAF,
    LEMON,
    MILK,
    NAVY,
    NUT,
    OCHRE,
    ORANGE,
    PAPER,
    PINE,
    RED,
    SAND,
    SKY,
    SLATE,
    STEEL,
    SUN,
    WHITE,
    WOOD,
    mix,
)
from atlas.gesture import S, bell, lerp, particles
from atlas.lettering import imprint
from atlas.miniature import cloud, sparkle
from shorts.common import SAFFRON, camera, desk, laptop, person, screen_glow, sun, walk_cycle, window

TITLE = "TRADS, the tortoise rollover alarm"
TK = dict(shirt=(76, 166, 68), pants=(90, 110, 140), hair=(110, 70, 40), style="messy")
DAD = dict(shirt=(150, 190, 228), pants=(60, 64, 80), hair=(50, 40, 34), specs_up=True)
SHELL = (186, 150, 82)


def tortoise(p, x, y, s=1.0, t=0.0, flip=0.0, paddle=0.0, col=SHELL, head=1.0):
    """Side view facing +x, belly at y. flip=1 lies on its back."""
    with p.at(x, y, 0, s):
        p.oval(0, 2, 40, 5, INK, 0, a=0.14)
        with p.at(0, -16 * flip, 180 * flip):
            legs = [(-24, 0), (-10, 0), (12, 0), (24, 0)]
            for i, (lx, ly) in enumerate(legs):
                kick = paddle * 6 * sin(t * 14 + i * 1.7)
                p.tube([(lx, -6), (lx + kick, 6 + 2 * paddle * cos(t * 14 + i))], 7, (150, 140, 96), 1.1)
            hx = 36 + 4 * head
            p.tube([(26, -8), (hx, -14 - 2 * sin(t * 1.5) * (1 - paddle))], 8, (156, 146, 100), 1.1)
            p.oval(hx + 4, -15, 7, 6, (156, 146, 100), 1.1)
            p.dot(hx + 7, -17, 1.2)
            shell = p.poly([(-34, -4), (-34, -40, 34, -40, 34, -4), (0, 0, -34, -4)], col, 1.8)
            with p.clip(shell):
                for i, (sx, sy, r) in enumerate([(-18, -18, 7), (0, -24, 8), (18, -18, 7), (-6, -10, 5), (10, -9, 5), (-26, -8, 4), (26, -8, 4)]):
                    p.oval(sx, sy, r * 1.2, r, mix(col, (70, 50, 30), 0.55), 0.8, INK, 0.9)
                    p.oval(sx, sy, r * 0.6, r * 0.5, mix(col, LEMON, 0.4), 0)
            p.line([(-34, -4), (34, -4)], 2.2, mix(col, INK, 0.3))


def printed(p, x, y, s, k=1.0):
    """A tiny 3D-printed green tortoise."""
    if k <= 0:
        return
    with p.at(x, y, 0, s * (0.7 + 0.3 * k)):
        p.poly([(-12, 0), (-12, -14, 12, -14, 12, 0)], mix(PAPER, (90, 190, 90), k), 1.2)
        p.dot(15, -4, 3.2, (90, 190, 90))
        for lx in (-8, 7):
            p.line([(lx, 0), (lx, 3)], 2.6, (60, 150, 70))


def printer(p, x, y, t, layer):
    with p.at(x, y):
        p.rect(-80, -170, 160, 170, (60, 64, 76), 2)
        p.rect(-70, -160, 140, 150, (200, 220, 232), 1.2)
        p.rect(-60, -22, 120, 10, SLATE, 1.2)
        nx = 32 * sin(t * 6)
        hy = -32 - 16 * layer
        p.line([(-70, hy - 12), (70, hy - 12)], 2.4, INK)
        p.rect(nx - 10, hy - 22, 20, 14, ORANGE, 1.2)
        p.poly([(nx - 4, hy - 8), (nx + 4, hy - 8), (nx, hy - 2)], INK, 0)
        with p.clip([(-60, -22), (60, -22), (60, hy), (-60, hy)]):
            printed(p, 0, -22, 2.2, 1)
        p.circle(52, -150, 3, (88, 214, 196))
        for i in range(3):
            p.line([(nx + 14 + 4 * i, hy - 18), (nx + 18 + 4 * i, hy - 26)], 1, INK, 0.4 * (0.5 + 0.5 * sin(t * 9 + i)))


def scene1(p, t):
    """At his desk TK prints thirty tiny tortoises; his own tortoise watches from a box."""
    with camera(p, t, (0, (430, 880, 1.6)), (10, (470, 900, 1.95))):
        p.rect(-900, -900, 2700, 1900, (226, 232, 214), 0)
        window(p, 70, 380, 300, 330, (196, 226, 240), WHITE, 4)
        p.rect(-900, 1000, 2700, 1200, (176, 150, 116), 2)
        desk(p, 480, 960, 560)
        printer(p, 620, 958, t, S(t, 0, 10) % 1)
        # Rows of tiny tortoises appear as the printer runs.
        for i in range(30):
            r, c = divmod(i, 10)
            k = S(t, 0.3 + i * 0.26, 0.6 + i * 0.26)
            printed(p, 245 + c * 30 + r * 8, 954 - r * 16, 0.9, k)
        # TK at the desk, leaning in.
        p.rect(200, 1030, 110, 12, SLATE, 1.4)
        for lx in (210, 298):
            p.line([(lx, 1042), (lx, 1160)], 3, INK)
        person(p, 260, 1100, 2.3, t, side=0.8, hips=-34, feet=((14, 0), (20, 0)),
               hands=((28, -50), (34, -56 + 3 * sin(t * 3))), lean=6, smile=0.8, look=(1, -1), **TK)
        # The real tortoise watches from its box.
        p.rect(470, 1080, 200, 90, mix(WOOD, INK, 0.2), 2)
        tortoise(p, 560, 1090, 1.3, t, head=0.6 + 0.4 * sin(t * 0.8))
        p.rect(470, 1092, 200, 80, WOOD, 2)
        p.line([(480, 1112), (660, 1112)], 1.2, mix(WOOD, INK, 0.4))


def pen(p, x0, x1, y):
    for i in range(int((x1 - x0) / 60) + 1):
        px = x0 + i * 60
        p.rect(px - 5, y - 70, 10, 74, WOOD, 1.4)
    p.rect(x0, y - 60, x1 - x0, 8, mix(WOOD, PAPER, 0.15), 1.3)
    p.rect(x0, y - 28, x1 - x0, 8, mix(WOOD, PAPER, 0.15), 1.3)


def backyard(p, t, gold=0.0):
    p.rect(-900, -900, 2700, 1700, mix((200, 228, 242), (252, 200, 140), gold), 0)
    sun(p, 760, 260 + 260 * gold, 60, t, mix(SUN, (255, 160, 70), gold))
    for i, (cx, cy) in enumerate([(160, 230), (520, 170)]):
        cloud(p, cx + 6 * t, cy, 1.4)
    # Shed at the left, house edge at the right.
    p.rect(-260, 420, 420, 380, mix((150, 110, 80), (170, 110, 70), gold), 2)
    p.poly([(-290, 420), (-50, 300), (190, 420)], mix(BARK, RED, 0.2), 2)
    p.rect(40, 560, 100, 240, (70, 50, 40), 2)
    p.rect(-200, 500, 130, 110, mix(SKY, LEMON, gold), 2)
    p.rect(-900, 800, 2700, 1400, mix(GRASS, (200, 180, 100), gold * 0.6), 1.6)
    for i in range(60):
        gx, gy = (i * 157) % 1400 - 200, 830 + (i * 73) % 600
        p.line([(gx, gy), (gx + 3, gy - 12)], 1.4, mix(LEAF, PINE, 0.4))


def scene2(p, t):
    """In the backyard a tortoise lies on its back; TK kneels at the fence, worried."""
    with camera(p, t, (0, (520, 1060, 1.5)), (10, (540, 1100, 2.0))):
        backyard(p, t)
        pen(p, 200, 1000, 1010)
        tortoise(p, 640, 1150, 1.9, t, flip=1, paddle=1)
        for k in range(3):
            a = 0.5 + 0.5 * sin(t * 5 + k)
            p.line([(570 + 30 * k, 1060 - 10 * k), (560 + 30 * k, 1040 - 10 * k)], 2, INK, 0.6 * a)
        # Kneeling at the fence, hands on the rail.
        person(p, 380, 1190, 2.3, t, side=0.6, hips=-30, feet=((-8, 0), (14, -2)), hands=((30, -30), (36, -32)),
               smile=-0.9, look=(1, 1), **TK)


def scene3(p, t):
    """In the shed: camera on a stick, a laptop, a model that spots the rollover. They call it TRADS."""
    detect = S(t, 5.9, 6.5)
    with camera(p, t, (0, (450, 820, 1.4)), (6.5, (470, 840, 1.55)), (10, (540, 840, 2.4))):
        p.rect(-900, -900, 2700, 1900, (120, 92, 70), 0)
        for i in range(14):
            p.line([(-200 + i * 90, -900), (-200 + i * 90, 1000)], 1.4, mix((120, 92, 70), INK, 0.3))
        q = window(p, 120, 360, 300, 260, (200, 232, 200), WOOD, 2)
        with p.clip([(120, 360), (420, 360), (420, 620), (120, 620)]):
            p.rect(120, 500, 300, 120, GRASS, 0)
            tortoise(p, 280, 560, 0.7, t, flip=1, paddle=1)
        # Camera on a stick, pointing out of the window.
        p.line([(470, 960), (470, 560)], 4, SLATE)
        p.rect(445, 520, 50, 36, INK, 1.4)
        p.circle(445, 538, 10, (60, 120, 160), 1.4)
        p.circle(495, 526, 4, (213, 61, 40), 0, a=0.5 + 0.5 * sin(t * 6))
        p.rect(-900, 960, 2700, 1200, (90, 70, 56), 2)
        desk(p, 520, 960, 520, (150, 112, 80))
        for i, (bx, by) in enumerate([(320, 940), (350, 944)]):
            p.rect(bx, by, 22, 16, [RED, GOLD][i], 1.2)
        # Laptop with the detection box.
        with p.at(560, 958):
            laptop(p, 0, 0, 170, 1, 1, t, content="none")
            with p.at(0, -62):
                tortoise(p, 0, 14, 0.55, t, flip=1, paddle=1)
                if detect > 0:
                    p.rect(-26, -14, 52, 36, None, 2, (213, 61, 40), detect)
                    p.rect(-26, -26, 46, 12, (213, 61, 40), 0, a=detect)
                    imprint(p, "TRADS", -3, -16, 10, detect, WHITE, bold=True, mono=True)
                    sparkle(p, 30, -28, t, 6.4, 20, 0.5)
        # Dad and TK lit by the screen.
        typing = 0.5 + 0.5 * sin(t * 12)
        person(p, 740, 1130, 2.4, t, face=-1, side=0.7, hips=-34, feet=((10, 0), (16, 0)),
               hands=((40, -44 + 2 * typing), (44, -42 - 2 * typing)), smile=0.6, look=(1, 0), **DAD)
        person(p, 380, 1110, 1.95, t, side=0.8, hips=-34, feet=((10, 0), (16, 0)),
               hands=((26, -50), (30, -58 + 8 * detect)), smile=0.2 + 0.8 * detect, look=(1, 0), **TK)
        screen_glow(p, 560, 900, 200, (190, 230, 255), 0.7)


def phone(p, x, y, s, t, buzz=1.0):
    with p.at(x + buzz * 2 * sin(t * 60), y, 0, s):
        p.rect(-10, -18, 20, 36, INK, 1.2)
        p.rect(-8, -15, 16, 28, mix(SKY, (250, 120, 100), buzz), 0)
        if buzz > 0:
            for side in (-1, 1):
                for k in (0, 1):
                    p.line([(side * (14 + 5 * k), -8), (side * (16 + 5 * k), 0, side * (14 + 5 * k), 8)], 1.4, INK, buzz)


def scene4(p, t):
    """Golden hour: the phone buzzes, TK runs out and flips the tortoise back; Dad smiles from the shed."""
    buzz = S(t, 0.4, 0.6) * (1 - S(t, 2.4, 2.8))
    run = S(t, 2.2, 6.2)
    flip = 1 - S(t, 6.6, 7.8)
    with camera(p, t, (0, (250, 860, 1.6)), (3, (420, 960, 1.35)), (7.5, (620, 1020, 1.6)), (10, (560, 1000, 1.45))):
        backyard(p, t, gold=1)
        pen(p, 480, 980, 1110)
        tortoise(p, 760, 1070, 1.6, t, flip=flip, paddle=flip)
        # Dad in the shed doorway.
        person(p, 92, 800, 2.0, t, face=1, side=0.3, hands=((-16, -48), (-10, -76)), smile=0.9, look=(1, 0), **DAD)
        # TK runs from the shed to the pen, then kneels to help.
        x = lerp(220, 660, run)
        y = lerp(880, 1120, run)
        if run < 1:
            feet, hands = walk_cycle(t * 11, 18, 12, 16, -48)
            person(p, x, y, 2.2, t, side=0.9, feet=feet, hands=hands, lean=10 * (run > 0), smile=-0.2, **TK)
            phone(p, x + 30, y - 120, 1.2, t, buzz)
        else:
            help_ = 1 - flip
            person(p, 660, 1130, 2.2, t, side=0.6, hips=-30, feet=((-8, 0), (14, -2)),
                   hands=((36, -20 + 10 * help_), (40, -18 + 10 * help_)), smile=-0.3 + 1.2 * help_, look=(1, 1), **TK)
        sparkle(p, 760, 1000, t, 7.9, 40, 0.8)
        if t > 7.9:
            for i, age, u, g in particles(t - 7.9, 10, 9, 0.6, 1.4):
                p.star(760 + g.uniform(-90, 90), 1000 - 80 * u, 6 * (1 - u), LEMON, 1 - u, 0, 4, u)


SCENES = [
    ("My son TK three-D printed thirty tiny tortoises for every kid in his class, all because his own pet tortoise was turning one.", scene1),
    ("Then one afternoon he came to me worried, because tortoises occasionally roll onto their backs and struggle to turn themselves over.", scene2),
    ("So, out in the shed, we grabbed a camera, wrote some code, and trained a model to spot it. He calls it TRADS.", scene3),
    ("So don't force AI on your children. Connect it to whatever they already care about, and eventually, they'll be teaching you.", scene4),
]
