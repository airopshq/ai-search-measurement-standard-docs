"""Animated months to weeks: month blocks split into days, and the boundary week stacks into one total."""
import math
import os
import sys

from splinx import draw as sx

from look import C, EDGE, OUT, padded, cross, set_theme, t

W, H = 760, 250
DAY_W, BASE, UNIT = 27, 186, 0.05
DAYS = [(f"Jan {d}", d, 1000) for d in range(22, 32)] + [(f"Feb {d}", d, 2000) for d in range(1, 12)]
WEEK = range(7, 14)
BAR_X, BAR_W, BAR_UNIT = 650, 44, 0.0105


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
    split = seg(u, 0.08, 0.22)
    mark = seg(u, 0.27, 0.36)
    stack = seg(u, 0.42, 0.74)
    compare = seg(u, 0.77, 0.82)
    jan_q = seg(u, 0.83, 0.88)
    feb_q = seg(u, 0.88, 0.93)
    verdict = seg(u, 0.92, 0.97)
    fade = 1.0

    t("Jan", 10 * DAY_W - 8, 30, 11, C.ink, "right", weight="semibold", opacity=100 * fade)
    t("Feb", 10 * DAY_W + 8, 30, 11, C.ink, weight="semibold", opacity=100 * fade)
    sx.line(10 * DAY_W, 18, 10 * DAY_W, BASE + 4, stroke=C.ink, width=1, dash=[3, 2.5], opacity=100 * fade)
    jan_label = "31,000 in January" if split < 0.5 else "1,000 a day"
    feb_label = "56,000 in February" if split < 0.5 else "2,000 a day"
    swap = 1 - abs(split - 0.5) * 2
    t(jan_label, 5 * DAY_W, BASE - 1000 * UNIT - 12, 11, C.muted, "center", opacity=100 * fade * (1 - swap))
    t(feb_label, 15.5 * DAY_W, BASE - 2000 * UNIT - 12, 11, C.muted, "center", opacity=100 * fade * (1 - swap))

    gap = 6 * split
    moving = []
    stack_y = BASE
    for i, (_, d, v) in enumerate(DAYS):
        x0 = i * DAY_W + gap / 2
        w0 = DAY_W - gap
        h0 = v * UNIT
        in_week = i in WEEK
        fill = sx.lerp_color(C.mint, C.forest, mark) if in_week else C.mint
        if in_week and stack > 0:
            k = i - WEEK[0]
            p = seg(stack, k * 0.08, 0.44 + k * 0.08)
            sx.rect(x0, BASE - h0, w0, h0, radius=2, fill=None, stroke=C.forest, width=0.8, dash=[2.5, 2],
                    opacity=60 * min(1, p * 4) * fade)
            h1 = v * BAR_UNIT
            pa, pb = seg(p, 0, 0.35), seg(p, 0.3, 1)
            y = lerp(lerp(BASE - h0, stack_y - h1, pb), 26, math.sin(math.pi * pb) ** 0.5)
            moving.append((lerp(x0, BAR_X, pb), y, lerp(w0, BAR_W, pb), lerp(h0, h1, pa), fill, p, v))
            stack_y -= h1
        else:
            sx.rect(x0, BASE - h0, w0, h0, radius=2 * split, fill=fill, stroke=C.forest if split > 0.02 else None,
                    width=0.7 * split, opacity=100 * fade)
        if split > 0:
            t(str(d), i * DAY_W + DAY_W / 2, BASE + 15, 9, C.muted, "center", opacity=100 * split * fade)
    if split < 1:
        for x, n, v in ((0, 10, 1000), (10 * DAY_W, 11, 2000)):
            sx.rect(x, BASE - v * UNIT, n * DAY_W, v * UNIT, fill=None, stroke=C.forest, width=0.8, opacity=100 * (1 - split) * fade)
    for x, y, w, h, fill, p, _ in moving:
        sx.rect(x, y, w, h, radius=2 * (1 - p), fill=fill, stroke=C.paper, width=0.8 * p, opacity=100 * fade)

    x0, x1 = 7 * DAY_W + 3, 14 * DAY_W - 3
    sx.polyline([[x0, BASE + 24], [x0, BASE + 29], [x1, BASE + 29], [x1, BASE + 24]], stroke=C.forest, width=1.2,
                fill=None, opacity=100 * mark * fade)
    t("Jan 29 – Feb 4", (x0 + x1) / 2, BASE + 46, 10.5, C.forest, "center", weight="semibold", opacity=100 * mark * fade)

    if stack > 0:
        total = int(round(sum(v * seg(p, 0.8, 1) for *_, p, v in moving)))
        top = BASE - 11000 * BAR_UNIT
        x_from, x_to = BAR_X - 34, BAR_X + BAR_W / 2
        y_from, y_to = BASE - 11000 * BAR_UNIT / 2 + 6, top - 8
        t(f"{total:,}", lerp(x_from, x_to, seg(compare, 0.35, 1)), lerp(y_from, y_to, seg(compare, 0, 0.6)),
          16 - 6 * compare, C.forest, "center",
          weight="semibold")
        t("3 × 1,000 + 4 × 2,000", BAR_X + BAR_W / 2, BASE + 15, 9.5, C.muted, "center",
          opacity=100 * stack * (1 - seg(compare, 0, 0.45)))
        t("one week", BAR_X + BAR_W / 2, BASE + 30, 9.5, C.muted, "center",
          opacity=100 * stack * (1 - seg(compare, 0, 0.45)))
    if compare > 0:
        late = 100 * seg(compare, 0.55, 1)
        t("this week", BAR_X + BAR_W / 2, BASE + 15, 9, C.forest, "center", weight="semibold", opacity=late)
        t("actual", BAR_X + BAR_W / 2, BASE + 28, 8.5, C.muted, "center", opacity=late)
        sx.line(BAR_X - 58, BASE, BAR_X + BAR_W + 58, BASE, stroke=C.hair, width=1, opacity=100 * compare)
    for g, x, value, name, err in ((jan_q, BAR_X - 50, 7750, "Jan ÷ 4", "30% low"),
                                   (feb_q, BAR_X + BAR_W + 14, 14000, "Feb ÷ 4", "27% high")):
        if g <= 0:
            continue
        h = value * BAR_UNIT * g
        sx.rect(x, BASE - h, 36, h, radius=2, fill=C.accent, stroke=C.accent, width=1, dash=[3, 2], opacity=18)
        sx.rect(x, BASE - h, 36, h, radius=2, fill=None, stroke=C.accent, width=1, dash=[3, 2])
        t(f"{value:,}", x + 18, BASE - h - 7, 10, C.accent, "center", weight="semibold", opacity=100 * seg(g, 0.5, 1))
        t(name, x + 18, BASE + 15, 9, C.accent, "center", opacity=100 * g)
        if verdict > 0:
            t(err, x + 18, BASE + 28, 8.5, C.accent, "center", opacity=100 * verdict)


def render(dark):
    set_theme(dark)
    name = "weeks-animated" + ("-dark" if dark else "")
    a = sx.Anim(name, W + 2 * EDGE, H + 2 * EDGE, padded(scene, W, H), duration=14, fps=30, loop=False)
    a.mp4(scale=2, bg=C.paper, workers=4)


if __name__ == "__main__":
    sx.OUT = os.path.join(OUT, "..", "motion")
    for dark in ([True] if "--dark" in sys.argv else [False] if "--light" in sys.argv else [False, True]):
        render(dark)
