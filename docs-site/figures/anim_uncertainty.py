"""Uncertainty in the smoothed score, on the simplex. With three states for the picture (recommend R, mention M with
average credit 0.2, no credit Z), every mix of states is a point in a triangle whose corners sit at the height of
their credit, so the score C = a.theta is the height and every line of equal score is horizontal. The Dirichlet
posterior is a cloud in the triangle; sliding its samples sideways onto the score axis gives the score's
distribution, its mean and its spread, which narrows like 1 / sqrt(n + tau + 1) as answers accumulate.

`scene(1)` is also the static figure.
"""
import math
import os
import sys

import numpy as np
from splinx import draw as sx
from splinx.math.prob import Dirichlet, Ternary

from look import C, EDGE, OUT, padded, set_theme, t

W, H = 760, 400
CREDIT = np.array([1.0, 0.2, 0.0])
PRIOR = np.array([2.0, 2.0, 6.0])
COUNTS = np.array([6.0, 6.0, 8.0])
TAU = PRIOR.sum()
Y0, Y1 = 340.0, 84.0
VZ, VM, VR = (40.0, Y0), (300.0, Y0 - 0.2 * (Y0 - Y1)), (150.0, Y1)
AX = 400.0
DOTS = 260
BIN = 0.02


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


def yc(c):
    return Y0 - c * (Y0 - Y1)


def triangle():
    T = Ternary(0, 0, 100, grid=0)
    T.V = np.array([VR, VM, VZ])
    return T


TRI = triangle()


def moments(alpha):
    mu = alpha / alpha.sum()
    mean = float(CREDIT @ mu)
    var = float(CREDIT @ (np.diag(mu) - np.outer(mu, mu)) @ CREDIT) / (alpha.sum() + 1)
    return mean, var


def beta_pdf(x, mean, var):
    k = mean * (1 - mean) / var - 1
    a, b = mean * k, (1 - mean) * k
    lg = math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b)
    x = np.clip(x, 1e-6, 1 - 1e-6)
    return np.exp(lg + (a - 1) * np.log(x) + (b - 1) * np.log(1 - x))


ALPHA20 = PRIOR + COUNTS
ALPHA80 = PRIOR + 4 * COUNTS
SAMPLES = Dirichlet(ALPHA20).sample(DOTS, 7)
SCORES = SAMPLES @ CREDIT
BINS = np.floor(SCORES / BIN).astype(int)
STACK = np.zeros(DOTS, int)
_seen = {}
for i in np.argsort(SCORES):
    STACK[i] = _seen.get(BINS[i], 0)
    _seen[BINS[i]] = STACK[i] + 1
ORDER = np.argsort(np.argsort(SCORES + np.random.default_rng(3).uniform(0, 0.3, DOTS)))
DOT_DX = 3.4


def band_colours(n):
    return [sx.lerp_color(C.answerstint, C.forest, (k + 1) / n) for k in range(n)]


