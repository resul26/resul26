"""48 kHz miniature instruments from the source film, shared by the score and foley."""

import math
import wave
from pathlib import Path

import numpy as np
from scipy import signal
from scipy.ndimage import maximum_filter1d, uniform_filter1d

SR = 48_000
BEAT = 60 / 72
BAR = BEAT * 4
rng = np.random.default_rng(37)


def mtof(m):
    return 440 * 2 ** ((m - 69) / 12)


def grid(d):
    return np.arange(round(d * SR)) / SR


def env_adsr(n, a, d, s, r):
    e = np.ones(n) * s
    na, nd, nr = int(a * SR), int(d * SR), int(r * SR)
    na = max(1, min(na, n))
    e[:na] = np.linspace(0, 1, na) ** 0.7
    nd = max(1, min(nd, n - na))
    e[na : na + nd] = 1 + (s - 1) * (1 - np.exp(-4 * np.linspace(0, 1, nd))) / (1 - math.exp(-4))
    nr = max(1, min(nr, n))
    e[-nr:] *= np.cos(np.linspace(0, math.pi / 2, nr)) ** 2
    return e


# ------------------------------------------------------------- instruments ----
def pluck(m, dur=1.4, bright=1.0):
    """kalimba / marimba: fast attack, harmonics that die quicker than the fundamental"""
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = mtof(m)
    s = np.sin(2 * np.pi * f * t) * np.exp(-t * 3.2)
    s += 0.42 * bright * np.sin(2 * np.pi * f * 2 * t + 0.3) * np.exp(-t * 6.5)
    s += 0.30 * bright * np.sin(2 * np.pi * f * 4.02 * t) * np.exp(-t * 14)
    s += 0.10 * bright * np.sin(2 * np.pi * f * 9.1 * t) * np.exp(-t * 40)
    s *= np.minimum(1.0, t / 0.003)
    return s


def bell(m, dur=2.6):
    """glockenspiel for the bar lines and the glints"""
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = mtof(m)
    s = np.sin(2 * np.pi * f * t) * np.exp(-t * 2.4)
    s += 0.5 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 5.0)
    s += 0.25 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 9.0)
    return s * np.minimum(1.0, t / 0.002)


def flute(m, dur, vib=0.006, breath=0.05):
    """the melody voice: a warm whistle with delayed vibrato and a little air"""
    n = int((dur + 0.25) * SR)
    t = np.arange(n) / SR
    f = mtof(m)
    v = vib * np.minimum(1.0, np.maximum(0.0, (t - 0.18) / 0.3)) * np.sin(2 * np.pi * 5.1 * t)
    ph = 2 * np.pi * np.cumsum(f * (1 + v)) / SR
    s = (
        np.sin(ph)
        + 0.36 * np.sin(2 * ph + 0.4)
        + 0.18 * np.sin(3 * ph)
        + 0.09 * np.sin(4 * ph)
        + 0.05 * np.sin(5 * ph)
    )
    air = rng.standard_normal(n)
    b, a = signal.butter(2, [f * 1.5 / (SR / 2), min(0.95, f * 4 / (SR / 2))], "band")
    s += breath * signal.lfilter(b, a, air) * 6
    return s * env_adsr(n, 0.045, 0.2, 0.82, 0.22)


def pad(ms, dur, bright=0.5):
    """slow strings-like pad: stacked, slightly detuned partials; returns (left, right)"""
    n = int((dur + 1.2) * SR)
    t = np.arange(n) / SR
    outL = np.zeros(n)
    outR = np.zeros(n)
    for m in ms:
        f = mtof(m)
        for det, pan in ((-0.004, -0.6), (0.0, 0.0), (0.0045, 0.6)):
            ph = rng.uniform(0, 6.28)
            s = np.zeros(n)
            for h, amp in (
                (1, 1.0),
                (2, 0.45 * bright),
                (3, 0.3 * bright),
                (4, 0.14 * bright),
                (5, 0.08 * bright),
                (6, 0.04 * bright),
            ):
                s += amp * np.sin(2 * np.pi * f * (1 + det) * h * t + ph * h)
            s *= 1 + 0.06 * np.sin(2 * np.pi * 0.31 * t + ph)
            outL += s * (0.5 - 0.5 * pan)
            outR += s * (0.5 + 0.5 * pan)
    e = env_adsr(n, 0.9, 0.5, 0.9, 1.3)
    k = 1.0 / (len(ms) * 2.2)
    return outL * e * k, outR * e * k


