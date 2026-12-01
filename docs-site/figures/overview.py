"""The calculation at a glance, laid out like the stage map: topics branch into demand and brand answers, which meet."""
import os
import sys

import numpy as np
from splinx import draw as sx

if os.path.exists(os.path.join(os.getcwd(), "look.py")):
    sys.path.insert(0, os.getcwd())

from look import C, arrow, check, cross, figure, set_theme, t  # noqa: E402

W, H = 980, 470
CW, CH, GAP = 140, 168, 14
ROW_D, ROW_A = 40, 282
X_T = 0
X_D = [184 + i * (CW + GAP) for i in range(4)]
X_C = X_D[3] + CW + 44
AW = 2 * CW + GAP


def card(x, y, w, colour, title):
    sx.rect(x, y, w, CH, radius=10, fill=C.paper, stroke=C.hair, width=1)
    sx.rect(x, y, w, 4, radius=2, fill=colour, stroke=None)
    t(title, x + 12, y + 24, 11.5, C.ink, weight="semibold")


def caption(text, x, y, colour):
    t(text, x + 12, y + CH - 12, 9.5, colour)


def lane(text, x, y, colour):
    sx.text(text.upper(), x, y, 9.5, colour, font="Inter", weight="semibold", tracking=90)


def person(x, y, s, colour):
    sx.circle(x, y - s * 0.9, s * 0.45, fill=colour, stroke=None)
    sx.sector(x, y + s * 0.55, s * 0.8, 0, 180, fill=colour, stroke=None)


def bubble(x, y, fill, stroke, w=13, h=8):
    sx.rect(x - w / 2, y - h / 2, w, h, radius=h / 2, fill=fill, stroke=stroke, width=0.9)


def lock(x, y, colour):
    sx.arc(x, y, 5, 0, 180, fill=None, stroke=colour, width=1.8)
    sx.rect(x - 7.5, y, 15, 11, radius=2.5, fill=colour, stroke=None)


def chevrons(x, y, w, h, n, colour_of):
    cw = w / n
    for i in range(n):
        x0, x1, notch = x + i * cw, x + (i + 1) * cw, 4
        left = [[x0, y], [x0, y + h]] if i == 0 else [[x0, y], [x0 + notch, y + h / 2], [x0, y + h]]
        right = [[x1 - notch, y], [x1, y + h / 2], [x1 - notch, y + h]] if i < n - 1 else [[x1, y], [x1, y + h]]
        sx.poly(left[:1] + right + left[1:][::-1], closed=True, fill=colour_of(i), stroke=None)


def stage_colour(i):
    return sx.lerp_color(C.topicstint, C.topics, 0.2 + 0.26 * i)


PROMPT_SHADES = (0.35, 0.65, 0.95)


def prompt_colour(k):
    return sx.lerp_color(C.topicstint, C.topics, PROMPT_SHADES[k])


# Topics -------------------------------------------------------------------------------------------------------------

def map_topics(x, y):
    card(x, y, CW, C.topics, "Map topics")
    gx, step = x + 58, 19
    chevrons(gx, y + 40, 4 * step, 11, 4, stage_colour)
    t("stage", x + 12, y + 49, 7.5, C.muted)
    cells = ({0, 2, 3}, {0, 1, 3}, {1, 2}, {2, 3})
    for r, (area, filled) in enumerate(zip(("Baggage", "Loyalty", "Delays", "Family"), cells)):
        yy = y + 70 + r * 18
        t(area, x + 12, yy + 3, 8, C.ink)
        for c in range(4):
            cx = gx + (c + 0.5) * step
            if c in filled:
                sx.rect(cx - 6.5, yy - 5, 13, 10, radius=3, fill=stage_colour(c), stroke=None)
            else:
                sx.rect(cx - 6.5, yy - 5, 13, 10, radius=3, fill=C.wash, stroke=None)
    caption("by area and stage", x, y, C.topics)


