"""Animated scoring: answers by state, widths set by credits, added into one bar, then smoothed toward the prior."""
import os
import sys

from splinx import draw as sx

from look import C, EDGE, OUT, padded, set_theme, t

W, H = 760, 300
TILE, GAP_T = 22, 6
GX, GY = 0, 64
BAR_Y, UNIT = 214, 21
STATES = ["R"] * 6 + ["P"] * 4 + ["N"] * 2 + ["D"] + ["O"] * 7
CREDIT = {"R": 1.0, "P": 0.25, "N": 0.10, "D": 0.0, "O": 0.0}
NAMES = {"R": "recommends", "P": "positive", "N": "neutral", "D": "negative", "O": "absent"}
RX = 500


def seg(u, a, b):
    if u <= a:
        return 0.0
    if u >= b:
        return 1.0
    v = (u - a) / (b - a)
    return v * v * (3 - 2 * v)


def lerp(a, b, v):
    return a + (b - a) * v


def fill(s):
    return {"R": C.forest, "P": C.leaf, "N": C.mint, "D": C.paper, "O": C.wash}[s]


def stroke(s):
    return {"R": None, "P": None, "N": C.forest, "D": C.accent, "O": C.hair}[s]


def scene(u):
    appear = seg(u, 0.0, 0.14)
    credit = seg(u, 0.20, 0.34)
    add = seg(u, 0.40, 0.58)
    total = seg(u, 0.60, 0.68)
    smooth = seg(u, 0.74, 0.92)

    t("Score", 0, 14, 9.5, C.answers, weight="semibold")
    t("20 answers to one prompt this month", 0, 34, 10.5, C.muted, opacity=100 * appear)
    t("width = credit", 300, 34, 10.5, C.answers, weight="medium", opacity=100 * credit)

    x_bar = 0.0
    paid = [i for i, s in enumerate(STATES) if CREDIT[s] > 0]
    for i, s in enumerate(STATES):
        a = seg(appear, i / 20 * 0.7, i / 20 * 0.7 + 0.3)
        if a <= 0:
            continue
        c = CREDIT[s]
        gx = GX + (i % 10) * (TILE + GAP_T)
        gy = GY + (i // 10) * (TILE + GAP_T)
        w0 = lerp(TILE, max(c * TILE, 0.0), credit)
        bw = c * UNIT
        k = paid.index(i) if c > 0 else 0
        mv = seg(add, k * 0.05, 0.4 + k * 0.05)
        x = lerp(gx, x_bar, mv)
        y = lerp(gy, BAR_Y, mv)
        w = lerp(w0, bw, mv)
        h = TILE
        if c == 0:
            sx.rect(gx, gy, TILE, TILE, radius=3, fill=fill(s), stroke=stroke(s), width=0.9, opacity=100 * a * (1 - credit))
            continue
        sx.rect(x, y, w, h, radius=3 * (1 - mv) + 0.5, fill=fill(s), stroke=stroke(s), width=0.9, opacity=100 * a)
        x_bar += bw

    if credit > 0:
        for k, s in enumerate(("R", "P", "N", "O")):
            ly = GY + 4 + k * 18
            sx.rect(300, ly, 12, 12, radius=2, fill=fill(s), stroke=stroke(s), width=0.8, opacity=100 * credit)
            label = "other" if s == "O" else NAMES[s]
            t(f"{label} · {CREDIT[s]:g}", 318, ly + 10, 9.5, C.muted, opacity=100 * credit)

    if add > 0:
        sx.rect(0, BAR_Y, 20 * UNIT, TILE, radius=3, fill=None, stroke=C.hair, width=0.9, opacity=100 * add)
        t("0", 0, BAR_Y + TILE + 16, 9, C.muted, opacity=100 * add)
        t("20 answers' worth", 20 * UNIT, BAR_Y + TILE + 16, 9, C.muted, "right", opacity=100 * add)
    if total > 0:
        t("7.2 of 20", 7.2 * UNIT + 6, BAR_Y - 8, 10.5, C.ink, weight="semibold", opacity=100 * total)
        t("score", 0, BAR_Y - 30, 10, C.muted, opacity=100 * total)
        t("0.36", 46, BAR_Y - 28, 18, C.answers, weight="semibold", opacity=100 * total)

    if smooth > 0:
        o = 100 * smooth
        sx.line(RX - 24, 50, RX - 24, 280, stroke=C.hair, width=1, opacity=o)
        t("Smooth", RX, 14, 9.5, C.answers, weight="semibold", opacity=o)
        t("recommendation share, with τ = 10", RX, 34, 10.5, C.muted, opacity=o)
        for i in range(20):
            sx.rect(RX + i * 12.5, 64, 10.5, 18, radius=2, fill=C.forest if i < 6 else C.wash,
                    stroke=None if i < 6 else C.hair, width=0.8, opacity=o)
        t("this month: 6 of 20 → 0.30", RX, 102, 10, C.ink, opacity=o)
        for i in range(10):
            sx.rect(RX + i * 12.5, 116, 10.5, 18, radius=2, fill=C.forest if i < 2 else C.wash, stroke=C.forest,
                    width=0.8, dash=[2, 2], opacity=o * (0.5 if i >= 2 else 0.8))
        t("prior: 10 pseudo-answers at 0.20", RX, 154, 10, C.ink, opacity=o)
        ny, x0, x1 = 214, RX + 6, RX + 250
        X = lambda v: x0 + (v - 0.15) / 0.2 * (x1 - x0)
        sx.line(x0, ny, x1, ny, stroke=C.hair, width=1.5, opacity=o)
        for v in (0.20, 0.30):
            sx.circle(X(v), ny, 5.5, fill=C.grey if v == 0.20 else C.paper, stroke=None if v == 0.20 else C.forest,
                      width=1.5, opacity=o)
            t(f"{v:.2f}", X(v), ny - 12, 9.5, C.muted, "center", opacity=o)
        pos = lerp(0.30, 0.267, seg(u, 0.84, 0.94))
        sx.circle(X(pos), ny, 6, fill=C.answers, stroke=None, opacity=o)
        t("smoothed 0.267", X(0.267), ny + 26, 10.5, C.answers, "center", weight="semibold", opacity=100 * seg(u, 0.9, 0.96))


def render(dark):
    set_theme(dark)
    name = "score-animated" + ("-dark" if dark else "")
    sx.Anim(name, W + 2 * EDGE, H + 2 * EDGE, padded(scene, W, H), duration=14, fps=30, loop=False).mp4(
        scale=2, bg=C.paper, workers=4)


if __name__ == "__main__":
    sx.OUT = os.path.join(OUT, "..", "motion")
    for dark in ([True] if "--dark" in sys.argv else [False] if "--light" in sys.argv else [False, True]):
        render(dark)
