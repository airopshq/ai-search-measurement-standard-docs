"""Smoothing one prompt's weekly score: the raw score from seven answers a week draws in, then the prior's weight tau
grows from 0 to 3 and the line settles toward the prompt's other weeks, most where a single week jumps.

`scene(1)` is also the static figure.
"""
import os
import sys

import numpy as np
from splinx import draw as sx

from look import C, EDGE, OUT, padded, set_theme, t
from synthetic import ETA, LAUNCH_WEEK, MONTHS, TAU, generate

W, H = 760, 280
D = generate()
K = D["prompts"].index("Best airline to fly to Europe from the US")
COUNTS = D["counts"][K].astype(float)
CREDIT = D["credit"]
N = len(COUNTS)
X0, TOP, BASE, WD = 34, 62, 214, 726
STEP = WD / (N - 1)
SMAX = 0.8


def smoothed(tau):
    total = COUNTS.sum(0)
    out = np.full(N, np.nan)
    for w in range(N):
        c = COUNTS[w]
        if c.sum() == 0:
            continue
        other = total - c
        prior = (other + ETA) / (other.sum() + 5 * ETA)
        out[w] = ((c + tau * prior) / (c.sum() + tau) * CREDIT).sum()
    return out


RAW = smoothed(0.0)
FINAL = smoothed(TAU)
FOCUS = int(np.nanargmax(RAW))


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


def X(w):
    return X0 + w * STEP


def Y(s):
    return BASE - s / SMAX * (BASE - TOP)


def scene(u):
    axes = seg(u, 0.00, 0.06)
    draw = seg(u, 0.08, 0.40)
    launch = seg(u, 0.42, 0.48)
    grow = seg(u, 0.52, 0.74)
    focus = seg(u, 0.78, 0.88)
    legend = seg(u, 0.90, 0.96)

    o = 100 * axes
    t("Weekly score, one prompt", 0, 14, 9.5, fade(C.answers, o), weight="semibold")
    t("“Best airline to fly to Europe from the US”, 7 answers a week", 0, 32, 10, fade(C.muted, o))
    for g in (0.2, 0.4, 0.6, 0.8):
        sx.line(X0, Y(g), X0 + WD, Y(g), stroke=fade(C.hair, o), width=0.6, dash=[2, 3])
        t(f"{g:.1f}", X0 - 6, Y(g) + 3, 8.5, fade(C.muted, o), "right")
    sx.line(X0, BASE, X0 + WD, BASE, stroke=fade(C.hair, o), width=1)
    for i, ws in enumerate(D["week_starts"]):
        if ws.day <= 7:
            t(MONTHS[ws.month - 1], X(i), BASE + 16, 9, fade(C.muted, o), "center")

    if launch > 0:
        lx = X(LAUNCH_WEEK)
        sx.line(lx, TOP - 8, lx, BASE, stroke=fade(C.accent, 100 * launch), width=0.9, dash=[3, 2.5])
        t("the airline launches routes to Europe", lx - 6, TOP - 2, 9.5, fade(C.accent, 100 * launch), "right",
          weight="medium")

    shown = draw * (N - 1)
    pts = []
    for w in range(N):
        if w > shown + 1e-9:
            break
        pts.append((X(w), Y(RAW[w])))
    if len(pts) > 1:
        f = shown - int(shown)
        last = int(shown)
        line = pts[:last + 1]
        if last + 1 < N and f > 0:
            x0, y0 = X(last), Y(RAW[last])
            x1, y1 = X(last + 1), Y(RAW[last + 1])
            line.append((x0 + (x1 - x0) * f, y0 + (y1 - y0) * f))
        sx.polyline(line, stroke=C.grey, width=1.2, fill=None)
    for x, y in pts:
        sx.circle(x, y, 2.2, fill=C.grey, stroke=None)

    if grow > 0:
        tau = TAU * grow
        cur = smoothed(tau)
        sx.polyline([(X(w), Y(cur[w])) for w in range(N)], stroke=fade(C.forest, 100 * min(1, grow * 4)), width=2.2,
                    fill=None)
        sx.tex(rf"$\tau={tau:.1f}$", X0 + WD, TOP + 22, 11, color=fade(C.forest, 100 * min(1, grow * 4)),
               anchor="right", valign="middle")

    if focus > 0:
        o = 100 * focus
        x = X(FOCUS)
        y0, y1 = Y(RAW[FOCUS]), Y(FINAL[FOCUS])
        sx.line(x + 8, y0, x + 8, y1 + 3, stroke=fade(C.answers, o), width=1.2)
        sx.poly([(x + 8, y1 + 1), (x + 4.5, y1 + 7), (x + 11.5, y1 + 7)], fill=fade(C.answers, o), stroke=None)
        t(f"{RAW[FOCUS]:.2f} from 7 answers", x - 10, y0 - 10, 9, fade(C.ink, o), "right", bg=C.paper)
        t(f"pulled to {FINAL[FOCUS]:.2f} by the prompt's other weeks", x - 10, y0 + 4, 9, fade(C.ink, o), "right", bg=C.paper)

    if legend > 0:
        o = 100 * legend
        sx.line(0, H - 20, 18, H - 20, stroke=fade(C.grey, o), width=1.2)
        t("raw weekly score", 24, H - 16, 10, fade(C.ink, o))
        sx.line(170, H - 20, 188, H - 20, stroke=fade(C.forest, o), width=2.2)
        t("smoothed", 194, H - 16, 10, fade(C.ink, o))
        t("the prior uses the prompt's other weeks, so the series is retrospective", X0 + WD, H - 16, 9.5,
          fade(C.muted, o), "right")


def render(dark):
    set_theme(dark)
    name = "smooth-animated" + ("-dark" if dark else "")
    sx.Anim(name, W + 2 * EDGE, H + 2 * EDGE, padded(scene, W, H), duration=16, fps=30, loop=False).mp4(
        scale=2, bg=C.paper, workers=4)


if __name__ == "__main__":
    sx.OUT = os.path.join(OUT, "..", "motion")
    for dark in ([True] if "--dark" in sys.argv else [False] if "--light" in sys.argv else [False, True]):
        render(dark)