def freeze(x, y):
    card(x, y, CW, C.topics, "Freeze prompts")
    for k, lw in enumerate((62, 50, 70)):
        yy = y + 44 + k * 16
        sx.rect(x + 12, yy - 6, lw + 22, 12, radius=6, fill=C.wash, stroke=None)
        sx.circle(x + 19, yy, 3, fill=prompt_colour(k), stroke=None)
        sx.line(x + 27, yy, x + 18 + lw, yy, stroke=C.grey, width=2, cap="round")
    lock(x + CW - 22, y + 54, C.topics)
    t("locked", x + CW - 22, y + 80, 7.5, C.muted, "center")
    n, mx0, mw = 8, x + 16, (CW - 32) / 7
    base = y + 124
    sx.line(x + 12, base, x + CW - 12, base, stroke=C.hair, width=1)
    for m in range(n):
        mx = mx0 + m * mw
        for k in range(3):
            sx.circle(mx, base - 8 - k * 9, 2.8, fill=prompt_colour(k), stroke=None)
        sx.line(mx, base, mx, base + 3, stroke=C.grey, width=1)
    t("Jan", mx0, base + 13, 7.5, C.muted, "center")
    t("Aug", mx0 + 7 * mw, base + 13, 7.5, C.muted, "center")
    caption("same prompts all period", x, y, C.topics)


# Demand -------------------------------------------------------------------------------------------------------------

def match(x, y):
    card(x, y, CW, C.demand, "Match")
    cx, cy = x + CW / 2, y + 88
    rng = np.random.default_rng(11)
    placed = []
    while len(placed) < 22:
        p = (rng.uniform(x + 16, x + CW - 16), rng.uniform(y + 42, y + 134))
        if abs(p[0] - cx) < 34 and abs(p[1] - cy) < 15:
            continue
        if all(abs(p[0] - q[0]) > 16 or abs(p[1] - q[1]) > 11 for q in placed):
            placed.append(p)
    near = [p for p in placed if np.hypot((p[0] - cx) / 1.4, p[1] - cy) < 34]
    for p in near:
        dx, dy = p[0] - cx, p[1] - cy
        k = min(27 / abs(dx) if dx else 9e9, 10 / abs(dy) if dy else 9e9)
        sx.line(cx + dx * k, cy + dy * k, p[0], p[1], stroke=C.demand, width=0.8)
    for p in placed:
        if p in near:
            bubble(*p, C.demandtint, C.demand)
        else:
            bubble(*p, C.paper, C.grey)
    sx.rect(cx - 26, cy - 9, 52, 18, radius=9, fill=C.demand, stroke=None)
    t("prompt", cx, cy + 3, 8, C.paper, "center", weight="semibold")
    caption("messages that match", x, y, C.demand)


def correct(x, y):
    card(x, y, CW, C.demand, "Correct")
    top, bot, th = y + 38, y + 96, 42
    sx.rect(x + 12, top, CW - 24, th, radius=6, fill=C.demandtint, stroke=None)
    sx.rect(x + 12, bot, CW - 24, th, radius=6, fill=C.wash, stroke=None)
    t("matched", x + 64, top + 13, 8, C.demand, "center", weight="medium")
    t("not matched", x + 64, bot + 13, 8, C.muted, "center", weight="medium")
    for i in range(5):
        cx = x + 28 + i * 18
        if i == 0:
            bubble(cx, top + 28, C.paper, C.accent)
        else:
            bubble(cx, top + 28, C.demand, None)
        if i == 4:
            bubble(cx, bot + 28, C.paper, C.demand)
        else:
            bubble(cx, bot + 28, C.grey, None)
    arrow((x + 28, top + 33), (x + 28, bot + 22), C.accent, 1.1, 3.5)
    cross(x + 36, top + th + 8, 2.6, C.accent, 1.2)
    arrow((x + 100, bot + 23), (x + 100, top + 34), C.demand, 1.1, 3.5)
    check(x + 109, top + th + 8, 3, C.demand, 1.2)
    caption("a review fixes mistakes", x, y, C.demand)


