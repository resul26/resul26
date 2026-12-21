# Velocity — 10 s ink-and-wash film

A skill card folds into a paper dart, flies a rising curve that leaves value bars in its wake, then banks and lands as the Velocity "V". Follow the saffron tick: card corner → dart nose → point of the V.

Built with the [Living Atlas](https://github.com/pradeepxkapoor/living-atlas) renderer (MIT, see `LICENSE`). Everything is drawn in Python.

- `show.py` — the drawing and timing (card → dart → V, chart, title)
- `score.py` — the music and foley (notes climb as each bar rises)
- `renders/velocity-10s-1080p.mp4` — the finished film with sound
- `renders/velocity-proof.jpg` — frame sheet decoded from the MP4

## Render

```sh
python -m pip install -r requirements.txt   # Linux may also need: apt-get install libegl1
python film.py sheet --width 960 --ss 1      # quick frame sheet -> out/sheet.jpg
python score.py                               # -> out/score.wav
python film.py movie --width 1920 --samples 4 --shutter 0.46 -j 4 -o out/master.mp4
python check.py out/master.mp4 --sheet out/proof.jpg
```

Edit the timing constants at the top of `show.py` (`FOLD`, `LAUNCH`, `APEX`, `LAND`, `TITLE`) and the title text at the bottom of `scene()`.