def scene(u):
    show = seg(u, 0.00, 0.08)
    lines = seg(u, 0.10, 0.22)
    data = seg(u, 0.26, 0.42)
    draw = seg(u, 0.45, 0.50)
    slide = seg(u, 0.50, 0.64)
    curve = seg(u, 0.66, 0.74)
    more = seg(u, 0.78, 0.90)
    note = seg(u, 0.92, 0.97)

    o = 100 * show
    t("The score's uncertainty, on the simplex", 0, 14, 9.5, fade(C.answers, o), weight="semibold")
    t("three states for the picture: recommend, mention (average credit 0.2), no credit", 0, 32, 10,
      fade(C.muted, o))

    alpha = PRIOR + COUNTS * (data + 3 * more)
    d = Dirichlet(alpha)
    if show > 0:
        TRI.bands(lambda p: d.pdf(p), levels=7, n=56, colors=band_colours(7), opacity=100 * show)
    sx.poly(TRI.V, closed=True, stroke=fade(C.answers, o), width=1.1, fill=None)
    for (x, y), label in zip((VR, VM, VZ), ("$R$", "$M$", "$Z$")):
        dx = 0 if label == "$R$" else (10 if label == "$M$" else -10)
        dy = -10 if label == "$R$" else 4
        sx.tex(label, x + dx, y + dy, 11, color=fade(C.ink, o), anchor="center" if label == "$R$" else
               ("left" if label == "$M$" else "right"), valign="middle")

    if lines > 0:
        for k in range(1, 10):
            c = k / 10
            g = 100 * seg(lines, k / 10 * 0.6, k / 10 * 0.6 + 0.4)
            y = yc(c)
            pts = []
            for (a, b) in ((VR, VM), (VM, VZ), (VZ, VR)):
                ca, cb = (Y0 - a[1]) / (Y0 - Y1), (Y0 - b[1]) / (Y0 - Y1)
                if (ca - c) * (cb - c) < 0:
                    f = (c - ca) / (cb - ca)
                    pts.append((a[0] + (b[0] - a[0]) * f, y))
            if len(pts) == 2:
                sx.line(pts[0][0], y, AX - 26, y, stroke=fade(C.hair, g), width=0.7, dash=[2, 3])
                sx.line(pts[0][0], y, pts[1][0], y, stroke=fade(C.answers, g * 0.7), width=0.8)
        t("same score along each line", AX - 8, yc(0.93), 9, fade(C.muted, 100 * lines), "right")

    sx.line(AX, Y0, AX, Y1, stroke=fade(C.ink, o), width=1)
    for c in (0.0, 0.2, 0.4, 0.6, 0.8, 1.0):
        sx.line(AX - 4, yc(c), AX, yc(c), stroke=fade(C.ink, o), width=1)
        t(f"{c:.1f}", AX - 7, yc(c) + 3, 8.5, fade(C.muted, o), "right")
    sx.tex(r"$C=a^{\top}\theta$", AX, Y1 - 16, 10, color=fade(C.ink, o), anchor="center", valign="middle")

    if show > 0:
        o2 = 100 * show
        m20 = alpha / alpha.sum()
        x, y = TRI.pt(m20)
        sx.circle(float(x), float(y), 3.6, fill=fade(C.paper, o2), stroke=fade(C.forest, o2), width=1.4)
        answers = int(round(20 * (data + 3 * more)))
        label = "prior: 10 pseudo-answers" if answers == 0 else f"prior + {answers} answers"
        t(label, 0, Y0 + 30, 9.5, fade(C.answers, o2), weight="semibold")
        sx.tex(rf"$\theta\mid c\sim\mathrm{{Dir}}({alpha[0]:.0f},\,{alpha[1]:.0f},\,{alpha[2]:.0f})$", 0, Y0 + 50,
               10, color=fade(C.ink, o2), valign="middle")

    gone = 1 - seg(more, 0, 0.3)
    if draw > 0 and gone > 0:
        for i in range(DOTS):
            g = seg(slide, ORDER[i] / DOTS * 0.7, ORDER[i] / DOTS * 0.7 + 0.3)
            x0, y0 = TRI.pt(SAMPLES[i])
            x1 = AX + 4 + STACK[i] * DOT_DX
            y1 = yc((BINS[i] + 0.5) * BIN)
            x, y = lerp(float(x0), x1, g), lerp(float(y0), y1, g)
            sx.circle(x, y, 1.3, fill=fade(C.forest, 100 * draw * gone * (1 - 0.55 * curve)), stroke=None)

    mean20, var20 = moments(ALPHA20)
    if curve > 0:
        ys = np.linspace(0.0, 1.0, 241)
        for alpha_k, colour, dash, op in ((ALPHA20, C.muted, [3, 2.5], 100 * more),
                                          (alpha, C.forest, None, 100 * curve)):
            if op <= 0:
                continue
            mean, var = moments(alpha_k)
            dens = beta_pdf(ys, mean, var)
            pts = [(AX + 2 + v * BIN * DOTS * DOT_DX, yc(c)) for c, v in zip(ys, dens)]
            pts = [(min(x, W - 6), y) for x, y in pts if x > AX + 3.2]
            if len(pts) < 2:
                continue
            sx.polyline(pts, stroke=fade(colour, op), width=1.6 if dash is None else 1.1, fill=None,
                        **({"dash": dash} if dash else {}))
        mean, var = moments(alpha)
        sd = math.sqrt(var)
        sx.rect(AX - 3, yc(mean + 2 * sd), 6, (yc(mean - 2 * sd) - yc(mean + 2 * sd)), radius=3,
                fill=fade(C.answers, 100 * curve), stroke=None)
        sx.line(AX - 10, yc(mean), AX + 150, yc(mean), stroke=fade(C.forest, 100 * curve), width=1, dash=[4, 3])

    rx = 584
    if curve > 0:
        o3 = 100 * curve
        t("Score of the smoothed shares", rx, 70, 9.5, fade(C.answers, o3), weight="semibold")
        sx.tex(r"$\mathbb{E}[C]=a^{\top}\mu,\quad \mu=\widetilde\theta$", rx, 96, 10.5, color=fade(C.ink, o3),
               valign="middle")
        sx.tex(r"$\operatorname{Var}(C)=\dfrac{a^{\top}\!\left[\operatorname{diag}(\mu)-\mu\mu^{\top}\right]a}{n+\tau+1}$",
               rx, 140, 10.5, color=fade(C.ink, o3), valign="middle")
        n_now = int(round(20 * (1 + 3 * more)))
        mean, var = moments(alpha)
        rows = ((r"$n$", f"{n_now}"), (r"$\mathbb{E}[C]$", f"{mean:.3f}"), (r"$\sigma$", f"{math.sqrt(var):.3f}"),
                (r"$\pm2\sigma$", f"{mean - 2 * math.sqrt(var):.2f} to {mean + 2 * math.sqrt(var):.2f}"))
        for k, (sym, val) in enumerate(rows):
            y = 196 + k * 24
            sx.tex(sym, rx, y, 10, color=fade(C.muted, o3), valign="middle")
            t(val, rx + 52, y + 4, 10.5, fade(C.ink if k != 2 else C.forest, o3), weight="semibold" if k == 2 else "regular")
    if more > 0:
        o4 = 100 * more
        t("dashed: 20 answers", rx, 304, 9, fade(C.muted, o4))
    if note > 0:
        o5 = 100 * note
        sx.tex(r"$\sigma\propto 1/\sqrt{n+\tau+1}$", rx, 336, 11, color=fade(C.forest, o5), valign="middle")
        t("4 × the answers, about half the spread", rx, 360, 9.5, fade(C.muted, o5))


def render(dark):
    set_theme(dark)
    name = "uncertainty-animated" + ("-dark" if dark else "")
    sx.Anim(name, W + 2 * EDGE, H + 2 * EDGE, padded(scene, W, H), duration=24, fps=30, loop=False).mp4(
        scale=2, bg=C.paper, workers=4)


if __name__ == "__main__":
    sx.OUT = os.path.join(OUT, "..", "motion")
    for dark in ([True] if "--dark" in sys.argv else [False] if "--light" in sys.argv else [False, True]):
        render(dark)
