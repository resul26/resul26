"""Short 5: Three laptops in the back of a car (choose how much control each task gets)."""

from math import cos, pi, sin, tau

from atlas.folio import (
    BARK,
    DEEP,
    GOLD,
    INK,
    LEMON,
    MILK,
    NAVY,
    ORANGE,
    PAPER,
    RED,
    RUST,
    SKY,
    SLATE,
    STEEL,
    WHITE,
    mix,
)
from atlas.gesture import S, bell, lerp
from atlas.lettering import imprint
from atlas.miniature import sparkle
from shorts.common import SAFFRON, TEAL_GLOW, camera, dial, laptop, person, screen_glow, sun, wheel, window

TITLE = "Three laptops in the back of a car"
MATT = dict(shirt=(46, 46, 52), pants=(60, 64, 80), hair=(50, 40, 34), specs_up=True)
CARS = [(213, 61, 40), (64, 96, 146), (236, 171, 63), (220, 224, 230), (60, 120, 100), (150, 90, 150)]
TAIL = (240, 60, 50)


def road(p, t, gold=1.0):
    p.rect(-900, -900, 2700, 1900, mix((200, 228, 242), (252, 196, 130), gold), 0)
    sun(p, 450, 380, 70, t, (255, 176, 60))
    for i, c in enumerate([(244, 170, 110), (236, 150, 100)]):
        p.rect(-900, 330 + 40 * i, 2700, 80, c, 0, a=0.4)
    # Skyline
    for i in range(14):
        h = 60 + (i * 47) % 90
        p.rect(-300 + i * 110, 430 - h, 90, h, (190, 140, 130), 0, a=0.6)
    p.rect(-900, 430, 2700, 1800, (176, 160, 150), 1.6)
    p.poly([(400, 430), (500, 430), (1500, 2200), (-600, 2200)], (120, 116, 124), 2)
    for lane in (-1, 1):
        for k in range(14):
            u0, u1 = k / 14, (k + 0.5) / 14
            f = lambda u: (450 + lane * 50 * (1 + 20 * u ** 2), 430 + 1700 * u ** 2)
            p.line([f(u0), f(u1)], 2 + 6 * u0, WHITE, 0.8)


def car_back(p, x, y, s, col, lights=1.0, inside=None, t=0.0):
    """Rear view of a hatchback, wheels on y."""
    with p.at(x, y, 0, s):
        p.oval(0, 2, 60, 6, INK, 0, a=0.2)
        for wx in (-40, 40):
            p.rect(wx - 11, -14, 22, 16, INK, 0)
        body = p.poly([(-58, -14), (-60, -54, -50, -64), (50, -64), (60, -54, 58, -14)], col, 2)
        roof = [(-44, -64), (-36, -104, 36, -104), (44, -64)]
        p.poly(roof, mix(col, INK, 0.1), 2)
        glass = [(-36, -68), (-30, -98, 30, -98), (36, -68)]
        q = p.poly(glass, (70, 90, 110), 1.2)
        if inside:
            with p.clip(q):
                inside(p, t)
        p.line([(-30, -92), (-18, -96)], 1.4, WHITE, 0.6)
        for lx in (-48, 48):
            p.rect(lx - 9, -50, 18, 10, mix(RED, TAIL, lights), 1.2)
            if lights:
                p.circle(lx, -45, 20, TAIL, 0, a=0.18 * lights)
        p.rect(-18, -36, 36, 12, WHITE, 1)


def tiny_backseat(p, t):
    p.rect(-60, -110, 120, 60, (60, 70, 90), 0)
    for i, lx in enumerate((-20, 0, 20)):
        p.circle(lx, -76, 16, (190, 230, 255), 0, a=0.25)
        p.rect(lx - 7, -80, 14, 9, (190, 230, 255), 0.6)
    p.circle(0, -88, 7, (240, 180, 130), 0.8)
    p.oval(0, -70, 12, 10, MATT["shirt"], 0.8)


