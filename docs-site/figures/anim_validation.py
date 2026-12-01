"""Instrument validation: how a Wilson interval narrows with more answers, how a difference interval is read against
an equivalence margin, and how a stopping rule decides when enough answers have been collected.

Each `*_scene(1)` is also the static figure.
"""
import math
import os
import random
import sys

from splinx import draw as sx

from look import C, EDGE, OUT, check, cross, padded, set_theme, t

Z = 1.645


def wilson(x, n, z=Z):
    p = x / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return c - h, c + h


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


# Wilson intervals ---------------------------------------------------------------------------------------------------

WW, WH = 760, 250
ROWS = ((8, 25), (30, 100), (120, 400))
AX0, AX1 = 150, 740


def wx(p):
    return AX0 + (AX1 - AX0) * p / 0.6


def wilson_scene(u):
    axes = seg(u, 0.00, 0.10)
    rows = [seg(u, 0.14 + k * 0.22, 0.30 + k * 0.22) for k in range(3)]
    note = seg(u, 0.84, 0.94)

    o = 100 * axes
    t("How precise is a rate?", 0, 14, 9.5, fade(C.forest, o), weight="semibold")
    t("about 30% of answers mention the brand; 90% Wilson intervals for three sample sizes (8/25, 30/100, 120/400)", 0, 32, 10,
      fade(C.muted, o))
    base = 196
    for p in (0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6):
        sx.line(wx(p), 54, wx(p), base, stroke=fade(C.hair, o), width=0.6, dash=None if p == 0 else [2, 3])
        t(f"{p:.0%}", wx(p), base + 16, 9, fade(C.muted, o), "center")
    t("share of answers that mention the brand", AX1, base + 34, 9, fade(C.muted, o), "right")
    for k, ((x, n), g) in enumerate(zip(ROWS, rows)):
        y = 78 + k * 46
        t(f"{n} answers", AX0 - 16, y + 4, 10.5, fade(C.ink, 100 * min(1, g * 3)), "right", weight="medium")
        if g <= 0:
            continue
        lo, hi = wilson(x, n)
        p = x / n
        a, b = lerp(p, lo, g), lerp(p, hi, g)
        sx.rect(wx(a), y - 6, wx(b) - wx(a), 12, radius=6, fill=fade(C.mint, 100 * g), stroke=C.forest, width=1)
        sx.circle(wx(p), y, 4, fill=C.forest, stroke=C.paper, width=1.2)
        if g >= 0.6:
            o2 = 100 * seg(g, 0.6, 1)
            t(f"{lo:.1%}", wx(lo) - 6, y + 4, 9, fade(C.muted, o2), "right", bg=C.paper)
            t(f"{hi:.1%}", wx(hi) + 6, y + 4, 9, fade(C.muted, o2), bg=C.paper)
            t(f"± {(hi - lo) / 2 * 100:.1f} points", AX1, y + 4, 9.5, fade(C.forest, o2), "right", weight="semibold")
    if note > 0:
        t("Four times the answers, about half the width: the half-width shrinks like 1/√n.", 0, WH - 4, 9.5,
          fade(C.muted, 100 * note))


# Equivalence --------------------------------------------------------------------------------------------------------

EW, EH = 760, 290
DELTA = 10.0
EX0, EX1 = 200, 600
CASES = (("Equivalent", -4.0, 6.0, "whole interval inside the margin", C.forest),
         ("Different", 12.0, 19.0, "whole interval beyond the margin", C.accent),
         ("Inconclusive", -2.0, 14.0, "the interval crosses a boundary", C.muted),
         ("The worked example", -8.5, 12.4, "+2 points, interval −8.5 to +12.4", C.muted))


def ex(d):
    return EX0 + (EX1 - EX0) * (d + 20) / 40