def pool(x, y):
    card(x, y, CW, C.demand, "Pool and scale")
    for gx, col, tint, name, sizes in ((x + 12, C.panela, C.panelatint, "panel A", (5, 4, 5.5)),
                                       (x + CW / 2 + 4, C.panelb, C.panelbtint, "panel B", (4.5, 5.5, 4))):
        gw = CW / 2 - 16
        sx.rect(gx, y + 34, gw, 36, radius=6, fill=tint, stroke=None)
        t(name, gx + gw / 2, y + 44, 7.5, col, "center", weight="medium")
        for i, s in enumerate(sizes):
            person(gx + 12 + i * 15, y + 61, s, col)
    arrow((x + 40, y + 72), (x + CW / 2 - 8, y + 82), C.demand, 1.1, 3.5)
    arrow((x + CW - 40, y + 72), (x + CW / 2 + 8, y + 82), C.demand, 1.1, 3.5)
    sx.rect(x + 12, y + 86, CW - 24, 56, radius=8, fill=C.demandtint, stroke=None)
    t("population", x + CW / 2, y + 96, 7.5, C.demand, "center", weight="medium")
    rng = np.random.default_rng(7)
    for r in range(3):
        for c in range(8):
            px = x + 22 + c * 13.6 + (r % 2) * 5 + rng.uniform(-1.2, 1.2)
            py = y + 111 + r * 11 + rng.uniform(-0.8, 0.8)
            person(px, py, rng.choice((2.4, 2.9, 3.4)), C.demand)
    caption("weighted to everyone", x, y, C.demand)


def weeks(x, y):
    card(x, y, CW, C.demand, "Into weeks")
    bx, bw = x + 12, CW - 24
    sx.rect(bx, y + 34, bw, 15, radius=3, fill=C.demand, stroke=None)
    t("one month", bx + bw / 2, y + 45, 8, C.paper, "center", weight="semibold")
    days = 28
    dw = bw / days
    rng = np.random.default_rng(3)
    level = 1 + 0.35 * np.linspace(0, 1, days) + rng.normal(0, 0.06, days)
    weekend = np.arange(days) % 7 >= 5
    level[weekend] *= 0.55
    t("days", bx, y + 60, 7.5, C.muted)
    base, hmax = y + 88, 22
    hs = hmax * level / level.max()
    for d in range(days):
        sx.rect(bx + d * dw + 0.5, base - hs[d], dw - 1, hs[d], radius=0.8,
                fill=C.demandtint if weekend[d] else sx.lerp_color(C.demandtint, C.demand, 0.6), stroke=None)
    wb, scale = y + 130, 29 / level.reshape(4, 7).sum(axis=1).max()
    for k in range(4):
        x0, x1 = bx + k * 7 * dw + 1.5, bx + (k + 1) * 7 * dw - 1.5
        xm = (x0 + x1) / 2
        sx.polyline([[x0, base + 3], [x0, base + 6], [x1, base + 6], [x1, base + 3]], stroke=C.demand, width=1, fill=None)
        yy = wb
        for d in range(k * 7, k * 7 + 7):
            hh = level[d] * scale
            sx.rect(xm - 10, yy - hh + 0.5, 20, hh - 1, radius=1.2,
                    fill=C.demandtint if weekend[d] else sx.lerp_color(C.demandtint, C.demand, 0.6), stroke=None)
            yy -= hh
        sx.line(xm, base + 6, xm, yy - 2, stroke=C.demand, width=0.9, dash=[1.6, 1.6])
        t(f"week {k + 1}", xm, wb + 10, 7, C.muted, "center")
    caption("days, then weeks", x, y, C.demand)


# Brand answers ------------------------------------------------------------------------------------------------------

STATES = (("recommends", "forest", "paper"), ("positive", "leaf", "paper"), ("neutral", "mint", "ink"),
          ("not mentioned", "wash", "muted"))


def classify(x, y):
    card(x, y, AW, C.answers, "Classify answers")
    px, py = x + 12, y + 80
    ax, aw = x + 92, 104
    for k in range(4):
        yy = y + 48 + k * 26
        sx.line(px + 54, py + 9, ax - 2, yy, stroke=C.answers, width=1)
    sx.rect(px, py, 56, 18, radius=9, fill=C.answers, stroke=None)
    t("prompt", px + 28, py + 12.5, 8, C.paper, "center", weight="semibold")
    for k, (name, fill, ink) in enumerate(STATES):
        yy = y + 38 + k * 26
        sx.rect(ax, yy, aw, 20, radius=5, fill=C.paper, stroke=C.hair, width=1)
        sx.rect(ax + 8, yy + 8.5, 20, 3, radius=1.5, fill=C.grey, stroke=None)
        if k < 3:
            sx.rect(ax + 32, yy + 6.5, 24, 7, radius=3.5, fill=getattr(C, fill), stroke=C.forest if fill == "mint" else None,
                    width=0.8)
            sx.rect(ax + 60, yy + 8.5, 34 - 10 * (k % 2), 3, radius=1.5, fill=C.grey, stroke=None)
        else:
            sx.rect(ax + 32, yy + 8.5, 56, 3, radius=1.5, fill=C.grey, stroke=None)
        arrow((ax + aw + 4, yy + 10), (ax + aw + 18, yy + 10), C.answers, 1, 3.5)
        tx = ax + aw + 22
        tw = AW - (tx - x) - 12
        sx.rect(tx, yy + 1, tw, 18, radius=9, fill=getattr(C, fill), stroke=C.hair if fill == "wash" else
                (C.forest if fill == "mint" else None), width=0.8)
        t(name, tx + tw / 2, yy + 13.5, 8.5, getattr(C, ink), "center", weight="semibold" if k < 2 else "medium")
    t("brand", x + AW - 12, y + 24, 8.5, C.muted, "right")
    sx.rect(x + AW - 64, y + 17.5, 18, 7, radius=3.5, fill=C.forest, stroke=None)
    caption("how the brand shows up in each answer", x, y, C.answers)


