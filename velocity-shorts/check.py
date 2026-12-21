"""Inspect the decoded movie, its frame clock and its soundtrack against show.py."""

import argparse
import math
import re
import subprocess
from pathlib import Path

import cv2
import numpy as np

import show
from atlas.export import ffmpeg
from atlas.sound import SR


def require(test, message):
    if not test:
        raise SystemExit(message)


def timeline():
    seq = show.seq
    for name, frame in zip(seq.names, seq.cuts):
        require(seq.locate(frame / seq.fps) == (name, 0), f"Cut drift at {name}.")
    for t in show.proof:
        require(0 <= t < seq.seconds, f"Proof {t} is outside the timeline.")
    if not hasattr(show, "tempo"):
        return
    clock = show.tempo
    a, b = clock.xy[0][0], clock.xy[-1][0]
    require(abs(a) < 1e-9 and abs(b - seq.seconds) < 1e-9, "Timing and scene list have different endpoints.")
    for sec, pose in clock.xy:
        require(abs(clock.cue(pose) - sec) < 1e-6, f"Sound sync failed at {sec}.")
    motion = np.array([clock(n / seq.fps) for n in range(seq.frames + 1)])
    require(
        np.isfinite(motion).all() and np.all(np.diff(motion) > 0), "The drawing clock stopped or reversed."
    )


def board(path, pics, cols):
    require(path.suffix.lower() in {".jpg", ".jpeg", ".png"}, "Give the sheet an image extension.")
    cols = min(len(pics), cols)
    while len(pics) % cols:
        pics.append(np.full_like(pics[0], (224, 236, 241)))
    grid = np.vstack([np.hstack(pics[i : i + cols]) for i in range(0, len(pics), cols)])
    path.parent.mkdir(exist_ok=True, parents=True)
    require(cv2.imwrite(str(path), grid), f"Could not save {path}.")
    print(f"Proof  {path}")


def video(src, first, last, fps, sheet, cols):
    cv2.setNumThreads(1)
    cap = cv2.VideoCapture(str(src))
    require(cap.isOpened(), f"Cannot open {src}")
    w, h = [int(cap.get(c)) for c in (cv2.CAP_PROP_FRAME_WIDTH, cv2.CAP_PROP_FRAME_HEIGHT)]
    require(w * 16 == h * 9 or w * 9 == h * 16, "Unexpected aspect ratio.")
    require(abs(cap.get(cv2.CAP_PROP_FPS) - fps) < 0.001, f"Expected {fps} fps. For drafts, specify --fps.")
    take = {first, last - 1, *(round(t * fps) for t in show.proof)}
    if sum(first <= n < last for n in take) < 4:
        take.update(np.linspace(first, last - 1, min(last - first, 8)).round().astype(int))
    pics = []
    changes = []
    flat = []
    n = first
    prev = None
    still = longest = 0
    try:
        while True:
            ok, img = cap.read()
            if not ok:
                break
            if sheet and n in take:
                thumb = cv2.resize(img, (234, 416) if h > w else (416, 234), interpolation=cv2.INTER_AREA)
                cv2.rectangle(thumb, (0, 0), (71, 19), (224, 236, 241), -1)
                cv2.putText(
                    thumb,
                    f"{n / fps:.2f}s",
                    (3, 14),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.472,
                    (33, 35, 40),
                    1,
                    cv2.LINE_AA,
                )
                pics.append(thumb)
            small = cv2.resize(img, (320, 180), interpolation=cv2.INTER_AREA)
            if np.std(cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)) < 3:
                flat.append(n)
            if prev is not None:
                diff = float(cv2.absdiff(small, prev).mean())
                changes.append(diff)
                still = still + 1 if diff == 0 else 0
                longest = max(longest, still)
            n += 1
            prev = small
    finally:
        cap.release()
    print(f"Video  {w} x {h}   {fps} fps   {n - first} frames   {(n - first) / fps:.3f} seconds")
    require(n == last, f"Expected {last - first} frames, decoded {n - first}.")
    if sheet:
        board(sheet, pics, cols)
    # Flag isolated changes. An intentional cut can also produce a peak.
    spikes = [
        first + i + 1
        for i, d in enumerate(changes)
        if 2 <= i < len(changes) - 2
        and d > 2.5
        and d > 2.8 * max(changes[i - 2 : i] + changes[i + 1 : i + 3])
    ]
    if changes:
        at = first + int(np.argmax(changes)) + 1
        print(f"Mean frame difference  {min(changes):.3f} to {max(changes):.3f}   largest at {at / fps:.3f}s")
    print(
        f"Flat frames  {len(flat)}   longest repeat after the first frame  {longest}   isolated changes  {len(spikes)}"
    )
    if flat or spikes:
        print("Inspect frames", sorted(flat[:6] + spikes[:12]))
    return not (flat or spikes or longest >= fps * 0.5)


