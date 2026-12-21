"""Local render, diagnostic stills, or H.264 with a sample-aligned WAV."""

import argparse
import multiprocessing as mp
import os
import shutil
import subprocess
import time
import wave
from collections import deque
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import cv2
import numpy as np

from .motion import FPS
from .render import Renderer


def ffmpeg():
    if os.getenv("FFMPEG"):
        return os.environ["FFMPEG"]
    if shutil.which("ffmpeg"):
        return "ffmpeg"
    import imageio_ffmpeg as io

    return io.get_ffmpeg_exe()


def init(width, ss, ink, only=None):
    global R, low, tour, W, H
    from stage import make, tour

    cv2.setNumThreads(1)
    W, H = width, width * 9 // 16
    t = time.time()
    world = make(only)
    R = Renderer(world, size=(W, H), ss=ss, grain=ink)
    pad = max(8, round(W * 0.022))
    low = Renderer(world, size=(W + 2 * pad, H + 2 * pad), ss=1, grain=False) if ss != 1 else None
    if mp.current_process().name == "MainProcess":
        print(
            "Ready in %.1fs / %d pieces / %d shapes"
            % (time.time() - t, len(world.order), sum(len(t.shapes) for t in world.order)),
            flush=True,
        )


def camera(f):
    x, y, z = tour.camera(f)
    return x, y, z * W / 1920


def still(n, override=None):
    if override:
        x, y, z = override
        cam = (x, y, z * W / 1920)
    else:
        cam = camera(n)
    return R.frame(n / FPS, cam)


def sweep(n):
    """Integrate the shutter with true scene samples plus in-between reprojections."""
    build = n < tour.build - 20
    if not low or not (build or tour.moving(n)):
        return still(n)
    a = camera(n - 0.4)
    b = camera(n + 0.4)
    travel = max(a[2], b[2]) * np.hypot(a[0] - b[0], a[1] - b[1]) + W * 0.55 * abs(1 - a[2] / b[2])
    speed = travel * 1920 / W
    if speed < (4.5 if build else 2.2):
        return still(n)
    count = 4 if speed > 42 else 2
    shutter = 0.42 if build else 0.52
    step = shutter / count
    warps = max(2, min(14, round(travel * shutter / 0.8 / count / 1.5)))
    acc = np.zeros((H, W, 3), np.float32)
    for j in range(count):
        f = n + (j + 0.5 - count / 2) * step
        x, y, z = camera(f)
        buf = low.frame(f / FPS, (x, y, z))
        for k in range(warps):
            u, v, w = camera(f + ((k + 0.5) / warps - 0.5) * step)
            s = w / z
            # The sample has a margin, so the shutter never invents a mirrored edge.
            dw, dh = low.size
            mat = np.float32(
                [[s, 0, (W - s * dw) * 0.5 + (x - u) * w], [0, s, (H - s * dh) * 0.5 + (y - v) * w]]
            )
            acc += cv2.warpAffine(buf, mat, (W, H), borderMode=cv2.BORDER_REFLECT)
    rgb = cv2.convertScaleAbs(acc, alpha=1 / (warps * count))
    # A moving sheet loses its fine grain as well as its fine lines.
    grain = 1 / (1 + (speed / 24) ** 1.25)
    return R.paper.apply(rgb, camera(n), (W, H), grain) if R.paper else rgb


def frame(n):
    return sweep(n).tobytes()


def frames(jobs, params, ids):
    if jobs == 1:
        init(*params)
        for n in ids:
            yield n, frame(n)
        return
    with ProcessPoolExecutor(jobs, initializer=init, initargs=params) as pool:
        # Bounded window even when a busy swoop precedes easily drawn holds.
        pending = deque()
        for n in ids:
            pending.append((n, pool.submit(frame, n)))
            if len(pending) >= jobs * 2:
                k, result = pending.popleft()
                yield k, result.result()
        for k, result in pending:
            yield k, result.result()


def save(path, rgb):
    path.parent.mkdir(exist_ok=True, parents=True)
    if not cv2.imwrite(str(path), rgb[:, :, ::-1]):
        raise OSError(path)


