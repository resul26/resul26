"""Variable-length shots, subframe sampling and local H.264 export."""

import argparse
import os

# Velocity shorts: render 9:16 by default. ATLAS_ASPECT=wide restores 16:9.
VERTICAL = os.environ.get("ATLAS_ASPECT", "vertical") != "wide"


def tall(width):
    return width * 16 // 9 if VERTICAL else width * 9 // 16

import subprocess
import time
import wave
from bisect import bisect_right
from collections import deque
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import cv2
import numpy as np
import skia

from .export import ffmpeg
from .folio import PAPER, Desk, rgba
from .render import Paper


class Sequence:
    """Positive whole or fractional durations in seconds, at a specified frame rate."""

    def __init__(self, parts, fps=30):
        if not isinstance(fps, int) or fps < 1:
            raise ValueError("Choose a positive integer frame rate.")
        self.fps = fps
        self.cuts = []
        self.starts = {}
        self.names = []
        self.frames = 0
        for name, d in parts:
            if (
                not name
                or name in self.starts
                or d <= 0
                or round(d * fps) < 1
                or abs(round(d * fps) - d * fps) > 1e-6
            ):
                raise ValueError(f"Invalid length or duplicate scene {name}")
            self.names.append(name)
            self.cuts.append(self.frames)
            self.starts[name] = self.frames / fps
            self.frames += round(d * fps)
        if not self.frames:
            raise ValueError("The sequence needs at least one shot.")
        self.seconds = self.frames / fps

    def locate(self, t):
        i = max(0, bisect_right(self.cuts, t * self.fps + 1e-8) - 1)
        return self.names[i], t - self.cuts[i] / self.fps


