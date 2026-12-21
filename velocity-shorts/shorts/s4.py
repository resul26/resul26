"""Short 4: Are we all going to lose our jobs? (every role transforms, everyone learns through their work)."""

from math import pi, sin

from atlas.folio import (
    BARK,
    DEEP,
    GOLD,
    INK,
    LEAF,
    LEMON,
    MILK,
    NAVY,
    NUT,
    ORANGE,
    PAPER,
    PINE,
    RUST,
    SKY,
    SLATE,
    STEEL,
    WHITE,
    WOOD,
    mix,
)
from atlas.gesture import S, bell, lerp
from atlas.lettering import imprint
from atlas.miniature import sparkle
from shorts.common import TEAL_GLOW, camera, chair, desk, laptop, person, screen_glow, walk_cycle, window

TITLE = "Are we all going to lose our jobs?"
MATT = dict(shirt=(150, 190, 228), pants=(60, 64, 80), hair=(50, 40, 34), specs_up=True)
SENIOR = dict(shirt=(140, 142, 150), pants=(56, 60, 76), hair=(70, 50, 40), beard=True, hood=True, headphones=True)
DEVS = [
    dict(shirt=(170, 80, 70), pants=NAVY, hair=(40, 30, 30)),
    dict(shirt=(90, 130, 100), pants=(70, 60, 60), hair=(150, 110, 70), style="long"),
    dict(shirt=(200, 160, 80), pants=NAVY, hair=(30, 26, 24)),
    dict(shirt=(110, 100, 160), pants=(60, 60, 70), hair=(90, 60, 40), style="long"),
    dict(shirt=(60, 110, 150), pants=(60, 60, 70), hair=NUT),
]


def room(p, t, warm=0.0):
    p.rect(-900, -900, 2700, 1900, mix((206, 210, 214), (238, 232, 218), warm), 0)
    p.rect(-900, 1000, 2700, 1200, mix((150, 150, 160), (190, 170, 140), warm), 2)


def code_screen(p, x, y, w, h, t, k=1.0):
    p.rect(x - 6, y - 6, w + 12, h + 12, INK, 2)
    q = p.rect(x, y, w, h, (28, 40, 60), 0)
    with p.clip([(x, y), (x + w, y), (x + w, y + h), (x, y + h)]):
        for j in range(22):
            yy = y + h - ((t * 60 + j * 22) % (h + 30))
            ln = 40 + (j * 53) % (w - 80)
            ind = 20 * (j % 3)
            p.line([(x + 16 + ind, yy), (x + 16 + ind + ln, yy)], 4, [TEAL_GLOW, (240, 200, 110), (180, 200, 240)][j % 3], k)


def scene1(p, t):
    """February 2023: excited about AI writing code, met with folded arms."""
    with camera(p, t, (0, (450, 760, 1.25)), (10, (470, 780, 1.45))):
        room(p, t)
        code_screen(p, 60, 330, 420, 260, t)
        # Calendar on the wall
        p.rect(610, 330, 150, 150, WHITE, 1.8)
        p.rect(610, 330, 150, 40, (213, 61, 40), 0)
        imprint(p, "FEB", 685, 362, 26, 1, WHITE, bold=True, mono=True)
        imprint(p, "2023", 685, 440, 44, 1, INK, bold=True)
        # Matt, beaming, gesturing at the screen.
        wave = 0.5 + 0.5 * sin(t * 3)
        person(p, 560, 900, 3.0, t, face=-1, side=0.5, hands=((-30, -74 - 8 * wave), (16, -48)), smile=1.0, look=(-1, 0), **MATT)
        # Rows of developers with folded arms, trading glances.
        for i, (x, y, s) in enumerate([(120, 1150, 2.6), (330, 1170, 2.7), (540, 1190, 2.8), (760, 1180, 2.7), (900, 1150, 2.6)]):
            glance = sin(t * 0.9 + i * 1.3)
            chair(p, x + 10, y, s * 0.9)
            person(p, x, y - 6, s, t + i, face=-1, side=0.35, hips=-34, feet=((-8, 0), (8, 0)),
                   hands=((-6, -52), (6, -52)), crossed=1, smile=-0.6, look=(1.5 * glance, 0),
                   **(SENIOR if i == 2 else DEVS[i]))


