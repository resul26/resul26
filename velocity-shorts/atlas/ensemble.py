"""Little acoustic colours. Use as single notes with atlas.sound.Mix.
All times in seconds, pitches in MIDI note numbers. No samples are needed.
"""

from functools import lru_cache
from math import pi

import numpy as np
from scipy import signal

from .sound import SR, env_adsr, grid, mtof


def curve_time(t, x, y):
    return np.clip((t - x) / (y - x), 0, 1)


def filter_air(n, lo, hi, seed=53):
    random = np.random.default_rng(seed)
    sos = signal.butter(2, [lo, min(hi, 0.475 * SR)], "bandpass", fs=SR, output="sos")
    data = signal.sosfilt(sos, random.standard_normal(n))
    return data / max(np.std(data), 1e-5)


@lru_cache(maxsize=96)
def felt(note, seconds=2.22, hard=0.51):
    """Duplex piano with unequal decays, hammer, key bed and delayed dampers."""
    hz = mtof(note)
    t = grid(seconds + 0.08)
    n = len(t)
    hz1 = 2 * pi * t * hz
    wave = 0.0
    for j, g in enumerate([1, 0.49, 0.31, 0.16, 0.096, 0.064, 0.041, 0.023, 0.016, 0.011], 1):
        if j * hz >= 16200:
            break
        f = hz1 * j * (1 + 0.000062 * (j * j - 1))
        gain = g * (0.79 + 0.34 * hard if j > 1 else 1.0)
        e = np.exp(-t * (0.91 + 0.014 * (note - 51) + j * 0.32 + j * j * 0.047))
        beats = (
            0.62 * np.sin(f - 0.21 * j)
            + 0.27 * np.sin(f * 1.00136 - 0.19 * j)
            + 0.11 * np.sin(f * 0.99795 - 0.3 * j)
        )
        wave = wave + gain * beats * e
    thump = np.exp(-t * 61) * np.sin(hz1 * 0.356)
    tap = filter_air(n, 321, 2230 + 2620 * hard, int(100 + note)) * np.exp(-t * 98)
    wave += 0.11 * thump + 0.047 * tap
    return (wave * np.minimum(1, t / 0.0036) * curve_time(t, seconds + 0.08, seconds - 0.087) ** 1.6).astype(
        "f"
    )


@lru_cache(maxsize=64)
def pizz(note, seconds=0.88, brightness=0.65):
    """Plucked string with the missing harmonics of a displaced pick."""
    t = grid(seconds)
    hz = mtof(note)
    attack = filter_air(len(t), 1000, 6110, int(8140 - note))
    wave = 0.0
    for h in range(1, min(24, int(12600 / hz))):
        q = 2 * pi * h * hz
        a = np.sin(0.237 * pi * h) / h ** (1.44 - 0.37 * brightness)
        wave += (
            np.sin(q * (t + 0.00009 * (1 - np.exp(-44 * t))) * (1 + 0.000012 * h * h) + 0.121 * h)
            * a
            * np.exp(-t * (4.35 + 0.62 * h))
        )
    wave += 0.13 * np.sin(t * 2 * pi * 287) * np.exp(-t * 29) + 0.061 * attack * np.exp(-153 * t)
    return (wave * np.minimum(1, t / 0.0018) * curve_time(t, seconds, seconds - 0.06)).astype("f")


