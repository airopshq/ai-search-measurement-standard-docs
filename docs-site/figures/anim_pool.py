"""Pooling and reweighting: the two panels' messages regroup by age band, each band is stretched or shrunk to its
target share by one weight, and the weighted pieces show how much of the denominator each panel supplies.

`scene(1)` is also the static figure.
"""
import os
import sys

from splinx import draw as sx

from look import C, EDGE, OUT, padded, set_theme, t

W, H = 760, 330
MASS = {("A", 0): 800, ("A", 1): 200, ("B", 0): 200, ("B", 1): 800}
TARGET = (0.60, 0.40)
TOTAL = sum(MASS.values())
BAND_M = tuple(MASS[("A", b)] + MASS[("B", b)] for b in range(2))
WEIGHT = tuple(TARGET[b] / (BAND_M[b] / TOTAL) for b in range(2))
OMEGA = {s: sum(TARGET[b] * MASS[(s, b)] / BAND_M[b] for b in range(2)) for s in "AB"}

K = 0.17
BASE = 290
COL = 46
PANEL_X = {"A": 38, "B": 100}
BAND_X = (262, 328)
BAR_X0, BAR_X1, BAR_Y, BAR_H = 430, 760, 150, 30
BANDS = ("18–44", "45+")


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


def panel_rect(s, b):
    below = MASS[(s, 0)] if b == 1 else 0
    h = MASS[(s, b)] * K
    return PANEL_X[s], BASE - below * K - h - (3 if b == 1 else 0), COL, h


def band_rect(s, b, weight):
    below = MASS[("A", b)] * weight if s == "B" else 0
    h = MASS[(s, b)] * K * weight
    return BAND_X[b], BASE - below * K - h - (3 if s == "B" else 0), COL, h


ORDER = (("A", 0), ("A", 1), ("B", 0), ("B", 1))


def bar_rect(s, b):
    width = BAR_X1 - BAR_X0
    x = BAR_X0
    for key in ORDER:
        w = width * MASS[key] * WEIGHT[key[1]] / TOTAL
        if key == (s, b):
            return x, BAR_Y, w, BAR_H
        x += w
    raise KeyError((s, b))


def lerp_rect(a, b, v):
    return tuple(lerp(p, q, v) for p, q in zip(a, b))


