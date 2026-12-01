"""Prompt volume at a glance, for the framework overview: panel messages are matched to a tracked prompt, counted as
a share of all eligible messages, corrected and reweighted across panels, and scaled to monthly then weekly volume."""
import math

import numpy as np
from splinx import draw as sx

from look import C, figure, t

W, H = 760, 228
CY0, CH = 6, 216
CARDS = ((0, 168, "Match messages"), (196, 160, "Count a share"), (384, 172, "Correct and weight"),
         (584, 176, "Scale to volume"))


def card(x, w, title):
    sx.rect(x, CY0, w, CH, radius=10, fill=C.paper, stroke=C.hair, width=1)
    sx.rect(x, CY0, w, 4, radius=2, fill=C.demand, stroke=None)
    t(title, x + 12, CY0 + 24, 10, C.demand, weight="semibold")


def joints():
    y = CY0 + CH / 2
    for (x, w, _), (nx, _, _) in zip(CARDS, CARDS[1:]):
        sx.line(x + w, y, nx, y, stroke=C.demand, width=1.3)
        sx.circle(x + w, y, 3, fill=C.demand, stroke=None)
        sx.circle(nx, y, 3, fill=C.demand, stroke=None)


def match():
    x0, w, _ = CARDS[0]
    rng = np.random.default_rng(4)
    cx, cy, r = x0 + w / 2, CY0 + 118, 34
    for _ in range(70):
        px, py = cx + rng.uniform(-74, 74), cy + rng.uniform(-62, 70)
        if math.hypot(px - cx, py - cy) < r + 4:
            continue
        sx.circle(px, py, 2, fill=C.grey, stroke=None)
    sx.circle(cx, cy, r, fill=C.demandtint, stroke=C.demand, width=1.2, dash=[4, 3])
    for k in range(13):
        a, d = rng.uniform(0, 2 * math.pi), r * math.sqrt(rng.uniform(0.08, 0.85))
        px, py = cx + d * math.cos(a), cy + d * math.sin(a)
        if k < 9:
            sx.circle(px, py, 2.6, fill=C.forest, stroke=None)
        else:
            sx.circle(px, py, 2.6, fill=C.paper, stroke=C.accent, width=1.1)
    star = [(cx + (7 if i % 2 == 0 else 3) * math.cos(math.radians(-90 + 36 * i)),
             cy + (7 if i % 2 == 0 else 3) * math.sin(math.radians(-90 + 36 * i))) for i in range(10)]
    sx.poly(star, closed=True, fill=C.accent, stroke=C.paper, width=0.8)
    t("tracked prompt", cx, cy - r - 8, 8.5, C.accent, "center")
    sx.circle(x0 + 16, CY0 + CH - 18, 2.6, fill=C.forest, stroke=None)
    t("verified", x0 + 24, CY0 + CH - 15, 8.5, C.muted)
    sx.circle(x0 + 84, CY0 + CH - 18, 2.6, fill=C.paper, stroke=C.accent, width=1.1)
    t("rejected", x0 + 92, CY0 + CH - 15, 8.5, C.muted)


def share():
    x0, w, _ = CARDS[1]
    n, step = 10, 9.5
    gx, gy = x0 + (w - n * step) / 2, CY0 + 42
    hot = {(0, 0), (1, 0), (2, 0), (0, 1), (1, 1)}
    for i in range(n):
        for j in range(n):
            fill = C.forest if (i, j) in hot else C.grey
            sx.rect(gx + i * step, gy + j * step, step - 2.5, step - 2.5, radius=1.5, fill=fill, stroke=None)
    fy = gy + n * step + 22
    sx.rect(x0 + 18, fy - 9, 9, 9, radius=1.5, fill=C.forest, stroke=None)
    t("assigned", x0 + 32, fy, 9, C.ink)
    sx.line(x0 + 16, fy + 8, x0 + w - 16, fy + 8, stroke=C.ink, width=1)
    sx.rect(x0 + 18, fy + 15, 9, 9, radius=1.5, fill=C.grey, stroke=None)
    t("all eligible, matched or not", x0 + 32, fy + 24, 9, C.ink)


