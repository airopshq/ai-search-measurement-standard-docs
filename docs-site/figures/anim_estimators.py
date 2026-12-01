"""Three ways to combine two panels, drawn as areas: the target mix sets each age band's width, the question's share
within the band sets its height, and the normalized share is the area. Panel A and Panel B each give one area; a
blend averages them; pooling first replaces each band's height with the message-weighted pooled rate.

`scene(1)` is also the static figure.
"""
import os
import sys

from splinx import draw as sx

from look import C, EDGE, OUT, padded, set_theme, t

W, H = 760, 380
TARGET = (0.60, 0.40)
RATES = {"A": (0.12, 0.04), "B": (0.06, 0.10)}
SHARE_A = (0.80, 0.20)
POOL = tuple(SHARE_A[b] * RATES["A"][b] + (1 - SHARE_A[b]) * RATES["B"][b] for b in range(2))
EST = {k: sum(TARGET[b] * RATES[k][b] for b in range(2)) for k in RATES}
EST["pool"] = sum(TARGET[b] * POOL[b] for b in range(2))

CX0, CX1, CY0, CY1 = 52.0, 412.0, 316.0, 70.0
YMAX = 0.14
DX0, DX1 = 470.0, 748.0
DMIN, DMAX = 0.07, 0.105
ROWS = (("A", "Panel A alone", 118), ("B", "Panel B alone", 168), ("blend", "Blend, 50/50", 218),
        ("pool", "Pool, then normalize", 268))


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


def cx(share):
    return CX0 + (CX1 - CX0) * share


def cy(rate):
    return CY0 - (CY0 - CY1) * rate / YMAX


def dx(v):
    return DX0 + (DX1 - DX0) * (v - DMIN) / (DMAX - DMIN)


def bands():
    return ((cx(0), cx(TARGET[0])), (cx(TARGET[0]), cx(1)))


def area(rates, grow, fill, fill_o):
    if fill_o <= 0:
        return
    for b, (x0, x1) in enumerate(bands()):
        y = lerp(CY0, cy(rates[b]), grow)
        sx.rect(x0 + 1, y, x1 - x0 - 2, CY0 - y, radius=0, fill=fade(fill, fill_o), stroke=None)


def level(rates, grow, line, width=1.6):
    for b, (x0, x1) in enumerate(bands()):
        y = lerp(CY0, cy(rates[b]), grow)
        sx.line(x0 + 1, y, x1 - 1, y, stroke=C.paper, width=width + 2.4)
        sx.line(x0 + 1, y, x1 - 1, y, stroke=line, width=width)


