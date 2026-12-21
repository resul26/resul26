"""Score for Velocity. A three-note question, paper foley, then notes that speed up with the dart."""

from pathlib import Path

from atlas.ensemble import felt, pizz, strings
from atlas.sound import Mix, bell, celesta, pencil, shimmer, whoosh
from show import BARS, FOLD, LAND, LAUNCH, TITLE, seq, tempo


def main():
    mix = Mix(seq.seconds)
    cue = tempo.cue
    # The question while the card waits on the page.
    for t, n in [(0.3, 72), (0.75, 76), (1.2, 79), (1.9, 77)]:
        mix.put(felt(n - 12, 1.8), cue(t), 0.15, -0.2)
        mix.put(celesta(n, 1.6), cue(t) + 0.01, 0.06, 0.15)
    # Pencil guides, then crisp paper folds.
    mix.put(pencil(0.5), cue(1.35), 0.09, -0.3)
    for i, t in enumerate((2.15, 2.6, 3.05, 3.55)):
        mix.put(pencil(0.18), cue(t), 0.12, 0.25 * (-1) ** i)
        mix.put(pizz(60 + 2 * i), cue(t), 0.07, 0.2)
    for j, n in enumerate((48, 55, 64)):
        mix.put(strings(n, 2.4), cue(FOLD[0]) + j * 0.03, 0.05, j * 0.3 - 0.3)
    # Wind-up and throw.
    mix.put(whoosh(0.35, -1), cue(4.05), 0.05, -0.2)
    mix.put(whoosh(0.9), cue(LAUNCH - 0.05), 0.12, 0.1)
    # One plucked note per bar as it rises, climbing the scale. Velocity made audible.
    scale = [60, 62, 64, 67, 69, 72, 74, 76]
    for (bx, by, tp), n in zip(BARS, scale):
        mix.put(pizz(n, 0.9), cue(tp + 0.1), 0.12, (bx - 800) / 900)
        mix.put(celesta(n + 12, 1.2), cue(tp + 0.1), 0.05, (bx - 800) / 900)
    for j, n in enumerate((53, 60, 69)):
        mix.put(strings(n, 3.0), cue(LAUNCH) + j * 0.03, 0.05, j * 0.3 - 0.3)
    # Bank, dive and land on the V.
    mix.put(whoosh(0.7, -1), cue(7.45), 0.08, 0.3)
    mix.put(shimmer([72, 76, 79, 84], 2.2), cue(LAND[1] - 0.1), 0.06)
    for j, n in enumerate((48, 55, 64, 72)):
        mix.put(felt(n, 2.6), cue(LAND[1]) + j * 0.02, 0.14, j * 0.2 - 0.3)
        mix.put(strings(n, 2.0), cue(LAND[1]) + j * 0.03, 0.045, j * 0.2 - 0.3)
    mix.put(bell(84, 2.4), cue(LAND[1] + 0.05), 0.06, 0.1)
    # The opening question returns, answered, under the title.
    for t, n in [(TITLE + 0.3, 72), (TITLE + 0.6, 76), (TITLE + 0.9, 79), (TITLE + 1.2, 84)]:
        mix.put(celesta(n, 1.4), cue(t), 0.06, 0.1)
    mix.master(Path("out/score.wav"), wet=0.24, tail=0.8)


if __name__ == "__main__":
    main()
