"""Animated results for the synthetic category: monthly volume times score, the weekly series with its events, topics
as demand by score, one topic through a crisis, the top prompts, and the weekly series written out as CSV rows.

Each `*_scene(1)` is also the static figure.
"""
import math
import os
import sys

import numpy as np
from splinx import draw as sx

from look import C, EDGE, OUT, check, padded, set_theme, t
from results import D, fmt, monthly_scores
from synthetic import LAUNCH_WEEK, MELTDOWN_WEEKS, MONTHS, OUTAGE, POLICY_WEEK, UPDATE_WEEKS

W = 760
MW, MH = 760, 270
WW, WH = 760, 280
TW, TH = 760, 360
DW, DH = 760, 384
PW, PH = 760, 330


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


def title(s, x=0, y=14, o=100):
    t(s, x, y, 9.5, fade(C.combine, o), weight="semibold")


# Monthly -------------------------------------------------------------------------------------------------------------

VOL, REC, MIXED = monthly_scores()


def monthly_scene(u):
    vol_in = seg(u, 0.03, 0.26)
    times = seg(u, 0.28, 0.32)
    score_in = seg(u, 0.34, 0.54)
    equals = seg(u, 0.56, 0.60)
    imp_in = seg(u, 0.62, 0.88)
    note = seg(u, 0.90, 0.96)

    pw, top, base = 210, 46, 214
    xs = (0, 275, 550)
    step = pw / 8
    for x0, name, g in zip(xs, ("Prompt volume", "Volume-weighted score", "AI Search Impressions"),
                           (1.0, score_in, imp_in)):
        title(name, x0, 14, 100 * min(1, g * 3))
        sx.line(x0, base, x0 + pw, base, stroke=fade(C.hair, 100 * min(1, g * 3)), width=1)
        for m in range(8):
            t(MONTHS[m][0], x0 + step * (m + 0.5), base + 14, 9, fade(C.muted, 100 * min(1, g * 3)), "center")

    hot = int(min(7, imp_in * 8)) if 0 < imp_in < 1 else -1
    if hot >= 0:
        for x0 in xs:
            sx.rect(x0 + hot * step + 1, top - 10, step - 2, base - top + 12, radius=4, fill=C.wash, stroke=None)

    vmax = 6e6
    for m in range(8):
        g = seg(vol_in, m / 8 * 0.7, m / 8 * 0.7 + 0.3)
        h = VOL[m] / vmax * (base - top) * g
        sx.rect(xs[0] + m * step + 4, base - h, step - 8, h, radius=2, fill=C.grey, stroke=None)
    if vol_in >= 1:
        t(fmt(VOL.max()), xs[0] + np.argmax(VOL) * step + step / 2, base - VOL.max() / vmax * (base - top) - 6, 9,
          C.ink, "center")

    smax = 0.3
    Y = lambda s: base - s / smax * (base - top)
    if score_in > 0:
        for g_ in (0.1, 0.2):
            sx.line(xs[1], Y(g_), xs[1] + pw, Y(g_), stroke=fade(C.hair, 100 * score_in), width=0.6, dash=[2, 3])
            t(f"{g_:.1f}", xs[1] - 4, Y(g_) + 3, 8.5, fade(C.muted, 100 * score_in), "right")
        shown = score_in * 7
        for series, col, w_ in ((REC / VOL, C.ink, 1.4), (MIXED / VOL, C.leaf, 2.0)):
            pts = [(xs[1] + step * (m + 0.5), Y(series[m])) for m in range(8)]
            last = int(shown)
            line = pts[:last + 1]
            if last < 7:
                f = shown - last
                (x0, y0), (x1, y1) = pts[last], pts[last + 1]
                line.append((x0 + (x1 - x0) * f, y0 + (y1 - y0) * f))
            if len(line) > 1:
                sx.polyline(line, stroke=col, width=w_, fill=None)
            for x, y in pts[:last + 1]:
                sx.circle(x, y, 2.6, fill=col, stroke=None)
        if score_in >= 1:
            t(f"{(MIXED / VOL)[-1]:.2f}", xs[1] + pw + 6, Y((MIXED / VOL)[-1]) + 4, 9, C.forest, weight="semibold")
            t(f"{(REC / VOL)[-1]:.2f}", xs[1] + pw + 6, Y((REC / VOL)[-1]) + 4, 9, C.ink)
    t("×", 242, 130, 20, fade(C.muted, 100 * times), "center")
    t("=", 517, 130, 20, fade(C.muted, 100 * equals), "center")

    umax = 1.6e6
    for m in range(8):
        g = seg(imp_in, m / 8, (m + 1) / 8)
        if g <= 0:
            continue
        hr = REC[m] / umax * (base - top) * g
        hm = (MIXED[m] - REC[m]) / umax * (base - top) * g
        x = xs[2] + m * step + 4
        sx.rect(x, base - hr, step - 8, hr, radius=1, fill=C.forest, stroke=None)
        sx.rect(x, base - hr - hm, step - 8, hm, radius=1, fill=C.leaf, stroke=None)
    if imp_in >= 1:
        t(fmt(MIXED.max()), xs[2] + np.argmax(MIXED) * step + step / 2,
          base - MIXED.max() / umax * (base - top) - 6, 9, C.ink, "center")

    o = 100 * note
    sx.rect(0, 246, 10, 10, radius=2, fill=fade(C.forest, o), stroke=None)
    t("recommendations", 16, 255, 10, fade(C.ink, o))
    sx.rect(130, 246, 10, 10, radius=2, fill=fade(C.leaf, o), stroke=None)
    t("with mention credit (0.25 positive, 0.10 neutral)", 146, 255, 10, fade(C.ink, o))
    t("Volume rises into the summer travel season; the score dips in July (engine update, cancellations).", 0, 268,
      9.5, fade(C.muted, o))