class Stock(Paper):
    N = 1536

    def __init__(self):
        super().__init__(seed=7, tpx=1.26)
        self.cached = None
        self.key = None

    def textures(self, cam, size):
        # Resolve wrapping on each axis once. Reuse the maps for all three
        # pigment layers, including the subpixel part of the coordinates.
        if (cam, size) == self.key:
            mo, fk, th = self.cached
            return mo.copy(), fk.copy(), th
        w, h = size
        cx, cy, z = cam

        def axis(n, center):
            d = (self.TPX * (center + (np.arange(n) - n / 2) / z)) % self.N
            return d.astype(np.float32)

        maps = cv2.convertMaps(
            np.tile(axis(w, cx), (h, 1)), np.tile(axis(h, cy)[:, None], (1, w)), cv2.CV_16SC2
        )
        fields = tuple(
            cv2.remap(layer, *maps, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
            for layer in (self.mottle, self.fleck, self.tooth)
        )
        if cx == 800 and cy == 450:
            mo, fk, th = fields
            self.cached = (mo.copy(), fk.copy(), th)
            self.key = (cam, size)
        return fields


class Print:
    def __init__(self, width, ss=1, paper=True):
        self.width = width
        self.height = h = tall(width)
        self.size = width, h
        self.ss = ss
        self.px = width / (900 if VERTICAL else 1600)
        self.raw = np.empty((h * ss, width * ss, 4), dtype=np.uint8)
        self.surface = skia.Surface(self.raw, skia.kBGRA_8888_ColorType, skia.kPremul_AlphaType)
        self.stock = Stock() if paper else None
        self.fields = []
        if paper:
            # A single continuous displacement field perturbs neighbouring strokes
            # together. The two scales suggest a wavering pen and a fibrous nib.
            g = np.random.default_rng(512)
            for axis in (0, 1):
                a = np.zeros((h, width), np.float32)
                for n, m in ((49, 0.46), (157, 0.246), (411, 0.117)):
                    a += cv2.resize(
                        g.standard_normal((round(n * h / width), n)).astype("f"),
                        self.size,
                        interpolation=cv2.INTER_CUBIC,
                    ) * (self.px * m)
                a += np.arange(width, dtype="f") if axis == 0 else np.arange(h, dtype="f")[:, None]
                self.fields.append(a)
            self.fields = cv2.convertMaps(*self.fields, cv2.CV_16SC2)

    def expose(self, draw, t, jitter=(0, 0)):
        c = self.surface.getCanvas()
        c.resetMatrix()
        c.clear(rgba(PAPER))
        c.save()
        c.translate(jitter[0] * self.ss, jitter[1] * self.ss)
        c.scale(self.px * self.ss, self.px * self.ss)
        p = Desk(c, t)
        if VERTICAL:
            p.center = (450.0, 800.0)
            p.cam = (450.0, 800.0, 1.0)
        draw(p, t)
        c.restore()
        if c.getSaveCount() != 1:
            raise ValueError("Unbalanced transform")
        self.cam, self.under = p.cam, p.under
        img = self.raw
        if self.ss > 1:
            img = cv2.resize(img, self.size, interpolation=cv2.INTER_AREA)
        return cv2.cvtColor(img, cv2.COLOR_BGRA2RGB)

    def frame(self, draw, t, samples=1, shutter=0.42, fps=30):
        if samples < 2:
            img = self.expose(draw, t)
        else:
            acc = None
            for i in range(samples):
                u = (i + 0.5) / samples - 0.5
                j = ((i * max(1, samples - 1) + samples // 2) % samples + 0.5) / samples - 0.5
                src = self.expose(draw, max(0, t + u * shutter / fps), (u * 0.6, j * 0.7))
                if acc is None:
                    acc = src.astype(np.uint16)
                else:
                    cv2.add(acc, src, acc, dtype=cv2.CV_16U)
                if i == samples // 2:
                    center = (self.cam, self.under)
            img = cv2.convertScaleAbs(acc, alpha=1 / samples)
            self.cam, self.under = center
        if self.stock:
            x, y, z = self.cam
            img = cv2.remap(img, *self.fields, interpolation=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
            if self.under:
                (a, b, c), k = self.under
                previous = self.stock.apply(img, (a, b, c * self.px), self.size)
            img = self.stock.apply(img, (x, y, z * self.px), self.size)
            if self.under:
                img = cv2.addWeighted(previous, 1 - k, img, k, 0)
        return img


def init(width, ss, paper, samples, shutter, fps):
    global studio, settings
    cv2.setNumThreads(1)
    studio = Print(width, ss, paper)
    settings = samples, shutter, fps


def render(n):
    import show

    samples, shutter, fps = settings
    t = n / fps
    if samples > 1 and hasattr(show, "sampling"):
        samples, shutter = show.sampling(t, samples, shutter)
    return studio.frame(show.draw, t, samples, shutter, fps).tobytes()


def stream(numbers, params, jobs):
    if jobs == 1:
        init(*params)
        for n in numbers:
            yield n, render(n)
        return
    with ProcessPoolExecutor(jobs, initializer=init, initargs=params) as pool:
        work = deque()
        for n in numbers:
            work.append((n, pool.submit(render, n)))
            if len(work) >= jobs + 2:
                k, f = work.popleft()
                yield k, f.result()
        for k, f in work:
            yield k, f.result()


def write(file, img):
    file.parent.mkdir(parents=True, exist_ok=True)
    if not cv2.imwrite(str(file), img[..., ::-1]):
        raise IOError(file)


def main():
    import show

    seq = show.seq
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["still", "sheet", "movie"])
    parser.add_argument(
        "numbers", type=float, nargs="*", help="Frame numbers. For movies use first and exclusive end."
    )
    parser.add_argument("--seconds", action="store_true", help="Interpret numbers as seconds.")
    parser.add_argument("--width", type=int, default=1920)
    parser.add_argument("--ss", type=int, default=1, help="Spatial supersampling factor.")
    parser.add_argument("--samples", type=int, default=1, help="Temporal samples per frame.")
    parser.add_argument("--shutter", type=float, default=0.42)
    parser.add_argument("--fps", type=int, default=seq.fps)
    parser.add_argument("--panel", type=int, default=512)
    parser.add_argument("--cols", type=int, default=3)
    parser.add_argument("--dry", action="store_true")
    parser.add_argument("-j", "--jobs", type=int, default=4)
    parser.add_argument("--silent", action="store_true")
    parser.add_argument("-o", "--output", type=Path)
    parser.add_argument("--crf", type=int, default=15)
    parser.add_argument("--preset", default="slow")
    parser.add_argument("--wav", type=Path, default=Path("out/score.wav"))
    a = parser.parse_args()
    fps = a.fps
    if (
        fps <= 0
        or a.width % 8
        or a.width < 32
        or min(a.jobs, a.ss, a.cols, a.samples, a.panel) < 1
        or a.samples > 128
    ):
        parser.error("Use a positive width divisible by 32, positive fps and sample counts.")
    if not 0 <= a.shutter <= 1:
        parser.error("Use a shutter fraction between 0 and 1")
    if not 0 <= a.crf <= 51:
        parser.error("Use a CRF between 0 and 51")
    nmax = round(seq.seconds * fps)
    ids = [round(n * fps if a.seconds else n) for n in a.numbers]
    params = (a.width, a.ss, not a.dry, a.samples, a.shutter, fps)
    if a.mode != "movie":
        init(*params)
        ids = ids or [round(t * fps) for t in show.proof]
        cols = min(len(ids), a.cols)
        w = a.panel
        h = tall(w)
        if a.mode == "sheet":
            img = np.full((((len(ids) + cols - 1) // cols) * h, cols * w, 3), PAPER, dtype=np.uint8)
        for i, n in enumerate(ids):
            if not (0 <= n < nmax):
                parser.error("Frame outside movie")
            rgb = np.frombuffer(render(n), np.uint8).reshape(tall(a.width), a.width, 3)
            if a.mode == "sheet":
                x = i % cols * w
                y = i // cols * h
                view = cv2.resize(rgb, (w, h), interpolation=cv2.INTER_AREA)
                cv2.rectangle(view, (0, 0), (46, 16), PAPER, -1)
                cv2.putText(
                    view,
                    "%05.2f" % (n / fps),
                    (1, 12),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.375,
                    (35, 26, 24),
                    1,
                    cv2.LINE_AA,
                )
                img[y : y + h, x : x + w] = view
            else:
                file = (a.output or Path("out")) / f"frame_{n:04d}.png"
                write(file, rgb)
                print(file)
        if a.mode == "sheet":
            write(a.output or Path("out/sheet.jpg"), img)
        return
    if len(ids) not in (0, 2):
        parser.error("Give a start and an exclusive end")
    first, end = ids or (0, nmax)
    if not 0 <= first < end <= nmax:
        parser.error("Invalid range")
    out = a.output or Path("out/master.mp4")
    if out.suffix.lower() != ".mp4":
        parser.error("Output must end in .mp4")
    out.parent.mkdir(exist_ok=True, parents=True)
    cmd = [
        ffmpeg(),
        "-y",
        "-loglevel",
        "error",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        f"{a.width}x{tall(a.width)}",
        "-r",
        str(fps),
        "-i",
        "-",
    ]
    if not a.silent:
        if not a.wav.exists():
            parser.error("Run score.py first, or specify --silent")
        with wave.open(str(a.wav)) as wav:
            if abs(wav.getnframes() - round(wav.getframerate() * seq.seconds)) > 1:
                parser.error("Regenerate score after changing the duration")
        cmd += [
            "-ss",
            str(first / fps),
            "-t",
            str((end - first) / fps),
            "-i",
            str(a.wav),
            "-c:a",
            "aac",
            "-b:a",
            "320k",
        ]
    cmd += [
        "-vf",
        "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709",
        "-c:v",
        "libx264",
        "-preset",
        a.preset,
        "-threads",
        "6",
        "-pix_fmt",
        "yuv420p",
        "-crf",
        str(a.crf),
        "-colorspace",
        "bt709",
        "-color_primaries",
        "bt709",
        "-color_trc",
        "bt709",
        "-g",
        str(2 * fps),
    ]
    entries = [str(t - first / fps) for t in seq.starts.values() if first / fps < t < end / fps]
    if entries:
        cmd += ["-force_key_frames", ",".join(entries)]
    cmd += ["-movflags", "+faststart+write_colr", str(out)]
    t = time.perf_counter()
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as process:
        try:
            for n, buf in stream(range(first, end), params, a.jobs):
                process.stdin.write(buf)
                if (n - first) % 50 == 0:
                    print("%d/%d  %.2fs" % (n, end, time.perf_counter() - t), flush=True)
        finally:
            process.stdin.close()
        if process.wait() != 0:
            raise RuntimeError("FFmpeg failed")
    print(out, round(time.perf_counter() - t, 2), "s")
