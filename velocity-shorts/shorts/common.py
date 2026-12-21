"""Shared pieces for the Velocity faceless shorts, drawn in the Living Atlas style.

Stage: 900 x 1600 paper units, y down. Keep the action between y 120 and 1130.
The caption band sits around y 1330, above the platform UI at the bottom.
"""

import json
import re
from functools import lru_cache
from math import cos, pi, sin, tau
from pathlib import Path

import skia

from atlas.folio import (
    BARK,
    DEEP,
    GOLD,
    INK,
    MILK,
    NAVY,
    NUT,
    ORANGE,
    PAPER,
    PEACH,
    SKY,
    SLATE,
    SUN,
    WHITE,
    mix,
)
from atlas.gesture import S, clamp, joint, lerp

W, H = 900, 1600
SCENE = 10.0
FADE = 0.35  # half-width of the crossfade between scenes
CAPTION_Y = 1330
SAFFRON = (250, 138, 22)
TEAL_GLOW = (88, 214, 196)
SCREEN = (198, 232, 246)


# ---------------------------------------------------------------- timing


def syllables(word):
    w = re.sub(r"[^a-z]", "", word.lower())
    if not w:
        return 1
    n = len(re.findall(r"[aeiouy]+", w))
    if w.endswith("e") and n > 1 and not w.endswith("le"):
        n -= 1
    return max(1, n)


def word_times(line, start=0.3, end=9.65):
    """Spread the words of one ten-second line by syllable weight, with breaths at commas."""
    words = line.split()
    weights = []
    for w in words:
        k = syllables(w) + 0.45
        weights.append(k)
    pauses = [0.9 if w[-1] in ",;:" else 1.4 if w[-1] in ".?!" else 0 for w in words]
    total = sum(weights) + sum(pauses[:-1])
    span = end - start
    out, t = [], start
    for w, k, pz in zip(words, weights, pauses):
        d = span * k / total
        out.append((w, t, t + d))
        t += d + span * pz / total
    return out


def load_timing(name, lines):
    """Use measured word times from narration when they exist, else the syllable estimate."""
    f = Path(__file__).parent / "timing" / f"{name}.json"
    if f.exists():
        data = json.loads(f.read_text())
        return [[(w["word"], w["start"], w["end"], w.get("card", -1)) for w in scene] for scene in data]
    return [word_times(line) for line in lines]


def chunks(words, size=3):
    """Group words into caption cards: by recorded card id if present, else up to `size`."""
    if words and len(words[0]) == 4 and words[0][3] >= 0:
        out = []
        for w in words:
            if out and out[-1][-1][3] == w[3]:
                out[-1].append(w)
            else:
                out.append([w])
        return out
    out, cur = [], []
    for w in words:
        cur.append(w)
        if len(cur) >= size or w[0][-1] in ",.;:?!":
            out.append(cur)
            cur = []
    if cur:
        out.append(cur)
    return out


# ---------------------------------------------------------------- captions


@lru_cache(maxsize=512)
def glyphs(text, size):
    fm = skia.FontMgr.RefDefault()
    face = None
    for family in ("Inter", "Inter Display", "DejaVu Sans", "Liberation Sans", "Arial"):
        face = fm.matchFamilyStyle(family, skia.FontStyle(800, 5, skia.FontStyle.kUpright_Slant))
        if face is not None:
            break
    face = face or fm.matchFamilyStyleCharacter("", skia.FontStyle.Bold(), ["en"], ord("a"))
    font = skia.Font(face, size)
    ids = font.textToGlyphs(text)
    widths = font.getWidths(ids)
    return tuple(zip(font.getPaths(ids), widths)), sum(widths)


