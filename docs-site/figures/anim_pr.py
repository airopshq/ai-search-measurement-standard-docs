"""Precision and recall with dots: every dot is five candidate messages. The true matches light up, the verifier's
accepted region is drawn around what it assigned, and copies of the dots fly into two rows: the accepted dots, of
which the true ones give precision, and the true dots, of which the accepted ones give recall. Their ratio is the
true count over the assigned count.

`scene(1)` is also the static figure.
"""
import os
import sys

from splinx import draw as sx

from look import C, EDGE, OUT, padded, set_theme, t

W, H = 380, 380
COLS, ROWS = 14, 6
GX, GY, DX, DY, R = 22.0, 58.0, 24.6, 20.0, 5.2
INSIDE = {(c, r) for c in range(5) for r in range(6)}
FALSE_POS = {(3, 1), (1, 4), (4, 5)}
MISSED = {(6, 0), (9, 1), (7, 3), (12, 2), (10, 4), (8, 5), (13, 0), (11, 3), (6, 5)}
PY, RY = 236.0, 304.0
ROW_DX = 9.2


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


def pos(c, r):
    return GX + c * DX, GY + r * DY


CELLS = [(c, r) for r in range(ROWS) for c in range(COLS)]
TRUE = {cell for cell in CELLS if (cell in INSIDE and cell not in FALSE_POS) or cell in MISSED}
ACCEPTED = sorted(INSIDE, key=lambda cr: (cr not in TRUE, cr[1], cr[0]))
TRUE_ROW = sorted(TRUE, key=lambda cr: (cr not in INSIDE, cr[1], cr[0]))


def fly(cells, g, y, colour_of):
    for k, cell in enumerate(cells):
        f = seg(g, k / len(cells) * 0.55, k / len(cells) * 0.55 + 0.45)
        if f <= 0:
            continue
        x0, y0 = pos(*cell)
        x1, y1 = 22 + k * ROW_DX, y
        x = lerp(x0, x1, f)
        yy = lerp(y0, y1, f)
        fill, stroke = colour_of(cell)
        sx.circle(x, yy, lerp(R, 3.6, f), fill=fill, stroke=stroke, width=1.1)


