"""Iterative proportional fitting on an age by region table. Each update multiplies every row (or every column) by
target over current sum, which puts that margin exactly on target and knocks the other one off again, by less each
time. The largest gap shrinks by about four each cycle and falls below the tolerance after six.

`scene(1)` is also the static figure.
"""
import math
import os
import sys

import numpy as np
from splinx import draw as sx

from look import C, EDGE, OUT, check, padded, set_theme, t

W, H = 760, 424
AGES = ("18–29", "30–44", "45+")
REGIONS = ("Urban", "Suburban", "Rural")
START = np.array([[0.021, 0.017, 0.12], [0.016, 0.319, 0.113], [0.3, 0.02, 0.074]])
T_ROW = np.array([0.26, 0.32, 0.42])
T_COL = np.array([0.40, 0.28, 0.32])
CYCLES = 11
EPS = 1e-4
DURATION = 26.5


def fit():
    states, factors = [START.copy()], []
    q = START.copy()
    for _ in range(CYCLES):
        f = T_ROW / q.sum(1)
        q = q * f[:, None]
        states.append(q.copy())
        factors.append(("row", f))
        f = T_COL / q.sum(0)
        q = q * f[None, :]
        states.append(q.copy())
        factors.append(("col", f))
    return states, factors


STATES, FACTORS = fit()


def gap(q):
    return max(np.abs(q.sum(1) - T_ROW).max(), np.abs(q.sum(0) - T_COL).max())


GAPS = [gap(q) for q in STATES]

LENGTHS = (2.6, 2.6, 1.8, 1.8, 1.1, 1.1) + (0.6,) * 16
STARTS = tuple(3.0 + sum(LENGTHS[:k]) for k in range(len(LENGTHS)))
END = STARTS[-1] + LENGTHS[-1]

MX0, MY0, CELL = 64, 88, 70
RB, BS = 300, 260
CB, CS = 306, 120
GX0, GX1, GY0, GY1 = 522, 748, 88, 292
LMAX, LMIN = -0.8, -5.0


def seg(u, a, b):
    if u <= a:
        return 0.0
    if u >= b:
        return 1.0
    v = (u - a) / (b - a)
    return v * v * (3 - 2 * v)


def mix(a, b, v):
    return a if v <= 0 else b if v >= 1 else sx.lerp_color(a, b, v)


def fade(colour, opacity):
    return mix(C.paper, colour, opacity / 100)


def state(sec):
    q, k_active, mult = STATES[0], None, 0.0
    for k, (a, n) in enumerate(zip(STARTS, LENGTHS)):
        if sec < a:
            break
        v = seg(sec, a + 0.35 * n, a + 0.9 * n)
        q = STATES[k] + (STATES[k + 1] - STATES[k]) * v
        if sec < a + n:
            k_active = k
            mult = seg(sec, a, a + 0.25 * n) * (1 - seg(sec, a + 0.85 * n, a + n))
    return q, k_active, mult


def gx(h):
    return GX0 + (GX1 - GX0) * h / (2 * CYCLES)


def gy(delta):
    v = math.log10(max(delta, 10 ** LMIN))
    return GY0 + (GY1 - GY0) * (LMAX - v) / (LMAX - LMIN)


def row_bar(i, share, target, o):
    y = MY0 + i * CELL + CELL / 2 - 6
    lo, hi = min(share, target), max(share, target)
    sx.rect(RB, y, BS * lo, 12, radius=2.5, fill=fade(C.demand, o), stroke=None)
    if hi - lo > 2e-4:
        if share > target:
            sx.rect(RB + BS * lo, y, BS * (hi - lo), 12, radius=2, fill=fade(C.accent, o), stroke=None)
        else:
            sx.rect(RB + BS * lo, y, BS * (hi - lo), 12, radius=2, fill=None, stroke=fade(C.accent, o), width=1,
                    dash=[2.5, 2])
    tx = RB + BS * target
    sx.line(tx, y - 5, tx, y + 17, stroke=fade(C.ink, o), width=1.4)


def col_bar(j, share, target, o):
    x = MX0 + j * CELL + CELL / 2 - 9
    lo, hi = min(share, target), max(share, target)
    sx.rect(x, CB, 18, CS * lo, radius=2.5, fill=fade(C.demand, o), stroke=None)
    if hi - lo > 2e-4:
        if share > target:
            sx.rect(x, CB + CS * lo, 18, CS * (hi - lo), radius=2, fill=fade(C.accent, o), stroke=None)
        else:
            sx.rect(x, CB + CS * lo, 18, CS * (hi - lo), radius=2, fill=None, stroke=fade(C.accent, o), width=1,
                    dash=[2.5, 2])
    ty = CB + CS * target
    sx.line(x - 5, ty, x + 23, ty, stroke=fade(C.ink, o), width=1.4)


