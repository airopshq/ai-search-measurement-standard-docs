"""Shared look for the methodology figures: palette, type, and the small marks they reuse."""
import os
from contextlib import contextmanager

import numpy as np
from splinx import draw as sx

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "public", "figures")

LIGHT = {
    "muted": "#726e68",
    "hair": "#e0dbd4",
    "paper": "#FFFFFF",
    "wash": "#f4f1ec",
    "mint": "#ece6dc",
    "forest": "#363430",
    "leaf": "#8a7f72",
    "grey": "#cfc9c1",
    "accent": "#726e68",
    "panela": "#4a5a68",
    "panelb": "#5b174c",
    "panelatint": "#e4e6e8",
    "panelbtint": "#eddfe8",
    "topics": "#1d1b19",
    "demand": "#5a524a",
    "answers": "#8c8073",
    "combine": "#a89a8a",
    "topicstint": "#e9e4dc",
    "demandtint": "#e7e1d7",
    "answerstint": "#efe9de",
    "combinetint": "#f0ebe2",
}
DARK = {
    "muted": "#b0a99f",
    "hair": "#3a3631",
    "paper": "#12110f",
    "wash": "#1d1b19",
    "mint": "#2a2622",
    "forest": "#d4cbbf",
    "leaf": "#a89c8c",
    "grey": "#4d4741",
    "accent": "#b8b1aa",
    "panela": "#a9b6c2",
    "panelb": "#c9a3bd",
    "panelatint": "#24282c",
    "panelbtint": "#2c2028",
    "topics": "#ebe7e1",
    "demand": "#c9bfb1",
    "answers": "#a09484",
    "combine": "#7d7265",
    "topicstint": "#2a2622",
    "demandtint": "#2a2723",
    "answerstint": "#2d2924",
    "combinetint": "#2e2a25",
}
INK = "#1d1b19"

PAL = sx.Palette(LIGHT, DARK, ink=INK)
C = type("C", (), {**LIGHT, "ink": INK})
DARK_INK = "#ebe7e1"


def set_theme(dark):
    """Point C at the light or dark colours (for raster exports such as animations)."""
    for k, v in (DARK if dark else LIGHT).items():
        setattr(C, k, v)
    C.ink = DARK_INK if dark else INK

sx.OUT = OUT
if sx.live():
    import tempfile

    sx.OUT = os.path.join(tempfile.gettempdir(), "splinx-live-figures")
sx.QUIET = True
sx.INCREMENTAL = False
sx.use_palette(PAL)


EDGE = 6


@contextmanager
def figure(name, W, H):
    """A W by H figure on a page with an EDGE margin on every side, so strokes on the edge are never clipped."""
    with sx.doc(name, W + 2 * EDGE, H + 2 * EDGE, svg=True):
        with sx.view(center=(W / 2, H / 2), zoom=1):
            yield
        issues = [m for m in sx.check(min_pt=7) if not m.startswith("tiny")]
        print(f"check {name}: " + ("clean" if not issues else f"{len(issues)} issues"))
        for m in issues:
            print("   ", m)


def t(s, x, y, size=12, color=INK, anchor="left", weight="regular", italic=False, **kw):
    return sx.text(s, x, y, size, color, anchor, font="Inter", weight=weight, italic=italic, **kw)


def it(s, x, y, size=11, color=C.muted, anchor="left", **kw):
    return t(s, x, y, size, color, anchor, **kw)


def bf(s, x, y, size=13, color=INK, anchor="left", **kw):
    return t(s, x, y, size, color, anchor, weight="semibold", **kw)


def eyebrow(s, x, y, color=C.forest, anchor="left"):
    return sx.text(s.upper(), x, y, 9.5, color, anchor, font="Inter", weight="semibold", tracking=80)


def math(s, x, y, size=12, color=INK, anchor="left", **kw):
    return sx.tex(s, x, y, size, color, anchor, **kw)


def card(x, y, w, h, fill=C.paper, stroke=C.hair, width=1.0, radius=6):
    return sx.rect(x, y, w, h, radius=radius, fill=fill, stroke=stroke, width=width)


def badge(n, x, y, r=7.5, fill=INK, color=C.paper):
    sx.circle(x, y, r, fill=fill, stroke=None)
    t(str(n), x, y + 3.4, 9, color, "center", weight="semibold")


def star(x, y, r=6.5, fill=C.accent):
    sx.star(x, y, r, 5, 0.45, fill=fill, stroke=INK, width=0.6)


def check(x, y, s=5, color=C.forest, width=1.6):
    sx.polyline([[x - s, y], [x - s * 0.35, y + s * 0.65], [x + s, y - s * 0.75]], stroke=color, width=width, fill=None)


def cross(x, y, s=4, color=C.accent, width=1.6):
    sx.line(x - s, y - s, x + s, y + s, stroke=color, width=width)
    sx.line(x - s, y + s, x + s, y - s, stroke=color, width=width)


def arrow(a, b, col=C.muted, w=0.9, head=4.5):
    return sx.arrow(a, b, col, w=w, head=head)


def pill(s, x, y, size=11, fill=C.mint, stroke=C.forest, color=INK, pad=9, h=22):
    w = sx.textw(s, size, font="Inter") + 2 * pad
    sx.rect(x, y, w, h, radius=h / 2, fill=fill, stroke=stroke, width=0.9)
    t(s, x + w / 2, y + h / 2 + size * 0.36, size, color, "center")
    return w


def scatter(rng, n, cx, cy, sx_, sy_):
    return np.c_[rng.normal(cx, sx_, n), rng.normal(cy, sy_, n)]


def padded(scene, W, H):
    """A scene drawn with a margin on every side, for a canvas of W + 2 * EDGE by H + 2 * EDGE."""
    def draw(u):
        with sx.view(center=(W / 2, H / 2), zoom=1):
            scene(u)
    return draw

