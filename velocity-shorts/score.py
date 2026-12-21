"""Music bed, foley and (optional) narration for one Velocity short.

SHORT=s1 python score.py  ->  out/score.wav (40 s, stereo, 48 kHz)

If narration/<short>.wav exists (the original 40 s voice track), it is mixed in at full
level and the music drops underneath it. Without it you get the music-and-foley cut.
"""

import os
import wave
from pathlib import Path

import numpy as np

from atlas.ensemble import felt, pizz, strings
from atlas.sound import SR, Mix, bell, celesta, pad, pencil, shimmer, water, whoosh
from show import NAME, WORDS, seq

# Four chords per short, one per scene, and a small motif that answers itself at the end.
HARMONY = {
    "s1": [(48, 55, 64), (45, 52, 60), (41, 48, 57), (43, 50, 59, 67)],
    "s2": [(45, 52, 60), (41, 48, 57), (48, 55, 64), (43, 50, 59, 66)],
    "s3": [(50, 57, 66), (47, 54, 62), (43, 50, 59), (45, 52, 61, 69)],
    "s4": [(45, 52, 60), (40, 47, 55), (41, 48, 57), (48, 55, 64, 71)],
    "s5": [(43, 50, 59), (40, 47, 55), (48, 55, 64), (50, 57, 66, 74)],
}
MOTIF = {
    "s1": [72, 74, 76, 79],
    "s2": [69, 72, 76, 74],
    "s3": [74, 78, 81, 79],
    "s4": [69, 71, 72, 76],
    "s5": [71, 74, 79, 78],
}
# Physical sounds tied to the picture: (seconds, kind, level, pan)
FOLEY = {
    "s1": [(t, "pencil", 0.07, -0.3) for t in (3.0, 6.2, 8.6)]
    + [(10 + t + 0.6, "coin", 0.06, -0.2) for t in (1.2, 2.4, 3.5, 4.6)]
    + [(21.4, "alarm", 0.05, 0.2), (30.5, "whoosh", 0.08, 0.2)],
    "s2": [(1.2 + 0.18 * i, "tick", 0.035, 0.3) for i in range(0, 40, 3)]
    + [(13.6, "door", 0.09, 0), (23.5, "spark", 0.05, -0.3), (24.3, "spark", 0.05, 0.3), (25.3, "spark", 0.05, -0.1), (26.5, "spark", 0.05, 0.2)]
    + [(33.5, "whoosh", 0.06, 0)],
    "s3": [(0.4 + i * 0.9, "tick", 0.03, 0.3) for i in range(10)]
    + [(14.5, "water", 0.04, 0), (26.4, "spark", 0.07, 0.1), (30.5, "buzz", 0.07, 0.2), (37.9, "spark", 0.07, 0)],
    "s4": [(12.0, "whoosh", 0.05, 0)] + [(21.0 + 1.1 * i, "spark", 0.035, -0.4 + 0.15 * i) for i in range(6)] + [(35.5, "spark", 0.06, 0)],
    "s5": [(2.0, "whoosh", 0.05, 0), (12.2, "spark", 0.05, -0.3), (14.8, "spark", 0.05, 0), (17.0, "spark", 0.05, 0.3)]
    + [(20 + c, "tick", 0.06, 0.2) for c in (0.0, 3.4, 4.8, 6.2)] + [(31.9 + 1.6 * i, "tick", 0.06, 0.1) for i in range(5)],
}


def sound(kind):
    if kind == "pencil":
        return pencil(0.3)
    if kind == "coin":
        return bell(91, 0.9)
    if kind == "alarm":
        return celesta(64, 0.6)
    if kind == "whoosh":
        return whoosh(1.0)
    if kind == "door":
        return whoosh(1.4, -1)
    if kind == "spark":
        return celesta(88, 1.2)
    if kind == "tick":
        return pencil(0.12)
    if kind == "water":
        return water(0.8)
    if kind == "buzz":
        return pizz(40, 0.6)
    raise ValueError(kind)


def load_voice(path, n):
    with wave.open(str(path)) as w:
        ch, rate, frames = w.getnchannels(), w.getframerate(), w.getnframes()
        data = np.frombuffer(w.readframes(frames), dtype=np.int16).astype(np.float64) / 32768
    data = data.reshape(-1, ch).mean(axis=1)
    if rate != SR:
        data = np.interp(np.arange(0, len(data), rate / SR), np.arange(len(data)), data)
    out = np.zeros(n)
    out[: min(n, len(data))] = data[:n]
    return out


def main():
    mix = Mix(seq.seconds)
    voice = Path("narration") / f"{NAME}.wav"
    # Shorts 1 and 2 were delivered with their own music bed baked into the voice track,
    # so with that track present we add only foley; the others get our bed, ducked.
    music = 0.0 if voice.exists() and NAME in ("s1", "s2") else 0.4 if voice.exists() else 1.0
    fx = 0.6 if voice.exists() else 1.0
    bed = music
    chords, motif = HARMONY[NAME], MOTIF[NAME]
    for i, chord in enumerate(chords):
        t0 = 10 * i
        for j, n in enumerate(chord):
            mix.put(strings(n, 9.6), t0 + j * 0.04, 0.03 * bed, j * 0.3 - 0.45)
            mix.put(felt(n, 3.0), t0 + 0.05 + j * 0.02, 0.07 * bed, j * 0.25 - 0.4)
        mix.put(pad(list(chord), 9.8, 0.35), t0, 0.05 * bed)
        # A quiet pulse: one low felt note on each caption card, so the music breathes with the words.
        for k, w in enumerate(WORDS[i]):
            s = w[1]
            if k % 3 == 0:
                mix.put(felt(chord[0] + 12, 1.2, 0.35), t0 + s, 0.035 * bed, 0.2)
        # The motif, rising scene by scene and resolved at the end.
        for k, n in enumerate(motif[: i + 1]):
            mix.put(celesta(n, 1.6), t0 + 1.0 + 0.42 * k, 0.05 * bed, 0.15)
        if i:
            mix.put(whoosh(0.8), t0 - 0.45, 0.03 * bed)
    mix.put(shimmer([motif[0], motif[2], motif[0] + 12], 3.0), 36.5, 0.04 * bed)
    for t, kind, level, pan in FOLEY[NAME]:
        mix.put(sound(kind), t, level * fx, pan)
    if voice.exists():
        v = load_voice(voice, mix.n)
        mix.put(v, 0, 0.9)
        print(f"Narration  {voice}")
    out = Path("out") / f"{NAME}_score.wav"
    mix.master(out, wet=0.2, tail=0.6)


if __name__ == "__main__":
    main()
