"""Optional end credits on the same moving paper. No font data is copied."""

from functools import lru_cache

import skia

from .folio import INK
from .gesture import S


@lru_cache(maxsize=64)
def type_run(text, families, size, bold):
    fm = skia.FontMgr.RefDefault()
    style = skia.FontStyle.Bold() if bold else skia.FontStyle.Normal()
    face = None
    for family in families:
        face = fm.matchFamilyStyle(family, style)
        if face is not None:
            break
    face = face or fm.matchFamilyStyleCharacter("", style, ["en"], ord("a"))
    if face is None:
        raise RuntimeError("Install a typeface or provide one known to your system")
    font = skia.Font(face, size)
    ids = font.textToGlyphs(text)
    if not all(ids):
        raise ValueError(f"No glyph for part of {text!r} in {face.getFamilyName()}")
    widths = font.getWidths(ids)
    return tuple(zip(font.getPaths(ids), widths)), sum(widths)


def imprint(p, text, x, y, size, progress=1, c=INK, bold=False, mono=False, maximum=1440):
    """A centre-aligned line of Latin type, registered by baseline."""
    if progress <= 0:
        return
    families = (
        ("Cascadia Mono", "Menlo", "DejaVu Sans Mono", "Consolas", "Liberation Mono", "Courier New")
        if mono
        else ("Georgia", "Iowan Old Style", "Liberation Serif", "DejaVu Serif", "Times New Roman")
    )
    run, width = type_run(text, families, size, bold)
    with p.at(x, y, s=min(1, maximum / max(1, width))):
        cursor = -width / 2
        for i, (outline, advance) in enumerate(run):
            k = S(progress * (len(text) + 4), i, i + 4)
            if k > 0 and outline is not None:
                with p.at(cursor, (1 - k) * size * 0.235, 0, 1, 0.61 + 0.39 * k):
                    p.shape(outline, c, 0, a=k)
            cursor += advance
