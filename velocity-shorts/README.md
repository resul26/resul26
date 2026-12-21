# Velocity faceless shorts, redrawn in the Living Atlas style

Five 40-second vertical shorts rebuilt from the Higgsfield faceless-video scripts in Drive, drawn as
ink-and-wash animation with the [Living Atlas](https://github.com/pradeepxkapoor/living-atlas)
renderer (MIT, see `LICENSE`).

The benchmark format is kept exactly: 40 s, 9:16 (1080 × 1920), four 10-second scenes, one narration
line per scene, word-timed burned captions, and the same picture beats as the original scripts.
The look replaces the painted-oil AI clips with drawn, editable scenes.

| Short | Source script (Drive) | Original output |
| --- | --- | --- |
| `s1` Nobody learns to ride efficiently | `shorts_animated-scripts_2026-10-26.md`, short 1 | Higgsfield short 1 (2026-10-26) |
| `s2` Open one front door | `shorts_animated-scripts_2026-10-26.md`, short 2 | Higgsfield short 2 (2026-10-26) |
| `s3` TRADS, the tortoise rollover alarm | `short-01_trads-tortoise_script.md` | `short-01_trads-tortoise_2026-10-29.mp4` |
| `s4` Are we all going to lose our jobs? | `short-02_lose-our-jobs_script.md` | `short-02_lose-our-jobs_real-matt_2026-10-30.mp4` |
| `s5` Three laptops in the back of a car | `short-03_three-laptops-in-a-car_script.md` | `short-03_three-laptops-in-a-car_2026-10-30.mp4` |

## Files

- `shorts/s1.py` … `shorts/s5.py`: the four scenes of each short, with the narration lines.
- `shorts/common.py`: captions, the character rig, props, camera.
- `show.py`: picks a short (`SHORT=s3`) and crossfades the scenes.
- `score.py`: music bed and foley; mixes `narration/<short>.wav` if present.
- `renders/`: finished MP4s (1080×1920, re-encoded at CRF 24 for the repo; `out/` holds the full-quality masters) and proof sheets.

## Narration and captions

Each short uses **its original narration**, taken from the hosted Higgsfield MP4
(`narration/<short>.wav`, mono 24 kHz). Shorts 1 and 2 were delivered with a music bed baked
into that track, so only foley is added on top. Shorts 3 to 5 had no music, so they get a
drawn-to-picture score, ducked under the voice.

Captions use the **same cards as the originals**: `shorts/cards.py` holds every caption card read
off the burned-in captions (sampled every 0.4 s), and `python -m shorts.cards` turns them into
word times in `shorts/timing/`. Each word in a card is timed by syllable weight.

The narration for shorts 1 and 2 was reworded after the Drive script tables were written.
The `SCENES` lines in `s1.py` and `s2.py` follow what is actually spoken.

To use a new voice instead: `python align.py s3 new_voice.wav` writes `narration/s3.wav`. It also
writes a rough `shorts/timing/s3.json` that fits the words into the voiced stretches of each scene.
Then rerender with `./render_all.sh s3`.

## Render

```sh
python -m pip install -r requirements.txt     # Linux may also need: apt-get install libegl1
SHORT=s1 python film.py sheet --width 576 --cols 6 --panel 288 -o out/s1.jpg   # quick proof
./render_all.sh            # all five: score, movie, check  (about 3 min each on 4 cores)
./render_all.sh s3 s4      # or just some
```

The renderer here is patched for 9:16 (`ATLAS_ASPECT=wide` restores 16:9).