# Weekly --------------------------------------------------------------------------------------------------------------

PARTS = D["units_parts"].sum(0)
EVENTS = ((POLICY_WEEK, "free carry-on", 34, "left"), (OUTAGE[1], "collection outage", 50, "right"),
          (LAUNCH_WEEK, "Europe routes launch", 34, "left"), (UPDATE_WEEKS[0], "engine update", 50, "right"),
          (MELTDOWN_WEEKS[0], "mass cancellations", 34, "left"))


def weekly_scene(u):
    axes = seg(u, 0.00, 0.06)
    sweep = seg(u, 0.08, 0.80)
    legend = seg(u, 0.84, 0.92)

    x0, top, base, w = 34, 54, 220, 726
    n = PARTS.shape[0]
    step = w / n
    umax = 400_000
    o = 100 * axes
    title("Weekly AI Search Impressions for the brand", o=o)
    for g in (100_000, 200_000, 300_000, 400_000):
        y = base - g / umax * (base - top)
        sx.line(x0, y, x0 + w, y, stroke=fade(C.hair, o), width=0.6, dash=[2, 3])
        t(fmt(g), x0 - 6, y + 3, 8.5, fade(C.muted, o), "right")
    for ws_i, ws in enumerate(D["week_starts"]):
        if ws.day <= 7:
            t(MONTHS[ws.month - 1], x0 + ws_i * step + 2, base + 16, 9, fade(C.muted, o))
    shown = sweep * (n + 1.5)
    for wk, label, ly, side in EVENTS:
        g = seg(shown, wk, wk + 1.5)
        if g <= 0:
            continue
        x = x0 + wk * step + step / 2
        sx.line(x, lerp(base, 58, g), x, base, stroke=C.accent, width=0.9, dash=[3, 2.5])
        t(label, x + (4 if side == "left" else -4), ly, 9.5, fade(C.accent, 100 * g), side, weight="medium")
    cols = (C.forest, C.leaf, C.mint)
    for i in range(n):
        g = max(0.0, min(1.0, (shown - i) / 1.5))
        if g <= 0:
            break
        y = base
        for j, c in enumerate(cols):
            h = PARTS[i, j] / umax * (base - top) * g
            sx.rect(x0 + i * step + 2, y - h, step - 4, h, fill=c, stroke=C.forest if j == 2 else None, width=0.4)
            y -= h
    sx.line(x0, base, x0 + w, base, stroke=fade(C.hair, o), width=1)
    o = 100 * legend
    lx = 0
    for label, c, s in (("recommendations", C.forest, None), ("positive mentions × 0.25", C.leaf, None),
                        ("neutral mentions × 0.10", C.mint, C.forest)):
        sx.rect(lx, 252, 10, 10, radius=2, fill=fade(c, o), stroke=fade(s, o) if s else None, width=0.6)
        lx += 16 + t(label, lx + 16, 261, 10, fade(C.ink, o)) + 22
    t("Weekly demand × smoothed score, summed over 40 prompts.", 0, 278, 9.5, fade(C.muted, o))