def equivalence_scene(u):
    axes = seg(u, 0.00, 0.08)
    band = seg(u, 0.10, 0.20)
    rows = [seg(u, 0.24 + k * 0.16, 0.36 + k * 0.16) for k in range(4)]
    note = seg(u, 0.90, 0.96)

    o = 100 * axes
    t("Equivalent, different or inconclusive", 0, 14, 9.5, fade(C.forest, o), weight="semibold")
    t("difference between two prompt versions, in percentage points, with its 90% interval", 0, 32, 10,
      fade(C.muted, o))
    top, base = 52, 236
    if band > 0:
        sx.rect(ex(-DELTA), top, (ex(DELTA) - ex(-DELTA)), base - top, radius=0, fill=fade(C.mint, 100 * band),
                stroke=None)
        for d in (-DELTA, DELTA):
            sx.line(ex(d), top, ex(d), base, stroke=fade(C.forest, 100 * band), width=1, dash=[3, 2.5])
        t("margin ±10 points, set in advance", ex(0), top + 14, 9, fade(C.forest, 100 * band), "center",
          weight="semibold")
    sx.line(ex(0), top + 22, ex(0), base, stroke=fade(C.ink, o), width=0.8)
    for d in (-20, -10, 0, 10, 20):
        t(f"{d:+d}" if d else "0", ex(d), base + 16, 9, fade(C.muted, o), "center")
    sx.line(EX0, base, EX1, base, stroke=fade(C.hair, o), width=1)
    for k, ((name, lo, hi, why, colour), g) in enumerate(zip(CASES, rows)):
        y = 74 + k * 42
        if g <= 0:
            continue
        mid = (lo + hi) / 2 if k < 3 else 2.0
        a, b = lerp(mid, lo, g), lerp(mid, hi, g)
        hot = k == 3
        sx.rect(ex(a), y - 5, ex(b) - ex(a), 10, radius=5, fill=fade(C.paper, 100 * g),
                stroke=fade(C.ink if hot else C.forest, 100 * g), width=1.4 if hot else 1.1)
        sx.circle(ex(mid), y, 3.6, fill=C.ink if hot else C.forest, stroke=C.paper, width=1.1)
        o2 = 100 * seg(g, 0.5, 1)
        t(name, EX0 - 16, y + 4, 10.5, fade(C.ink, o2), "right", weight="semibold" if hot else "medium")
        verdict = name if k < 3 else "Inconclusive"
        vx = EX1 + 18
        if verdict == "Equivalent":
            check(vx + 4, y, 4, fade(C.forest, o2), 1.6)
        elif verdict == "Different":
            sx.circle(vx + 4, y, 4.2, fill=fade(C.accent, o2), stroke=None)
        else:
            sx.circle(vx + 4, y, 4.2, fill=None, stroke=fade(C.muted, o2), width=1.4)
        t(verdict, vx + 14, y + 1, 10, fade(colour if k < 3 else C.ink, o2), weight="semibold")
        t(why, vx + 14, y + 15, 8.5, fade(C.muted, o2))
    if note > 0:
        t("An interval that contains zero is not evidence of no difference: it may just be wide.", 0, EH - 4, 9.5,
          fade(C.muted, 100 * note))


# Stopping rule ------------------------------------------------------------------------------------------------------

SW, SH = 760, 316
random.seed(11)
DRAWS = [1 if random.random() < 0.3 else 0 for _ in range(60)]
RUN, LOW, HIGH, HALF = [], [], [], []
_x = 0
for _i, _v in enumerate(DRAWS, 1):
    _x += _v
    _lo, _hi = wilson(_x, _i)
    RUN.append(_x / _i)
    LOW.append(_lo)
    HIGH.append(_hi)
    HALF.append((_hi - _lo) / 2)
STOP = next(i for i in range(5, len(DRAWS) + 1)
            if HALF[i - 1] <= 0.125 and max(RUN[i - 5:i]) - min(RUN[i - 5:i]) <= 0.05)
SX0, SX1 = 60, 740


def sxp(i):
    return SX0 + (SX1 - SX0) * (i - 1) / (len(DRAWS) - 1)