def scene1(p, t):
    """Golden-hour traffic; through the rear window, three glowing laptops in a back seat."""
    with camera(p, t, (0, (450, 800, 1.0)), (4, (450, 880, 1.25)), (10, (450, 1010, 3.2))):
        road(p, t)
        for i, (x, y, s) in enumerate([(300, 520, 0.45), (600, 540, 0.48), (380, 640, 0.7), (640, 700, 0.8), (190, 760, 0.95), (720, 900, 1.25)]):
            car_back(p, x, y, s, CARS[i], 0.6 + 0.4 * sin(t * 2 + i), t=t)
        car_back(p, 430, 1120, 2.2, (238, 236, 228), 0.9, tiny_backseat, t)


def scene2(p, t):
    """One laptop works alone, one he checks every few minutes, one he works on with it."""
    creep = S(t, 7.6, 9.2)
    with camera(p, t, (0, (450, 860, 1.25)), (5, (450, 880, 1.45)), (10, (450, 860, 1.3))):
        p.rect(-900, -900, 2700, 1900, (40, 44, 58), 0)
        # Side windows with traffic rolling past.
        for wx in (-40, 640):
            q = p.rect(wx, 300, 300, 330, (250, 196, 140), 2)
            with p.clip([(wx, 300), (wx + 300, 300), (wx + 300, 630), (wx, 630)]):
                sun(p, wx + 150, 380, 30, t, (255, 176, 60))
                off = -120 * creep
                for k in range(3):
                    p.rect(wx - 60 + k * 170 + off, 520, 150, 80, CARS[k + (wx > 0) * 3], 1.6)
                    p.rect(wx - 40 + k * 170 + off, 480, 100, 44, mix(CARS[k], INK, 0.2), 1.4)
        # Back seat
        p.rect(-200, 640, 1300, 600, (90, 70, 60), 2)
        p.rect(-200, 980, 1300, 600, (110, 86, 70), 2)
        person(p, 450, 1000, 3.2, t, side=0.0, hips=-30, feet=((-14, 16), (14, 16)),
               hands=((-30, -36), (lerp(30, 44, 0.5 + 0.5 * sin(t * 14)), -36)), smile=0.6,
               look=(1.2 * sin(t * 0.9), 0), **MATT)
        # Left: works by itself. Centre: monitored. Right: collaboration.
        laptop(p, 170, 1010, 170, 1, 1, t, "bar", seed=0)
        laptop(p, 450, 1100, 150, 1, 1, t, "chart")
        laptop(p, 730, 1010, 170, 1, 1, t, "code", seed=3)
        for i, c in enumerate((2.2, 4.8, 7.0)):
            sparkle(p, 450, 980, t, c, 30, 0.5)
        imprint(p, "AUTO", 170, 1060, 22, 1, WHITE, bold=True, mono=True)
        imprint(p, "CHECK", 450, 1150, 22, 1, WHITE, bold=True, mono=True)
        imprint(p, "WITH ME", 730, 1060, 22, 1, WHITE, bold=True, mono=True)


def car_top(p, x, y, s, col, t):
    with p.at(x, y, 0, s):
        p.oval(0, 6, 40, 70, INK, 0, a=0.18)
        p.rect(-38, -70, 76, 140, col, 2, r=22)
        p.rect(-30, -40, 60, 30, (70, 90, 110), 1.4, r=6)
        p.rect(-30, 26, 60, 22, (70, 90, 110), 1.4, r=6)
        for hx in (-26, 26):
            p.rect(hx - 6, -70, 12, 6, LEMON, 1)


def steering(p, x, y, r, angle, hands):
    with p.at(x, y, angle):
        p.circle(0, 0, r, None, 7, INK)
        p.circle(0, 0, r * 0.25, SLATE, 1.4)
        for a in (pi / 2, pi * 7 / 6, -pi / 6):
            p.line([(0, 0), (r * cos(a), r * sin(a))], 5, INK)
    for k in range(hands):
        hx = x + (-1 if k == 0 else 1) * r
        p.circle(hx, y, 16, (240, 180, 130), 1.6)