def caption(p, words, t, y=CAPTION_Y, size=66):
    """Word-timed captions: the spoken word turns saffron and lifts slightly."""
    for card in chunks(words):
        a, b = card[0][1] - 0.05, card[-1][2] + 0.1
        if not (a <= t < b):
            continue
        k_in = S(t, a, a + 0.12)
        space = size * 0.28
        runs = [(w[0], w[1], w[2], *glyphs(w[0].upper(), size)) for w in card]
        width = sum(r[4] for r in runs) + space * (len(runs) - 1)
        scale = min(1, 800 / width)
        with p.at(450, y, 0, scale * (0.92 + 0.08 * k_in)):
            # A soft paper wash keeps the type legible over any drawing.
            with p.at(0, -size * 0.34, 0, 1, 0.42):
                p.circle(0, 0, width / 2 + 50, PAPER, 0, a=0.72 * k_in)
            x = -width / 2
            for w, s, e, run, wid in runs:
                on = S(t, s - 0.04, s + 0.06) * (1 - S(t, e, e + 0.1))
                lift = -6 * on
                col = mix(INK, SAFFRON, on)
                cursor = x
                for outline, adv in run:
                    if outline is not None:
                        with p.at(cursor, lift):
                            p.shape(outline, col, 0, a=k_in)
                    cursor += adv
                x += wid + space
        return


# ---------------------------------------------------------------- characters


def person(
    p,
    x,
    y,
    s=1.0,
    t=0.0,
    shirt=DEEP,
    pants=NAVY,
    hair=NUT,
    skin=PEACH,
    face=1,
    side=0.0,
    hands=((-14, -46), (14, -46)),
    feet=((-6, 0), (6, 0)),
    hips=-46,
    lean=0.0,
    smile=0.3,
    glasses=False,
    specs_up=False,
    beard=False,
    style="short",
    crossed=0.0,
    hood=False,
    headphones=False,
    look=(0, 0),
    breathe=True,
):
    """A painted figure about 100 units tall. Feet near y, face toward +x when face=1.

    hands and feet are targets in the figure's own units, relative to its root (0, 0).
    side blends a front view (0) into a profile (1).
    """
    spread = 8.5 * (1 - side) + 1.5
    b = 0.8 * sin(t * 2.2) if breathe else 0
    sh_y = hips - 33 + b
    with p.at(x, y, 0, s * face, s):
        p.oval(0, 1, 20, 3.5, INK, 0, a=0.13)
        hip = [(-spread * 0.6, hips), (spread * 0.6, hips)]
        # Far leg and arm first in profile.
        for i in (0, 1):
            knee, foot = joint(hip[i], feet[i], 24, 24, -1 if side > 0.5 else (1 if i else -1) * 0.3)
            p.tube([hip[i], knee, foot], 7.2, pants, 1.4)
            p.oval(foot[0] + 2.5 * (side > 0.3), foot[1] - 1.5, 6, 3, BARK, 1.1)
        with p.at(0, 0, lean):
            torso = [
                (-spread - 2.5, sh_y + 2),
                (-spread - 3.5, sh_y + 12, -spread * 0.9, hips + 2),
                (spread * 0.9, hips + 2),
                (spread + 3.5, sh_y + 12, spread + 2.5, sh_y + 2),
                (0, sh_y - 3, -spread - 2.5, sh_y + 2),
            ]
            if hood:
                p.poly([(-6, sh_y - 2), (0, sh_y + 6), (6, sh_y - 2)], mix(shirt, INK, 0.2), 1)
            p.poly(torso, shirt, 1.5)
            p.line([(0, sh_y + 3), (0, hips - 2)], 0.8, mix(shirt, INK, 0.35), 0.6)
            shoulder = [(-spread - 1, sh_y + 3), (spread + 1, sh_y + 3)]
            for i in (0, 1):
                elbow, hand = joint(shoulder[i], hands[i], 17, 16, 1 if i else -1)
                p.tube([shoulder[i], elbow, hand], 5.6, shirt, 1.3)
                p.circle(hand[0], hand[1], 3.4, skin, 1)
            if crossed > 0:
                with p.at(a=crossed):
                    p.tube([(-spread, sh_y + 15), (spread, sh_y + 13)], 6.4, mix(shirt, WHITE, 0.08), 1.3)
                    p.tube([(-spread + 1, sh_y + 10), (spread - 1, sh_y + 17)], 6, shirt, 1.3)
            # Head
            hx, hy = look[0] * 1.5, sh_y - 12 + look[1]
            p.tube([(0, sh_y), (hx * 0.4, sh_y - 5)], 5, skin, 1)
            with p.at(hx, hy):
                p.oval(0, 0, 9, 10, skin, 1.4)
                ex = 4 * side
                if style == "messy":
                    p.poly(
                        [(-10, -2), (-12, -12, -2, -16, 4, -14), (8, -16, 13, -9, 10, -3), (6, -8, -4, -9, -10, -2)],
                        hair,
                        1.2,
                    )
                    for k in range(4):
                        p.line([(-6 + 4 * k, -12), (-8 + 4 * k, -17)], 1.6, hair)
                elif style == "long":
                    p.poly([(-10, 4), (-12, -12, -2, -15, 4, -13), (12, -12, 12, 2, 10, 10), (6, -6, -4, -8, -10, 4)], hair, 1.2)
                else:
                    p.poly([(-9.5, -2), (-10, -12, 0, -14, 6, -12), (10, -10, 10, -4, 9.5, -3), (4, -8, -4, -8, -9.5, -2)], hair, 1.2)
                if beard:
                    p.poly([(-8, 2), (-6, 11, 6, 11, 8, 2), (4, 6, -4, 6, -8, 2)], hair, 0.9)
                for k in ((-3.6 + ex, 0), (3.6 + ex, 0)) if side < 0.6 else ((4.5, 0),):
                    p.dot(k[0] + look[0], -1 + look[1] * 0.3, 1.25, INK)
                m = smile
                mx = 1.5 * side + look[0] * 0.6
                p.line([(mx - 3, 5), (mx, 5 + 2.4 * m, mx + 3, 5)], 1.1, INK)
                if glasses:
                    for gx in (-3.8 + ex, 3.8 + ex):
                        p.circle(gx, -1, 3.2, None, 0.9)
                if specs_up:
                    p.line([(-7, -9), (7, -9)], 1.6, INK)
                    for gx in (-3.5, 3.5):
                        p.oval(gx, -9.5, 3, 1.8, None, 0.9)
                if headphones:
                    p.tube([(-9, 10), (0, 15), (9, 10)], 2.4, SLATE, 0.8)


