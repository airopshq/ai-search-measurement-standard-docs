"""Animated aggregation: each prompt is demand times score, the areas add into one total, and averaging first overshoots."""
import os
import sys

from splinx import draw as sx

from look import C, EDGE, OUT, cross, padded, set_theme, t

W, H = 760, 300
BASE = 250
K, S = 0.026, 140
PROMPTS = (("carry-on prompt", 10000, 0.36, 3600), ("pet prompt", 1000, 0.80, 800))
COL_X, COL_W = 400, 120
AVG_X = 600


def seg(u, a, b):
    if u <= a:
        return 0.0
    if u >= b:
        return 1.0
    v = (u - a) / (b - a)
    return v * v * (3 - 2 * v)


def lerp(a, b, v):
    return a + (b - a) * v


def scene(u):
    first = seg(u, 0.02, 0.16)
    second = seg(u, 0.22, 0.36)
    add = seg(u, 0.44, 0.62)
    total = seg(u, 0.64, 0.70)
    avg = seg(u, 0.78, 0.92)

    t("Per prompt, then summed", 0, 14, 9.5, C.combine, weight="semibold")
    t("width = demand, height = score, area = impressions", 0, 34, 10.5, C.muted)
    sx.line(0, BASE, 360, BASE, stroke=C.hair, width=1)

    stack_top = BASE
    x = 0.0
    for i, (name, demand, score, imp) in enumerate(PROMPTS):
        grow = first if i == 0 else second
        if grow <= 0:
            x += demand * K + 10
            continue
        w0, h0 = demand * K, score * S
        h1 = w0 * h0 / COL_W
        mv = seg(add, i * 0.5, 0.5 + i * 0.5)
        go = seg(mv, 0.2, 1)
        rx, ry = lerp(x, COL_X, go), lerp(BASE - h0 * grow, stack_top - h1, go)
        rw, rh = lerp(w0, COL_W, go), lerp(h0 * grow, h1, go)
        fill = C.forest if i == 0 else C.leaf
        if mv > 0:
            sx.rect(x, BASE - h0, w0, h0, radius=2, fill=None, stroke=fill, width=1, dash=[3, 2.5], opacity=70 * seg(mv, 0.6, 1))
            t(f"{imp:,}", x + w0 / 2 if i == 0 else x + w0 + 6, BASE - h0 / 2 + 4 if i == 0 else BASE - h0 + 12, 10,
              C.muted, "center" if i == 0 else "left", opacity=100 * seg(mv, 0.7, 1))
        sx.rect(rx, ry, rw, rh, radius=2, fill=fill, stroke=C.paper, width=1)
        label_o = 100 * grow * (1 - seg(mv, 0, 0.2))
        if i == 0:
            t(f"{demand:,} × {score:.2f} = {imp:,}", x + w0 / 2, BASE - h0 / 2 + 4, 10.5, C.paper, "center",
              weight="semibold", opacity=label_o)
        else:
            t(f"{demand:,} × {score:.2f}", x + w0 + 6, BASE - h0 + 12, 10.5, C.ink, opacity=label_o)
            t(f"= {imp:,}", x + w0 + 6, BASE - h0 + 27, 10.5, C.ink, opacity=label_o)
        if mv > 0:
            t(f"{imp:,}", COL_X + COL_W + 8, ry + rh / 2 + 4, 10, C.muted, opacity=100 * seg(mv, 0.8, 1))
        stack_top -= h1
        x += w0 + 10

    if add > 0:
        sx.line(COL_X - 10, BASE, COL_X + COL_W + 10, BASE, stroke=C.hair, width=1, opacity=100 * add)
    if total > 0:
        t("4,400", COL_X + COL_W / 2, stack_top - 10, 18, C.combine, "center", weight="semibold", opacity=100 * total)
        t("impressions", COL_X + COL_W / 2, BASE + 18, 10, C.muted, "center", opacity=100 * total)

    if avg > 0:
        area = 11000 * K * 0.58 * S
        ah = area / COL_W
        sx.rect(AVG_X, BASE - ah * avg, COL_W, ah * avg, radius=2, fill=C.accent, stroke=C.accent, width=1.2,
                dash=[4, 3], opacity=20)
        sx.line(AVG_X - 10, BASE, AVG_X + COL_W + 10, BASE, stroke=C.hair, width=1)
        t("Average score × total demand", AVG_X + COL_W + 10, 14, 9.5, C.accent, "right", weight="semibold", opacity=100 * avg)
        t("0.58 × 11,000", AVG_X + COL_W / 2, BASE - ah / 2, 10.5, C.accent, "center", opacity=100 * avg)
        t("6,380", AVG_X + COL_W / 2, BASE - ah - 10, 18, C.accent, "center", weight="semibold",
          opacity=100 * seg(u, 0.88, 0.94))
        o = 100 * seg(u, 0.90, 0.96)
        cross(AVG_X + 18, BASE + 14, 4, C.accent, 1.5)
        t("45% too high", AVG_X + 28, BASE + 18, 10, C.accent, opacity=o)


def render(dark):
    set_theme(dark)
    name = "aggregate-animated" + ("-dark" if dark else "")
    sx.Anim(name, W + 2 * EDGE, H + 2 * EDGE, padded(scene, W, H), duration=14, fps=30, loop=False).mp4(
        scale=2, bg=C.paper, workers=4)


if __name__ == "__main__":
    sx.OUT = os.path.join(OUT, "..", "motion")
    for dark in ([True] if "--dark" in sys.argv else [False] if "--light" in sys.argv else [False, True]):
        render(dark)
