"""Caption cards read off the burned-in captions of the original Higgsfield shorts.

Each card is (first second shown, first second gone, text), sampled every 0.4 s, so times are
good to about 0.4 s. `python -m shorts.cards` writes shorts/timing/<short>.json with each
word timed inside its card by syllable weight.
"""

import json
from pathlib import Path

CARDS = {
    "s1": [
        (1.2, 2.8, "Nobody learns to ride"), (2.8, 3.6, "a bike efficiently."), (4.0, 6.0, "You wobble, you overcorrect,"),
        (6.0, 6.8, "and you put a"), (6.8, 7.6, "foot down on the"), (7.6, 8.8, "warm summer road."),
        (10.8, 12.0, "Now picture a parent"), (12.0, 13.2, "who charges a shiny"), (13.2, 14.8, "coin for every single"),
        (14.8, 15.4, "wobble."), (16.0, 17.2, "That little rider would"), (17.2, 18.4, "never climb back onto"), (18.4, 19.2, "the bike."),
        (21.2, 22.0, "That is what a"), (22.0, 23.2, "usage cap does to"), (23.2, 24.8, "people learning AI at"),
        (24.8, 25.4, "work."), (26.0, 27.2, "Early mistakes aren't a"), (27.2, 28.0, "cost,"), (28.0, 28.8, "they're tuition."),
        (31.2, 32.0, "The biggest bills come"), (32.0, 33.6, "from machines running all"), (33.6, 34.2, "day long,"),
        (34.4, 36.0, "never from people learning,"), (36.0, 37.6, "so let the training"), (37.6, 38.8, "wheels come off slowly."),
    ],
    "s2": [
        (1.2, 2.4, "Most companies choose their"), (2.4, 3.6, "AI projects in a"), (3.6, 4.4, "boardroom."),
        (4.8, 6.4, "They score forty ideas"), (6.4, 8.0, "before anyone has touched"), (8.0, 8.8, "the real work."),
        (11.6, 12.0, "There is a better"), (12.0, 12.8, "first move."), (13.6, 14.8, "Open one safe front"),
        (14.8, 15.6, "door to the tools,"), (15.6, 17.2, "and let every single"), (17.2, 18.4, "person walk inside."),
        (21.2, 22.4, "Then simply watch."), (23.2, 24.0, "A few desks light"), (24.0, 25.2, "up, and those people"),
        (25.2, 26.8, "build things nobody in"), (26.8, 28.0, "the boardroom would ever"), (28.0, 28.6, "have imagined."),
        (30.8, 32.4, "Those glowing windows become"), (32.4, 33.6, "your map."), (33.6, 34.8, "Begin from the bottom,"),
        (34.8, 36.0, "and only then go"), (36.0, 38.0, "top-down, wherever the work"), (38.0, 39.2, "will not get stuck."),
    ],
    "s3": [
        (0.8, 2.4, "My son TK three-D"), (2.4, 4.4, "printed thirty tiny tortoises"), (4.4, 5.6, "for every kid in"),
        (5.6, 6.4, "his class,"), (6.4, 7.6, "all because his own"), (7.6, 8.8, "pet tortoise was turning"), (8.8, 9.4, "one."),
        (11.2, 12.4, "Then one afternoon he"), (12.4, 13.2, "came to me worried,"), (13.2, 15.2, "because tortoises occasionally"),
        (15.2, 16.8, "roll onto their backs"), (16.8, 18.0, "and struggle to turn"), (18.0, 18.8, "themselves over."),
        (20.8, 22.0, "So, out in the"), (22.0, 22.8, "shed,"), (22.8, 24.0, "we grabbed a camera,"), (24.0, 25.2, "wrote some code,"),
        (25.2, 26.0, "and trained a model"), (26.0, 26.8, "to spot it."), (27.6, 29.2, "He calls it TRADS."),
        (30.8, 33.2, "So don't force AI"), (33.2, 34.4, "on your children."), (34.4, 35.6, "Connect it to whatever"),
        (35.6, 36.8, "they already care about,"), (36.8, 38.4, "and eventually, they'll be"), (38.4, 39.2, "teaching you."),
    ],
    "s4": [
        (0.4, 1.6, "Back in February twenty"), (1.6, 2.4, "twenty-three,"), (2.8, 4.0, "I gathered our developers"),
        (4.0, 5.2, "to share my excitement"), (5.2, 7.6, "about ChatGPT writing code,"), (7.6, 8.8, "and was met with"),
        (8.8, 9.6, "folded arms."), (11.2, 12.4, "Our most senior developer"), (12.4, 14.0, "asked whether everybody in"),
        (14.0, 14.8, "that room was going"), (14.8, 16.0, "to lose their job,"), (16.4, 17.2, "and honestly,"),
        (17.6, 18.4, "I'd felt that same"), (18.4, 19.0, "dread."), (20.4, 21.6, "So I explained that"),
        (21.6, 22.8, "every role would transform"), (22.8, 24.8, "completely, and that everyone"),
        (24.8, 26.8, "across the organisation would"), (26.8, 28.4, "learn artificial intelligence"),
        (28.4, 29.2, "through their own work."), (31.2, 32.4, "Today GoTeam has grown"), (32.4, 34.0, "past twelve hundred people,"),
        (34.0, 35.2, "and my answer is"), (35.2, 36.0, "the same,"), (36.4, 37.2, "your job will change,"),
        (37.6, 38.8, "and we'll make you"), (38.9, 39.7, "ready."),
    ],
    "s5": [
        (1.6, 3.2, "Recently I sat in"), (3.2, 3.6, "the back of a"), (3.6, 5.2, "car in traffic, with"),
        (5.2, 6.8, "three laptops open and"), (6.8, 8.4, "three different AI agents"), (8.4, 9.2, "running at once."),
        (11.2, 12.4, "One I ignored for"), (12.4, 12.8, "half an hour,"), (12.8, 14.8, "another I monitored every"),
        (14.8, 15.4, "few minutes,"), (15.6, 16.8, "and the third needed"), (16.8, 18.8, "me collaborating right alongside"),
        (20.0, 21.6, "We already drive this"), (21.6, 23.2, "way, with parking sensors,"), (23.6, 24.8, "lane assist,"),
        (24.8, 27.2, "cruise control and self-driving,"), (27.2, 28.4, "each handing the car"), (28.4, 29.2, "more responsibility."),
        (30.8, 32.0, "Yet businesses treat AI"), (32.0, 33.6, "as all or nothing,"), (34.0, 35.2, "so choose deliberately how"),
        (35.2, 36.8, "much control each task"), (36.8, 38.4, "deserves, as you would"), (38.4, 39.2, "behind the wheel."),
    ],
}


def build(name):
    from shorts.common import syllables

    scenes = [[], [], [], []]
    for card, (a, b, text) in enumerate(CARDS[name]):
        words = text.split()
        weights = [syllables(w) + 0.35 for w in words]
        total = sum(weights)
        span = b - a - 0.1
        t = a
        i = int(a // 10)
        for w, k in zip(words, weights):
            d = span * k / total
            scenes[i].append({"word": w, "start": round(t - 10 * i, 3), "end": round(t + d - 10 * i, 3), "card": card})
            t += d
    f = Path(__file__).parent / "timing" / f"{name}.json"
    f.parent.mkdir(exist_ok=True)
    f.write_text(json.dumps(scenes, indent=1))
    return f


if __name__ == "__main__":
    for n in CARDS:
        print(build(n))
