"""Short 1: Nobody learns to ride efficiently (training wheels and usage caps)."""

from math import pi, sin

from atlas.folio import (
    BARK,
    BLUSH,
    DEEP,
    GRASS,
    GREEN,
    INK,
    LEAF,
    LEMON,
    MILK,
    NAVY,
    NUT,
    ORANGE,
    PAPER,
    PINE,
    RED,
    ROSE,
    RUST,
    SAND,
    SILVER,
    SKY,
    SLATE,
    STEEL,
    SUN,
    WHITE,
    WOOD,
    mix,
)
from atlas.gesture import S, bell, lerp, particles
from atlas.miniature import cloud, sparkle
from shorts.common import (
    SAFFRON,
    bicycle,
    camera,
    chair,
    desk,
    person,
    rider_on,
    screen_glow,
    smooth,
    sun,
    walk_cycle,
    window,
)

TITLE = "Nobody learns to ride efficiently"
KID = dict(shirt=(47, 145, 73), hair=NUT)
PARENT = dict(shirt=(41, 76, 133), pants=(60, 60, 70), hair=BARK)
GROUND = 960


def houses(p, x0, n, y=GROUND - 60, t=0, dusk=0.0):
    cols = [(236, 200, 160), (205, 222, 236), (240, 214, 196), (214, 228, 196)]
    for i in range(n):
        x = x0 + i * 230
        c = mix(cols[i % 4], (120, 110, 140), dusk * 0.5)
        p.rect(x, y - 190, 180, 190, c, 2)
        p.poly([(x - 14, y - 190), (x + 90, y - 268), (x + 194, y - 190)], mix(RUST, NAVY, dusk * 0.3), 2)
        for wx in (x + 24, x + 112):
            window(p, wx, y - 150, 44, 50, mix(SKY, LEMON, dusk), WHITE)
        p.rect(x + 74, y - 80, 34, 80, mix(WOOD, INK, 0.1), 1.6)
        p.oval(x + 210, y - 34, 26, 40, mix(GREEN, PINE, i % 2), 1.6)


def street(p, t, x0=-400, x1=2400, dusk=0.0):
    p.rect(x0, -800, x1 - x0, GROUND + 740, mix((214, 236, 246), (250, 196, 140), dusk), 0)
    p.rect(x0, GROUND - 60, x1 - x0, 60, mix(GRASS, (190, 170, 110), dusk * 0.5), 1.6)
    p.rect(x0, GROUND, x1 - x0, 1400, mix((196, 190, 182), (170, 150, 140), dusk), 2)
    p.rect(x0, GROUND + 230, x1 - x0, 1200, mix((150, 190, 110), (170, 150, 110), dusk), 1.6)
    for i in range(int((x1 - x0) / 120)):
        x = x0 + i * 120
        p.rect(x, GROUND + 120, 60, 8, WHITE, 0, a=0.9)
    p.rect(x0, GROUND - 6, x1 - x0, 10, (230, 226, 218), 1.4)


def scene1(p, t):
    """A small rider wobbles down a sunlit street, foot down again and again; a parent jogs behind."""
    stall = sum(bell(t, c, 0.55) for c in (3.0, 6.2, 8.6))
    speed = 62 * (1 - 0.85 * min(1, stall))
    x = 180 + 62 * t - 40 * sum(S(t, c - 0.6, c + 0.8) for c in (3.0, 6.2, 8.6))
    wob = 5 * sin(t * 4.1) + 3 * sin(t * 7.3)
    with camera(p, t, (0, (x - 40, GROUND - 40, 2.5)), (10, (x - 50, GROUND - 50, 2.35))):
        street(p, t)
        houses(p, -260, 10, t=t)
        for i, (cx, cy) in enumerate([(200, 330), (700, 280), (1300, 350)]):
            cloud(p, cx + 8 * t, cy, 1.3)
        sun(p, 1400, 260, 50, t)
        tilt = wob * (1 - stall) - 7 * min(1, stall)
        with p.at(x, GROUND + 60, tilt):
            bike = bicycle(p, 0, 0, 1.0, x, steer=4 * sin(t * 5.3))
            rider_on(p, bike, 0.85, t, style="messy", smile=0.2 - 0.6 * min(1, stall), foot_down=min(1, stall * 1.4), ground=8, **KID)
        # Wobble marks
        for k in (0, 1):
            a = 0.5 + 0.5 * sin(t * 4.1 + k * pi)
            p.line([(x - 70 - 8 * k, GROUND - 10 - 20 * k), (x - 82, GROUND - 30 - 20 * k, x - 72, GROUND - 46 - 20 * k)], 2, INK, 0.5 * a * (1 - stall))
        # Parent jogs behind with a hand out.
        px = x - 165
        feet, hands = walk_cycle(t * 7, 13, 8)
        person(p, px, GROUND + 50, 1.55, t, side=0.85, feet=feet, hands=(hands[0], (26, -70)), smile=0.6, glasses=True, **PARENT)


