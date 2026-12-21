"""Fit caption word times to a narration track without a speech model.

python align.py s3 path/to/voice.wav
  -> narration/s3.wav (mono, 24 kHz, 40 s) and shorts/timing/s3.json

For each 10 s scene it finds the voiced span (energy in the speech band), splits it into
voiced runs, and spreads the scene's words across the voiced time in proportion to their
syllables, so pauses in the voice become gaps in the captions.
"""

import importlib
import json
import sys
import wave
from pathlib import Path

import numpy as np
from scipy import signal

from shorts.common import syllables

SR = 24_000
HOP = 0.01


def read(path):
    with wave.open(str(path)) as w:
        ch, rate, n = w.getnchannels(), w.getframerate(), w.getnframes()
        x = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float64) / 32768
    x = x.reshape(-1, ch).mean(axis=1)
    if rate != SR:
        x = signal.resample_poly(x, SR, rate)
    return x


def voiced(x):
    sos = signal.butter(4, [250, 3500], "bandpass", fs=SR, output="sos")
    y = signal.sosfiltfilt(sos, x)
    hop = int(HOP * SR)
    frames = len(y) // hop
    e = np.sqrt(np.mean(y[: frames * hop].reshape(frames, hop) ** 2, axis=1) + 1e-12)
    db = 20 * np.log10(e)
    floor = np.percentile(db, 15)
    peak = np.percentile(db, 95)
    on = db > floor + 0.45 * (peak - floor)
    # Close gaps shorter than 120 ms, drop blips shorter than 60 ms.
    on = signal.medfilt(on.astype(float), 7) > 0.5
    return on


def align(name, wav):
    short = importlib.import_module(f"shorts.{name}")
    x = read(wav)
    n = 40 * SR
    x = np.pad(x, (0, max(0, n - len(x))))[:n]
    out_wav = Path("narration") / f"{name}.wav"
    out_wav.parent.mkdir(exist_ok=True)
    with wave.open(str(out_wav), "w") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())
    on = voiced(x)
    scenes = []
    for i, (line, _) in enumerate(short.SCENES):
        a, b = int(i * 10 / HOP), int((i + 1) * 10 / HOP)
        seg = on[a:b]
        idx = np.nonzero(seg)[0]
        words = line.split()
        if len(idx) == 0:
            raise SystemExit(f"No speech found in scene {i + 1}")
        t = np.arange(len(seg)) * HOP
        # Cumulative voiced time inside the scene.
        cum = np.cumsum(seg) * HOP
        total = cum[-1]
        weights = np.array([syllables(w) + 0.35 for w in words], float)
        edges = np.concatenate([[0], np.cumsum(weights) / weights.sum() * total])
        times = []
        for k, w in enumerate(words):
            s = t[np.searchsorted(cum, edges[k], side="right").clip(0, len(t) - 1)]
            e = t[np.searchsorted(cum, edges[k + 1] - 1e-6, side="left").clip(0, len(t) - 1)] + HOP
            times.append({"word": w, "start": round(float(s), 3), "end": round(float(max(e, s + 0.08)), 3)})
        scenes.append(times)
        print(f"scene {i + 1}: speech {t[idx[0]]:.2f}-{t[idx[-1]]:.2f} s, {len(words)} words")
    f = Path("shorts/timing") / f"{name}.json"
    f.parent.mkdir(exist_ok=True)
    f.write_text(json.dumps(scenes, indent=1))
    print(f"Saved {out_wav} and {f}")


if __name__ == "__main__":
    align(sys.argv[1], sys.argv[2])