def celesta(m, dur=1.6):
    """glassy and bright: the sparkle on top of the arpeggio"""
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = mtof(m)
    s = np.sin(2 * np.pi * f * t) * np.exp(-t * 4.0)
    s += 0.55 * np.sin(2 * np.pi * f * 3.0 * t) * np.exp(-t * 7.0)
    s += 0.35 * np.sin(2 * np.pi * f * 5.04 * t) * np.exp(-t * 11.0)
    s += 0.22 * np.sin(2 * np.pi * f * 8.1 * t) * np.exp(-t * 18.0)
    return s * np.minimum(1.0, t / 0.0015)


def hat(open_=False):
    n = int((0.16 if open_ else 0.05) * SR)
    b, a = signal.butter(2, 6500 / (SR / 2), "high")
    s = signal.lfilter(b, a, rng.standard_normal(n))
    t = np.arange(n) / SR
    return s * np.exp(-t * (22 if open_ else 80)) * np.minimum(1.0, t / 0.001)


def shimmer(ms, dur):
    """high strings: a bright, slowly trembling halo two octaves up; returns (left, right)"""
    n = int((dur + 1.0) * SR)
    t = np.arange(n) / SR
    outL = np.zeros(n)
    outR = np.zeros(n)
    for m in ms:
        f = mtof(m + 24)
        for det, pan in ((-0.003, -0.8), (0.003, 0.8)):
            ph = rng.uniform(0, 6.28)
            trem = 1 + 0.35 * np.sin(2 * np.pi * rng.uniform(5.0, 6.5) * t + ph)
            sg = np.zeros(n)
            for hh, amp in ((1, 1.0), (2, 0.6), (3, 0.45), (4, 0.3), (5, 0.2), (7, 0.1)):
                if f * hh < 15000:
                    sg += amp * np.sin(2 * np.pi * f * (1 + det) * hh * t + ph * hh)
            sg *= trem
            outL += sg * (0.5 - 0.5 * pan)
            outR += sg * (0.5 + 0.5 * pan)
    e = env_adsr(n, 0.7, 0.4, 0.9, 1.0)
    k = 1.0 / (len(ms) * 3.0)
    return outL * e * k, outR * e * k


def whoosh(dur, direction=1.0):
    """the camera's swoop: air that rises as it pulls out and flies, and closes as it lands; returns (L, R)"""
    n = int(dur * SR)
    x = np.linspace(0, 1, n)
    w = rng.standard_normal(n)
    layers = []
    for lo, hi, centre, width, g in (
        (250, 900, 0.30, 0.30, 0.9),
        (900, 2800, 0.50, 0.26, 1.0),
        (2800, 7000, 0.66, 0.2, 0.8),
        (7000, 13000, 0.76, 0.14, 0.5),
    ):
        b, a = signal.butter(2, [lo / (SR / 2), hi / (SR / 2)], "band")
        layers.append(signal.lfilter(b, a, w) * np.exp(-(((x - centre) / width) ** 2)) * g)
    sg = np.sum(layers, axis=0) * np.sin(np.pi * np.clip(x * 1.02, 0, 1)) ** 0.8
    pan = direction * (-0.7 + 1.4 * x)
    return sg * np.sqrt(0.5 * (1 - pan)), sg * np.sqrt(0.5 * (1 + pan))


def bass(m, dur):
    n = int((dur + 0.1) * SR)
    t = np.arange(n) / SR
    f = mtof(m)
    s = (
        np.sin(2 * np.pi * f * t)
        + 0.35 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t * 3)
        + 0.12 * np.sin(2 * np.pi * 3 * f * t) * np.exp(-t * 6)
    )
    return s * env_adsr(n, 0.012, 0.25, 0.7, 0.12)


def kick():
    n = int(0.3 * SR)
    t = np.arange(n) / SR
    f = 46 + 70 * np.exp(-t * 32)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 13)
    return s * np.minimum(1.0, t / 0.002)


def noise_band(dur, lo, hi):
    n = int(dur * SR)
    b, a = signal.butter(2, [lo / (SR / 2), hi / (SR / 2)], "band")
    return signal.lfilter(b, a, rng.standard_normal(n))


def shaker(dur=0.09, acc=1.0):
    s = noise_band(dur, 4500, 11000)
    t = np.arange(len(s)) / SR
    return s * np.exp(-t * 55) * np.minimum(1.0, t / 0.004) * acc