# Topics --------------------------------------------------------------------------------------------------------------

def topic_data():
    names, vol, imp = [], [], []
    for name in dict.fromkeys(D["topics"]):
        idx = [k for k in range(D["n"]) if D["topics"][k] == name]
        names.append(name)
        vol.append(D["weekly_volume"][idx].sum())
        imp.append(D["units_parts"][idx].sum())
    return names, np.array(vol), np.array(imp)


T_NAMES, T_VOL, T_IMP = topic_data()
T_SCORE = T_IMP / T_VOL
T_ORDER = [k for k in np.argsort(-T_IMP) if T_NAMES[k] != "Cheap flights"] + [T_NAMES.index("Cheap flights")]
T_LABELS = {
    "Cheap flights": (0, -30, "center"),
    "Seat comfort": (-24, 4, "right"),
    "Family travel": (0, 34, "center"),
    "Delays and cancellations": (0, 42, "center"),
    "Pets and assistance": (0, 24, "center"),
}


def topics_scene(u):
    axes = seg(u, 0.00, 0.08)
    grow = seg(u, 0.10, 0.70)
    avg_in = seg(u, 0.74, 0.80)
    callout = seg(u, 0.84, 0.92)

    x0, x1, y0, y1 = 50, 740, 316, 66
    X = lambda v: x0 + (v - 1e6) / (12.6e6 - 1e6) * (x1 - x0)
    Y = lambda s: y0 - s / 0.6 * (y0 - y1)
    o = 100 * axes
    title("Impressions by question area", o=o)
    t("Horizontal: demand. Vertical: score. Circle area: AI Search Impressions.", 0, 32, 10, fade(C.muted, o))
    for s in (0.1, 0.2, 0.3, 0.4, 0.5, 0.6):
        sx.line(x0, Y(s), x1, Y(s), stroke=fade(C.hair, o), width=0.6, dash=[2, 3])
        t(f"{s:.1f}", x0 - 6, Y(s) + 3, 8.5, fade(C.muted, o), "right")
    for v in (4e6, 6e6, 8e6, 10e6):
        t(fmt(v), X(v), y0 + 16, 8.5, fade(C.muted, o), "center")
    sx.line(x0, y0, x1, y0, stroke=fade(C.hair, o), width=1)
    t("score", x0 - 6, y1 - 14, 9, fade(C.muted, o), "right")
    t("demand, Jan–Aug", x1, y0 + 30, 9, fade(C.muted, o), "right")

    avg = T_IMP.sum() / T_VOL.sum()
    if avg_in > 0:
        sx.line(x0, Y(avg), lerp(x0, x1, avg_in), Y(avg), stroke=C.forest, width=0.8, dash=[5, 3])
        t(f"category average {avg:.2f}", x1, Y(avg) - 5, 9, fade(C.forest, 100 * avg_in), "right", bg=C.paper)

    n = len(T_ORDER)
    shown = []
    for r_i, k in enumerate(T_ORDER):
        g = seg(grow, r_i / n * 0.8, r_i / n * 0.8 + 0.2)
        if g <= 0:
            continue
        shown.append((k, g))
    for k, g in sorted(shown, key=lambda kg: -T_IMP[kg[0]]):
        r = math.sqrt(T_IMP[k]) / 52 * (1 - (1 - g) ** 3)
        hot = T_NAMES[k] == "Cheap flights"
        sx.circle(X(T_VOL[k]), Y(T_SCORE[k]), max(r, 0.1), fill=C.accent if hot and callout > 0 else C.leaf,
                  stroke=C.paper, width=1.5)
    for k, g in shown:
        R = math.sqrt(T_IMP[k]) / 52
        cx, cy = X(T_VOL[k]), Y(T_SCORE[k])
        hot = T_NAMES[k] == "Cheap flights"
        dx, dy, anchor = T_LABELS.get(T_NAMES[k], (0, -R - 6, "center"))
        if T_NAMES[k] == "Baggage":
            dx, dy, anchor = R + 6, 4, "left"
        if T_NAMES[k] == "Flights to Europe":
            dx -= 22
        lo = 100 * seg(g, 0.6, 1)
        t(T_NAMES[k], cx + dx, cy + dy, 9.5, fade(C.accent if hot and callout > 0 else C.ink, lo), anchor,
          weight="semibold" if hot and callout > 0 else "medium", bg=C.paper)
        if R > 16:
            t(fmt(T_IMP[k]), cx, cy + 4, 9, fade(C.paper, lo), "center", weight="semibold")
    if callout > 0:
        k = T_NAMES.index("Cheap flights")
        R = math.sqrt(T_IMP[k]) / 52
        t("highest demand, lowest score", X(T_VOL[k]) - R - 10, Y(T_SCORE[k]) + 4, 9.5,
          fade(C.accent, 100 * callout), "right", bg=C.paper)