def audio(src, duration):
    cmd = [
        ffmpeg(),
        "-hide_banner",
        "-nostdin",
        "-nostats",
        "-loglevel",
        "info",
        "-xerror",
        "-i",
        str(src),
        "-map",
        "0:a:0",
        "-c:a",
        "pcm_f32le",
        "-f",
        "f32le",
        "-",
    ]
    result = subprocess.run(cmd, capture_output=True)
    log = result.stderr.decode("utf-8", "replace")
    require(
        result.returncode == 0,
        "Audio decode failed. Use --silent only for an intentionally silent movie.\n" + log[-640:],
    )
    require(re.search(rf"Audio: [^\n]*\b{SR} Hz, stereo", log), f"Expected a stereo soundtrack at {SR} Hz.")
    lr = np.frombuffer(result.stdout, dtype="<f4").reshape(-1, 2)
    require(
        lr.size and abs(len(lr) - round(duration * SR)) <= 2048,
        "Audio length differs by more than AAC padding.",
    )
    require(np.isfinite(lr).all(), "Invalid audio samples.")
    peak = float(np.abs(lr).max())
    require(0 < peak < 1, "Silent or clipped output. Inspect the mix.")
    rms = np.sqrt(np.mean(lr.astype(float) ** 2, axis=0))

    def db(x):
        return 20 * math.log10(max(1e-10, x))

    tail = float(np.abs(lr[-960:]).max())
    print(
        f"Audio  {len(lr) / SR:.3f} seconds   {SR} Hz stereo   peak {db(peak):.1f} dBFS   "
        f"RMS L/R {db(rms[0]):.1f} / {db(rms[1]):.1f} dBFS   last 20 ms {db(tail):.1f} dBFS"
    )
    require(min(rms) > 1e-8, "One audio channel is silent.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("movie", type=Path, nargs="?", default=Path("out/master.mp4"))
    parser.add_argument("--fps", type=int, default=show.seq.fps)
    span = parser.add_mutually_exclusive_group()
    span.add_argument("--frames", type=int, nargs=2, metavar=("FIRST", "END"))
    span.add_argument("--seconds", type=float, nargs=2, metavar=("FIRST", "END"))
    parser.add_argument("--silent", action="store_true")
    parser.add_argument(
        "--strict", action="store_true", help="Fail on flat frames, half-second repeats or isolated cuts."
    )
    parser.add_argument("--sheet", type=Path)
    parser.add_argument("--cols", type=int, default=4)
    args = parser.parse_args()
    require(min(args.fps, args.cols) > 0, "Columns and frame rate must be positive.")
    total = round(show.seq.seconds * args.fps)
    start, end = args.frames or (0, total)
    if args.seconds:
        start, end = [round(t * args.fps) for t in args.seconds]
    require(0 <= start < end <= total, "Specify a nonempty range with an exclusive end.")
    timeline()
    clean = video(args.movie, start, end, args.fps, args.sheet, args.cols)
    if not args.silent:
        audio(args.movie, (end - start) / args.fps)
    if args.strict:
        require(clean, "Review the flagged frames.")


if __name__ == "__main__":
    main()