def screen_glow(p, x, y, r, col=SCREEN, k=1.0):
    for i in range(6):
        p.circle(x, y, r * (1 - i * 0.15), col, 0, a=0.045 * k)


def laptop(p, x, y, w=60, open_=1.0, glow=1.0, t=0, content="code", col=(214, 218, 222), seed=0):
    """Base centred at (x, y); the screen rises behind it."""
    hgt = w * 0.66
    lid = open_ * hgt
    with p.at(x, y):
        if glow > 0 and lid > 4:
            screen_glow(p, 0, -lid * 0.55, w * 1.25, SCREEN, glow)
        p.poly([(-w / 2, 0), (w / 2, 0), (w / 2 + 6, 7), (-w / 2 - 6, 7)], col, 1.3)
        if lid > 1:
            p.poly([(-w / 2, 0), (w / 2, 0), (w / 2 - 2, -lid), (-w / 2 + 2, -lid)], mix(col, INK, 0.2), 1.3)
            sc = [(-w / 2 + 5, -3), (w / 2 - 5, -3), (w / 2 - 6, -lid + 4), (-w / 2 + 6, -lid + 4)]
            q = p.poly(sc, mix(NAVY, SCREEN, 0.25 + 0.7 * glow), 0.8)
            with p.clip(q):
                if content == "code":
                    for j in range(8):
                        ln = (0.3 + 0.6 * ((j * 7 + seed * 3) % 5) / 5) * (w - 16)
                        yy = -lid + 8 + j * (lid - 10) / 8 - (t * 9) % ((lid - 10) / 8)
                        p.line([(-w / 2 + 9, yy), (-w / 2 + 9 + ln, yy)], 1.4, mix(INK, SKY, 0.4), glow)
                elif content == "chart":
                    pts = [(-w / 2 + 8 + i * (w - 16) / 6, -6 - (lid - 14) * (0.2 + 0.12 * i + 0.05 * sin(t * 2 + i))) for i in range(7)]
                    p.line(pts, 1.6, ORANGE, glow)
                elif content == "bar":
                    k = (t * 0.25 + seed * 0.3) % 1
                    p.rect(-w / 2 + 9, -lid / 2 - 3, (w - 18), 6, None, 1, INK)
                    p.rect(-w / 2 + 9, -lid / 2 - 3, (w - 18) * k, 6, TEAL_GLOW, 0)