# Delays and cancellations --------------------------------------------------------------------------------------------

_IDX = [k for k in range(D["n"]) if D["topics"][k] == "Delays and cancellations"]
_C = D["counts"][_IDX].sum(0).astype(float)
D_SHARE = _C / _C.sum(1, keepdims=True)
D_VOL = D["weekly_volume"][_IDX].sum(0)
D_IMP = D["units_parts"][_IDX].sum((0, 2))
_BEFORE = slice(MELTDOWN_WEEKS[0] - 8, MELTDOWN_WEEKS[0] - 4)
D_CF = D_VOL * (D_IMP[_BEFORE].sum() / D_VOL[_BEFORE].sum())


def delays_scene(u):
    axes = seg(u, 0.00, 0.06)
    sweep = seg(u, 0.08, 0.60)
    frame = seg(u, 0.64, 0.70)
    cf = seg(u, 0.72, 0.82)
    lost = seg(u, 0.84, 0.92)

    x0, w = 40, 720
    n = D_SHARE.shape[0]
    step = w / n
    top, base = 80, 196
    t2, b2 = 248, 330
    o = 100 * axes
    title("Delays and cancellations, week by week", o=o)
    t("the area's five prompts: what the answers said, and the impressions that followed", 0, 32, 10,
      fade(C.muted, o))
    lx = 0
    for label, col, st in (("recommendation", C.forest, None), ("positive", C.leaf, None), ("neutral", C.mint, None),
                           ("negative", C.accent, None), ("absent", C.wash, C.hair)):
        sx.rect(lx, 48, 10, 10, radius=2, fill=fade(col, o), stroke=fade(st, o) if st else None, width=0.6)
        lx += 16 + t(label, lx + 16, 57, 9.5, fade(C.ink, o)) + 16

    t("answers", x0, top - 10, 9, fade(C.muted, o), weight="semibold")
    for v, y in ((1.0, top), (0.5, (top + base) / 2), (0.0, base)):
        t(f"{v:.0%}", x0 - 8, y + 3, 8.5, fade(C.muted, o), "right")
    t("impressions", x0, t2 - 14, 9, fade(C.muted, o), weight="semibold")
    sx.line(x0, b2, x0 + w, b2, stroke=fade(C.hair, o), width=1)
    for ws_i, ws in enumerate(D["week_starts"]):
        if ws.day <= 7:
            t(MONTHS[ws.month - 1], x0 + ws_i * step + 2, b2 + 16, 9, fade(C.muted, o))

    shown = sweep * (n + 1.5)
    cols = (C.forest, C.leaf, C.mint, C.accent, C.wash)
    for i in range(n):
        g = max(0.0, min(1.0, (shown - i) / 1.5))
        if g <= 0:
            break
        y = base
        for j, col in enumerate(cols):
            h = D_SHARE[i, j] * (base - top) * g
            sx.rect(x0 + i * step + 1.5, y - h, step - 3, h, fill=col, stroke=C.hair if j == 4 else None, width=0.4)
            y -= h

    imax = max(D_IMP.max(), D_CF.max()) * 1.08
    Y = lambda v: b2 - v / imax * (b2 - t2)
    pi = [(x0 + i * step + step / 2, Y(D_IMP[i])) for i in range(n)]
    m0, m1 = MELTDOWN_WEEKS[0], MELTDOWN_WEEKS[-1]
    if lost > 0:
        span = range(m0 - 1, min(n, m1 + 2))
        upper = [(x0 + i * step + step / 2, Y(D_CF[i])) for i in span]
        lower = [pi[i] for i in span]
        sx.poly(upper + lower[::-1], closed=True, fill=fade(C.accent, 22 * lost), stroke=None)
    last = min(n - 1, int(shown))
    if shown > 0:
        line = pi[:last + 1]
        if last < n - 1:
            f = shown - last
            (xa, ya), (xb, yb) = pi[last], pi[last + 1]
            line.append((xa + (xb - xa) * f, ya + (yb - ya) * f))
        if len(line) > 1:
            sx.polyline(line, stroke=C.forest, width=2.2, fill=None)

    mx = x0 + m0 * step
    if frame > 0:
        sx.rect(mx, top - 6, step * len(MELTDOWN_WEEKS), (b2 - top + 6) * frame, radius=4, fill=None,
                stroke=C.accent, width=1.2, dash=[3, 2.5])
        t("mass cancellations", mx - 8, top + 6, 9.5, fade(C.accent, 100 * frame), "right", weight="semibold")
        neg = D_SHARE[m0:m1 + 1, 3]
        t(f"negative in {neg.min():.0%} to {neg.max():.0%} of answers", mx - 8, top + 22, 9,
          fade(C.accent, 100 * frame), "right")
    if cf > 0:
        span = list(range(m0 - 1, n))
        pc = [(x0 + i * step + step / 2, Y(D_CF[i])) for i in span]
        k = max(2, int(round(len(pc) * cf)))
        sx.polyline(pc[:k], stroke=C.forest, width=1.3, fill=None, dash=[4, 3])
        if cf >= 1:
            t("at the score before the crisis", pc[-1][0], pc[-1][1] - 9, 9, C.forest, "right", bg=C.paper)
    if lost > 0:
        gap = float((D_CF[m0:m1 + 1] - D_IMP[m0:m1 + 1]).sum())
        t(f"about {fmt(gap)} impressions lost", mx - 8, Y(D_IMP[m0]) + 4, 9.5, fade(C.accent, 100 * lost), "right",
          weight="semibold", bg=C.paper)
    t("Negative mentions earn no credit, so impressions fall below what the earlier score would have given.", 0,
      DH - 6, 9.5, fade(C.muted, 100 * lost))