def coin(p, x, y, r, a=1.0):
    p.circle(x, y, r, LEMON, 1.6, INK, a)
    p.circle(x, y, r * 0.66, None, 1, ORANGE, a)
    p.line([(x - r * 0.3, y - r * 0.4), (x - r * 0.1, y - r * 0.55)], 1.6, WHITE, a)


def scene2(p, t):
    """The parent charges a coin for every wobble; the rider stops and looks away."""
    with camera(p, t, (0, (560, GROUND - 40, 2.0)), (5.5, (620, GROUND - 40, 2.1)), (10, (760, GROUND - 30, 2.5))):
        street(p, t)
        houses(p, -150, 6, t=t)
        # Picket fence
        for i in range(26):
            fx = 300 + i * 34
            p.poly([(fx, GROUND - 4), (fx, GROUND - 92), (fx + 11, GROUND - 106), (fx + 22, GROUND - 92), (fx + 22, GROUND - 4)], WHITE, 1.4)
        p.rect(290, GROUND - 76, 900, 9, WHITE, 1.3)
        p.rect(290, GROUND - 34, 900, 9, WHITE, 1.3)
        stop = S(t, 3.6, 5.2)
        # Rider: wobbling forward, then the bike leans on the fence.
        bx = lerp(520 + 18 * t, 760, stop)
        lean = lerp(4 * sin(t * 4), -14, stop)
        with p.at(bx, GROUND + 40, lean):
            bike = bicycle(p, 0, 0, 1.0, bx)
            if stop < 0.5:
                rider_on(p, bike, 0.85, t, style="messy", smile=-0.2, **KID)
        if stop >= 0.5:
            turn = S(t, 5.6, 7.0)
            feet = ((-6, 0), (6, 0))
            person(p, 860, GROUND + 70, 0.95 * 1.25, t, side=1 - turn, face=1 if turn < 0.5 else -1,
                   smile=-0.7, look=(0, 3 * turn), hands=((-12, -40), (12, -40)), feet=feet, style="messy", **KID)
        # Parent with a ticket book.
        tears = [1.2, 2.4, 3.5, 4.6]
        arm = max(bell(t, c, 0.25) for c in tears)
        person(p, 430, GROUND + 70, 1.6, t, side=0.4, hands=((12, -58), (22 + 10 * arm, -62 - 8 * arm)), smile=0.5, glasses=True, **PARENT)
        with p.at(430 + 1.6 * 14, GROUND + 70 - 1.6 * 60, -8):
            p.rect(-10, -14, 20, 26, MILK, 1.3)
            for j in range(4):
                p.line([(-6, -8 + j * 6), (6, -8 + j * 6)], 0.8, SLATE)
        # Each tear sends a shiny coin to a growing pile.
        for i, c in enumerate(tears):
            k = S(t, c, c + 0.7)
            if t > c:
                start = (470, GROUND - 30)
                end = (380 + 16 * i, GROUND + 98 - 6 * (i % 2))
                x = lerp(start[0], end[0], k)
                y = lerp(start[1], end[1], k) - 120 * sin(pi * k)
                coin(p, x, y, 11)
                sparkle(p, x, y, t, c + 0.55, 18, 0.4)


