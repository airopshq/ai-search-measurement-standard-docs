"""Classifying answers: twenty answers pass one at a time through three questions, recommendation first, and each
lands in exactly one of six states.

`scene(1)` is also the static figure.
"""
import math
import os
import sys

from splinx import draw as sx

from look import C, EDGE, OUT, padded, set_theme, t

W, H = 760, 300
ORDER = "RORPONROOPDRPROONPRO"
TILE, PITCH = 16, 20
QX, QW, QH = 150, 180, 32
ROWS = (78, 158, 238)
BX = 384
SENT = (("P", "Positive", "0.25", 384), ("N", "Neutral", "0.10", 494), ("D", "Negative", "0", 584),
        ("X", "Unknown", "0", 676))
START, EACH, GAP = 0.10, 0.13, 0.034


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


def look(s):
    return {"R": (C.forest, None), "P": (C.leaf, None), "N": (C.mint, C.forest), "D": (C.paper, C.accent),
            "X": (C.wash, C.hair), "O": (C.wash, C.grey)}[s]


def pile(i):
    return 6 + (i % 4) * PITCH, 66 + (i // 4) * PITCH


def bin_slot(s, k):
    if s == "R":
        return BX + k * PITCH, ROWS[0] - TILE / 2
    if s == "O":
        return BX + k * PITCH, ROWS[1] - TILE / 2
    x = dict((a, x) for a, _, _, x in SENT)[s]
    return x + k * PITCH, ROWS[2] - TILE / 2


def path(i, s, k):
    x0, y0 = pile(i)
    mid = QX + QW / 2 - TILE / 2
    pts = [(x0, y0), (QX - 26, ROWS[0] - TILE / 2), (mid, ROWS[0] - TILE / 2)]
    if s != "R":
        pts.append((mid, ROWS[1] - TILE / 2))
        if s != "O":
            pts.append((mid, ROWS[2] - TILE / 2))
    end = bin_slot(s, k)
    pts.append((QX + QW + 10, end[1]))
    pts.append(end)
    return pts


def along(pts, v):
    lens = [math.dist(a, b) for a, b in zip(pts, pts[1:])]
    d = v * sum(lens)
    for (a, b), n in zip(zip(pts, pts[1:]), lens):
        if d <= n:
            f = d / n if n else 1
            return a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f
        d -= n
    return pts[-1]


def arrow(x0, y0, x1, y1, colour, o):
    sx.line(x0, y0, x1, y1, stroke=fade(colour, o), width=1)
    dx, dy = x1 - x0, y1 - y0
    n = math.hypot(dx, dy)
    ux, uy = dx / n, dy / n
    sx.poly([(x1, y1), (x1 - 6 * ux - 3.5 * uy, y1 - 6 * uy + 3.5 * ux), (x1 - 6 * ux + 3.5 * uy, y1 - 6 * uy - 3.5 * ux)],
            fill=fade(colour, o), stroke=None)


def scene(u):
    show = seg(u, 0.00, 0.08)
    note = seg(u, 0.90, 0.96)
    o = 100 * show

    t("Answer states", 0, 14, 9.5, fade(C.answers, o), weight="semibold")
    t("20 answers to one prompt", 0, 34, 10, fade(C.muted, o))
    for i in range(20):
        x, y = pile(i)
        sx.rect(x, y, TILE, TILE, radius=3, fill=None, stroke=fade(C.hair, o), width=0.8, dash=[2, 2])
    arrived = {s: 0 for s in "RPNDXO"}
    seen = {s: 0 for s in "RPNDXO"}
    moving = []
    for i, s in enumerate(ORDER):
        k = seen[s]
        seen[s] += 1
        a = seg(show, i / 20 * 0.6, i / 20 * 0.6 + 0.4)
        p = seg(u, START + i * GAP, START + i * GAP + EACH)
        if p >= 1:
            arrived[s] += 1
        moving.append((i, s, k, a, p))

    for i, s, k, a, p in moving:
        if a <= 0:
            continue
        pts = path(i, s, k)
        x, y = along(pts, p)
        fill, stroke = look(s)
        tint = seg(p, 0.78, 1)
        sx.rect(x, y, TILE, TILE, radius=3, fill=fade(mix(C.grey, fill, tint), 100 * a),
                stroke=fade(stroke, 100 * tint) if stroke else None, width=1)

    for k, (text, y) in enumerate(zip(("Recommends the brand?", "Mentions the brand?", "What sentiment?"), ROWS)):
        sx.rect(QX, y - QH / 2, QW, QH, radius=QH / 2, fill=fade(C.answerstint, o), stroke=fade(C.answers, o), width=1)
        t(text, QX + QW / 2, y + 4, 10.5, fade(C.ink, o), "center", weight="medium")
    mid = QX + QW / 2
    for y0, y1, label, colour in ((ROWS[0], ROWS[1], "no", C.muted), (ROWS[1], ROWS[2], "yes", C.answers)):
        arrow(mid, y0 + QH / 2, mid, y1 - QH / 2 - 2, C.muted, o)
        t(label, mid + 8, (y0 + y1) / 2 + 4, 9.5, fade(colour, o), weight="semibold" if label == "yes" else "regular")
    for y, label, colour in ((ROWS[0], "yes", C.answers), (ROWS[1], "no", C.muted), (ROWS[2], "", C.muted)):
        arrow(QX + QW + 4, y, BX - 8, y, colour, o)
        if label:
            t(label, QX + QW + 14, y - 7, 9.5, fade(colour, o), weight="semibold" if label == "yes" else "regular")

    totals = {s: ORDER.count(s) for s in "RPNDXO"}
    for s, y, name, credit in (("R", ROWS[0], "Recommendation", "1"), ("O", ROWS[1], "Absent", "0")):
        lx = BX + totals[s] * PITCH + 10
        t(name, lx, y - 1, 10.5, fade(C.ink, o), weight="medium")
        t(f"{arrived[s]} of 20  ·  credit {credit}", lx, y + 13, 9.5, fade(C.muted, o))
    for s, name, credit, x in SENT:
        y = ROWS[2] + TILE / 2 + 16
        t(name, x, y, 10, fade(C.ink, o), weight="medium")
        t(f"{arrived[s]}  ·  credit {credit}", x, y + 13, 9, fade(C.muted, o))
        if totals[s] == 0:
            sx.rect(x, ROWS[2] - TILE / 2, TILE, TILE, radius=3, fill=None, stroke=fade(C.hair, o), width=0.8,
                    dash=[2, 2])

    if note > 0:
        o = 100 * note
        t("Recommendation is checked first, so every answer lands in exactly one state:", 0, H - 6, 9.5,
          fade(C.muted, o))
        sx.tex(r"$\theta_R+\theta_P+\theta_N+\theta_D+\theta_X+\theta_O=1$", 364, H - 9, 10, color=fade(C.ink, o),
               valign="middle")


def render(dark):
    set_theme(dark)
    name = "states-animated" + ("-dark" if dark else "")
    sx.Anim(name, W + 2 * EDGE, H + 2 * EDGE, padded(scene, W, H), duration=20, fps=30, loop=False).mp4(
        scale=2, bg=C.paper, workers=4)


if __name__ == "__main__":
    sx.OUT = os.path.join(OUT, "..", "motion")
    for dark in ([True] if "--dark" in sys.argv else [False] if "--light" in sys.argv else [False, True]):
        render(dark)