# Top prompts ---------------------------------------------------------------------------------------------------------

P_IMP = D["units_parts"].sum((1, 2))
P_ORDER = np.argsort(-P_IMP)[:10]
P_TOTAL = P_IMP.sum()


def top_scene(u):
    show = seg(u, 0.00, 0.06)
    bars = seg(u, 0.08, 0.70)
    total = seg(u, 0.74, 0.92)

    title("Top 10 prompts by AI Search Impressions", o=100 * show)
    x0, bw = 330, 300
    mx = P_IMP[P_ORDER[0]]
    running = 0.0
    for r, k in enumerate(P_ORDER):
        g = seg(bars, r / 10 * 0.8, r / 10 * 0.8 + 0.2)
        y = 40 + r * 27
        t(D["prompts"][k], x0 - 10, y + 13, 10, fade(C.ink, 100 * min(1, g * 3)), "right", maxw=320)
        if g <= 0:
            continue
        w = P_IMP[k] / mx * bw * g
        hot = D["topics"][k] == "Loyalty programs"
        sx.rect(x0, y + 2, w, 16, radius=3, fill=C.forest if hot else C.leaf, stroke=None)
        t(f"{fmt(P_IMP[k])} · {P_IMP[k] / P_TOTAL:.1%}", x0 + w + 6, y + 14, 9.5, fade(C.muted, 100 * seg(g, 0.6, 1)))
        running += P_IMP[k] * seg(g, 0.6, 1)
    if total > 0:
        o = 100 * total
        bx, by, bh = 724, 42, 10 * 27 - 6
        sx.rect(bx, by, 18, bh, radius=4, fill=fade(C.wash, o), stroke=fade(C.hair, o), width=0.8)
        share = P_IMP[P_ORDER].sum() / P_TOTAL
        h = bh * share * total
        sx.rect(bx, by + bh - h, 18, h, radius=4, fill=fade(C.combine, o), stroke=None)
        t(f"{share * total:.0%}", bx + 9, by + bh - h - 6, 9.5, fade(C.combine, o), "center", weight="semibold")
        t("of the total", bx + 9, by + bh + 14, 8.5, fade(C.muted, o), "center")
    t("The top 10 of 40 prompts carry 52% of the total. Dark bars: loyalty programs, the airline's strongest question area.",
      0, 322, 9.5, fade(C.muted, 100 * total))


