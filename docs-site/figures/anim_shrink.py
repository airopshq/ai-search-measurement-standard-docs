"""Shrinkage toward the even split: the daily shares start flat, the noisy category curve appears, and as the
effective evidence grows the weight on the curve rises along lambda = N / (N + h), pulling the shares from the even
split toward the curve. It ends at N = h, lambda = 0.5, with the page's worked day.

`scene(1)` is also the static figure.
"""
import os
import sys

import numpy as np
from splinx import draw as sx

from look import C, EDGE, OUT, padded, set_theme, t

W, H = 760, 300
N_DAYS, HC = 31, 100.0
X0, CW, BASE, SCALE = 0.0, 15.2, 250.0, 3200.0
PX0, PX1, PY0, PY1 = 548.0, 748.0, 70.0, 220.0
NMAX = 500.0


def curve():
    rng = np.random.default_rng(4)
    pattern = np.array([1.25 if d % 7 not in (5, 6) else 0.55 for d in range(N_DAYS)])
    q = pattern * rng.uniform(0.6, 1.5, N_DAYS)
    q = q / q.sum()
    d = int(np.argmax(q))
    rest = np.delete(np.arange(N_DAYS), d)
    q[rest] *= 0.95 / q[rest].sum()
    q[d] = 0.05
    return q, d


Q, DAY = curve()
EVEN = 1 / N_DAYS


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


def px(n):
    return PX0 + (PX1 - PX0) * n / NMAX


def py(lam):
    return PY1 - (PY1 - PY0) * lam


def evidence(u):
    return lerp(lerp(0.0, 20.0, seg(u, 0.32, 0.44)), 100.0, seg(u, 0.52, 0.66))