def brush():
    s = noise_band(0.22, 1400, 6500)
    t = np.arange(len(s)) / SR
    return s * (np.exp(-t * 26) + 0.25 * np.exp(-t * 9)) * np.minimum(1.0, t / 0.002)


def swell(dur, lo=1500, hi=9000):
    """reverse-cymbal breath into a cut"""
    s = noise_band(dur, lo, hi)
    t = np.linspace(0, 1, len(s))
    return s * t**3


def pencil(dur=0.22):
    """a pencil stroke: scratchy band-passed noise with a little tooth"""
    s = noise_band(dur, 2200, 7000)
    t = np.arange(len(s)) / SR
    tooth = 0.6 + 0.4 * np.sin(2 * np.pi * 38 * t + rng.uniform(0, 6))
    return s * tooth * np.maximum(0, np.sin(np.pi * t / dur)) ** 0.6


def water(dur):
    s = noise_band(dur, 350, 2600)
    t = np.linspace(0, 1, len(s))
    wob = 0.7 + 0.3 * np.sin(2 * np.pi * 2.3 * t * dur + rng.uniform(0, 6))
    return s * wob * np.sin(np.pi * t) ** 1.2


class Mix:
    """Equal-power pan, softly coupled peaks and a paper-sized concert hall."""

    def __init__(self, seconds):
        self.n = round(seconds * SR)
        self.lr = np.zeros((self.n, 2))

    def put(self, sound, t, level, pan=0):
        i = round(t * SR)
        b = max(0, -i)
        i = max(0, i)
        if i >= self.n:
            return
        if type(sound) == tuple:
            for ch, sig in enumerate(sound):
                n = min(len(sig) - b, self.n - i)
                if n > 0:
                    self.lr[i : i + n, ch] += sig[b : b + n] * level
        else:
            n = min(len(sound) - b, self.n - i)
            if n <= 0:
                return
            vol = np.sqrt([1 - pan, 1 + pan]) * level
            self.lr[i : i + n] += sound[b : b + n, None] * vol

    def master(self, dest, wet=0.22, tail=2.8):
        out = self.lr.copy()
        for ch in range(2):
            t = grid(2.45)
            gen = np.random.default_rng(411 + ch)
            ir = gen.normal(size=len(t)) * np.exp(-3.23 * t)
            ir = signal.sosfilt(signal.butter(2, [193, 7600], fs=SR, btype="band", output="sos"), ir)
            ir[: int(0.021 * SR)] = 0
            ir /= np.linalg.norm(ir)
            out[:, ch] += (
                wet * signal.oaconvolve(ir, self.lr[:, ch] * 0.79 + self.lr[:, 1 - ch] * 0.21)[: self.n]
            )
        out = signal.sosfilt(signal.butter(2, 36, fs=SR, btype="high", output="sos"), out, axis=0)
        out += 0.54 * signal.sosfilt(signal.butter(1, 3140, fs=SR, btype="high", output="sos"), out, axis=0)
        n = round(SR * tail)
        out[-n:] *= np.cos(np.linspace(0, math.pi / 2, n))[:, None] ** 1.7
        out[:1920] *= np.linspace(0, 1, 1920)[:, None]
        assert np.isfinite(out).all() and np.max(abs(out)) > 0
        # Look-ahead volume rider, linked in stereo, then a smooth ceiling.
        out *= 0.143 / np.sqrt(np.mean(out**2))
        pk = maximum_filter1d(abs(out).max(1), size=5000)
        gain = uniform_filter1d(np.minimum(1, 0.873 / (pk + 1e-9)), size=2100)
        out *= gain[:, None]
        out = 0.956 * np.tanh(out * 1.09)
        # Four-times oversampling to measure the true peak.
        tp = max(np.max(np.abs(signal.resample_poly(out[:, i], 4, 1))) for i in range(2))
        target = 10 ** (-2.45 / 20)
        out *= target / tp
        path = Path(dest)
        path.parent.mkdir(exist_ok=True, parents=True)
        with wave.open(str(path), "wb") as f:
            f.setparams((2, 2, SR, 0, "NONE", "not compressed"))
            f.writeframes(np.rint(out * 32767).astype("<i2").tobytes())
        db = lambda x: 20 * np.log10(max(x, 1e-12))
        print(
            "Seconds %.3f, RMS %.1f dB, peak %.1f dB, true peak %.1f dB, final 20ms %.1f dB"
            % (
                self.n / SR,
                db(np.sqrt(np.mean(out**2))),
                db(np.max(abs(out))),
                db(target),
                db(np.max(abs(out[-960:]))),
            )
        )