def scene(u):
    axes = seg(u, 0.00, 0.06)
    a_in = seg(u, 0.08, 0.18)
    a_dot = seg(u, 0.18, 0.22)
    b_in = seg(u, 0.25, 0.35)
    b_dot = seg(u, 0.35, 0.39)
    blend = seg(u, 0.42, 0.50)
    mids = seg(u, 0.54, 0.59)
    slide = seg(u, 0.61, 0.73)
    p_fill = seg(u, 0.74, 0.80)
    p_dot = seg(u, 0.80, 0.85)
    note = seg(u, 0.88, 0.95)

    o = 100 * axes
    t("Normalized share as an area", 0, 14, 9.5, fade(C.demand, o), weight="semibold")
    t("width = target share of the age band, height = question share within it", 0, 32, 10, fade(C.muted, o))

    for r in (0.0, 0.04, 0.08, 0.12):
        y = cy(r)
        sx.line(CX0, y, CX1, y, stroke=fade(C.hair, o), width=0.6 if r else 1)
        t(f"{int(round(r * 100))}%", CX0 - 8, y + 3.5, 9, fade(C.muted, o), "right")
    split = cx(TARGET[0])
    sx.line(split, CY1 - 6, split, CY0, stroke=fade(C.hair, o), width=0.8, dash=[3, 2.5])
    for b, ((x0, x1), name) in enumerate(zip(bands(), ("18–44", "45+"))):
        t(name, (x0 + x1) / 2, CY0 + 18, 10, fade(C.ink, o), "center", weight="semibold")
        sx.tex(rf"$t_{b + 1}={TARGET[b]:.2f}$", (x0 + x1) / 2, CY0 + 36, 10, color=fade(C.muted, o), anchor="center")

    fill_a = 100 * a_in * (1 - b_in)
    fill_b = 100 * b_in * (1 - mids)
    if p_fill > 0:
        area(POOL, 1, C.demandtint, 100 * p_fill)
    if a_in > 0:
        area(RATES["A"], a_in, C.panelatint, fill_a)
    if b_in > 0:
        area(RATES["B"], b_in, C.panelbtint, fill_b)
    if a_in > 0:
        level(RATES["A"], a_in, fade(C.panela, 100 * a_in))
    if b_in > 0:
        level(RATES["B"], b_in, fade(C.panelb, 100 * b_in))
    if p_fill > 0:
        level(POOL, 1, fade(C.demand, 100 * p_fill), width=2.2)
    for k, g in (("A", a_in), ("B", b_in)):
        if g <= 0:
            continue
        colour = C.panela if k == "A" else C.panelb
        for b, (x0, x1) in enumerate(bands()):
            r = RATES[k][b]
            above = r >= RATES["B" if k == "A" else "A"][b]
            y = cy(r * g) + (-6 if above else 13)
            t(f"{k} {int(round(r * 100))}%", x1 - 6, y, 9, fade(colour, 100 * seg(g, 0.6, 1)), "right", weight="semibold")

    if mids > 0:
        for b, (x0, x1) in enumerate(bands()):
            ra, rb = RATES["A"][b], RATES["B"][b]
            lo, hi = cy(max(ra, rb)), cy(min(ra, rb))
            xm = x0 + 22
            sx.line(xm, lo, xm, hi, stroke=fade(C.muted, 100 * mids), width=1)
            for yy in (lo, hi):
                sx.line(xm - 4, yy, xm + 4, yy, stroke=fade(C.muted, 100 * mids), width=1)
            r = lerp((ra + rb) / 2, POOL[b], slide)
            y = cy(r)
            sx.circle(xm, y, 3.6, fill=fade(C.demand, 100 * mids), stroke=C.paper, width=1.2)
            t(f"{r * 100:.1f}%", xm + 9, y - 6, 9.5, fade(C.demand, 100 * mids), weight="semibold")
            if slide > 0:
                share = SHARE_A[b]
                t(f"{int(round(max(share, 1 - share) * 100))}% from panel {'A' if share > 0.5 else 'B'}", xm + 9,
                  y + 14, 9, fade(C.ink, 100 * slide), bg=mix(C.paper, C.demandtint, p_fill))

    o = 100 * axes
    t("Estimates of the same share", DX0, 14, 9.5, fade(C.demand, o), weight="semibold")
    t("with T = 1,000,000 eligible messages", DX0, 32, 10, fade(C.muted, o))
    for v in (0.08, 0.09, 0.10):
        sx.line(dx(v), 88, dx(v), 290, stroke=fade(C.hair, o), width=0.6)
        t(f"{int(round(v * 100))}%", dx(v), 306, 9, fade(C.muted, o), "center")

    shown = {"A": a_dot, "B": b_dot, "blend": blend, "pool": p_dot}
    for key, label, y in ROWS:
        g = shown[key]
        if g <= 0:
            continue
        o = 100 * g
        colour = {"A": C.panela, "B": C.panelb, "blend": C.ink, "pool": C.demand}[key]
        v = 0.5 * (EST["A"] + EST["B"]) if key == "blend" else EST[key]
        t(label, DX0, y - 14, 10, fade(C.ink, o), weight="semibold" if key == "pool" else "regular", bg=C.paper)
        sx.line(DX0, y, DX1, y, stroke=fade(C.hair, o), width=0.6, dash=[1.5, 3])
        if key == "blend":
            lo = 0.7 * EST["B"] + 0.3 * EST["A"]
            hi = 0.3 * EST["B"] + 0.7 * EST["A"]
            sx.rect(dx(lo), y - 3, dx(hi) - dx(lo), 6, radius=3, fill=fade(C.grey, o), stroke=None)
            t("30/70 to 70/30", dx(hi) + 8, y + 3.5, 8.5, fade(C.muted, o), bg=C.paper)
        sx.circle(dx(v), y, 4.6 if key == "pool" else 4, fill=fade(colour, o), stroke=C.paper, width=1.2)
        t(f"{v * 100:.1f}%  ·  {int(round(v * 1e6)):,}", DX1, y - 14, 10, fade(colour, o), "right",
          weight="semibold", bg=C.paper)

    if note > 0:
        o = 100 * note
        t("Pooling lands above both panels: each panel reports its", DX0, 336, 9.5, fade(C.muted, o))
        t("higher rate in the band where it supplies most messages.", DX0, 352, 9.5, fade(C.muted, o))


def render(dark):
    set_theme(dark)
    name = "estimators-animated" + ("-dark" if dark else "")
    sx.Anim(name, W + 2 * EDGE, H + 2 * EDGE, padded(scene, W, H), duration=24, fps=30, loop=False).mp4(
        scale=2, bg=C.paper, workers=4)


if __name__ == "__main__":
    sx.OUT = os.path.join(OUT, "..", "motion")
    for dark in ([True] if "--dark" in sys.argv else [False] if "--light" in sys.argv else [False, True]):
        render(dark)
