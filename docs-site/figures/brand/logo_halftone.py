"""Halftone logo variants for AI Search Measurement: a dot field whose dot size traces two blobs, demand (teal) and
brand answers (green), flowing into each other; where they overlap the dots turn forest."""
import math

from splinx import draw as sx

FOREST, TEAL, LEAF, INK = "#1D5B3B", "#14A3A8", "#6DB33F", "#1E2A23"
C1, C2 = (0.38, 0.58), (0.62, 0.40)


def mix(a, b, t):
    return sx.lerp_color(a, b, max(0.0, min(1.0, t)))


def field(x, y, k1=0.03, k2=0.025):
    a = math.exp(-((x - C1[0]) ** 2 + (y - C1[1]) ** 2) / k1)
    b = math.exp(-((x - C2[0]) ** 2 + (y - C2[1]) ** 2) / k2)
    return a, b


def colour(a, b, palette=(TEAL, LEAF, FOREST), core=0.35):
    t, l, f = palette
    if a > core and b > core:
        return f
    return mix(t, l, b / (a + b + 1e-9))


def grid_points(kind, n):
    pts = []
    if kind == "square":
        for i in range(n):
            for j in range(n):
                pts.append(((i + 0.5) / n, (j + 0.5) / n))
    elif kind == "hex":
        rows = int(n * 1.15)
        for j in range(rows):
            for i in range(n + 1):
                pts.append(((i + 0.5 * (j % 2)) / n, (j + 0.5) / rows))
    elif kind == "rotated":
        step = 1 / n
        for i in range(-n, 2 * n):
            for j in range(-n, 2 * n):
                u, v = i * step, j * step
                x = 0.5 + (u - 0.5) * math.cos(math.pi / 4) - (v - 0.5) * math.sin(math.pi / 4)
                y = 0.5 + (u - 0.5) * math.sin(math.pi / 4) + (v - 0.5) * math.cos(math.pi / 4)
                if 0 <= x <= 1 and 0 <= y <= 1:
                    pts.append((x, y))
    elif kind == "polar":
        for ring in range(1, n // 2 + 1):
            r = ring / n
            m = max(1, int(2 * math.pi * ring))
            for k in range(m):
                a = 2 * math.pi * k / m + ring * 0.3
                pts.append((0.5 + r * math.cos(a), 0.5 + r * math.sin(a)))
        pts.append((0.5, 0.5))
    return pts


def halftone(ox, oy, s, kind="square", n=13, mask="circle", palette=(TEAL, LEAF, FOREST), dmin=0.6, dmax=1.9,
             badge=None, shape="dot", size=64):
    if badge:
        sx.rect(ox, oy, size * s, size * s, radius=16 * s, fill=badge, stroke=None)
    scale = 13 / n
    for x, y in grid_points(kind, n):
        if mask == "circle" and (x - 0.5) ** 2 + (y - 0.5) ** 2 > 0.25:
            continue
        if mask == "square" and not (0.04 < x < 0.96 and 0.04 < y < 0.96):
            continue
        a, b = field(x, y)
        v = min(1.0, a + b)
        if v < 0.06:
            continue
        col = colour(a, b, palette)
        r = (dmin + (dmax - dmin) * v) * s * scale
        px, py = ox + x * size * s, oy + y * size * s
        if shape == "dot":
            sx.circle(px, py, r, fill=col, stroke=None)
        else:
            sx.rect(px - r, py - r, 2 * r, 2 * r, radius=0.3 * r, fill=col, stroke=None)


VARIANTS = (
    ("D1  Original: square grid", dict()),
    ("D2  Fine grid", dict(n=19, dmin=0.4, dmax=1.5)),
    ("D3  Coarse grid, bold dots", dict(n=9, dmin=0.9, dmax=2.6)),
    ("D4  Hex grid", dict(kind="hex", n=13)),
    ("D5  Print screen, 45°", dict(kind="rotated", n=12)),
    ("D6  Polar rings", dict(kind="polar", n=22, dmin=0.5, dmax=1.7)),
    ("D7  Light on forest badge", dict(n=13, badge=FOREST, palette=("#5FD9DE", "#B6E07F", "#FFFFFF"), mask="square")),
    ("D8  Square pixels", dict(n=12, shape="square", mask="square", dmin=0.5, dmax=1.8)),
)

W, H = 1240, 800
with sx.doc("logo-halftone", W, H, svg=True):
    sx.text("AI Search Measurement: halftone variants", 40, 46, 20, INK, font="Inter", weight="semibold")
    for k, (name, kw) in enumerate(VARIANTS):
        col, row = k % 4, k // 4
        x, y = 40 + col * 300, 84 + row * 352
        sx.rect(x - 14, y - 14, 276, 326, radius=14, fill="#FFFFFF", stroke="#D3DBD5", width=1)
        halftone(x + 46, y + 4, 2.5, **kw)
        sx.line(x, y + 196, x + 248, y + 196, stroke="#E5EBE7", width=1)
        halftone(x, y + 212, 0.56, **kw)
        sx.text("AI Search", x + 44, y + 228, 14, INK, font="Inter", weight="semibold")
        sx.text("Measurement", x + 44, y + 246, 14, INK, font="Inter", weight="semibold")
        sx.text(name, x, y + 292, 12, "#66736B", font="Inter")