def desk(p, x, y, w=160, col=(196, 152, 104), legs=True):
    with p.at(x, y):
        p.poly([(-w / 2, 0), (w / 2, 0), (w / 2 + 12, 10), (-w / 2 - 12, 10)], col, 1.5)
        p.rect(-w / 2 - 12, 10, w + 24, 7, mix(col, INK, 0.25), 1.3)
        if legs:
            for lx in (-w / 2 - 4, w / 2 + 4):
                p.rect(lx - 3, 17, 6, 52, mix(col, INK, 0.35), 1.2)


def chair(p, x, y, s=1.0, col=SLATE):
    with p.at(x, y, 0, s):
        p.rect(-14, -40, 28, 5, col, 1.2)
        p.rect(-12, -78, 5, 40, col, 1.2)
        p.line([(-12, -35), (-12, 0)], 2.4, INK)
        p.line([(12, -35), (12, 0)], 2.4, INK)


def window(p, x, y, w, h, sky=SKY, frame=WHITE, panes=2):
    q = p.rect(x, y, w, h, sky, 2)
    p.line([(x + w / 2, y), (x + w / 2, y + h)], 2.4, frame)
    if panes > 2:
        p.line([(x, y + h / 2), (x + w, y + h / 2)], 2.4, frame)
    p.rect(x - 5, y + h, w + 10, 6, frame, 1.4)
    return q


def dial(p, x, y, r, level, col=SAFFRON, n=5):
    """A five-step control dial; level runs 0..1."""
    p.circle(x, y, r, MILK, 1.6)
    for i in range(n):
        a = pi * (0.8 + 1.4 * i / (n - 1))
        p.line([(x + r * 0.72 * cos(a), y + r * 0.72 * sin(a)), (x + r * 0.9 * cos(a), y + r * 0.9 * sin(a))], 1.4)
    a = pi * (0.8 + 1.4 * level)
    p.line([(x, y), (x + r * 0.68 * cos(a), y + r * 0.68 * sin(a))], 2.6, col)
    p.dot(x, y, r * 0.14, INK)


def sun(p, x, y, r, t=0, col=SUN):
    for i in range(3):
        p.circle(x, y, r * (1.8 - 0.3 * i), col, 0, a=0.08)
    p.circle(x, y, r, col, 0)
    for i in range(16):
        a = tau * i / 16 + t * 0.1
        p.line([(x + r * 1.15 * cos(a), y + r * 1.15 * sin(a)), (x + r * 1.32 * cos(a), y + r * 1.32 * sin(a))], 1.4, ORANGE, 0.7)


def smooth(t, *keys):
    """Smoothly step between (time, value) keys, holding at both ends."""
    if t <= keys[0][0]:
        return keys[0][1]
    for (a, va), (b, vb) in zip(keys, keys[1:]):
        if t <= b:
            k = S(t, a, b)
            if isinstance(va, tuple):
                return tuple(lerp(u, v, k) for u, v in zip(va, vb))
            return lerp(va, vb, k)
    return keys[-1][1]


ACTION = (450, 640)  # where the camera target lands on screen, above the captions


def camera(p, t, *keys):
    """Keys of (time, (x, y, zoom)). The target lands in the action zone above the captions."""
    x, y, z = smooth(t, *keys)
    return p.view(x, y, z, anchor=ACTION)