def score(x, y):
    card(x, y, AW, C.answers, "Score and smooth")
    weeks_n = 12
    px0, pw = x + 62, AW - 74
    cw = pw / weeks_n
    rng = np.random.default_rng(9)
    trend = 0.45 + 0.24 * np.sin(np.linspace(-0.4, 2.8, weeks_n))
    counts = np.full(weeks_n, 5)
    counts[7] = 2
    raw = np.clip(trend + rng.normal(0, 0.07, weeks_n), 0.1, 0.9)
    raw[7] = 0.9
    smooth = trend + 0.4 * (raw - trend)
    smooth[7] = trend[7] + 0.05
    top, ph = y + 42, 54
    sx.line(px0, top + ph, px0 + pw, top + ph, stroke=C.hair, width=1)
    xs = px0 + (np.arange(weeks_n) + 0.5) * cw
    pts = np.c_[xs, top + ph * (1 - raw)]
    line = np.c_[xs, top + ph * (1 - smooth)]
    sx.polyline(line, stroke=C.answers, width=2.4, fill=None)
    for k, (px, py) in enumerate(pts):
        thin = counts[k] < 5
        sx.circle(px, py, 3, fill=C.paper, stroke=C.muted if not thin else C.accent, width=1.2,
                  dash=[1.6, 1.3] if thin else None)
    fills = ("forest", "leaf", "mint", "wash")
    ty = top + ph + 8
    t("score", x + 12, top + ph / 2 + 3, 8, C.muted)
    t("answers", x + 12, ty + 21, 8, C.muted)
    for k in range(weeks_n):
        mix = rng.choice(4, counts[k], p=[0.3, 0.2, 0.15, 0.35])
        for j, s in enumerate(sorted(mix)):
            col = fills[s]
            sx.rect(xs[k] - cw / 2 + 3, ty + j * 7.5, cw - 6, 6, radius=1.5, fill=getattr(C, col),
                    stroke=C.hair if col == "wash" else (C.forest if col == "mint" else None), width=0.6)
    lx = x + AW - 12
    t("smoothed", lx, y + 24, 8.5, C.muted, "right")
    sx.line(lx - 62, y + 21, lx - 48, y + 21, stroke=C.answers, width=2.4, cap="round")
    t("weekly score", lx - 72, y + 24, 8.5, C.muted, "right")
    sx.circle(lx - 136, y + 21, 3, fill=C.paper, stroke=C.muted, width=1.2)
    t("few answers", xs[7] + 6, pts[7][1] + 3, 8, C.accent)
    caption("a score per week, steadied", x, y, C.answers)


# Combine ------------------------------------------------------------------------------------------------------------

