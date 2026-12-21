"""Velocity faceless shorts in the Living Atlas style.

Pick a short with the SHORT environment variable (s1 ... s5). Each short is 40 s:
four 10 s scenes, one narration line per scene, word-timed captions, 9:16.
"""

import importlib
import os

from atlas.reel import Sequence
from shorts.common import FADE, SCENE, caption, load_timing

NAME = os.environ.get("SHORT", "s1")
short = importlib.import_module(f"shorts.{NAME}")

seq = Sequence([(f"scene{i + 1}", SCENE) for i in range(4)], fps=30)
WORDS = load_timing(NAME, [line for line, _ in short.SCENES])
proof = [1.5, 5, 8.5, 11.5, 15, 18.5, 21.5, 25, 28.5, 31.5, 35, 39.5]


def draw(p, seconds):
    i = min(3, int(seconds // SCENE))
    local = seconds - i * SCENE
    short.SCENES[i][1](p, local)
    # Crossfade into the next scene across the cut.
    if i < 3 and local > SCENE - FADE:
        k = (local - (SCENE - FADE)) / (2 * FADE)
        with p.layer(k):
            short.SCENES[i + 1][1](p, local - SCENE)
    if i > 0 and local < FADE:
        k = 1 - (local + FADE) / (2 * FADE)
        with p.layer(k):
            short.SCENES[i - 1][1](p, local + SCENE)
    caption(p, WORDS[i], local)
