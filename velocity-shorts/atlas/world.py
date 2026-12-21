"""Tile assembly, survey guides and painter's order for a Living Atlas sheet."""

from . import extras
from .core import Tile

WORLD_CENTER = (0.0, 50.0)


class World:
    def __init__(self):
        self.tiles = {}
        self.order = []
        self.under = []

    def add(self, tile):
        self.tiles[tile.name] = tile

    def finalize(self):
        for t in self.tiles.values():
            t.finalize(WORLD_CENTER)
            t.ground_shapes = [s for s in t.shapes if not s.sky]
            t.sky_shapes = [s for s in t.shapes if s.sky]
            if t.kind in ("tile", "sat"):
                _placeholder(t)
        self.order = sorted(self.tiles.values(), key=lambda t: getattr(t, "zkey", (t.i + t.j, t.i)))
        return self

    def bounds(self):
        xs, ys = [], []
        for t in self.tiles.values():
            for s in t.shapes:
                xs += [s.bbox[0], s.bbox[2]]
                ys += [s.bbox[1], s.bbox[3]]
        return min(xs), min(ys), max(xs), max(ys)


def _placeholder(t):
    """The pencil promise of a tile: its footprint, ruled and ticked."""
    keep = t.shapes
    t.shapes = []
    t.cur_group = None
    if t.kind == "tile":
        e = [[(0, 0), (1, 0)], [(1, 0), (1, 1)], [(1, 1), (0, 1)], [(0, 1), (0, 0)]]
        a = t.guide(e[1:3], ticks=10, over=0.06)
        b = t.guide(e[:1] + e[3:], over=0.06)
        c = t.guide([[(0, 0), (1, 1)], [(1, 0), (0, 1)]], over=0.0, w=0.3)
        d = t.guide(
            [[(1, 1, 0), (1, 1, -0.11)], [(0, 1, 0), (0, 1, -0.11)], [(1, 0, 0), (1, 0, -0.11)]], over=0.2
        )
        shapes = [a, b, c, d]
        x = t.guide(
            [[(0.44, 0.5), (0.56, 0.5)], [(0.5, 0.44), (0.5, 0.56)], t.ring(0.5, 0.5, 0.035, n=14)],
            over=0.0,
            w=0.36,
        )
        x.stage = "cross"
        shapes.append(x)
    else:
        cu, cv, ru, rv = getattr(t, "foot", (0.5, 0.5, 0.3, 0.3))
        a = t.guide([t.ring(cu, cv, ru, rv=rv, n=36)])
        b = t.guide(
            [[(cu - ru * 1.2, cv), (cu + ru * 1.2, cv)], [(cu, cv - rv * 1.2), (cu, cv + rv * 1.2)]],
            ticks=4,
            over=0.05,
        )
        x = t.guide(
            [[(cu - 0.05, cv), (cu + 0.05, cv)], [(cu, cv - 0.05), (cu, cv + 0.05)]], over=0.0, w=0.36
        )
        x.stage = "cross"
        shapes = [a, b, x]
    for k, s in enumerate(shapes):
        s.tp = -1.0 + 0.07 * k  # rewritten by the timeline
        s.dp = 0.26
        s.te = 0.16 + 0.05 * k
        s.de = 0.3
    t.placeholder = shapes
    t.shapes = keep


def build_world(layout, builders, starts, only=None, tempo=1.40):
    """layout maps a unique name to (i, j[, kind[, sort_key]])."""
    w = World()
    main = {tuple(x[:2]) for x in layout.values() if len(x) == 2 or x[2] == "tile"}
    for name, spec in layout.items():
        if only and name not in only:
            continue
        i, j = spec[:2]
        kind = spec[2] if len(spec) > 2 else "tile"
        t = Tile(name, i, j, kind, seed=sum((i + 1) * ord(c) for i, c in enumerate(name)))
        t.start = starts.get(name, 0)
        t.rate = (1.4 if kind == "sat" else 1.0) / tempo
        if len(spec) > 3:
            t.zkey = spec[3]
        builders[name](t)
        if kind == "tile":
            faces = [f for f, nb in (("L", (i, j + 1)), ("R", (i + 1, j))) if nb not in main]
            if faces:
                t.underside(faces, depth=20 if i + j >= 2 else 28)
        if kind == "sat":
            t.bob = (1.4, 8 + len(name) % 4, len(name) * 2.4)
        if kind in ("tile", "sat"):
            extras.construction_marks(t)
        w.add(t)
    return w.finalize()