def scene(u):
    sec = u * DURATION
    show = seg(sec, 0.0, 1.0)
    margins = seg(sec, 1.0, 2.4)
    done = seg(sec, END + 0.5, END + 1.6)
    q, k, mult = state(sec)
    kind = FACTORS[k][0] if k is not None else None

    o = 100 * show
    t("Iterative proportional fitting", 0, 14, 9.5, fade(C.demand, o), weight="semibold")
    t("shares of eligible messages by age and region; each square's area is its share", 0, 32, 10, fade(C.muted, o))
    if k is not None:
        cycle = k // 2 + 1
        what = "fit age: every row × (target ÷ row sum)" if kind == "row" else \
            "fit region: every column × (target ÷ column sum)"
        t(f"Cycle {cycle}  ·  {what}", 0, 56, 10, C.demand, weight="semibold")
    elif sec >= END:
        t(f"After {CYCLES} cycles both margins are on target; the pattern inside the table is kept", 0, 56, 10,
          fade(C.forest, 100 * done), weight="semibold")

    for j, name in enumerate(REGIONS):
        t(name, MX0 + j * CELL + CELL / 2, MY0 - 8, 9.5, fade(C.ink, o), "center", weight="semibold")
    for i, name in enumerate(AGES):
        t(name, MX0 - 10, MY0 + i * CELL + CELL / 2 + 4, 9.5, fade(C.ink, o), "right", weight="semibold")
        for j in range(3):
            x0, y0 = MX0 + j * CELL, MY0 + i * CELL
            hot = (kind == "row") or (kind == "col")
            sx.rect(x0 + 2, y0 + 2, CELL - 4, CELL - 4, radius=6, fill=None,
                    stroke=fade(C.demand if hot and mult > 0.5 else C.hair, o), width=0.8)
            side = (CELL - 24) * math.sqrt(q[i, j] / 0.28)
            cx, cy = x0 + CELL / 2, y0 + CELL / 2 - 6
            sx.rect(cx - side / 2, cy - side / 2, side, side, radius=3, fill=fade(C.demand, o), stroke=None)
            t(f"{q[i, j]:.3f}", cx, y0 + CELL - 7, 8.5, fade(C.muted, o), "center")

    if margins > 0:
        o = 100 * margins
        t("row sums", RB, MY0 - 8, 9.5, fade(C.demand if kind == "row" else C.muted, o), weight="semibold")
        for i in range(3):
            share = q[i].sum()
            row_bar(i, share, T_ROW[i], o)
            y = MY0 + i * CELL + CELL / 2 + 4
            if kind == "row" and mult > 0:
                t(f"× {FACTORS[k][1][i]:.3f}", 470, y, 9.5, fade(C.accent, 100 * mult), "right", weight="semibold")
            else:
                t(f"{share:.3f}", 470, y, 9.5, fade(C.ink, o), "right")
        t("column", 0, CB + 12, 9.5, fade(C.demand if kind == "col" else C.muted, o), weight="semibold")
        t("sums", 0, CB + 26, 9.5, fade(C.demand if kind == "col" else C.muted, o), weight="semibold")
        for j in range(3):
            share = q[:, j].sum()
            col_bar(j, share, T_COL[j], o)
            x = MX0 + j * CELL + CELL / 2
            if kind == "col" and mult > 0:
                t(f"× {FACTORS[k][1][j]:.3f}", x, CB + CS * 0.42 + 24, 9.5, fade(C.accent, 100 * mult), "center",
                  weight="semibold")
            else:
                t(f"{share:.3f}", x, CB + CS * 0.42 + 24, 9.5, fade(C.ink, o), "center")
        lx = RB
        ly = CB + 14
        sx.line(lx + 4, ly - 9, lx + 4, ly + 3, stroke=fade(C.ink, o), width=1.4)
        lx += 12 + t("target", lx + 12, ly, 9, fade(C.muted, o)) + 16
        sx.rect(lx, ly - 8, 16, 9, radius=2, fill=fade(C.accent, o), stroke=None)
        lx += 22 + t("over", lx + 22, ly, 9, fade(C.muted, o)) + 14
        sx.rect(lx, ly - 8, 16, 9, radius=2, fill=None, stroke=fade(C.accent, o), width=1, dash=[2.5, 2])
        t("short of target", lx + 22, ly, 9, fade(C.muted, o))

    o = 100 * show
    t("Largest gap to any target", GX0 - 40, 14, 9.5, fade(C.demand, o), weight="semibold")
    sx.tex(r"$\Delta$", GX0 - 10, GY0 - 18, 10, color=fade(C.muted, o), anchor="right", valign="middle")
    for e in (-1, -2, -3, -4, -5):
        y = gy(10 ** e)
        sx.line(GX0, y, GX1, y, stroke=fade(C.hair, o), width=0.6)
        sx.tex(rf"$10^{{{e}}}$", GX0 - 8, y, 9, color=fade(C.muted, o), anchor="right", valign="middle")
    ye = gy(EPS)
    sx.line(GX0, ye, GX1, ye, stroke=fade(C.accent, o), width=1, dash=[4, 3])
    sx.tex(r"$\varepsilon=10^{-4}$", GX0 + 4, ye + 12, 9, color=fade(C.accent, o), valign="middle")
    for c in range(CYCLES + 1):
        t(str(c), gx(2 * c), GY1 + 18, 9, fade(C.muted, o), "center")
    t("cycle", (GX0 + GX1) / 2, GY1 + 34, 9, fade(C.muted, o), "center")

    pts = []
    for h in range(2 * CYCLES + 1):
        at = 2.4 if h == 0 else STARTS[h - 1] + LENGTHS[h - 1] * 0.9
        g = seg(sec, at, at + 0.3)
        if g > 0:
            pts.append((h, gx(h), gy(GAPS[h]), g))
    for (_, x0, y0, _), (_, x1, y1, g) in zip(pts, pts[1:]):
        sx.line(x0, y0, x0 + (x1 - x0) * g, y0 + (y1 - y0) * g, stroke=C.demand, width=1.2)
    for h, x, y, g in pts:
        if h % 2 == 1:
            sx.circle(x, y, 3.4, fill=C.paper, stroke=fade(C.demand, 100 * g), width=1.3)
        else:
            sx.circle(x, y, 3.6, fill=fade(C.forest if GAPS[h] <= EPS else C.demand, 100 * g), stroke=C.paper, width=1)
    if pts:
        h, x, y, g = pts[-1]
        m, e = f"{GAPS[h]:.1e}".split("e")
        sx.tex(rf"${m}\times10^{{{int(e)}}}$", x + 8 if h <= 2 else x - 7, y + 12, 8.5, color=fade(C.ink, 100 * g),
               anchor="left" if h <= 2 else "right", valign="middle", bg=C.paper)

    ly = GY1 + 56
    sx.circle(GX0 + 4, ly - 3, 3.4, fill=C.paper, stroke=fade(C.demand, o), width=1.3)
    t("after fitting age", GX0 + 13, ly, 9, fade(C.muted, o))
    sx.circle(GX0 + 4, ly + 13, 3.6, fill=fade(C.demand, o), stroke=None)
    t("after fitting region", GX0 + 13, ly + 16, 9, fade(C.muted, o))
    if done > 0:
        check(GX0 + 4, ly + 40, 4.2, fade(C.forest, 100 * done), 1.6)
        sx.tex(r"$\Delta\leq\varepsilon$", GX0 + 15, ly + 40, 10, color=fade(C.forest, 100 * done), valign="middle")
        t(f"after cycle {CYCLES}: stop", GX0 + 58, ly + 44, 9.5, fade(C.forest, 100 * done))

    sx.tex(r"$q_c\leftarrow q_c\,\dfrac{t_{r,g_r(c)}}{\sum_{c':\,g_r(c')=g_r(c)}q_{c'}}$", RB, CB + 70, 11,
           color=fade(C.ink, o), valign="middle")
    t("one number per row or column:", RB, CB + 104, 9, fade(C.muted, o))
    t("target share over current share", RB, CB + 117, 9, fade(C.muted, o))


def render(dark):
    set_theme(dark)
    name = "ipf-animated" + ("-dark" if dark else "")
    sx.Anim(name, W + 2 * EDGE, H + 2 * EDGE, padded(scene, W, H), duration=DURATION, fps=30, loop=False).mp4(
        scale=2, bg=C.paper, workers=4)


if __name__ == "__main__":
    sx.OUT = os.path.join(OUT, "..", "motion")
    for dark in ([True] if "--dark" in sys.argv else [False] if "--light" in sys.argv else [False, True]):
        render(dark)