def stopping_scene(u):
    axes = seg(u, 0.00, 0.08)
    run = seg(u, 0.10, 0.78)
    stop = seg(u, 0.80, 0.90)
    note = seg(u, 0.92, 0.97)

    o = 100 * axes
    t("When to stop collecting", 0, 14, 9.5, fade(C.forest, o), weight="semibold")
    t("one prompt, answers collected one at a time", 0, 32, 10, fade(C.muted, o))
    t1, b1 = 60, 170
    Y1 = lambda p: b1 - p / 0.8 * (b1 - t1)
    t2, b2 = 196, 262
    Y2 = lambda h: b2 - h / 0.4 * (b2 - t2)
    for p in (0.0, 0.2, 0.4, 0.6, 0.8):
        sx.line(SX0, Y1(p), SX1, Y1(p), stroke=fade(C.hair, o), width=0.6, dash=None if p == 0 else [2, 3])
        t(f"{p:.0%}", SX0 - 8, Y1(p) + 3, 8.5, fade(C.muted, o), "right")
    t("running rate and its 90% interval", SX0, t1 - 8, 9, fade(C.muted, o), weight="semibold")
    for h in (0.0, 0.2, 0.4):
        sx.line(SX0, Y2(h), SX1, Y2(h), stroke=fade(C.hair, o), width=0.6, dash=None if h == 0 else [2, 3])
        t(f"{h:.1f}", SX0 - 8, Y2(h) + 3, 8.5, fade(C.muted, o), "right")
    t("half-width", SX0, t2 - 6, 9, fade(C.muted, o), weight="semibold")
    sx.line(SX0, Y2(0.125), SX1, Y2(0.125), stroke=fade(C.accent, o), width=1, dash=[4, 3])
    t("0.125", SX1, Y2(0.125) - 5, 9, fade(C.accent, o), "right", bg=C.paper)
    for i in (1, 10, 20, 30, 40, 50, 60):
        t(str(i), sxp(i), b2 + 16, 8.5, fade(C.muted, o), "center")
    t("answers", SX1, b2 + 32, 9, fade(C.muted, o), "right")

    shown = 1 + run * (len(DRAWS) - 1)
    k = int(shown)
    if run > 0:
        idx = range(1, k + 1)
        band = [(sxp(i), Y1(HIGH[i - 1])) for i in idx] + [(sxp(i), Y1(LOW[i - 1])) for i in reversed(idx)]
        if len(band) > 2:
            sx.poly(band, closed=True, fill=C.mint, stroke=None)
        if k > 1:
            sx.polyline([(sxp(i), Y1(RUN[i - 1])) for i in idx], stroke=C.forest, width=1.8, fill=None)
            sx.polyline([(sxp(i), Y2(HALF[i - 1])) for i in idx], stroke=C.forest, width=1.6, fill=None)
        for i in idx:
            sx.circle(sxp(i), b1 + 8, 1.6, fill=C.forest if DRAWS[i - 1] else C.grey, stroke=None)

    if stop > 0:
        o = 100 * stop
        x = sxp(STOP)
        sx.line(x, t1 - 2, x, b2, stroke=fade(C.forest, o), width=1.2)
        sx.rect(sxp(STOP - 4) - 3, Y1(max(RUN[STOP - 5:STOP])) - 6, x - sxp(STOP - 4) + 6,
                Y1(min(RUN[STOP - 5:STOP])) - Y1(max(RUN[STOP - 5:STOP])) + 12, radius=4, fill=None,
                stroke=fade(C.accent, o), width=1)
        t(f"stop at {STOP} answers", x + 8, t1 + 6, 10, fade(C.forest, o), weight="semibold", bg=C.paper)
        t(f"half-width {HALF[STOP - 1]:.3f} ≤ 0.125", x + 8, t1 + 22, 9, fade(C.ink, o), bg=C.paper)
        t("last five rates within 0.05", x + 8, t1 + 36, 9, fade(C.ink, o), bg=C.paper)
    if note > 0:
        t("Dots under the rate: each answer, filled if it mentions the brand. Both conditions must hold at once.",
          0, SH - 4, 9.5, fade(C.muted, 100 * note))


SCENES = {"wilson": (wilson_scene, WW, WH, 12), "equivalence": (equivalence_scene, EW, EH, 14),
          "stopping": (stopping_scene, SW, SH, 16)}


def render(dark, names):
    set_theme(dark)
    for name in names:
        scene, w, h, dur = SCENES[name]
        out = f"{name}-animated" + ("-dark" if dark else "")
        sx.Anim(out, w + 2 * EDGE, h + 2 * EDGE, padded(scene, w, h), duration=dur, fps=30, loop=False).mp4(
            scale=2, bg=C.paper, workers=4)


def build():
    from look import figure
    for name, (scene, w, h, _) in SCENES.items():
        with figure(f"validation-{name}", w, h):
            scene(1.0)


if __name__ == "__main__":
    sx.OUT = os.path.join(OUT, "..", "motion")
    names = [a for a in sys.argv[1:] if not a.startswith("--")] or list(SCENES)
    for dark in ([True] if "--dark" in sys.argv else [False] if "--light" in sys.argv else [False, True]):
        render(dark, names)