def weight():
    x0, w, _ = CARDS[2]
    bx, bw, bh = x0 + 14, 66, 20
    rows = ((CY0 + 62, "panel A", C.panela, 0.7), (CY0 + 128, "panel B", C.panelb, 0.3))
    tx, tw = x0 + 110, 50
    ty = (rows[0][0] + rows[1][0]) / 2
    for y, _, _, _ in rows:
        pts = []
        for i in range(31):
            u = i / 30
            a, b, c, d = (1 - u) ** 3, 3 * (1 - u) ** 2 * u, 3 * (1 - u) * u * u, u ** 3
            p0, p1, p2, p3 = (bx + bw, y + bh / 2), (bx + bw + 16, y + bh / 2), (tx - 16, ty + bh / 2), (tx, ty + bh / 2)
            pts.append((a * p0[0] + b * p1[0] + c * p2[0] + d * p3[0], a * p0[1] + b * p1[1] + c * p2[1] + d * p3[1]))
        sx.poly(pts, stroke=C.hair, width=1.3, fill=None)
    for y, name, col, young in rows:
        t(name, bx, y - 7, 8.5, C.muted)
        sx.rect(bx, y, bw * young - 1, bh, radius=3, fill=col, stroke=None)
        sx.rect(bx + bw * young + 1, y, bw * (1 - young) - 1, bh, radius=3, fill=sx.lerp_color(C.paper, col, 0.45),
                stroke=None)
    t("target mix", tx, ty - 7, 8.5, C.muted)
    target = 0.6
    sx.rect(tx, ty, tw * target - 1, bh, radius=3, fill=C.demand, stroke=None)
    sx.rect(tx + tw * target + 1, ty, tw * (1 - target) - 1, bh, radius=3, fill=C.demandtint, stroke=None)
    sx.line(tx + tw * target, ty - 4, tx + tw * target, ty + bh + 4, stroke=C.ink, width=1.4)
    t("younger", bx, CY0 + 172, 8, C.muted)
    t("older", bx + bw, CY0 + 172, 8, C.muted, "right")
    cy = CY0 + CH - 18
    sx.circle(bx + 6, cy - 3, 6, fill=C.paper, stroke=C.forest, width=1.3)
    sx.line(bx + 3, cy - 3, bx + 5.5, cy - 0.5, stroke=C.forest, width=1.3)
    sx.line(bx + 5.5, cy - 0.5, bx + 9.5, cy - 6, stroke=C.forest, width=1.3)
    t("matching errors corrected", bx + 18, cy, 8.5, C.muted)


def scale():
    x0, w, _ = CARDS[3]
    t("× population total", x0 + 12, CY0 + 46, 9, C.ink)
    base = CY0 + 118
    heights = (0.45, 0.5, 0.62, 0.8, 0.95, 0.78)
    mw = (w - 24) / len(heights)
    for k, hgt in enumerate(heights):
        sx.rect(x0 + 12 + k * mw + 2, base - 50 * hgt, mw - 4, 50 * hgt, radius=2, fill=C.demand, stroke=None)
    t("monthly", x0 + 12, base + 14, 8.5, C.muted)
    wb = CY0 + 186
    n = 24
    ww = (w - 24) / n
    for k in range(n):
        mh = heights[k // 4]
        wobble = 1 + 0.12 * math.sin(k * 1.7)
        hh = 26 * mh * wobble
        sx.rect(x0 + 12 + k * ww + 0.8, wb - hh, ww - 1.6, hh, radius=1, fill=C.demandtint, stroke=C.demand, width=0.5)
    t("weekly", x0 + 12, wb + 14, 8.5, C.muted)


def build():
    with figure("prompt-volume-overview", W, H):
        for x, w, title in CARDS:
            card(x, w, title)
        joints()
        match()
        share()
        weight()
        scale()


if __name__ == "__main__":
    build()