def scene(u):
    dots = seg(u, 0.00, 0.08)
    truth = seg(u, 0.10, 0.20)
    region = seg(u, 0.24, 0.34)
    prec = seg(u, 0.40, 0.56)
    rec = seg(u, 0.62, 0.78)
    ratio = seg(u, 0.84, 0.94)

    o = 100 * dots
    t("Precision and recall", 0, 14, 9.5, fade(C.demand, o), weight="semibold")
    t("each dot is five candidate messages", 0, 32, 9.5, fade(C.muted, o))

    if region > 0:
        x0, y0 = pos(0, 0)
        x1, y1 = pos(4, 5)
        pad = 9
        w = (x1 - x0 + 2 * pad) * region
        sx.rect(x0 - pad, y0 - pad, w, y1 - y0 + 2 * pad, radius=8, fill=fade(C.demandtint, 100 * region),
                stroke=C.demand, width=1.3, dash=[4, 3])
        t("accepted by the verifier", x0 - pad, y1 + pad + 13, 8.5, fade(C.demand, 100 * region), weight="semibold")

    for k, cell in enumerate(CELLS):
        a = seg(dots, k / len(CELLS) * 0.6, k / len(CELLS) * 0.6 + 0.4)
        if a <= 0:
            continue
        x, y = pos(*cell)
        is_true = cell in TRUE
        g = seg(truth, (cell[0] / COLS) * 0.5, (cell[0] / COLS) * 0.5 + 0.5) if is_true else 0
        fill = mix(C.paper, C.leaf, g)
        stroke = mix(C.grey, C.leaf, g)
        if cell in FALSE_POS and region > 0:
            stroke = mix(stroke, C.accent, region)
        if cell in MISSED and region > 0:
            stroke = mix(stroke, C.forest, region)
        dim = 1 - 0.55 * max(prec * (cell not in INSIDE), rec * (cell not in TRUE)) * (1 - ratio)
        sx.circle(x, y, R, fill=fade(fill, 100 * a * dim), stroke=fade(stroke, 100 * a * dim), width=1.2)

    lx = pos(5, 5)[0] + 6
    if region > 0:
        o2 = 100 * region
        sx.circle(lx, 196, 4, fill=fade(C.paper, o2), stroke=fade(C.accent, o2), width=1.2)
        t("accepted, but not a match", lx + 9, 199, 8.5, fade(C.muted, o2))
        sx.circle(lx + 0, 210, 4, fill=fade(C.leaf, o2), stroke=fade(C.forest, o2), width=1.2)
        t("a match the verifier missed", lx + 9, 213, 8.5, fade(C.muted, o2))
    elif truth > 0:
        o2 = 100 * truth
        sx.circle(lx, 196, 4, fill=fade(C.leaf, o2), stroke=fade(C.leaf, o2), width=1.2)
        t("truly asks the prompt's question", lx + 9, 199, 8.5, fade(C.muted, o2))

    def accepted_colour(cell):
        return (C.leaf, C.leaf) if cell in TRUE else (C.paper, C.accent)

    def true_colour(cell):
        return (C.leaf, C.leaf) if cell in INSIDE else (C.leaf, C.forest)

    if prec > 0:
        fly(ACCEPTED, prec, PY, accepted_colour)
        if prec >= 1:
            o3 = 100 * seg(u, 0.56, 0.60)
            sx.tex(r"$\pi=\dfrac{|A\cap T|}{|A|}=\dfrac{27}{30}$", 0, PY - 26, 10, color=fade(C.ink, o3),
                   valign="middle", colors={r"|A\cap T|": fade(C.leaf, o3), r"|A|": fade(C.demand, o3)})
            sx.decimal(0.9 * seg(u, 0.56, 0.61), W, PY - 26, 15, digits=2, color=fade(C.demand, o3), anchor="right")
    if rec > 0:
        fly(TRUE_ROW, rec, RY, true_colour)
        if rec >= 1:
            o4 = 100 * seg(u, 0.78, 0.82)
            sx.tex(r"$\rho=\dfrac{|A\cap T|}{|T|}=\dfrac{27}{36}$", 0, RY - 26, 10, color=fade(C.ink, o4),
                   valign="middle", colors={r"|A\cap T|": fade(C.leaf, o4), r"|T|": fade(C.forest, o4)})
            sx.decimal(0.75 * seg(u, 0.78, 0.83), W, RY - 26, 15, digits=2, color=fade(C.forest, o4), anchor="right")
    if ratio > 0:
        o5 = 100 * ratio
        sx.line(0, 330, W, 330, stroke=fade(C.hair, o5), width=0.8)
        sx.tex(r"$\kappa=\dfrac{\pi}{\rho}=\dfrac{|T|}{|A|}=\dfrac{36}{30}=1.2$", 0, 356, 11, color=fade(C.ink, o5),
               valign="middle", colors={r"|T|": fade(C.forest, o5), r"|A|": fade(C.demand, o5)})
        t("true count ÷ assigned", W, 360, 8.5, fade(C.muted, o5), "right")


def render(dark):
    set_theme(dark)
    name = "pr-animated" + ("-dark" if dark else "")
    sx.Anim(name, W + 2 * EDGE, H + 2 * EDGE, padded(scene, W, H), duration=22, fps=30, loop=False).mp4(
        scale=2, bg=C.paper, workers=4)


if __name__ == "__main__":
    sx.OUT = os.path.join(OUT, "..", "motion")
    for dark in ([True] if "--dark" in sys.argv else [False] if "--light" in sys.argv else [False, True]):
        render(dark)
