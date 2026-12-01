"""Animated retrieve and verify: messages by meaning, the candidate circle, and verdicts on each candidate."""
import os
import sys

import numpy as np
from splinx import draw as sx

from look import C, EDGE, OUT, padded, check, cross, set_theme, star, t

W, H = 760, 330
PX, PY, R = 200, 150, 44
X0 = 410
ROWS = [
    (0.92, "airlines that don't charge for a carry-on", True, ""),
    (0.90, "which airlines still have free cabin bags", True, ""),
    (0.87, "what about on international flights?", False, "follow-up, no context"),
    (0.85, "budget airlines with free hand luggage", True, ""),
    (0.82, "my bag was lost yesterday, what do I do", False, "different question"),
    (0.79, "free carry-on airlines for a weekend trip", True, ""),
    (0.75, "how much is a checked bag", False, "different question"),
]


def seg(u, a, b):
    if u <= a:
        return 0.0
    if u >= b:
        return 1.0
    v = (u - a) / (b - a)
    return v * v * (3 - 2 * v)


def lerp(a, b, v):
    return a + (b - a) * v


rng = np.random.default_rng(7)
CLUSTERS = [((65, 92), "cooking"), ((335, 220), "hotels"), ((62, 220), "coding"), ((330, 88), "home and garden")]
BG = np.vstack([np.c_[rng.normal(cx, 24, 46), rng.normal(cy, 13, 46)] for (cx, cy), _ in CLUSTERS])
AROUND = np.c_[rng.normal(PX, 34, 50), rng.normal(PY, 24, 50)]
AROUND = AROUND[np.hypot(AROUND[:, 0] - PX, AROUND[:, 1] - PY) > R + 4]
NEAR = np.c_[rng.normal(PX, 13, 30), rng.normal(PY, 11, 30)]
NEAR = NEAR[np.hypot(NEAR[:, 0] - PX, NEAR[:, 1] - PY) < R - 6]
ORDER = np.argsort(np.hypot(NEAR[:, 0] - PX, NEAR[:, 1] - PY))[:len(ROWS)]


def row_y(i):
    return 92 + i * 30


def scene(u):
    appear = seg(u, 0.0, 0.08)
    prompt = seg(u, 0.10, 0.16)
    grow = seg(u, 0.19, 0.29)
    fly = seg(u, 0.32, 0.64)
    fade = 1.0
    o = 100 * fade

    t("Retrieve", 0, 14, 9.5, C.forest, weight="semibold", opacity=o)
    t("Panel messages, positioned by embedding similarity", 0, 32, 10.5, C.muted, opacity=o * appear)
    pts = np.vstack([BG, AROUND])
    n = len(pts)
    for i, (x, y) in enumerate(pts):
        a = seg(appear, i / n * 0.6, i / n * 0.6 + 0.4)
        sx.circle(x, y, 2, fill=C.grey, stroke=None, opacity=o * a)
    for (cx, cy), name in CLUSTERS:
        t(name, cx, cy - 30, 9.5, C.muted, "center", opacity=o * appear)
    t("air travel", PX, PY - 56, 9.5, C.muted, "center", opacity=o * appear)

    for i, (x, y) in enumerate(NEAR):
        a = seg(appear, 0.3, 1.0)
        col = sx.lerp_color(C.grey, C.leaf, grow)
        sx.circle(x, y, 2 + 0.4 * grow, fill=col, stroke=None, opacity=o * a)
    if grow > 0:
        sx.circle(PX, PY, R * grow, fill=None, stroke=C.forest, width=1.2, dash=[4, 3], opacity=o)
        t("the L closest messages become candidates", 0, 300, 10.5, C.forest, weight="medium", opacity=o * grow)
    if prompt > 0:
        star(PX, PY, 8 * prompt)
        sx.line(PX, PY + 10, PX, 250, stroke=C.muted, width=0.8, opacity=o * prompt)
        t("Tracked prompt", PX, 264, 10.5, C.ink, "center", weight="semibold", opacity=o * prompt)
        t("Which airlines allow a free carry-on bag?", PX, 280, 10, C.muted, "center", opacity=o * prompt)

    if fly > 0:
        sx.rect(X0, 26, 350, 296, radius=10, fill=C.paper, stroke=C.hair, width=1, opacity=o * fly)
        t("Verify", X0 + 16, 50, 9.5, C.forest, weight="semibold", opacity=o * fly)
        t("Candidates sorted by similarity", X0 + 16, 68, 10.5, C.muted, opacity=o * fly)
    for r, idx in enumerate(ORDER if fly > 0 else []):
        sim, text, ok, why = ROWS[r]
        sx_, sy_ = NEAR[idx]
        ty = row_y(r)
        f = seg(fly, r * 0.09, 0.38 + r * 0.09)
        rows_in = seg(fly, r * 0.09 + 0.32, r * 0.09 + 0.44)
        cx_, cy_ = X0 + 10, PY
        x = (1 - f) ** 2 * sx_ + 2 * (1 - f) * f * cx_ + f * f * (X0 + 18)
        y = (1 - f) ** 2 * sy_ + 2 * (1 - f) * f * cy_ + f * f * (ty - 4)
        if f > 0:
            sx.circle(x, y, 2.4 + 1.2 * f, fill=C.leaf, stroke=None, opacity=o * (1 - rows_in))
        verdict = seg(u, 0.67 + r * 0.032, 0.72 + r * 0.032)
        bar_col = C.leaf if (ok or verdict < 0.5) else sx.lerp_color(C.leaf, C.grey, verdict)
        sx.rect(X0 + 16, ty - 8, 44 * (sim - 0.6) / 0.35 * rows_in, 8, radius=2, fill=bar_col, stroke=None, opacity=o)
        text_col = C.ink if ok else sx.lerp_color(C.ink, C.muted, verdict)
        t(f"{sim:.2f}", X0 + 66, ty, 9.5, C.muted, opacity=o * rows_in)
        t(f"“{text}”", X0 + 94, ty, 10, text_col, opacity=o * rows_in)
        if verdict > 0:
            if ok:
                check(X0 + 330, ty - 4, 4.2 * verdict, C.forest)
            else:
                cross(X0 + 330, ty - 4, 3.6 * verdict, C.accent)
                t(why, X0 + 94, ty + 12, 9, C.accent, opacity=o * verdict)
    summary = seg(u, 0.91, 0.96)
    if summary > 0:
        t("4 of 7 accepted: they ask for the same information as the prompt", X0 + 16, 308, 10, C.forest,
          weight="medium", opacity=o * summary)


def render(dark):
    set_theme(dark)
    name = "match-animated" + ("-dark" if dark else "")
    sx.Anim(name, W + 2 * EDGE, H + 2 * EDGE, padded(scene, W, H), duration=16, fps=30, loop=False).mp4(scale=2, bg=C.paper, workers=4)


if __name__ == "__main__":
    sx.OUT = os.path.join(OUT, "..", "motion")
    for dark in ([True] if "--dark" in sys.argv else [False] if "--light" in sys.argv else [False, True]):
        render(dark)
