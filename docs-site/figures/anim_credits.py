"""Credits change the total: the same demand and answers scored with every allowed pair of mention credits. Cells fill
from the smallest total to the largest, the pairs that break the ordering rule are ruled out, and the chosen pair is
compared with the two extremes.

`scene(1)` is also the static figure.
"""
import os
import sys

import numpy as np
from splinx import draw as sx

from look import C, EDGE, OUT, padded, set_theme, t
from synthetic import credit_grid, generate

W, H = 760, 320
LEVELS, GRID = credit_grid(generate())
CHOSEN = (2, 1)
X0, Y0, CWD, CHT = 110, 62, 84, 38
LO, HI = GRID.min(), GRID.max()
ALLOWED = [(i, j) for i in range(5) for j in range(5) if LEVELS[j] <= LEVELS[i]]
RANK = {c: r for r, c in enumerate(sorted(ALLOWED, key=lambda c: GRID[c]))}
STOPS = np.array([[0xE2, 0xF1, 0xE8], [0x2F, 0xB3, 0x6D], [0x23, 0x62, 0x47]]) / 255


def seg(u, a, b):
    if u <= a:
        return 0.0
    if u >= b:
        return 1.0
    v = (u - a) / (b - a)
    return v * v * (3 - 2 * v)


def mix(a, b, v):
    return a if v <= 0 else b if v >= 1 else sx.lerp_color(a, b, v)


def fade(colour, opacity):
    return mix(C.paper, colour, opacity / 100)


def fmt(v):
    return f"{v / 1e6:.1f}M"


def heat(v, dark):
    if dark is not None:
        u = (v - LO) / (HI - LO)
        return (C.mint, C.leaf, C.forest)[0 if u < 0.25 else 1 if u < 0.75 else 2]
    u = (v - LO) / (HI - LO)
    a = STOPS[0] + (STOPS[1] - STOPS[0]) * min(u * 2, 1) if u < 0.5 else STOPS[1] + (STOPS[2] - STOPS[1]) * (u - 0.5) * 2
    return "#%02X%02X%02X" % tuple(int(round(c * 255)) for c in a)


DARK_MODE = None


def scene(u):
    axes = seg(u, 0.00, 0.08)
    ruled = seg(u, 0.10, 0.20)
    fill = seg(u, 0.24, 0.62)
    chosen = seg(u, 0.68, 0.76)
    extremes = seg(u, 0.80, 0.92)

    o = 100 * axes
    t("Total impressions by mention credit", 0, 14, 9.5, fade(C.answers, o), weight="semibold")
    t("Jan–Aug, same demand and answers in every cell; only the credits change", 0, 32, 10, fade(C.muted, o))
    for i, ap in enumerate(LEVELS):
        t(f"{ap:g}", X0 - 10, Y0 + i * CHT + CHT / 2 + 4, 10, fade(C.ink, o), "right")
    for j, a0 in enumerate(LEVELS):
        t(f"{a0:g}", X0 + j * CWD + CWD / 2, Y0 + 5 * CHT + 16, 10, fade(C.ink, o), "center")
    t("neutral mention credit", X0 + 2.5 * CWD, Y0 + 5 * CHT + 34, 10, fade(C.muted, o), "center")
    t("positive", X0 - 64, Y0 - 14, 10, fade(C.muted, o))
    t("credit", X0 - 64, Y0 - 2, 10, fade(C.muted, o))

    n = len(ALLOWED)
    for i in range(5):
        for j in range(5):
            x, y = X0 + j * CWD, Y0 + i * CHT
            sx.rect(x + 2, y + 2, CWD - 4, CHT - 4, radius=4, fill=None, stroke=fade(C.hair, o), width=0.8)
            if (i, j) not in RANK:
                g = 100 * ruled
                sx.rect(x + 2, y + 2, CWD - 4, CHT - 4, radius=4, fill=fade(C.wash, g), stroke=fade(C.hair, g),
                        width=0.8, dash=[3, 2])
                sx.line(x + 12, y + CHT - 10, x + CWD - 12, y + 10, stroke=fade(C.hair, g), width=0.8)
                continue
            r = RANK[(i, j)]
            g = seg(fill, r / n * 0.75, r / n * 0.75 + 0.25)
            if g <= 0:
                continue
            v = GRID[i, j]
            dark = (v - LO) / (HI - LO) > 0.45
            sx.rect(x + 2, y + 2, CWD - 4, CHT - 4, radius=4, fill=fade(heat(v, DARK_MODE), 100 * g), stroke=None)
            t(fmt(v), x + CWD / 2, y + CHT / 2 + 4, 10.5, fade("#FFFFFF" if dark else C.ink, 100 * g), "center",
              weight="semibold" if (i, j) == CHOSEN and chosen > 0 else "regular")
    if ruled > 0:
        t("ruled out: neutral credit above positive", X0 + 3 * CWD + 4, Y0 - 10, 9, fade(C.muted, 100 * ruled))

    rx = X0 + 5 * CWD + 26
    base = GRID[CHOSEN]
    if chosen > 0:
        i, j = CHOSEN
        sx.rect(X0 + j * CWD, Y0 + i * CHT, CWD, CHT, radius=6, fill=None, stroke=fade(C.accent, 100 * chosen), width=2)
        t("Chosen: 0.25 and 0.10", rx, 80, 11, fade(C.accent, 100 * chosen), weight="semibold")
        t(f"{fmt(base)} impressions", rx, 98, 10.5, fade(C.ink, 100 * chosen))
    if extremes > 0:
        o = 100 * extremes
        for k, (label, v, cell) in enumerate((("Recommendations only", GRID[0, 0], (0, 0)),
                                              ("Full credit for any mention", GRID[4, 4], (4, 4)))):
            y = 140 + k * 70
            t(label, rx, y, 10, fade(C.muted, o))
            bw = 160 * v / HI
            sx.rect(rx, y + 8, 160 * base / HI, 10, radius=3, fill=None, stroke=fade(C.accent, o), width=0.9,
                    dash=[2.5, 2])
            sx.rect(rx, y + 8, bw, 10, radius=3, fill=fade(heat(v, DARK_MODE), o), stroke=None)
            rel = f"{v / base:.0%} of the chosen" if v < base else f"{v / base:.1f}× the chosen"
            t(f"{fmt(v)}  ·  {rel}", rx, y + 34, 10, fade(C.ink, o))
        t("dashed: the chosen total", rx, 282, 9, fade(C.muted, o))


def render(dark):
    global DARK_MODE
    set_theme(dark)
    DARK_MODE = True if dark else None
    name = "credits-animated" + ("-dark" if dark else "")
    sx.Anim(name, W + 2 * EDGE, H + 2 * EDGE, padded(scene, W, H), duration=14, fps=30, loop=False).mp4(
        scale=2, bg=C.paper, workers=4)


if __name__ == "__main__":
    sx.OUT = os.path.join(OUT, "..", "motion")
    for dark in ([True] if "--dark" in sys.argv else [False] if "--light" in sys.argv else [False, True]):
        render(dark)