__all__ = [n for n in dir() if not n.startswith("_")] + ["clamp", "GOLD", "MILK"]


def walk_cycle(phase, stride=12.0, lift=7.0, swing=10.0, arm_y=-46):
    """Feet and hand targets for a figure walking toward +x."""
    feet, hands = [], []
    for i, off in ((0, 0), (1, pi)):
        a = phase + off
        feet.append((stride * sin(a), -lift * max(0, cos(a))))
        hands.append(((-1 if i == 0 else 1) * 9 - swing * sin(a), arm_y + 2 * abs(cos(a))))
    return tuple(feet), tuple(hands)


def wheel(p, x, y, r, angle, col=INK, hub=SLATE, spokes=6, tyre=3.2):
    p.circle(x, y, r, None, tyre, col)
    p.circle(x, y, r - 2.5, None, 0.8, mix(col, PAPER, 0.4))
    for i in range(spokes):
        a = angle + tau * i / spokes
        p.line([(x, y), (x + (r - 2) * cos(a), y + (r - 2) * sin(a))], 0.7, mix(INK, PAPER, 0.35))
    p.dot(x, y, 2.6, hub)


def bicycle(p, x, y, s, dist, frame=(213, 61, 40), training=1.0, steer=0.0):
    """Side view, facing +x, ground contact at (x, y). Returns pedal, saddle and bar points (world)."""
    R = 30
    ang = dist / R
    with p.at(x, y, 0, s):
        if training > 0:
            with p.at(a=training):
                p.line([(-38, -30), (-52, -12)], 2.2, SLATE)
                wheel(p, -52, -11, 11, ang * 2.7, INK, SLATE, 4, 2.4)
        wheel(p, -38, -30, R, ang)
        with p.at(40, -30, steer):
            wheel(p, 0, 0, R, ang)
        bb = (0, -28)
        pts = [(-38, -30), bb, (-12, -74), (30, -70), (40, -30)]
        p.line([(-38, -30), (-12, -74)], 3.2, frame)
        p.line([(-38, -30), bb], 3.2, frame)
        p.line([bb, (-12, -74)], 3.6, frame)
        p.line([(-12, -74), (-11, -68)], 2.4, INK)
        p.line([bb, (30, -70)], 3.6, frame)
        p.line([(-12, -66), (30, -70)], 3.6, frame)
        p.line([(30, -70), (40, -30)], 3.2, frame)
        p.line([(30, -70), (33, -84), (40, -86)], 2.6, INK)
        p.poly([(-22, -70), (-2, -70), (-4, -66), (-20, -66)], INK, 0)
        p.circle(0, -28, 9, None, 1.6)
        c = ang
        pedals = []
        for off in (0, pi):
            px, py = 13 * cos(c + off), -28 + 13 * sin(c + off)
            p.line([bb, (px, py)], 2.2, SLATE)
            p.rect(px - 5, py - 1.5, 10, 3, INK, 0)
            pedals.append((x + s * px, y + s * py))
    return pedals, (x + s * -11, y + s * -70), (x + s * 38, y + s * -86)


def rider_on(p, bike, s, t, shirt, hair, style="messy", smile=0.5, foot_down=0.0, look=(0, 0), ground=None):
    """Seat a profile figure on a bicycle returned by bicycle()."""
    pedals, saddle, bar = bike
    sx, sy = saddle
    rel = lambda q: ((q[0] - sx) / s, (q[1] - sy) / s)
    feet = [rel(pedals[0]), rel(pedals[1])]
    if foot_down > 0 and ground is not None:
        down = rel((sx + 22 * s, ground))
        feet[1] = (lerp(feet[1][0], down[0], foot_down), lerp(feet[1][1], down[1], foot_down))
    hand = rel(bar)
    person(p, sx, sy, s, t, shirt=shirt, hair=hair, style=style, side=1, hips=0,
           feet=tuple(feet), hands=((hand[0] - 2, hand[1]), (hand[0] + 1, hand[1] + 1)),
           lean=8, smile=smile, look=look, breathe=False)
