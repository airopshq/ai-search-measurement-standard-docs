"""AI Search Impressions at a glance, for the framework overview, told as a weekly time series: answers to each prompt
are collected every week, each week gets a score, the prompt's weekly volume weights that score, and the prompts add up
into one weekly series."""
import numpy as np
from splinx import draw as sx

from look import C, figure, t

W, H = 760, 228
CY0, CH = 6, 216
CARDS = ((0, 176, "Collect answers"), (200, 172, "Score each week"), (396, 176, "Weight by volume"),
         (596, 164, "Add up"))
WEEKS = 8
TOP, BASE = CY0 + 56, CY0 + 176

rng = np.random.default_rng(12)
wk = np.arange(WEEKS)
SCORE = np.array([0.55 + 0.10 * np.sin(wk / 2.2) + 0.03 * rng.normal(size=WEEKS),
                  0.32 + 0.05 * wk / WEEKS + 0.03 * rng.normal(size=WEEKS),
                  0.16 + 0.12 * np.clip(wk - 3, 0, None) / WEEKS + 0.02 * rng.normal(size=WEEKS)])
VOLUME = np.array([0.42 + 0.12 * wk / WEEKS, 0.70 + 0.25 * np.sin(wk / 3.0), 0.55 + 0.30 * wk / WEEKS])
IMPRESSIONS = SCORE * VOLUME


def prompt_colour(p):
    return sx.lerp_color(C.combinetint, C.combine, (1.0, 0.62, 0.34)[p])


def card(x, w, title):
    sx.rect(x, CY0, w, CH, radius=10, fill=C.paper, stroke=C.hair, width=1)
    sx.rect(x, CY0, w, 4, radius=2, fill=C.combine, stroke=None)
    t(title, x + 12, CY0 + 24, 10, C.combine, weight="semibold")


def joints():
    y = CY0 + CH / 2
    for (x, w, _), (nx, _, _) in zip(CARDS, CARDS[1:]):
        sx.line(x + w, y, nx, y, stroke=C.combine, width=1.3)
        sx.circle(x + w, y, 3, fill=C.combine, stroke=None)
        sx.circle(nx, y, 3, fill=C.combine, stroke=None)


def axis(x0, x1, label=True):
    sx.line(x0, BASE, x1, BASE, stroke=C.hair, width=1)
    if label:
        t("weeks", x1, BASE + 14, 8, C.muted, "right")


def cols(x0, x1):
    cw = (x1 - x0) / WEEKS
    return x0 + (wk + 0.5) * cw, cw


def note(text, x, y, anchor="left"):
    t(text, x, y, 8.5, C.muted, anchor)


STATE_FILL = ("forest", "leaf", "mint", "wash")


def collect():
    x0, w, _ = CARDS[0]
    note("every prompt, every week", x0 + 12, CY0 + 44)
    gx0, gx1 = x0 + 40, x0 + w - 12
    xs, cw = cols(gx0, gx1)
    rows = (TOP + 16, TOP + 56, TOP + 96)
    states = np.random.default_rng(4)
    for p, ry in enumerate(rows):
        sx.rect(x0 + 12, ry - 7, 20, 14, radius=7, fill=prompt_colour(p), stroke=None)
        sx.line(x0 + 17, ry, x0 + 27, ry, stroke=C.paper, width=1.6, cap="round")
        sx.line(gx0 - 2, ry + 20, gx1, ry + 20, stroke=C.hair, width=0.6) if p < 2 else None
        for k in range(WEEKS):
            picks = states.choice(4, 4, p=[0.3 - 0.08 * p, 0.2, 0.15, 0.35 + 0.08 * p])
            for j, s in enumerate(sorted(picks)):
                col = STATE_FILL[s]
                cx, cy = xs[k] - 3.2 + (j % 2) * 6.4, ry - 3.2 + (j // 2) * 6.4
                sx.rect(cx - 2.6, cy - 2.6, 5.2, 5.2, radius=1.2, fill=getattr(C, col),
                        stroke=C.hair if col == "wash" else (C.forest if col == "mint" else None), width=0.5)
    axis(gx0, gx1)


def score():
    x0, w, _ = CARDS[1]
    note("brand score per prompt", x0 + 12, CY0 + 44)
    px0, px1 = x0 + 14, x0 + w - 14
    xs, _ = cols(px0, px1)
    for g in (0.25, 0.5, 0.75):
        sx.line(px0, BASE - g * (BASE - TOP), px1, BASE - g * (BASE - TOP), stroke=C.wash, width=1)
    axis(px0, px1)
    for p in range(3):
        ys = BASE - SCORE[p] * (BASE - TOP) / 0.8
        sx.polyline(np.c_[xs, ys], stroke=prompt_colour(p), width=2, fill=None)
        for x, y in zip(xs, ys):
            sx.circle(x, y, 2.3, fill=C.paper, stroke=prompt_colour(p), width=1.2)


def weight():
    x0, w, _ = CARDS[2]
    p = 1
    bx0, bx1 = x0 + 14, x0 + w - 14
    xs, cw = cols(bx0, bx1)
    vmax = VOLUME[p].max()
    hmax = BASE - TOP - 8
    for k in range(WEEKS):
        vh = hmax * VOLUME[p][k] / vmax
        ih = vh * SCORE[p][k]
        bx = xs[k] - cw / 2 + 2.5
        sx.rect(bx, BASE - vh, cw - 5, vh, radius=2.5, fill=C.wash, stroke=C.hair, width=0.8)
        sx.rect(bx, BASE - ih, cw - 5, ih, radius=2.5, fill=prompt_colour(p), stroke=None)
    axis(bx0, bx1)
    lx = x0 + 12
    sx.rect(lx, CY0 + 37, 9, 9, radius=2, fill=C.wash, stroke=C.hair, width=0.8)
    note("volume", lx + 14, CY0 + 45)
    sx.rect(lx + 64, CY0 + 37, 9, 9, radius=2, fill=prompt_colour(p), stroke=None)
    note("impressions", lx + 78, CY0 + 45)


def total():
    x0, w, _ = CARDS[3]
    note("all prompts, stacked", x0 + 12, CY0 + 44)
    bx0, bx1 = x0 + 14, x0 + w - 14
    xs, cw = cols(bx0, bx1)
    sums = IMPRESSIONS.sum(axis=0)
    scale = (BASE - TOP - 34) / sums.max()
    for k in range(WEEKS):
        y = BASE
        for p in range(3):
            hh = IMPRESSIONS[p][k] * scale
            sx.rect(xs[k] - cw / 2 + 2, y - hh, cw - 4, hh - 0.8, radius=1.5, fill=prompt_colour(p), stroke=None)
            y -= hh
    ys = BASE - sums * scale - 6
    sx.polyline(np.c_[xs, ys], stroke=C.ink, width=1.4, fill=None)
    for x, y in zip(xs, ys):
        sx.circle(x, y, 2, fill=C.ink, stroke=None)
    t("weekly total", xs[-1], ys[-1] - 8, 8.5, C.ink, "right", weight="semibold")
    axis(bx0, bx1, label=False)
    cx, cy = x0 + w - 44, BASE + 6
    sx.rect(cx, cy, 32, 14, radius=3, fill=C.combinetint, stroke=C.combine, width=0.8)
    t("CSV", cx + 16, cy + 10, 7.5, C.combine, "center", weight="semibold")


def build():
    with figure("impressions-overview", W, H):
        for x, w, title in CARDS:
            card(x, w, title)
        joints()
        collect()
        score()
        weight()
        total()


if __name__ == "__main__":
    build()