def aggregate(x, y, h):
    w = W - x
    sx.rect(x, y, w, h, radius=10, fill=C.wash, stroke=C.hair, width=1)
    sx.rect(x, y, w, 4, radius=2, fill=C.combine, stroke=None)
    t("Aggregate", x + 12, y + 24, 11.5, C.ink, weight="semibold")
    t("and export", x + 12, y + 40, 11.5, C.ink, weight="semibold")

    base = y + 132
    xx = x + 44
    for rw, rh in ((40, 34), (20, 58), (28, 20)):
        sx.rect(xx, base - rh, rw, rh, radius=2, fill=C.combinetint, stroke=C.combine, width=0.9)
        xx += rw + 5
    sx.line(x + 44, base + 6, x + 84, base + 6, stroke=C.demand, width=1.6, cap="round")
    t("demand", x + 64, base + 18, 8, C.demand, "center")
    sx.line(x + 38, base, x + 38, base - 34, stroke=C.answers, width=1.6, cap="round")
    t("score", x + 33, base - 14, 8, C.answers, "right")
    t("one block per prompt", x + 12, base + 36, 8.5, C.muted)

    arrow((x + w / 2, base + 46), (x + w / 2, base + 62), C.combine, 1.2, 4)
    hs = (20, 26, 23, 32, 28, 36, 30, 38)
    bw = (w - 28) / len(hs)
    b2 = base + 112
    for i, hh in enumerate(hs):
        sx.rect(x + 14 + i * bw + 1, b2 - hh, bw - 2, hh, radius=1.5,
                fill=C.combine if i == len(hs) - 1 else C.combinetint, stroke=None)
    t("one total per week", x + 12, b2 + 14, 8.5, C.muted)
    arrow((x + w / 2, b2 + 24), (x + w / 2, b2 + 40), C.combine, 1.2, 4)

    ty = b2 + 48
    sx.rect(x + 14, ty, w - 28, 54, radius=5, fill=C.paper, stroke=C.hair, width=0.9)
    sx.rect(x + 14, ty, w - 28, 15, radius=5, fill=C.combinetint, stroke=None)
    t("week", x + 22, ty + 11, 7.5, C.combine, weight="semibold")
    t("impressions", x + w - 22, ty + 11, 7.5, C.combine, "right", weight="semibold")
    for r in range(3):
        yy = ty + 24 + r * 10
        sx.line(x + 22, yy, x + 46, yy, stroke=C.grey, width=1.6, cap="round")
        sx.line(x + w - 52, yy, x + w - 22, yy, stroke=C.combine, width=1.6, cap="round")
    t("CSV for the model", x + 12, y + h - 12, 9.5, C.combine)


def build():
    with figure("method-overview", W, H):
        lane("Topics", X_T, ROW_D - 14, C.topics)
        lane("Demand", X_D[0], ROW_D - 14, C.demand)
        lane("Brand answers", X_D[0], ROW_A - 14, C.answers)
        lane("Combine", X_C, ROW_D - 14, C.combine)

        map_topics(X_T, ROW_D)
        freeze(X_T, ROW_A)
        arrow((CW / 2, ROW_D + CH + 1), (CW / 2, ROW_A - 1), C.topics, 1.4, 5)

        for x, draw in zip(X_D, (match, correct, pool, weeks)):
            draw(x, ROW_D)
        for a, b in zip(X_D, X_D[1:]):
            arrow((a + CW + 1, ROW_D + CH / 2), (b - 1, ROW_D + CH / 2), C.demand, 1.4, 5)
        classify(X_D[0], ROW_A)
        score(X_D[2], ROW_A)
        arrow((X_D[0] + AW + 1, ROW_A + CH / 2), (X_D[2] - 1, ROW_A + CH / 2), C.answers, 1.4, 5)

        fy = ROW_A + CH / 2
        bx = CW + 22
        sx.polyline([[CW + 1, fy], [bx, fy], [bx, ROW_D + CH / 2], [X_D[0] - 8, ROW_D + CH / 2]], stroke=C.demand,
                    width=1.6, fill=None)
        arrow((X_D[0] - 9, ROW_D + CH / 2), (X_D[0] - 1, ROW_D + CH / 2), C.demand, 1.6, 5)
        sx.line(bx, fy, X_D[0] - 8, fy, stroke=C.answers, width=1.6)
        arrow((X_D[0] - 9, fy), (X_D[0] - 1, fy), C.answers, 1.6, 5)
        sx.circle(bx, fy, 3.2, fill=C.topics, stroke=None)

        aggregate(X_C, ROW_D, ROW_A + CH - ROW_D)
        ex = X_D[3] + CW + 1
        arrow((ex, ROW_D + CH / 2), (X_C - 1, ROW_D + CH / 2), C.demand, 1.6, 5)
        arrow((ex, fy), (X_C - 1, fy), C.answers, 1.6, 5)


if __name__ == "__main__":
    set_theme(sx.checkbox("dark", False))
    build()