def scene3(p, t):
    """Parking sensors, lane assist, cruise control, self-driving: each hands the car more."""
    cuts = (0.0, 3.4, 4.8, 6.2, 10.0)
    stage = max([0] + [i for i in range(4) if t >= cuts[i]])
    k = min(1.0, max(0.0, (t - cuts[stage]) / (cuts[stage + 1] - cuts[stage])))
    with camera(p, t, (0, (450, 820, 1.0)), (10, (450, 800, 1.05))):
        p.rect(-900, -900, 2700, 2700, (170, 166, 160), 0)
        p.rect(170, -900, 360, 2700, (110, 108, 118), 2)
        for j in range(16):
            yy = (j * 120 + t * 160 * (stage > 0)) % 1920 - 200
            p.rect(345, yy, 10, 60, WHITE, 0)
        cy = 900
        car_top(p, 350, cy, 2.1, (238, 236, 228), t)
        if stage == 0:
            for i in range(4):
                r = 60 + 40 * ((t * 1.5 + i * 0.25) % 1)
                p.line([(350 - r, cy + 150 + r * 0.3), (350, cy + 150 + r * 0.6, 350 + r, cy + 150 + r * 0.3)], 3, ORANGE, 1 - ((t * 1.5 + i * 0.25) % 1))
        if stage == 1:
            for lx in (184, 516):
                p.line([(lx, -100), (lx, 1700)], 6, TEAL_GLOW, 0.5 + 0.5 * sin(t * 6))
        if stage == 2:
            imprint(p, "100", 350, cy + 230, 40, 1, INK, bold=True, mono=True)
            p.circle(350, cy + 216, 44, None, 3, SAFFRON)
        if stage == 3:
            for i in range(5):
                p.line([(330 + 10 * i, cy - 160 - 30 * i), (360 + 10 * i, cy - 200 - 30 * i)], 2, TEAL_GLOW, 0.6)
        # Wheel inset: fewer hands each stage.
        p.circle(720, 470, 130, MILK, 2.4)
        hands = [2, 2, 1, 0][stage]
        ang = 30 * sin(t * 1.4) if stage == 3 else 6 * sin(t * 2)
        steering(p, 720, 470, 78, ang, hands)
        # Autonomy ladder
        labels = ["PARK SENSORS", "LANE ASSIST", "CRUISE", "SELF-DRIVING"]
        for i, lab in enumerate(labels):
            on = 1 if i < stage else S(k, 0, 0.2) if i == stage else 0
            y = 1080 - i * 90
            p.rect(570, y - 34, 300, 62, mix(MILK, LEMON, on), 2, r=10)
            imprint(p, lab, 720, y + 9, 26, 1, INK, bold=True, mono=True)


def scene4(p, t):
    """At a glass wall, five task cards, five dials: each set deliberately."""
    tasks = [("INBOX TRIAGE", 0.95), ("WEEKLY REPORT", 0.7), ("CLIENT EMAIL", 0.45), ("PRICING", 0.2), ("HIRING CALL", 0.0)]
    with camera(p, t, (0, (450, 800, 1.0)), (10, (470, 780, 1.12))):
        p.rect(-900, -900, 2700, 2700, (226, 232, 236), 0)
        p.rect(-900, 1150, 2700, 1200, (170, 160, 150), 2)
        p.rect(40, 200, 600, 900, (210, 236, 246), 2.4)
        p.rect(40, 200, 600, 900, WHITE, 0, a=0.25)
        for i, (name, level) in enumerate(tasks):
            y = 260 + i * 166
            start = 1.0 + i * 1.6
            k = S(t, start, start + 1.0)
            p.rect(80, y, 520, 138, WHITE, 2, r=10)
            imprint(p, name, 290, y + 80, 34, 1, INK, bold=True)
            dial(p, 530, y + 69, 50, lerp(0.5, level, k))
            if 0 < k < 1:
                sparkle(p, 530, y + 30, t, start + 0.9, 26, 0.5)
        # Matt reaches to the dial being set.
        i = min(4, max(0, int((t - 1.0) / 1.6)))
        y = 260 + i * 166 + 69
        person(p, 680, 1170, 3.2, t, face=-1, side=0.5, hands=((-16, -46), (-44, max(-110, (y - 1170) / 3.2))), smile=0.6, look=(-1, 0), **MATT)


SCENES = [
    ("Recently I sat in the back of a car in traffic, with three laptops open and three different AI agents running at once.", scene1),
    ("One I ignored for half an hour, another I monitored every few minutes, and the third needed me collaborating right alongside.", scene2),
    ("We already drive this way, with parking sensors, lane assist, cruise control and self-driving, each handing the car more responsibility.", scene3),
    ("Yet businesses treat AI as all or nothing, so choose deliberately how much control each task deserves, as you would behind the wheel.", scene4),
]