def scene(u):
    bars = seg(u, 0.00, 0.08)
    dots = seg(u, 0.10, 0.20)
    plot = seg(u, 0.22, 0.28)
    note = seg(u, 0.72, 0.82)
    n = evidence(u)
    lam = n / (n + HC)

    o = 100 * bars
    t("Daily shares of one month", 0, 14, 9.5, fade(C.demand, o), weight="semibold")
    sx.line(0, 36, 20, 36, stroke=fade(C.muted, o), width=1, dash=[4, 3])
    lx = 26 + t("even split, 1/31", 26, 40, 9.5, fade(C.ink, o)) + 18
    sx.circle(lx + 4, 36, 2.8, fill=C.paper, stroke=fade(C.accent, 100 * dots), width=1.2)
    lx += 12 + t("category curve", lx + 12, 40, 9.5, fade(C.ink, 100 * dots)) + 18
    sx.rect(lx, 30, 10, 12, radius=1.5, fill=fade(C.demand, o), stroke=None)
    t("share used", lx + 16, 40, 9.5, fade(C.ink, o), weight="semibold")

    ye = BASE - EVEN * SCALE
    for d in range(N_DAYS):
        a = seg(bars, d / N_DAYS * 0.6, d / N_DAYS * 0.6 + 0.4)
        if a <= 0:
            continue
        share = (1 - lam) * EVEN + lam * Q[d]
        h = share * SCALE * a
        hot = d == DAY and note > 0
        sx.rect(X0 + d * CW + 2, BASE - h, CW - 4, h, radius=1.5,
                fill=mix(C.demand, C.forest, note if hot else 0), stroke=None)
    sx.line(X0, ye, X0 + N_DAYS * CW, ye, stroke=fade(C.muted, o), width=1, dash=[4, 3])
    for d in range(N_DAYS):
        g = seg(dots, d / N_DAYS * 0.6, d / N_DAYS * 0.6 + 0.4)
        if g <= 0:
            continue
        sx.circle(X0 + d * CW + CW / 2, BASE - Q[d] * SCALE, 2.6, fill=C.paper, stroke=fade(C.accent, 100 * g), width=1.2)
    sx.line(X0, BASE, X0 + N_DAYS * CW, BASE, stroke=fade(C.hair, o), width=1)
    t("day 1", X0, BASE + 16, 9, fade(C.muted, o))
    t("day 31", X0 + N_DAYS * CW, BASE + 16, 9, fade(C.muted, o), "right")

    if note > 0:
        o = 100 * note
        x0 = X0 + DAY * CW
        blend = (1 - lam) * EVEN + lam * Q[DAY]
        for y, colour in ((BASE - Q[DAY] * SCALE, C.accent), (BASE - blend * SCALE, C.forest), (ye, C.muted)):
            sx.line(x0 - 5, y, x0 + 1, y, stroke=fade(colour, o), width=1.6)
        parts = (("curve 5.0%", C.accent, "regular"), (f"used {blend:.1%}", C.forest, "semibold"),
                 ("even 3.2%", C.muted, "regular"))
        widths = [sx.textw(p, 9, font="Inter", weight=w) for p, _, w in parts]
        lx = x0 + CW / 2 - (sum(widths) + 28) / 2
        ly = BASE - Q[DAY] * SCALE - 14
        for (label, colour, weight), w in zip(parts, widths):
            t(label, lx, ly, 9, fade(colour, o), weight=weight)
            lx += w + 14

    if plot <= 0:
        return
    o = 100 * plot
    t("Weight on the curve", PX0 - 26, 14, 9.5, fade(C.demand, o), weight="semibold")
    sx.line(PX0 - 36, 24, PX0 - 36, H - 8, stroke=fade(C.hair, o), width=1)
    for v in (0.0, 0.5, 1.0):
        sx.line(PX0, py(v), PX1, py(v), stroke=fade(C.hair, o), width=0.6 if v else 1, dash=None if not v else [2, 3])
        t(f"{v:g}", PX0 - 6, py(v) + 3, 8.5, fade(C.muted, o), "right")
    sx.tex(r"$\lambda$", PX0 - 6, PY0 - 16, 10, color=fade(C.muted, o), anchor="right", valign="middle")
    pts = [(px(k), py(k / (k + HC))) for k in np.linspace(0, NMAX, 80)]
    sx.polyline(pts, stroke=fade(C.demand, o), width=1.6, fill=None)
    for v, label in ((0, "0"), (HC, "h"), (NMAX, "500")):
        t(label, px(v), PY1 + 15, 9, fade(C.muted, o), "center", italic=label == "h")
    sx.tex(r"$N^{\mathrm{eff}}$", (PX0 + PX1) / 2 + 30, PY1 + 30, 9.5, color=fade(C.muted, o), anchor="center",
           valign="middle")
    sx.line(px(HC), py(0.5), px(HC), PY1, stroke=fade(C.hair, o), width=0.8, dash=[2, 2.5])
    x, y = px(n), py(lam)
    sx.line(x, y, x, PY1, stroke=fade(C.forest, o), width=0.8, dash=[2, 2.5])
    sx.line(PX0, y, x, y, stroke=fade(C.forest, o), width=0.8, dash=[2, 2.5])
    sx.circle(x, y, 4.2, fill=fade(C.forest, o), stroke=C.paper, width=1.2)
    sx.tex(rf"$\lambda={lam:.2f}$", PX1, PY1 - 44, 11, color=fade(C.forest, o), anchor="right", valign="middle")
    sx.tex(rf"$N^{{\mathrm{{eff}}}}={n:.0f}$", PX1, PY1 - 22, 9.5, color=fade(C.muted, o), anchor="right",
           valign="middle")
    sx.tex(r"$\lambda=\dfrac{N^{\mathrm{eff}}}{N^{\mathrm{eff}}+h}$", PX0 - 26, H - 22, 11, color=fade(C.ink, o),
           valign="middle")


def render(dark):
    set_theme(dark)
    name = "shrink-animated" + ("-dark" if dark else "")
    sx.Anim(name, W + 2 * EDGE, H + 2 * EDGE, padded(scene, W, H), duration=18, fps=30, loop=False).mp4(
        scale=2, bg=C.paper, workers=4)


if __name__ == "__main__":
    sx.OUT = os.path.join(OUT, "..", "motion")
    for dark in ([True] if "--dark" in sys.argv else [False] if "--light" in sys.argv else [False, True]):
        render(dark)