def scene2(p, t):
    """The senior developer raises a hand; the room goes still; Matt's smile fades."""
    raise_ = S(t, 0.8, 3.0)
    fade = S(t, 5.8, 8.2)
    with camera(p, t, (0, (540, 1000, 1.45)), (3.2, (545, 980, 1.8)), (6.0, (555, 800, 2.2)), (10, (555, 790, 2.4))):
        room(p, t)
        code_screen(p, 60, 330, 420, 260, t * (1 - 0.8 * fade), 1 - 0.5 * fade)
        person(p, 560, 900, 3.0, t, face=-1, side=0.5,
               hands=((-30 + 20 * fade, lerp(-78, -44, fade)), (16, -48)), smile=lerp(1.0, -0.4, fade), look=(-1, lerp(0, 1.5, fade)), **MATT)
        # The remote, lowering with the hand.
        for i, (x, y, s) in enumerate([(120, 1150, 2.6), (330, 1170, 2.7), (540, 1190, 2.8), (760, 1180, 2.7), (900, 1150, 2.6)]):
            chair(p, x + 10, y, s * 0.9)
            if i == 2:
                person(p, x, y - 6, s, t, face=-1, side=0.35, hips=-34, feet=((-8, 0), (8, 0)),
                       hands=((-6, -52), (lerp(6, 8, raise_), lerp(-52, -110, raise_))), crossed=1 - raise_,
                       smile=-0.4, look=(-1, 0), **SENIOR)
            else:
                person(p, x, y - 6, s, t + i, face=-1, side=0.35, hips=-34, feet=((-8, 0), (8, 0)),
                       hands=((-6, -52), (6, -52)), crossed=1, smile=-0.6, look=(lerp(0, 1.5 if x < 540 else -1.5, raise_), 0),
                       breathe=False, **DEVS[i])


def office(p, t, rows, people, glow, warm=0.0, busy=0.0):
    room(p, t, warm)
    for i in range(5):
        window(p, -220 + i * 260, 220, 180, 300, mix((196, 222, 240), (210, 236, 250), warm), WHITE, 4)
    spots = [(x, y) for y in rows for x in (120, 450, 780)]
    for i, (x, y) in enumerate(spots):
        desk(p, x, y, 200)
        g = glow(i)
        laptop(p, x - 10, y, 70, min(1, g * 1.5), g, t, "code" if i % 2 else "chart", seed=i)
        if g > 0:
            p.circle(x - 10, y - 30, 110, TEAL_GLOW, 0, a=0.12 * g)
        if people(i):
            look = 0.5 + 0.5 * g
            person(p, x + 70, y + 80, 1.8, t + i, face=-1, side=0.7, hips=-34, feet=((8, 0), (14, 0)),
                   hands=((40, -50 + 6 * g), (46, -48 - 4 * g + 3 * busy * sin(t * 9 + i))), lean=8 * g,
                   smile=-0.2 + 0.9 * g, look=(1, 0), **DEVS[i % 5])


def scene3(p, t):
    """Every role transforms: Matt walks the floor and the laptops light up, one by one."""
    with camera(p, t, (0, (300, 900, 1.6)), (5, (520, 1000, 1.5)), (10, (500, 1100, 1.15))):
        office(p, t, (880, 1160), lambda i: True, lambda i: S(t, 1.0 + 1.1 * i, 1.6 + 1.1 * i))
        x = lerp(120, 780, S(t, 0.5, 9.5))
        feet, hands = walk_cycle(t * 6, 10, 6, 8, -46)
        person(p, x, 1060, 2.7, t, side=0.85, feet=feet, hands=hands, smile=0.7, look=(1, 0), **MATT)


def scene4(p, t):
    """Today: a busier, brighter floor; the senior developer coaches; Matt watches from the doorway."""
    with camera(p, t, (0, (450, 980, 1.05)), (10, (520, 1060, 1.5))):
        office(p, t, (820, 1040, 1260), lambda i: i not in (4,), lambda i: 1, warm=1, busy=1)
        # Senior dev, smiling, coaching a younger colleague at the centre desk.
        x, y = 450, 1040
        person(p, x + 150, y + 80, 2.2, t, face=-1, side=0.6, hands=((-20, -60), (-48, -70 + 4 * sin(t * 2))),
               smile=1.0, look=(-1, 1), **SENIOR)
        person(p, x + 60, y + 80, 1.8, t, face=-1, side=0.7, hips=-34, feet=((8, 0), (14, 0)),
               hands=((40, -44), (46, -46)), smile=0.8, look=(1, 0), shirt=(240, 150, 120), pants=NAVY, hair=(40, 30, 30), style="long")
        # Matt in the doorway.
        p.rect(-60, 640, 150, 380, (120, 92, 70), 2)
        p.rect(-46, 654, 122, 366, (246, 236, 214), 0)
        person(p, 15, 1010, 2.4, t, face=1, side=0.3, hands=((-14, -46), (14, -46)), smile=0.9, look=(1, 0), **MATT)
        sparkle(p, x + 40, y - 60, t, 5.5, 34, 0.7)


SCENES = [
    ("Back in February twenty twenty-three, I gathered our developers to share my excitement about ChatGPT writing code, and was met with folded arms.", scene1),
    ("Our most senior developer asked whether everybody in that room was going to lose their job, and honestly, I'd felt that same dread.", scene2),
    ("So I explained that every role would transform completely, and that everyone across the organisation would learn artificial intelligence through their own work.", scene3),
    ("Today GoTeam has grown past twelve hundred people, and my answer is the same, your job will change, and we'll make you ready.", scene4),
]
