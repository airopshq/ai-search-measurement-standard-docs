"""Counting assigned messages: eligible messages per panel and cell, the ones that matched any prompt, the ones assigned
to our prompt, and why the share divides by every eligible message.

`scene(1)` is also the static figure.
"""
import os
import sys

import numpy as np
from splinx import draw as sx

from look import C, EDGE, OUT, check, cross, padded, set_theme, t

W, H = 760, 350
UNIT = 10
ROWS = 10
P, SQ = 7.0, 5.6
GAP = 20
GY = 70
BLOCKS = (("Panel 1", "18–34", 3200, 700, 60), ("Panel 1", "35+", 2400, 450, 30),
          ("Panel 2", "18–34", 2600, 500, 40), ("Panel 2", "35+", 1800, 350, 20))
TOTAL = tuple(sum(b[k] for b in BLOCKS) for k in (2, 3, 4))
BAR_W = 330
RX = 410


def seg(u, a, b):
    if u <= a:
        return 0.0
    if u >= b:
        return 1.0
    v = (u - a) / (b - a)
    return v * v * (3 - 2 * v)


def lerp(a, b, v):
    return a + (b - a) * v


def mix(a, b, v):
    return a if v <= 0 else b if v >= 1 else sx.lerp_color(a, b, v)


def fade(colour, opacity):
    return mix(C.paper, colour, opacity / 100)


def layout():
    rng = np.random.default_rng(7)
    out, x = [], 0.0
    for panel, cell, m, matched, a in BLOCKS:
        n, nm, na = m // UNIT, matched // UNIT, a // UNIT
        order = rng.permutation(n)
        kind = np.zeros(n, dtype=int)
        kind[order[:nm]] = 1
        kind[order[:na]] = 2
        rank = np.empty(n, dtype=int)
        rank[np.argsort(-kind, kind="stable")] = np.arange(n)
        out.append((x, n, kind, rank))
        x += (n // ROWS) * P + GAP
    return out


BLOCK_XY = layout()


def cell(x0, i):
    return x0 + (i // ROWS) * P, GY + (i % ROWS) * P


def num(n):
    return f"{int(round(n)):,}"


def scene(u):
    grid = seg(u, 0.00, 0.14)
    matched = seg(u, 0.18, 0.30)
    assigned = seg(u, 0.34, 0.44)
    sort = seg(u, 0.46, 0.64)
    total = seg(u, 0.64, 0.74)
    right = seg(u, 0.76, 0.84)
    wrong = seg(u, 0.86, 0.95)

    t("One prompt, one month", 0, 14, 9.5, C.demand, weight="semibold")
    t("each square is 10 eligible messages", 0, 32, 10.5, fade(C.muted, 100 * grid))

    for (panel, label, m, nm, na), (x0, n, kind, rank) in zip(BLOCKS, BLOCK_XY):
        colour = C.panela if panel == "Panel 1" else C.panelb
        t(f"{panel} · {label}", x0, GY - 12, 10, fade(colour, 100 * grid), weight="semibold")
        tokens = []
        hits = int((kind > 0).sum())
        for i in range(n):
            a = seg(grid, i / n * 0.6, i / n * 0.6 + 0.4)
            if a <= 0:
                continue
            k = kind[i]
            x, y = cell(x0, i)
            fill = C.grey
            if k >= 1:
                fill = mix(C.grey, C.leaf, matched)
            if k == 2:
                fill = mix(fill, C.forest, assigned)
            p = seg(sort, rank[i] / hits * 0.6, rank[i] / hits * 0.6 + 0.4) if k > 0 else 0
            if p > 0:
                tokens.append((x, y, p, fill, rank[i]))
                fill = C.grey
            sx.rect(x, y, SQ, SQ, radius=1.2, fill=fade(fill, 100 * a), stroke=None)
        for x, y, p, fill, r in tokens:
            tx, ty = cell(x0, r)
            sx.rect(lerp(x, tx, p), lerp(y, ty, p), SQ, SQ, radius=1.2, fill=fill, stroke=None)

        ly = GY + ROWS * P + 20
        t(f"{num(m * grid)} eligible", x0, ly, 10, fade(C.ink, 100 * grid))
        if matched > 0:
            t(f"{num(nm * matched)} matched", x0, ly + 17, 10, fade(C.leaf, 100 * matched))
        if assigned > 0:
            t(f"{num(na * assigned)} assigned", x0, ly + 34, 10, fade(C.forest, 100 * assigned), weight="semibold")

    if total <= 0:
        return
    o = 100 * total
    sy = 214
    sx.line(0, sy, W, sy, stroke=fade(C.hair, o), width=0.8)
    t("Summed over panels and cells", 0, sy + 24, 9.5, fade(C.demand, o), weight="semibold")
    m, nm, na = TOTAL
    t(f"{num(m * total)} eligible  ·  {num(nm * total)} matched any prompt  ·  {num(na * total)} assigned to our prompt",
      W, sy + 24, 10, fade(C.muted, o), "right")

    by = sy + 96
    if right > 0:
        o = 100 * right
        sx.tex(r"$\widehat S_{km}=\dfrac{\sum A_{sbkm}}{\sum M_{sbm}}=\dfrac{150}{10{,}000}$", 0, sy + 61, 11,
               color=fade(C.ink, o), valign="middle")
        t("1.5%", BAR_W, sy + 66, 20, fade(C.forest, o), "right", weight="semibold")
        sx.rect(0, by, BAR_W, 12, radius=3, fill=fade(C.wash, o), stroke=fade(C.hair, o), width=0.8)
        sx.rect(0, by, BAR_W * na / m * right, 12, radius=1.5, fill=fade(C.forest, o), stroke=None)
        check(6, by + 32, 4.4, fade(C.forest, o), 1.6)
        t("150 of all 10,000 eligible messages", 18, by + 36, 10, fade(C.ink, o))
    if wrong > 0:
        o = 100 * wrong
        sx.tex(r"$\dfrac{\sum A_{sbkm}}{\sum \mathrm{matched}}=\dfrac{150}{2{,}000}$", RX, sy + 61, 11, color=fade(C.ink, o),
               valign="middle")
        t("7.5%", RX + BAR_W, sy + 66, 20, fade(C.accent, o), "right", weight="semibold")
        sx.rect(RX, by, BAR_W, 12, radius=3, fill=fade(C.wash, o), stroke=fade(C.hair, o), width=0.8)
        sx.rect(RX, by, BAR_W * na / nm * wrong, 12, radius=1.5, fill=fade(C.accent, o), stroke=None)
        cross(RX + 6, by + 32, 3.6, fade(C.accent, o), 1.6)
        t("150 of the 2,000 matched only: five times too high", RX + 18, by + 36, 10, fade(C.ink, o))


def render(dark):
    set_theme(dark)
    name = "counts-animated" + ("-dark" if dark else "")
    sx.Anim(name, W + 2 * EDGE, H + 2 * EDGE, padded(scene, W, H), duration=16, fps=30, loop=False).mp4(
        scale=2, bg=C.paper, workers=4)


if __name__ == "__main__":
    sx.OUT = os.path.join(OUT, "..", "motion")
    for dark in ([True] if "--dark" in sys.argv else [False] if "--light" in sys.argv else [False, True]):
        render(dark)