# Export --------------------------------------------------------------------------------------------------------------

E_ROWS = 6
E_VALUES = PARTS.sum(1)[:E_ROWS]
E_STARTS = D["week_starts"][:E_ROWS]
EW, EH = 760, 282


def export_scene(u):
    import datetime as _dt

    x0, y0, w = 0, 30, 760
    cols = ((16, "granularity", "left"), (176, "period_start_date", "left"), (366, "period_end_date", "left"),
            (744, "ai_search_impressions", "right"))
    row_h = 26
    head_y = y0 + 34
    body_h = row_h * (E_ROWS + 1) + 14
    sx.rect(x0, y0 - 22, 92, 26, radius=6, fill=C.wash, stroke=C.hair, width=1)
    t("weekly.csv", x0 + 12, y0 - 5, 9.5, C.ink, weight="semibold")
    sx.rect(x0, y0, w, 41 + (E_ROWS + 1) * row_h + 6, radius=8, fill=C.paper, stroke=C.hair, width=1)
    sx.rect(x0 + 0.5, y0 + 0.5, w - 1, 40, radius=8, fill=C.wash, stroke=None)
    sx.rect(x0 + 0.5, y0 + 20, w - 1, 21, radius=0, fill=C.wash, stroke=None)
    for x, name, anchor in cols:
        t(name, x, head_y - 4, 9.5, C.combine, anchor, weight="semibold")
    sx.line(x0, y0 + 41, x0 + w, y0 + 41, stroke=C.hair, width=1)
    for i in range(E_ROWS):
        y = y0 + 41 + (i + 1) * row_h - 8
        ws = E_STARTS[i]
        end = ws + _dt.timedelta(days=6)
        values = ("weekly", f"{ws:%Y-%m-%d}", f"{end:%Y-%m-%d}", f"{E_VALUES[i]:.2f}")
        for (x, _, anchor), v in zip(cols, values):
            t(v, x, y, 10, C.ink if anchor == "right" else C.ink, anchor)
        if i < E_ROWS - 1:
            sx.line(x0 + 12, y + 9, x0 + w - 12, y + 9, stroke=C.hair, width=0.5)
    ye = y0 + 41 + (E_ROWS + 1) * row_h - 8
    for x, _, anchor in cols:
        t("…", x, ye, 10, C.muted, anchor)
    t("One row per period. The pair (granularity, period_start_date) identifies a row; dates are inclusive, in UTC.",
      0, EH - 4, 9.5, C.muted)


SCENES = {"monthly": (monthly_scene, MW, MH, 16), "weekly": (weekly_scene, WW, WH, 16),
          "topics": (topics_scene, TW, TH, 16), "delays": (delays_scene, DW, DH, 18),
          "top": (top_scene, PW, PH, 12), "export": (export_scene, EW, EH, 0)}


def render(dark, names):
    set_theme(dark)
    for name in names:
        scene, w, h, dur = SCENES[name]
        out = f"results-{name}-animated" + ("-dark" if dark else "")
        sx.Anim(out, w + 2 * EDGE, h + 2 * EDGE, padded(scene, w, h), duration=dur, fps=30, loop=False).mp4(
            scale=2, bg=C.paper, workers=4)


if __name__ == "__main__":
    sx.OUT = os.path.join(OUT, "..", "motion")
    names = [a for a in sys.argv[1:] if not a.startswith("--")] or [n for n in SCENES if SCENES[n][3]]
    for dark in ([True] if "--dark" in sys.argv else [False] if "--light" in sys.argv else [False, True]):
        render(dark, names)
