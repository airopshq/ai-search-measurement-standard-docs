"""Search interest as the timing signal: the panel fixes each month's total, a proxy keyword's weekly search interest
decides how that total is spread over the month's days, and the days add up into calendar weeks.

`scene(1)` is also the static figure.
"""
import os
import sys

from splinx import draw as sx

from look import C, EDGE, OUT, padded, set_theme, t

W, H = 760, 392
MONTHS = (("Jan", 31, 31000), ("Feb", 29, 46400), ("Mar", 31, 62000))
SEARCH = (74, 60, 48, 44, 42, 58, 66, 50, 62, 84, 100, 76, 56)
DAYS = sum(d for _, d, _ in MONTHS)
WEEKS = DAYS // 7

X0, X1 = 6.0, 754.0
DX = (X1 - X0) / DAYS
A_BASE, A_K = 148.0, 0.034
B_BASE, B_K = 252.0, 0.52
C_BASE, C_K = 372.0, 0.0042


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


def model():
    month_of, even, shaped = [], [], []
    for m, (_, n, total) in enumerate(MONTHS):
        start = len(month_of)
        idx = range(start, start + n)
        weight = sum(SEARCH[d // 7] for d in idx)
        for d in idx:
            month_of.append(m)
            even.append(total / n)
            shaped.append(total * SEARCH[d // 7] / weight)
    return month_of, even, shaped


MONTH_OF, EVEN, SHAPED = model()
WEEK_SHAPED = [sum(SHAPED[w * 7:(w + 1) * 7]) for w in range(WEEKS)]
WEEK_EVEN = [sum(EVEN[w * 7:(w + 1) * 7]) for w in range(WEEKS)]
BOUNDS = [sum(n for _, n, _ in MONTHS[:m]) for m in range(len(MONTHS) + 1)]


def dx(day):
    return X0 + day * DX


def scene(u):
    months = seg(u, 0.00, 0.08)
    line = seg(u, 0.10, 0.24)
    split = seg(u, 0.27, 0.36)
    shape = seg(u, 0.40, 0.58)
    drop = seg(u, 0.61, 0.82)
    compare = seg(u, 0.85, 0.94)

    o = 100 * months
    t("Panel: one total per month", 0, 14, 9.5, fade(C.demand, o), weight="semibold")
    t("height = volume per day", 0, 32, 10, fade(C.muted, o))
    for b in BOUNDS[1:-1]:
        sx.line(dx(b), 40, dx(b), B_BASE + 8, stroke=fade(C.hair, o), width=0.8, dash=[3, 2.5])
    sx.line(X0, A_BASE, X1, A_BASE, stroke=fade(C.hair, o), width=1)

    for m, (name, n, total) in enumerate(MONTHS):
        a, b = BOUNDS[m], BOUNDS[m + 1]
        g = seg(shape, m * 0.25, 0.5 + m * 0.25)
        tops = []
        for d in range(a, b):
            h = lerp(EVEN[d], SHAPED[d], g) * A_K * months
            tops.append(h)
            sx.rect(dx(d) + 0.4, A_BASE - h, DX - 0.8, h, radius=0.6, fill=fade(C.demandtint, o), stroke=None)
        pts = []
        for k, d in enumerate(range(a, b)):
            pts += [(dx(d), A_BASE - tops[k]), (dx(d + 1), A_BASE - tops[k])]
        sx.polyline(pts, stroke=fade(C.demand, o), width=1.6, fill=None)
        if g > 0:
            ye = A_BASE - EVEN[a] * A_K
            sx.line(dx(a), ye, dx(b), ye, stroke=fade(C.muted, 100 * g), width=0.9, dash=[3, 2.5])
        t(name, (dx(a) + dx(b)) / 2, A_BASE + 16, 10, fade(C.ink, o), "center", weight="semibold")
        t(f"{total:,}", dx(a) + 6, A_BASE - max(EVEN[a], SHAPED[a]) * A_K - 8, 9.5, fade(C.ink, o))
    if shape > 0:
        t("dashed: even split  ·  each month's total is unchanged", X1, 32, 9.5, fade(C.muted, 100 * shape), "right")

    o = 100 * line
    t("Search interest for the proxy keyword, weekly", 0, 186, 9.5, fade(C.demand, 100 * seg(line, 0, 0.3)),
      weight="semibold")
    t("“free carry-on airlines”, index, peak week = 100", 0, 202, 9, fade(C.muted, 100 * seg(line, 0, 0.3)))
    sx.line(X0, B_BASE, X1, B_BASE, stroke=fade(C.hair, 100 * seg(line, 0, 0.3)), width=1)
    shown = line * WEEKS
    pts = []
    for w, s in enumerate(SEARCH):
        f = max(0.0, min(1.0, shown - w))
        if f <= 0:
            break
        y = B_BASE - s * B_K
        pts += [(dx(w * 7), y), (dx(w * 7 + 7 * f), y)]
    if pts:
        sx.polyline(pts, stroke=C.muted, width=1.4, fill=None)
    if split > 0:
        for m in range(len(MONTHS)):
            a, b = BOUNDS[m], BOUNDS[m + 1]
            share = [SEARCH[d // 7] for d in range(a, b)]
            for k, d in enumerate(range(a, b)):
                h = share[k] * B_K
                sx.rect(dx(d) + 0.4, B_BASE - h, DX - 0.8, h, radius=0.6,
                        fill=fade(C.demandtint, 100 * split), stroke=None)
        sx.polyline(pts, stroke=C.demand, width=1.4, fill=None)
        t("within each month, the days' shares add up to 1", X1, 186, 9, fade(C.demand, 100 * split), "right")

    if drop > 0 or compare > 0:
        t("Weekly volume", 0, 290, 9.5, fade(C.demand, 100 * seg(drop, 0, 0.2)), weight="semibold")
    sx.line(X0, C_BASE, X1, C_BASE, stroke=fade(C.hair, 100 * seg(drop, 0, 0.2)), width=1)
    for w in range(WEEKS):
        g = seg(drop, w * 0.06, 0.28 + w * 0.06)
        if g <= 0:
            continue
        h1 = WEEK_SHAPED[w] * C_K
        x = dx(w * 7) + 2
        wd = 7 * DX - 4
        h = h1 * g
        y = C_BASE - h
        boundary = any(w * 7 < b < (w + 1) * 7 for b in BOUNDS[1:-1])
        if g < 1:
            glow = 100 * (1 - abs(2 * g - 1))
            top = A_BASE - max(SHAPED[w * 7:(w + 1) * 7]) * A_K
            sx.rect(dx(w * 7) + 0.5, top - 3, 7 * DX - 1, A_BASE - top + 3, radius=2, fill=None,
                    stroke=fade(C.forest, glow), width=1.4)
        sx.rect(x, y, wd, h, radius=2, fill=C.forest if boundary else C.demand, stroke=None)
        if g >= 1:
            top = max(h1, WEEK_EVEN[w] * C_K * seg(compare, 0, 0.3))
            t(f"{WEEK_SHAPED[w] / 1000:.1f}k", x + wd / 2, C_BASE - top - 6, 8.5, C.ink, "center")
        if compare > 0:
            he = WEEK_EVEN[w] * C_K
            sx.rect(x, C_BASE - he, wd, he, radius=2, fill=None, stroke=fade(C.ink, 100 * compare), width=0.9,
                    dash=[2.5, 2])
    if compare > 0:
        o = 100 * compare
        lx = 120
        sx.rect(lx, 280, 16, 10, radius=2, fill=None, stroke=fade(C.ink, o), width=0.9, dash=[2.5, 2])
        t("even split", lx + 22, 289, 9, fade(C.muted, o))
        sx.rect(lx + 96, 280, 16, 10, radius=2, fill=fade(C.forest, o), stroke=None)
        t("week spans two months", lx + 118, 289, 9, fade(C.muted, o))


def render(dark):
    set_theme(dark)
    name = "seoweeks-animated" + ("-dark" if dark else "")
    sx.Anim(name, W + 2 * EDGE, H + 2 * EDGE, padded(scene, W, H), duration=20, fps=30, loop=False).mp4(
        scale=2, bg=C.paper, workers=4)


if __name__ == "__main__":
    sx.OUT = os.path.join(OUT, "..", "motion")
    for dark in ([True] if "--dark" in sys.argv else [False] if "--light" in sys.argv else [False, True]):
        render(dark)