def scene3(p, t):
    """At work: a glowing screen, a red limit light, the same stopped posture."""
    with camera(p, t, (0, (430, 790, 1.55)), (10, (450, 800, 1.85))):
        p.rect(-600, -600, 2100, 1600, (232, 228, 220), 0)
        p.rect(-600, 1000, 2100, 1200, (196, 178, 150), 2)
        window(p, 80, 300, 320, 360, (196, 222, 240), WHITE, 4)
        for i in range(3):
            p.rect(560 + i * 60, 360 + (i % 2) * 20, 40, 300 - (i % 2) * 20, mix(STEEL, PAPER, 0.4), 1.2)
        # Plant
        p.rect(110, 860, 60, 70, RUST, 1.5)
        for k in range(6):
            p.line([(140, 862), (100 + 16 * k, 760 + 12 * (k % 2))], 3, LEAF)
        desk(p, 470, 860, 430)
        # Monitor
        limit = S(t, 1.4, 2.2)
        blink = 0.6 + 0.4 * sin(t * 6)
        p.rect(520, 860, 20, 0, INK)
        with p.at(500, 690):
            screen_glow(p, 0, 0, 230, (200, 230, 246), 1 - 0.5 * limit)
            p.rect(-150, -100, 300, 190, INK, 2)
            q = p.rect(-140, -90, 280, 170, mix((200, 230, 246), (250, 214, 208), limit), 0)
            for j in range(6):
                p.line([(-118, -64 + j * 22), (-118 + 150 + 60 * ((j * 3) % 2), -64 + j * 22)], 3, mix(SLATE, PAPER, 0.3 + 0.5 * limit))
            if limit > 0:
                with p.at(a=limit):
                    p.rect(-110, -30, 220, 62, (213, 61, 40), 2)
                    from atlas.lettering import imprint
                    imprint(p, "LIMIT REACHED", 0, 10, 24, 1, WHITE, bold=True, mono=True)
            p.rect(-12, 90, 24, 70, SLATE, 1.5)
            p.rect(-60, 160, 120, 12, SLATE, 1.5)
        # Red light on the desk
        p.circle(700, 846, 14, (213, 61, 40), 1.6, INK, 0.3 + 0.7 * limit * blink)
        p.circle(700, 846, 34, (213, 61, 40), 0, a=0.15 * limit * blink)
        # The worker sinks back like the stopped rider.
        slump = S(t, 2.4, 4.5)
        chair(p, 330, 1000, 1.9)
        person(p, 320, 930, 2.1, t, side=0.75, hips=-2, lean=-6 * slump,
               feet=((16, 34), (24, 34)), hands=((lerp(26, 6, slump), lerp(-34, -8, slump)), (lerp(30, 10, slump), lerp(-36, -6, slump))),
               smile=lerp(0.2, -0.7, slump), look=(1, lerp(0, 3, slump)), shirt=(110, 140, 190), pants=NAVY, hair=(60, 40, 30), style="long")


def scene4(p, t):
    """Servers hum far away; in front, the rider pedals off without training wheels at golden hour."""
    dusk = 1.0
    with camera(p, t, (0, (400, 900, 1.9)), (10, (470, 780, 1.35))):
        p.rect(-900, -900, 2700, 1900, (252, 214, 160), 0)
        for i, c in enumerate(((255, 196, 120), (250, 176, 110))):
            p.rect(-400, 560 + i * 120, 1700, 140, c, 0, a=0.5)
        sun(p, 640, 640, 74, t, (255, 186, 70))
        # Distant server hall: racks with blinking lights.
        p.rect(-60, 520, 520, 210, (120, 120, 150), 2)
        for i in range(7):
            rx = -40 + i * 70
            p.rect(rx, 560, 50, 160, (70, 74, 100), 1.4)
            for j in range(6):
                on = sin(t * (3 + i) + j * 1.7) > 0.2
                p.dot(rx + 12 + 12 * (j % 3), 580 + 22 * j, 2.6, (88, 214, 196) if on else (60, 64, 80))
        p.rect(-900, 730, 2700, 1500, (214, 190, 130), 1.6)
        # A path curving away into the light.
        p.poly([(150, 1500), (660, 1500), (500, 740), (470, 740)], (236, 220, 190), 1.6)
        # Training wheels left on the ground.
        for wx in (190, 222):
            p.circle(wx, 1010, 12, None, 2.4)
            p.dot(wx, 1010, 2.4, SLATE)
        p.line([(190, 1010), (222, 1010)], 2, SLATE)
        # The rider pedals away, getting smaller.
        k = S(t, 0.6, 9.8)
        x = lerp(380, 485, k)
        y = lerp(1040, 760, k ** 0.8)
        s = lerp(1.8, 0.3, k ** 0.7)
        with p.at(x, y, -3 + 2 * sin(t * 2)):
            bike = bicycle(p, 0, 0, s, 180 * t, training=0)
            rider_on(p, bike, 0.85 * s, t, style="messy", smile=0.9, **KID)
        for i, age, u, g in particles(t - 0.5, 16, 7, 9, 1.2):
            p.dot(x - 30 * s - 50 * u, y - 10 * s + g.uniform(-10, 10), 3 * (1 - u), (250, 230, 200), 1 - u)


SCENES = [
    ("Nobody learns to ride a bike efficiently. You wobble, you overcorrect, and you put a foot down on the warm summer road.", scene1),
    ("Now picture a parent who charges a shiny coin for every single wobble. That little rider would never climb back onto the bike.", scene2),
    ("That is what a usage cap does to people learning AI at work. Early mistakes aren't a cost, they're tuition.", scene3),
    ("The biggest bills come from machines running all day long, never from people learning, so let the training wheels come off slowly.", scene4),
]