@lru_cache(maxsize=80)
def strings(note, duration=1.41, style=0):
    """Three string players with independent pitch movement and bow pressure."""
    base = mtof(note)
    t = grid(duration + 0.27)
    wave = np.zeros(len(t))
    g = np.random.default_rng(142 + note + style * 409)
    for player in range(3):
        ph = g.uniform(0, 6.28)
        osc = g.uniform(4.8, 5.83)
        speed = (
            1 + (-0.0035 + 0.0034 * player) + 0.0037 * np.sin(2 * pi * osc * t + ph) * curve_time(t, 0, 0.43)
        )
        speed += 0.0017 * np.cos(2 * pi * 1.45 * t - ph) - 0.004 * np.exp(-t * 18)
        phases = 2 * pi * base * np.cumsum(speed) / SR
        line = np.zeros(len(t))
        for j, wt in enumerate([1, 0.56, 0.38, 0.269, 0.181, 0.121, 0.068, 0.048, 0.04, 0.02, 0.014], 1):
            if j * base > 13021:
                break
            body = (
                1
                + 0.34 * np.exp(-(((base * j - 568) / 128) ** 2))
                + 0.24 * np.exp(-(((base * j - 2180) / 520) ** 2))
            )
            line += (
                np.sin(j * (phases + ph) + 0.11 * j)
                * wt
                * body
                * (1 + 0.084 * np.sin(j * 1.2 + player * 3.6))
            )
        wave += line * (1 + 0.11 * np.cos(2 * pi * g.uniform(1.43, 2.96) * t + ph))
    rasp = filter_air(len(t), 2620, 7610, 192 + note)
    env = env_adsr(
        len(t),
        min(0.28 if style == 0 else 0.089, duration * 0.56),
        min(0.26, duration * 0.31),
        0.74,
        min(0.51, duration * 0.43 + 0.24),
    )
    return ((wave * 0.352 + rasp * 0.011) * env * (0.95 + 0.25 * curve_time(t, 0, duration))).astype("f")


def whistle(m, d=0.53, scoop=1.0):
    t = grid(d + 0.18)
    hz = mtof(m)
    ph = (
        2
        * pi
        * np.cumsum(
            hz * (1 - scoop * 0.022 * np.exp(-24 * t) + 0.0034 * np.sin(34 * t) * curve_time(t, 0.08, 0.25))
        )
        / SR
    )
    e = env_adsr(len(t), 0.026, 0.091, 0.71, 0.23)
    return (
        np.sin(ph)
        + 0.19 * np.sin(2 * ph)
        + 0.046 * np.sin(3 * ph)
        + filter_air(len(t), hz * 1.65, hz * 5.23, 801 + m) * 0.047
    ) * e


def object_tone(hz, d, material="porcelain", seed=0):
    """Modal partials and short mechanical onset, tuned for a foreground contact."""
    h, air, base = {
        "porcelain": ([1, 1.553, 2.814, 4.153, 5.247, 6.14], 0.114, 0.36),
        "wood": ([1, 2.45, 2.728, 3.96], 0.25, 1.8),
        "bronze": ([1, 1.185, 1.522, 1.907, 2.613, 3.58, 4.233], 0.074, 0.26),
        "steel": ([1, 2.16, 3.61, 4.83, 5.26], 0.246, 0.72),
        "felt": ([1, 1.49, 2.19, 2.53], 0.31, 1.3),
    }[material]
    t = grid(d)
    w = 0.0
    for i, k in enumerate(h):
        if hz * k > 16601:
            continue
        w += (
            np.sin(2 * pi * hz * k * t + 0.72 * i + 0.1)
            * np.exp(-(5 * base / d) * t * (1 + i * 0.38))
            / (1 + 0.65 * i)
        )
    w += air * filter_air(len(t), hz * 0.68, min(15300, hz * 7), 741 + seed) * np.exp(-t * 201)
    return w * np.minimum(1, t / 0.00082) * curve_time(t, d, d * 0.82) ** 2


def slide(f0, f1, d, breath=0.0, power=1, harm=0.12, seed=0):
    t = grid(d)
    u = t / d
    hz = f0 + (f1 - f0) * u**power
    phi = 2 * pi * np.cumsum(hz) / SR
    tone = np.sin(phi) + harm * np.sin(2 * phi)
    return (tone + breath * filter_air(len(t), 700, 4321, 936 + seed)) * np.sin(pi * u) ** 1.68


def woodwind_chord(notes, d, level=0.8):
    x = grid(d + 0.3)
    w = 0.0
    for i, m in enumerate(notes):
        ph = 2 * pi * mtof(m) * (x + 0.00052 * np.cos(8 * x + i))
        w += np.sin(ph) + 0.15 * np.sin(2 * ph) + 0.09 * np.sin(4 * ph)
    return level * w * env_adsr(len(x), 0.08, 0.16, 0.69, 0.34) / len(notes)
