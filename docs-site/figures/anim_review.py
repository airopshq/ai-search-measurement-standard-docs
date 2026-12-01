"""The review sample: 100 candidates drawn from each side of the verifier, reviewed by hand, and the two sample rates
scaled back to all candidates to give the true count, recall and the correction.

`scene(1)` is also the static figure.
"""
import os
import sys

import numpy as np
from splinx import draw as sx

from look import C, EDGE, OUT, padded, set_theme, t

W, H = 760, 300
P, SQ = 7.0, 5.6
POP_Y = 50
GRID_Y, STEP, R = 160, 12.5, 4.4
SIDES = (
    {"x": 0, "title": "Accepted by the verifier", "n": 150, "hits": 90, "hit": "forest", "miss": "accent",
     "hit_label": "really match", "miss_label": "don't", "rate": r"$\pi=\tfrac{90}{100}=0.9$",
     "scaled": r"$0.9\times150=135$", "scaled_label": "right"},
    {"x": 272, "title": "Rejected by the verifier", "n": 350, "hits": 13, "hit": "leaf", "miss": "hair",
     "hit_label": "really match", "miss_label": "don't", "rate": r"$\tfrac{13}{100}=0.13$",
     "scaled": r"$0.13\times350\approx45$", "scaled_label": "missed"},
)
BX, BY, BW, BH = 548, 26, 212, 272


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


def sample(n, seed):
    picked = np.random.default_rng(seed).permutation(n)[:100]
    slot = np.full(n, -1)
    slot[picked] = np.arange(100)
    return slot


SLOTS = (sample(150, 3), sample(350, 5))