def main():
    from stage import tour

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["still", "shots", "sheet", "movie"])
    parser.add_argument(
        "frames", nargs="*", type=int, help="zero-based frames, or first and exclusive end for movie"
    )
    parser.add_argument("-j", "--jobs", type=int, default=4)
    parser.add_argument("-o", "--output", type=Path)
    parser.add_argument("--silent", action="store_true")
    parser.add_argument("--dry", action="store_true", help="skip paper texture for previews")
    parser.add_argument("--ss", type=int, default=2)
    parser.add_argument("--width", type=int, default=1920)
    parser.add_argument("--crf", type=int, default=15)
    parser.add_argument("--only", nargs="+")
    parser.add_argument("--at", nargs=3, type=float, metavar=("X", "Y", "ZOOM"))
    a = parser.parse_args()
    if a.width < 32 or a.width % 32:
        parser.error("width must be a positive multiple of 32")
    if a.jobs < 1 or a.ss < 1 or not 0 <= a.crf <= 51:
        parser.error("set positive --jobs and --ss, and --crf between 0 and 51")
    if a.mode == "movie" and len(a.frames) not in (0, 2):
        parser.error("a movie frame range requires both start and exclusive end")
    if a.mode == "movie" and a.at:
        parser.error("--at is for stills and sheets only")
    params = (a.width, a.ss, not a.dry, a.only)
    dest = Path("out")
    dest.mkdir(exist_ok=True)
    if a.mode != "movie":
        init(*params)
        ids = a.frames or [tour.build - 50] + [f + 50 for f in tour.cuts[:-1]] + [tour.frames - 30]
        if a.mode == "sheet":
            w, h = 608, 342
            cols = min(len(ids), 3)
            sheet = np.full((((len(ids) + cols - 1) // cols) * h, w * cols, 3), 235, np.uint8)
        for i, n in enumerate(ids):
            pic = still(n, a.at)
            if a.mode == "sheet":
                y, x = divmod(i, cols)
                small = cv2.resize(pic, (w, h), interpolation=cv2.INTER_AREA)
                cv2.rectangle(small, (0, 0), (57, 20), (251, 250, 244), -1)
                cv2.putText(
                    small, "%04d" % n, (4, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.54, (46, 43, 52), 1, cv2.LINE_AA
                )
                sheet[y * h : y * h + h, x * w : x * w + w] = small
            else:
                output = (a.output or dest) / ("frame_%04d.png" % n)
                save(output, pic)
                print(output)
        if a.mode == "sheet":
            save(a.output or dest / "sheet.jpg", sheet)
        return
    start, end = a.frames or (0, tour.frames)
    if not (0 <= start < end <= tour.frames):
        parser.error("frame range outside timeline")
    wav = dest / "score.wav"
    if not a.silent and not wav.exists():
        parser.error("Render score.py first, or use --silent")
    if not a.silent:
        with wave.open(str(wav), "rb") as score:
            if abs(score.getnframes() - round(tour.seconds * score.getframerate())) > 1:
                parser.error("score length differs from timeline. Run score.py again")
    path = a.output or dest / "master.mp4"
    if path.suffix.lower() != ".mp4":
        parser.error("choose an .mp4 movie path")
    path.parent.mkdir(exist_ok=True, parents=True)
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
        f"{a.width}x{a.width * 9 // 16}",
        "-r",
        str(FPS),
        "-i",
        "-",
    ]
    if not a.silent:
        cmd += [
            "-ss",
            str(start / FPS),
            "-t",
            str((end - start) / FPS),
            "-i",
            str(wav),
            "-c:a",
            "aac",
            "-b:a",
            "256k",
        ]
    cmd += [
        "-vf",
        # Set the colour description on the frames as well as the output stream.
        # Newer FFmpeg builds can derive x264's VUI from these frame properties.
        "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,"
        "setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709",
        "-c:v",
        "libx264",
        "-preset",
        "slow",
        "-threads",
        "5",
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
        "50",
    ]
    cuts = [f for f in tour.cuts if start < f < end]
    if cuts:
        cmd += ["-force_key_frames", ",".join(str((f - start) / FPS) for f in cuts)]
    cmd += ["-movflags", "+faststart+write_colr", str(path)]
    t = time.time()
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as proc:
        try:
            for n, buf in frames(a.jobs, params, range(start, end)):
                proc.stdin.write(buf)
                if (n - start) % 50 == 0:
                    print("%d/%d   %.1f seconds" % (n, end, time.time() - t), flush=True)
        finally:
            proc.stdin.close()
        if proc.wait() != 0:
            raise RuntimeError("ffmpeg exited with code " + str(proc.returncode))
    print("Saved", path, round(time.time() - t, 1), "s")