def scene(u):
    panels = seg(u, 0.00, 0.10)
    pool = seg(u, 0.14, 0.34)
    reweight = seg(u, 0.40, 0.56)
    contrib = seg(u, 0.62, 0.82)
    formula = seg(u, 0.85, 0.94)

    o = 100 * panels
    t("Pool, then reweight to the target", 0, 14, 9.5, fade(C.demand, o), weight="semibold")
    t("height = eligible messages", 0, 32, 10, fade(C.muted, o))
    sx.line(0, BASE + 1, 380, BASE + 1, stroke=fade(C.hair, o), width=1)

    for s in "AB":
        x = PANEL_X[s] + COL / 2
        t(f"Panel {s}", x, BASE + 18, 10, fade(C.panela if s == "A" else C.panelb, o), "center", weight="semibold")
        for b in range(2):
            _, y, _, h = panel_rect(s, b)
            if s == "A":
                t(BANDS[b], PANEL_X[s] - 7, y + h / 2 + 3.5, 8.5, fade(C.muted, o), "right")
            else:
                t(BANDS[b], PANEL_X[s] + COL + 7, y + h / 2 + 3.5, 8.5, fade(C.muted, o))
    for b in range(2):
        x = BAND_X[b] + COL / 2
        t(BANDS[b], x, BASE + 18, 10, fade(C.ink, 100 * pool), "center", weight="semibold")
    for x0, x1, y, g, label in ((186, 248, 200, pool, "pool by band"), (386, 420, BAR_Y + BAR_H / 2, contrib, "")):
        if g <= 0:
            continue
        sx.line(x0, y, lerp(x0, x1, g), y, stroke=fade(C.muted, 100 * g), width=1)
        sx.poly([(x1 - 6, y - 4), (x1, y), (x1 - 6, y + 4)], fill=fade(C.muted, 100 * seg(g, 0.8, 1)), stroke=None)
        if label:
            t(label, (x0 + x1) / 2, y - 10, 9, fade(C.muted, 100 * g), "center")

    for i, (s, b) in enumerate(ORDER):
        colour = C.panela if s == "A" else C.panelb
        pv = seg(pool, i * 0.16, 0.52 + i * 0.16)
        cv = seg(contrib, i * 0.16, 0.52 + i * 0.16)
        start = panel_rect(s, b)
        sx.rect(*start, radius=2, fill=fade(colour, o), stroke=None)
        x, y, w, h = start
        t(f"{MASS[(s, b)]:,}", x + w / 2, y + h / 2 + 3.5, 9, fade(C.paper, o), "center")
        if pv <= 0:
            continue
        final = band_rect(s, b, lerp(1, WEIGHT[b], reweight))
        r = lerp_rect(start, final, pv)
        sx.rect(*r, radius=2, fill=colour, stroke=None)
        if pool >= 1:
            x, y, w, h = r
            n = MASS[(s, b)] * lerp(1, WEIGHT[b], reweight)
            t(f"{n:,.0f}", x + w / 2, y + h / 2 + 3.5, 9, C.paper, "center")
        if cv > 0:
            sx.rect(*lerp_rect(final, bar_rect(s, b), cv), radius=2, fill=colour, stroke=None)

    if reweight > 0:
        o = 100 * reweight
        for b in range(2):
            x, y, w, h = band_rect("B", b, WEIGHT[b])
            sx.tex(rf"$w={WEIGHT[b]:.1f}$", x + w / 2, y - 22, 10, color=fade(C.demand, o), anchor="center")
            t(f"{TARGET[b]:.0%} of weight", x + w / 2, y - 8, 8.5, fade(C.muted, o), "center")
        sx.tex(r"$w_b=\dfrac{t_b}{M_b/M}$", 217, 120, 11, color=fade(C.ink, o), anchor="center", valign="middle")

    if contrib > 0:
        o = 100 * contrib
        t("Each panel's share of the weighted messages", BAR_X0, 116, 9.5, fade(C.demand, o), weight="semibold")
        for s in "AB":
            xa = bar_rect(s, 0)[0]
            xb = bar_rect(s, 1)
            mid = (xa + xb[0] + xb[2]) / 2
            colour = C.panela if s == "A" else C.panelb
            t(f"Panel {s}  {OMEGA[s]:.0%}", mid, BAR_Y + BAR_H + 20, 11, fade(colour, o), "center", weight="semibold")
        for s, b in ORDER:
            x, y, w, h = bar_rect(s, b)
            t(BANDS[b], x + w / 2, y - 6, 8.5, fade(C.muted, 100 * seg(contrib, 0.7, 1)), "center")

    if formula > 0:
        o = 100 * formula
        sx.tex(r"$\omega_s=\sum_b t_b\dfrac{M_{sb}}{M_b}$", BAR_X0, 244, 11, color=fade(C.ink, o), valign="middle")
        sx.tex(r"$\omega_A=0.60(0.80)+0.40(0.20)=0.56$", BAR_X0, 284, 10.5, color=fade(C.panela, o),
               valign="middle")


def render(dark):
    set_theme(dark)
    name = "pool-animated" + ("-dark" if dark else "")
    sx.Anim(name, W + 2 * EDGE, H + 2 * EDGE, padded(scene, W, H), duration=20, fps=30, loop=False).mp4(
        scale=2, bg=C.paper, workers=4)


if __name__ == "__main__":
    sx.OUT = os.path.join(OUT, "..", "motion")
    for dark in ([True] if "--dark" in sys.argv else [False] if "--light" in sys.argv else [False, True]):
        render(dark)