def pop_xy(x0, i):
    return x0 + (i // 10) * P, POP_Y + (i % 10) * P


def grid_xy(x0, k):
    return x0 + (k % 10) * STEP + R, GRID_Y + (k // 10) * STEP + R


def scene(u):
    pop = seg(u, 0.00, 0.08)
    draw = seg(u, 0.11, 0.21)
    fly = seg(u, 0.24, 0.42)
    review = seg(u, 0.46, 0.62)
    rate = seg(u, 0.66, 0.76)
    total = seg(u, 0.80, 0.86)
    recall = seg(u, 0.87, 0.91)
    corr = seg(u, 0.92, 0.96)

    for side, slot in zip(SIDES, SLOTS):
        x0, n, hits = side["x"], side["n"], side["hits"]
        hit, miss = getattr(C, side["hit"]), getattr(C, side["miss"])
        o = 100 * pop
        t(side["title"], x0, 14, 9.5, fade(C.demand, o), weight="semibold")
        t(f"{n} candidates", x0, 36, 12, fade(C.ink, o), weight="semibold")

        for i in range(n):
            a = seg(pop, i / n * 0.6, i / n * 0.6 + 0.4)
            if a <= 0:
                continue
            x, y = pop_xy(x0, i)
            k = slot[i]
            if k < 0:
                sx.rect(x, y, SQ, SQ, radius=1.2, fill=fade(C.grey, 100 * a), stroke=None)
                continue
            d = seg(draw, k / 100 * 0.6, k / 100 * 0.6 + 0.4)
            sx.rect(x, y, SQ, SQ, radius=1.2, fill=fade(mix(C.grey, C.demand, d), 100 * a), stroke=None)

        if draw > 0:
            lx = x0 + 12 + sx.textw(f"{n} candidates", 12, font="Inter", weight="semibold")
            sx.rect(lx, 27, SQ + 1, SQ + 1, radius=1.2, fill=fade(C.demand, 100 * draw), stroke=None)
            t("100 sampled for review", lx + 11, 35, 9.5, fade(C.muted, 100 * draw))
        for i in np.flatnonzero(slot >= 0):
            k = slot[i]
            f = seg(fly, k / 100 * 0.75, k / 100 * 0.75 + 0.25)
            if f <= 0:
                continue
            px, py = pop_xy(x0, i)
            gx, gy = grid_xy(x0, k)
            cx, cy = lerp(px + SQ / 2, gx, f), lerp(py + SQ / 2, gy, f)
            r = seg(review, k / 100 * 0.7, k / 100 * 0.7 + 0.3)
            good = k < hits
            if good:
                fill, stroke = mix(C.demand, hit, r), None
            elif side["hit"] == "forest":
                fill, stroke = mix(C.demand, C.paper, r), (miss if r > 0 else None)
            else:
                fill, stroke = mix(C.demand, C.wash, r), (miss if r > 0 else None)
            sx.circle(cx, cy, lerp(SQ / 2, R, f), fill=fill, stroke=fade(stroke, 100 * r) if stroke else None, width=1)

        tx = x0 + 140
        if review > 0:
            o = 100 * review
            got = int(round(hits * seg(review, 0, 0.9)))
            sx.circle(tx + 5, GRID_Y + 10, 4.4, fill=fade(hit, o), stroke=None)
            t(f"{got} {side['hit_label']}", tx + 15, GRID_Y + 14, 10.5, fade(C.ink, o))
            sx.circle(tx + 5, GRID_Y + 30, 4.4, fill=fade(C.paper if side["hit"] == "forest" else C.wash, o),
                      stroke=fade(miss, o), width=1)
            t(f"{100 - got} {side['miss_label']}", tx + 15, GRID_Y + 34, 10.5, fade(C.muted, o))
        if rate > 0:
            o = 100 * rate
            sx.tex(side["rate"], tx, GRID_Y + 70, 11, color=fade(C.ink, o), valign="middle")
            w = sx.tex(side["scaled"], tx, GRID_Y + 100, 11, color=fade(hit if side["hit"] == "forest" else C.forest, o),
                       valign="middle")
            t(side["scaled_label"], tx + w + 5, GRID_Y + 104, 10.5, fade(C.muted, o))

    if total <= 0:
        return
    o = 100 * total
    sx.rect(BX, BY, BW, BH, radius=10, fill=fade(C.mint, o), stroke=fade(C.forest, o), width=1.2)
    t("True count", BX + 18, BY + 26, 9.5, fade(C.forest, o), weight="semibold")
    w = sx.tex(r"$135+45=$", BX + 18, BY + 66, 14, color=fade(C.ink, o), valign="middle")
    t("180", BX + 24 + w, BY + 74, 24, fade(C.forest, o), weight="semibold")
    t("instead of 150 assigned", BX + 18, BY + 98, 10, fade(C.muted, o))
    if recall > 0:
        o = 100 * recall
        sx.line(BX + 18, BY + 120, BX + BW - 18, BY + 120, stroke=fade(C.hair, o), width=0.8)
        t("recall", BX + 18, BY + 144, 10, fade(C.muted, o))
        sx.tex(r"$\rho=\dfrac{135}{180}=0.75$", BX + 18, BY + 178, 13, color=fade(C.ink, o), valign="middle")
    if corr > 0:
        o = 100 * corr
        t("correction", BX + 18, BY + 218, 10, fade(C.muted, o))
        sx.tex(r"$\kappa=\dfrac{\pi}{\rho}=\dfrac{0.9}{0.75}=1.2$", BX + 18, BY + 252, 13, color=fade(C.forest, o),
               valign="middle")


def render(dark):
    set_theme(dark)
    name = "review-animated" + ("-dark" if dark else "")
    sx.Anim(name, W + 2 * EDGE, H + 2 * EDGE, padded(scene, W, H), duration=20, fps=30, loop=False).mp4(
        scale=2, bg=C.paper, workers=4)


if __name__ == "__main__":
    sx.OUT = os.path.join(OUT, "..", "motion")
    for dark in ([True] if "--dark" in sys.argv else [False] if "--light" in sys.argv else [False, True]):
        render(dark)
