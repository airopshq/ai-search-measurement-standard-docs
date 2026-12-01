"""Which answers count: the month's scheduled collections for one prompt, the blank, duplicate, unlabeled and
uncollected ones set aside with their reason, the usable count n, and a week without usable answers left empty
rather than set to zero.

`scene(1)` is also the static figure.
"""
import os
import sys

from splinx import draw as sx

from look import C, EDGE, OUT, cross, padded, set_theme, t

W, H = 760, 262
COLS, PX, PY, CW, CH = 12, 36, 48, 26, 34
GY = 52
ISSUES = {5: "blank", 9: "duplicate", 14: "label failed", 19: "not collected"}
DUP_OF = 2
TRAY_Y = 190
RX = 486
SCORES = (0.30, 0.36, 0.28, None, 0.33, 0.38)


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


def slot(i):
    return (i % COLS) * PX, GY + (i // COLS) * PY


KEPT = [i for i in range(24) if i not in ISSUES]
TRAY = {i: k for k, i in enumerate(sorted(ISSUES))}


def card(x, y, kind, o, flag):
    stroke = mix(C.hair, C.accent, flag)
    if kind == "not collected":
        sx.rect(x, y, CW, CH, radius=3, fill=None, stroke=fade(stroke, o), width=1, dash=[2.5, 2])
        return
    sx.rect(x, y, CW, CH, radius=3, fill=fade(C.paper, o), stroke=fade(stroke, o), width=1 + 0.4 * flag)
    if kind == "blank":
        return
    for j, w in enumerate((18, 14, 16)):
        sx.rect(x + 4, y + 7 + j * 7, w, 2.6, radius=1.3, fill=fade(C.grey, o), stroke=None)


def scene(u):
    show = seg(u, 0.00, 0.12)
    flag = seg(u, 0.15, 0.28)
    remove = seg(u, 0.33, 0.54)
    count = seg(u, 0.58, 0.66)
    chart = seg(u, 0.72, 0.84)
    wrong = seg(u, 0.87, 0.95)

    o = 100 * show
    t("Scheduled collections for one prompt this month", 0, 14, 9.5, fade(C.answers, o), weight="semibold")
    t("24 runs of the same prompt, same engine, locale and setup", 0, 32, 10, fade(C.muted, o))

    for i in range(24):
        a = seg(show, i / 24 * 0.6, i / 24 * 0.6 + 0.4)
        if a <= 0:
            continue
        x, y = slot(i)
        kind = ISSUES.get(i, "kept")
        if kind != "kept":
            out = seg(remove, 0, 0.5)
            if out < 1:
                card(x, y, kind, 100 * a * (1 - out), flag)
            sx.rect(x, y, CW, CH, radius=3, fill=None, stroke=fade(C.hair, 100 * out), width=0.8, dash=[2, 2])
            if flag * (1 - out) > 0:
                t(kind, x + CW / 2, y + CH + 12, 8, fade(C.accent, 100 * flag * (1 - out)), "center")
            back = seg(remove, 0.4, 1)
            if back > 0:
                tx, ty = TRAY[i] * 112, TRAY_Y + 8 + 8 * (1 - back)
                card(tx, ty, kind, 100 * back, 1)
                t(kind, tx + CW + 8, ty + CH / 2 + 4, 8.5, fade(C.accent, 100 * back))
            continue
        card(x, y, kind, 100 * a, 0)

    if flag > 0 and remove < 1:
        x0, y0 = slot(DUP_OF)
        x1, y1 = slot(9)
        g = 100 * flag * (1 - remove)
        sx.line(x0 + CW / 2, y0 - 4, x1 + CW / 2, y1 - 4, stroke=fade(C.accent, g), width=0.9, dash=[2, 2])
        sx.line(x0 + CW / 2, y0 - 4, x0 + CW / 2, y0, stroke=fade(C.accent, g), width=0.9)
        sx.line(x1 + CW / 2, y1 - 4, x1 + CW / 2, y1, stroke=fade(C.accent, g), width=0.9)
    if remove > 0:
        t("Set aside, with the reason recorded", 0, TRAY_Y - 2, 9.5, fade(C.muted, 100 * remove), weight="semibold")
    if count > 0:
        o = 100 * count
        w = sx.tex(r"$n_{kp}=20$", 0, 156, 12, color=fade(C.answers, o), valign="middle")
        t("usable answers left, one vote each", w + 10, 160, 9.5, fade(C.muted, o))

    if chart <= 0:
        return
    o = 100 * chart
    sx.line(RX - 22, 8, RX - 22, H - 8, stroke=fade(C.hair, o), width=1)
    t("Weekly score, same prompt", RX, 14, 9.5, fade(C.answers, o), weight="semibold")
    t("week 4: no usable answers", RX, 32, 10, fade(C.muted, o))
    base, top, step = 200, 70, 50
    Y = lambda s: base - s / 0.5 * (base - top)
    sx.line(RX, base, RX + 5 * step + 12, base, stroke=fade(C.hair, o), width=1)
    t("0", RX - 6, base + 3, 8.5, fade(C.muted, o), "right")
    for w in range(6):
        t(f"wk {w + 1}", RX + w * step, base + 16, 8.5, fade(C.muted, o), "center")
    pts = [(RX + w * step, Y(s) if s is not None else None) for w, s in enumerate(SCORES)]
    shown = chart * 6
    for w in range(5):
        (x0, y0), (x1, y1) = pts[w], pts[w + 1]
        f = max(0.0, min(1.0, shown - w - 1))
        if y0 is None or y1 is None or f <= 0:
            continue
        sx.line(x0, y0, x0 + (x1 - x0) * f, y0 + (y1 - y0) * f, stroke=C.forest, width=1.8)
    for w, (x, y) in enumerate(pts):
        if shown < w + 0.5:
            continue
        if y is None:
            sx.line(x, top + 10, x, base - 4, stroke=fade(C.hair, o), width=1, dash=[2, 2.5])
            t("empty", x, top + 2, 9, fade(C.ink, o), "center", weight="semibold")
            continue
        sx.circle(x, y, 3.6, fill=C.forest, stroke=C.paper, width=1.2)
    if wrong > 0:
        o = 100 * wrong
        (x2, y2), (x3, _), (x4, y4) = pts[2], pts[3], pts[4]
        sx.polyline([(x2, y2), (x3, base), (x4, y4)], stroke=fade(C.accent, o), width=1.2, dash=[3, 2.5], fill=None)
        cross(x3, base - 10, 3.6, fade(C.accent, o), 1.5)
        t("filled with 0: a fake drop", x3, base + 34, 9, fade(C.accent, o), "center")


def render(dark):
    set_theme(dark)
    name = "frame-animated" + ("-dark" if dark else "")
    sx.Anim(name, W + 2 * EDGE, H + 2 * EDGE, padded(scene, W, H), duration=16, fps=30, loop=False).mp4(
        scale=2, bg=C.paper, workers=4)


if __name__ == "__main__":
    sx.OUT = os.path.join(OUT, "..", "motion")
    for dark in ([True] if "--dark" in sys.argv else [False] if "--light" in sys.argv else [False, True]):
        render(dark)
