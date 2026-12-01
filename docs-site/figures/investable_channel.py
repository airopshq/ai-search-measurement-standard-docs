"""AI search as an investable channel: a brand earns its place in AI answers like organic, but its exposure is counted
like paid media and enters the marketing mix model as its own channel, with its own share of revenue and return."""
import os
import sys

import numpy as np
from splinx import draw as sx

if os.path.exists(os.path.join(os.getcwd(), "look.py")):
    sys.path.insert(0, os.getcwd())

from contextlib import contextmanager  # noqa: E402

from look import C, arrow, figure, set_theme, t  # noqa: E402

W, H = 1040, 464
CY, CH = 44, 412
CARDS = ((0, 236, "Earn your place"), (262, 236, "Count the exposure"), (524, 516, "Prove the return"))
WEEKS = 12

rng = np.random.default_rng(21)
wk = np.arange(WEEKS)
VOLUME = 0.55 + 0.25 * np.sin(wk / 2.6) + 0.06 * rng.normal(size=WEEKS)
SCORE = 0.25 + 0.45 * wk / WEEKS + 0.05 * rng.normal(size=WEEKS)
IMPRESSIONS = VOLUME * SCORE

STATES = (("recommends", "forest", "paper", 1.0), ("positive", "leaf", "paper", 0.55), ("neutral", "mint", "ink", 0.3),
          ("absent", "wash", "muted", 0.0))
CHANNELS = (("TV", "grey"), ("Paid search", "panela"), ("Paid social", "panelb"), ("AI search", "combine"))
_k = np.arange(WEEKS)
SERIES = (0.55 + 0.35 * (np.sin(_k / 1.4) > 0.2) * np.abs(np.sin(_k / 1.4)),
          0.6 + 0.15 * np.sin(_k / 1.9) + 0.06 * np.cos(_k * 1.7),
          0.35 + 0.35 * _k / WEEKS + 0.08 * np.sin(_k * 1.3),
          None)


P = dict.fromkeys(("topic", "docs", "answers", "share", "joint1", "people", "seen", "bars", "joint2", "inputs", "model",
                   "flow", "revenue", "ai", "roi", "focus"), 1.0)
P["focus"] = 0.0
FOCUS = None
NOTES = {"Earn your place": "won in the answer",
         "Count the exposure": "people who saw you, like ad impressions",
         "Prove the return": "AI search as its own line in the media plan"}


def seg(u, a, b):
    if u <= a:
        return 0.0
    if u >= b:
        return 1.0
    v = (u - a) / (b - a)
    return v * v * (3 - 2 * v)


def col(name):
    return getattr(C, name)


STRONG = ("forest", "leaf", "accent", "panela", "panelb", "topics", "demand", "answers", "combine", "muted", "ink")
TINTS = ("mint", "panelatint", "panelbtint", "topicstint", "demandtint", "answerstint", "combinetint")


@contextmanager
def greyed(on=True):
    if not on:
        yield
        return
    saved = {k: getattr(C, k) for k in STRONG + TINTS + ("grey",)}
    for k in STRONG:
        setattr(C, k, saved["grey"])
    for k in TINTS:
        setattr(C, k, C.wash)
    C.grey = C.hair
    lerp = sx.lerp_color
    levels = ((C.paper, 0.0), (C.wash, 0.25), (C.hair, 0.5), (saved["grey"], 1.0))
    level = dict(levels)

    def grey_lerp(a, b, u):
        v = level.get(a, 1.0) * (1 - u) + level.get(b, 1.0) * u
        return min(levels, key=lambda c: abs(c[1] - v))[0]

    sx.lerp_color = grey_lerp
    try:
        yield
    finally:
        sx.lerp_color = lerp
        for k, v in saved.items():
            setattr(C, k, v)


def top_edge(x, w, r=12, n=10):
    left = [(x + r - r * np.cos(a), CY + r - r * np.sin(a)) for a in np.linspace(0, np.pi / 2, n)]
    right = [(x + w - r + r * np.cos(a), CY + r - r * np.sin(a)) for a in np.linspace(np.pi / 2, 0, n)]
    return left + right


def card(x, w, title, note, ghost=False):
    sx.rect(x, CY, w, CH, radius=12, fill=C.paper, stroke=C.grey if ghost else C.hair, width=1,
            dash=[4, 3] if ghost else None)
    if not ghost:
        sx.polyline(top_edge(x, w), stroke=C.combine, width=2.5, fill=None, cap="round")
    t(title, x + 14, CY + 26, 11.5, C.ink, weight="semibold")
    with greyed(title == "Count the exposure" and FOCUS == "volume"):
        t(note, x + 14, CY + CH - 14, 8.5, C.muted)


def band(x0, x1, label, colour):
    y = 14
    w = sx.textw(label, 8.5, font="Inter") + 16
    mid = (x0 + x1) / 2
    sx.polyline([[x0 + 2, y + 8], [x0 + 2, y], [mid - w / 2, y]], stroke=colour, width=1.2, fill=None)
    sx.polyline([[mid + w / 2, y], [x1 - 2, y], [x1 - 2, y + 8]], stroke=colour, width=1.2, fill=None)
    t(label, (x0 + x1) / 2, y + 3, 8.5, colour, "center", weight="semibold")


def weekly(x, y, values, w, h, colour, faded=False):
    bw = w / len(values)
    for k, v in enumerate(values):
        hh = h * v
        sx.rect(x + k * bw + 1.5, y + h - hh, bw - 3, hh, radius=1.5,
                fill=sx.lerp_color(C.paper, colour, 0.45) if faded else colour, stroke=None)
    sx.line(x, y + h, x + w, y + h, stroke=C.hair, width=1)


# Earn -----------------------------------------------------------------------------------------------------------------

def page(x, y, w, h, mine):
    sx.rect(x, y, w, h, radius=4, fill=C.combinetint if mine else C.paper, stroke=C.combine if mine else C.hair,
            width=1)


def text_lines(x, y, widths, colour):
    for k, lw in enumerate(widths):
        sx.rect(x, y + k * 5.5, lw, 2.4, radius=1.2, fill=colour, stroke=None)


def site_pages(cx, y):
    page(cx - 14, y - 5, 34, 40, True)
    page(cx - 20, y, 34, 40, True)
    sx.rect(cx - 15, y + 5, 24, 11, radius=2, fill=sx.lerp_color(C.combinetint, C.combine, 0.35), stroke=None)
    text_lines(cx - 15, y + 21, (22, 16, 20), C.combine)


def review_page(cx, y):
    page(cx - 17, y + 4, 34, 36, False)
    for k in range(5):
        sx.circle(cx - 11 + k * 5.5, y + 11, 2, fill=C.muted if k < 4 else C.hair, stroke=None)
    text_lines(cx - 12, y + 18, (24, 18, 22, 10), C.grey)


def thread_page(cx, y):
    page(cx - 18, y + 1, 36, 38, False)
    sx.rect(cx - 13, y + 6, 20, 9, radius=4.5, fill=C.wash, stroke=C.hair, width=0.7)
    sx.rect(cx - 6, y + 18, 20, 9, radius=4.5, fill=C.wash, stroke=C.hair, width=0.7)
    text_lines(cx - 13, y + 31, (18,), C.grey)


ANSWERS = (("forest", "recommends", "paper", (True, False)), ("leaf", "positive", "paper", (True, False)),
           ("mint", "neutral", "ink", (False,)), (None, "absent", "muted", (False, False)))


TEXT = (((14, "brand", 38), (58, 16)),
        ((44, 26), (20, "brand", 22)),
        ((30, 18, 22), ("brand", 40)),
        ((66, 12), (38, 24)))


def hull(points):
    pts = sorted(map(tuple, points))
    def half(seq):
        out = []
        for p in seq:
            while len(out) >= 2 and (out[-1][0] - out[-2][0]) * (p[1] - out[-2][1]) - \
                    (out[-1][1] - out[-2][1]) * (p[0] - out[-2][0]) <= 0:
                out.pop()
            out.append(p)
        return out
    lower, upper = half(pts), half(pts[::-1])
    return np.array(lower[:-1] + upper[:-1])


def topic_map(x0, y0, w, h):
    rng_t = np.random.default_rng(14)
    centres = ((0.1, 0.32, 9), (0.22, 0.56, 13), (0.34, 0.26, 10), (0.47, 0.52, 12), (0.6, 0.24, 9),
               (0.73, 0.5, 14), (0.86, 0.24, 10), (0.94, 0.66, 8))
    picked = {1, 3, 5}
    clusters = []
    for k, (fx, fy, n) in enumerate(centres):
        c = np.array([x0 + fx * w, y0 + fy * h])
        spread = np.array([8.5, 5.8]) if k in picked else np.array([7, 5])
        pts = c + rng_t.normal(size=(n, 2)) * spread
        pts[:, 0] = np.clip(pts[:, 0], x0 + 2, x0 + w - 2)
        pts[:, 1] = np.clip(pts[:, 1], y0 + 5, y0 + h - 9)
        clusters.append(pts)
    start_rng = np.random.default_rng(3)
    m = seg(P["topic"], 0.0, 0.55)
    starts = [np.c_[start_rng.uniform(x0 + 2, x0 + w - 2, len(c)), start_rng.uniform(y0 + 2, y0 + h - 2, len(c))]
              for c in clusters]
    final = clusters
    clusters = [st * (1 - m) + c * m for st, c in zip(starts, final)]
    ring_s = seg(P["topic"], 0.5, 0.85)
    green = seg(P["topic"], 0.7, 1.0) > 0.5
    for gx in np.arange(x0 + 6, x0 + w, 12):
        sx.line(gx, y0, gx, y0 + h, stroke=C.wash, width=0.6)
    for gy in np.arange(y0 + 4, y0 + h, 10):
        sx.line(x0, gy, x0 + w, gy, stroke=C.wash, width=0.6)
    sx.line(x0, y0, x0, y0 + h, stroke=C.hair, width=0.8)
    sx.line(x0, y0 + h, x0 + w, y0 + h, stroke=C.hair, width=0.8)
    for gx in np.arange(x0 + 6, x0 + w, 24):
        sx.line(gx, y0 + h, gx, y0 + h + 2.5, stroke=C.hair, width=0.8)
    for gy in np.arange(y0 + 4, y0 + h, 20):
        sx.line(x0 - 2.5, gy, x0, gy, stroke=C.hair, width=0.8)
    for _ in range(40):
        sx.circle(rng_t.uniform(x0 + 2, x0 + w - 2), rng_t.uniform(y0 + 2, y0 + h - 2), 1.1, fill=C.hair, stroke=None)

    ang = np.linspace(0, 2 * np.pi, 64, endpoint=False)
    unit = np.c_[np.cos(ang), np.sin(ang)]
    for k, pts in enumerate(final if ring_s > 0 else []):
        mine = k in picked and green
        centre = pts.mean(axis=0)
        vals, vecs = np.linalg.eigh(np.cov(pts.T) + np.eye(2) * 2)
        axes = vecs * np.sqrt(vals)
        for sigma in (2.0,):
            ring = centre + (unit @ axes.T) * sigma * ring_s
            outer = sigma == 2.0
            if mine:
                sx.poly(ring, closed=True, fill=C.combinetint if outer else None, stroke=C.combine,
                        width=0.9 if outer else 0.6, dash=[3, 2] if outer else None)
            else:
                sx.poly(ring, closed=True, fill=None, stroke=C.hair, width=0.6, dash=[2, 2] if outer else None)

    for k, pts in enumerate(final if P["topic"] > 0.6 else []):
        mine = k in picked and green
        for i, p in enumerate(pts):
            near = np.argsort(np.hypot(*(pts - p).T))[1:3]
            for j in near:
                if j > i or i not in np.argsort(np.hypot(*(pts - pts[j]).T))[1:3]:
                    sx.line(p[0], p[1], pts[j][0], pts[j][1], stroke=C.combine if mine else C.hair,
                            width=0.6 if mine else 0.5)
    for k, pts in enumerate(clusters):
        mine = k in picked and green
        for p in pts:
            sx.circle(p[0], p[1], 1.9 if mine else 1.5, fill=C.forest if mine else C.grey, stroke=None)
        if ring_s < 0.5:
            continue
        cx, cy = pts.mean(axis=0)
        colour = C.combine if mine else C.muted
        sx.line(cx - 2.2, cy, cx + 2.2, cy, stroke=colour, width=0.7)
        sx.line(cx, cy - 2.2, cx, cy + 2.2, stroke=colour, width=0.7)


def earn():
    x, w, _ = CARDS[0]
    t("Know what topics to measure", x + 14, CY + 52, 8.5, C.ink, weight="semibold")
    topic_map(x + 16, CY + 59, w - 30, 44)

    t("What the engine reads", x + 14, CY + 114, 8.5, C.ink, weight="semibold")
    docs = (("your pages", True, site_pages), ("reviews", False, review_page), ("communities", False, thread_page))
    slot = (w - 28) / 3
    centres = []
    for k, (name, mine, draw) in enumerate(docs):
        cx = x + 14 + slot * (k + 0.5)
        centres.append(cx)
        if P["docs"] <= k / 3:
            continue
        draw(cx, CY + 126)
        t(name, cx, CY + 178, 7.5, C.combine if mine else C.muted, "center", weight="semibold" if mine else "regular")

    t("Its answers", x + 14, CY + 198, 8.5, C.ink, weight="semibold")
    ay0, ah, gap = CY + 206, 22, 6
    hub = (x + w / 2, CY + 188)
    for cx in centres if P["docs"] >= 1 else []:
        sx.line(cx, CY + 182, hub[0], hub[1] + 8, stroke=C.hair, width=0.9)
    for k, (fill, name, ink, cites) in enumerate(ANSWERS):
        y = ay0 + k * (ah + gap)
        if P["answers"] <= k / 4:
            continue
        grow = seg(P["answers"], k / 4, k / 4 + 0.3)
        sx.rect(x + 14, y, w - 28, ah, radius=6, fill=C.paper, stroke=C.hair, width=0.9)
        for line, segments in enumerate(TEXT[k]):
            lx, ly = x + 22, y + 7 + line * 8
            for piece in segments:
                if piece == "brand":
                    sx.rect(lx, ly - 3.2, max(26 * grow, 1), 6.4, radius=3.2, fill=col(fill),
                            stroke=C.forest if fill == "mint" else None, width=0.7)
                    lx += 29
                else:
                    sx.rect(lx, ly - 1.3, piece, 2.6, radius=1.3, fill=C.grey, stroke=None)
                    lx += piece + 3
        tw = 66
        for j, mine in enumerate(cites):
            dx = x + w - 30 - tw - (len(cites) - j) * 12
            sx.rect(dx, y + 5, 9, 12, radius=1.5, fill=C.combinetint if mine else C.paper,
                    stroke=C.combine if mine else C.grey, width=0.9)
            sx.line(dx + 2.5, y + 9, dx + 6.5, y + 9, stroke=C.combine if mine else C.grey, width=0.9)
            sx.line(dx + 2.5, y + 12, dx + 5.5, y + 12, stroke=C.combine if mine else C.grey, width=0.9)
        sx.rect(x + w - 20 - tw, y + 4, tw, 14, radius=7, fill=col(fill) if fill else C.wash,
                stroke=C.forest if fill == "mint" else (C.hair if not fill else None), width=0.8)
        t(name, x + w - 20 - tw / 2, y + 14, 7.5, col(ink), "center", weight="medium")

    sy = CY + 332
    t("Share of answers", x + 14, sy, 8.5, C.ink, weight="semibold")
    n, gx, gw, gh = 10, x + 14, w - 28, 40
    cw = gw / n
    for i in range(n):
        rec = 0.28 + 0.26 * i / (n - 1)
        shares = (("forest", rec), ("leaf", 0.2), ("mint", 0.12), ("wash", 1 - rec - 0.32))
        acc = 0
        for fill, share in shares:
            hh = share * gh * seg(P["share"], i / n * 0.7, i / n * 0.7 + 0.3)
            if hh < 1.2:
                acc += hh
                continue
            sx.rect(gx + i * cw + 1.5, sy + 8 + gh - acc - hh + 0.5, cw - 3, hh - 1, radius=1.5, fill=col(fill),
                    stroke=C.forest if fill == "mint" else (C.hair if fill == "wash" else None), width=0.6)
            acc += hh


# Count ----------------------------------------------------------------------------------------------------------------

def person(x, y, s, colour, outline=None):
    sx.circle(x, y - s * 0.95, s * 0.48, fill=colour, stroke=outline, width=0.7)
    sx.sector(x, y + s * 0.6, s * 0.85, 0, 180, fill=colour, stroke=outline, width=0.7)


ASKED = ((23, 0.5), (16, 0.4), (11, 0.45), (6, 0.35))


def crowd(n, seen_rate, seed, w, lane=9.0, tries=80, gap=4.2):
    rng = np.random.default_rng(seed)
    xs = []
    while len(xs) < n:
        cands = rng.uniform(0, w, tries)
        if xs:
            d = np.abs(cands[:, None] - np.array(xs)[None, :]).min(axis=1)
            if d.max() < gap:
                break
            xs.append(float(cands[int(d.argmax())]))
        else:
            xs.append(float(cands[0]))
    return [(px, (k % 2) * lane + rng.uniform(-0.6, 0.6), int(rng.choice(4, p=(0.4, 0.2, 0.2, 0.2))),
             rng.uniform() < seen_rate) for k, px in enumerate(sorted(xs))]


CROWDS = [crowd(n, rate, 70 + r, 140) for r, (n, rate) in enumerate(ASKED)]


def figure_kind(x, y, s, colour, kind):
    if kind == 3:
        s *= 0.84
        y += s * 0.2
    person(x, y, s, colour)
    if kind == 1:
        sx.circle(x, y - s * 1.55, s * 0.24, fill=colour, stroke=None)
    elif kind == 2:
        sx.rect(x - s * 0.62, y - s * 1.32, s * 1.24, s * 0.26, radius=s * 0.13, fill=colour, stroke=None)


def blend(a, b, u):
    return a if u <= 0 else b if u >= 1 else sx.lerp_color(a, b, u)


def count():
    x, w, _ = CARDS[1]
    pw = w - 28
    seen = 0.0 if FOCUS == "volume" else P["seen"]
    t("Who asked this week", x + 14, CY + 54, 9, C.ink, weight="semibold")
    total = sum(len(c) for c in CROWDS)
    order = sorted(((r, i) for r, c in enumerate(CROWDS) for i in range(len(c))), key=lambda q: (q[0], CROWDS[q[0]][q[1]][0]))
    rank = {q: k for k, q in enumerate(order)}
    for r, people in enumerate(CROWDS):
        ry = CY + 64 + r * 36
        sx.rect(x + 14, ry, pw, 30, radius=7, fill=C.paper, stroke=C.hair, width=0.9)
        sx.rect(x + 22, ry + 9, 12, 12, radius=3, fill=C.wash, stroke=C.hair, width=0.7)
        t("?", x + 28, ry + 18.5, 7.5, C.muted, "center", weight="semibold")
        text_lines(x + 40, ry + 11, (22, 14), C.grey)
        for i, (px, py, kind, saw) in enumerate(people):
            if P["people"] <= rank[(r, i)] / total:
                continue
            colour = blend(C.muted, C.combine if saw else C.grey, seen)
            figure_kind(x + 74 + px, ry + 11 + py, 3.0, colour, kind)
    with greyed(FOCUS == "volume"):
        count_rest(x, w, pw, seen)


def count_rest(x, w, pw, seen):
    ly = CY + 218
    o = seen
    person(x + 19, ly - 2, 4, blend(C.paper, C.combine, o))
    t("saw you in the answer", x + 28, ly + 1, 8, blend(C.paper, C.combine, o), weight="medium")
    person(x + w - 52, ly - 2, 4, blend(C.paper, C.grey, o))
    t("didn't", x + w - 14, ly + 1, 8, blend(C.paper, C.muted, o), "right")

    cx = x + w / 2
    if P["bars"] <= 0:
        return
    sx.line(cx, CY + 230, cx, CY + 246, stroke=C.combine, width=1.2)
    sx.poly([(cx - 4.5, CY + 243), (cx, CY + 249), (cx + 4.5, CY + 243)], closed=True, fill=C.combine, stroke=None)
    t("counted as impressions", cx + 10, CY + 242, 7.5, C.muted)

    t("AI Search Impressions", x + 14, CY + 270, 9.5, C.combine, weight="semibold")
    values = IMPRESSIONS / IMPRESSIONS.max() * 0.92
    bw = pw / len(values)
    by, bh = CY + 280, 86
    for k, v in enumerate(values):
        hh = bh * v * seg(P["bars"], k / len(values) * 0.6, k / len(values) * 0.6 + 0.4)
        if hh < 0.5:
            continue
        last = k == len(values) - 1
        sx.rect(x + 14 + k * bw + 1.5, by + bh - hh, bw - 3, hh, radius=1.5,
                fill=C.combine if last else sx.lerp_color(C.paper, C.combine, 0.5), stroke=None)
    sx.line(x + 14, by + bh, x + 14 + pw, by + bh, stroke=C.hair, width=1)
    t("this week", x + w - 14, by + bh + 12, 7.5, C.combine, "right", weight="medium")
    t("weeks", x + 14, by + bh + 12, 7.5, C.muted)


# Prove ----------------------------------------------------------------------------------------------------------------

def channel_colour(fill):
    return {"grey": sx.lerp_color(C.paper, C.muted, 0.55)}.get(fill) or col(fill)


def series(k):
    values = SERIES[k] if SERIES[k] is not None else IMPRESSIONS
    return (values - values.min()) / (values.max() - values.min())


def spark_points(k, x0, y0, w, h):
    v = series(k)
    return np.c_[np.linspace(x0, x0 + w, len(v)), y0 + h - h * v]


def partial(path, f):
    """The first fraction f of a polyline, and the point where it ends."""
    lengths = np.hypot(*np.diff(path, axis=0).T)
    target = f * lengths.sum()
    out, run = [path[0]], 0.0
    for p0, p1, ln in zip(path[:-1], path[1:], lengths):
        if run + ln >= target:
            end = p0 + (p1 - p0) * ((target - run) / ln if ln else 0)
            out.append(end)
            return np.array(out), end
        out.append(p1)
        run += ln
    return np.array(out), path[-1]


def model_box(mx0, my, mw, mh):
    sx.rect(mx0, my, mw, mh, radius=9, fill=C.ink, stroke=None)
    t("Marketing", mx0 + mw / 2, my + 24, 9.5, C.paper, "center", weight="semibold")
    t("mix model", mx0 + mw / 2, my + 37, 9.5, C.paper, "center", weight="semibold")
    g = seg(P["flow"], 0.25, 0.85)
    if g <= 0:
        return
    soft = sx.lerp_color(C.ink, C.paper, 0.75)
    base = my + mh - 10
    for k in range(6):
        hh = 18 * 0.62 ** k * seg(g, k / 8, k / 8 + 0.4)
        if hh > 0.4:
            sx.rect(mx0 + 10 + k * 5, base - hh, 3.4, hh, radius=0.8, fill=soft, stroke=None)
    xs = np.linspace(0, 1, 40)
    curve = xs ** 2.2 / (xs ** 2.2 + 0.18 ** 2.2)
    shown = max(2, int(len(xs) * g))
    sx.polyline(np.c_[mx0 + 44 + xs[:shown] * 26, base - curve[:shown] * 18], stroke=soft, width=1.3, fill=None)
    sx.line(mx0 + 8, base + 1.5, mx0 + 38, base + 1.5, stroke=sx.lerp_color(C.ink, C.paper, 0.35), width=0.6)
    sx.line(mx0 + 42, base + 1.5, mx0 + 72, base + 1.5, stroke=sx.lerp_color(C.ink, C.paper, 0.35), width=0.6)


def prove():
    x, w, _ = CARDS[2]
    strip_x, strip_w = x + 14, 112
    rows = [CY + 76 + k * 52 for k in range(4)]
    mx0, mw, mh = x + 150, 80, 84
    my = (rows[0] + rows[-1]) / 2 - mh / 2
    entry = np.array([mx0 - 1, my + mh / 2])
    focus = P["focus"]
    for k_c, ((name, fill), ry) in enumerate(zip(CHANNELS, rows)):
        if P["inputs"] <= k_c / 4:
            continue
        colour, key = channel_colour(fill), fill == "combine"
        path = np.array([[strip_x + strip_w, ry], [strip_x + strip_w + 8, ry], entry])
        if P["model"] > 0:
            sx.polyline(path, stroke=C.hair, width=1, fill=None)
            f = seg(P["flow"], k_c * 0.1, k_c * 0.1 + 0.6)
            if f > 0:
                done, head = partial(path, f)
                line_colour = sx.lerp_color(colour, C.paper, 0.6 * focus) if not key else colour
                sx.polyline(done, stroke=line_colour, width=1.5 if not key else 1.8, fill=None)
                if f < 1:
                    sx.circle(head[0], head[1], 2.4, fill=colour, stroke=None)
        sx.rect(strip_x, ry - 18, strip_w, 36, radius=7, fill=C.paper, stroke=colour if key else C.hair,
                width=1.4 if key else 0.8)
        sx.rect(strip_x + 9, ry - 12, 7, 7, radius=2, fill=colour, stroke=None)
        t(name, strip_x + 21, ry - 5.5, 8, C.ink, weight="semibold" if key else "regular")
        sx.polyline(spark_points(k_c, strip_x + 9, ry + 2, strip_w - 18, 12), stroke=colour, width=1.4 if key else 1.1,
                    fill=None)
    t("each channel's exposure", strip_x, CY + 50, 8, C.muted)
    if P["model"] <= 0.3:
        return
    model_box(mx0, my, mw, mh)

    cx = mx0 + mw + 26
    cw = x + w - cx - 58
    if P["revenue"] <= 0:
        return
    top, base = CY + 66, CY + 262
    exit_pt = np.array([mx0 + mw + 1, my + mh / 2])
    arrow(tuple(exit_pt), (cx - 6, my + mh / 2), C.grey, 1, 4)
    t("Revenue, by channel", cx, top - 12, 9, C.ink, weight="semibold")
    n = 12
    k = np.arange(n)
    layers = [("baseline", C.paper, 0.40 + 0.04 * np.sin(k / 2.0)),
              ("TV", channel_colour("grey"), 0.12 + 0.03 * np.cos(k / 1.7)),
              ("Paid search", channel_colour("panela"), 0.14 + 0.02 * np.sin(k / 2.4)),
              ("Paid social", channel_colour("panelb"), 0.09 + 0.02 * np.sin(k / 1.3)),
              ("AI search", channel_colour("combine"), 0.015 + 0.065 * (k / (n - 1)) ** 1.3)]
    total = sum(layer for _, _, layer in layers)
    scale = (base - top) / total.max()
    bw = cw / n
    xs = cx + (np.arange(n) + 0.5) * bw
    m = P["revenue"]
    bars = seg(m, 0.45, 1.0)
    acc = np.zeros(n)
    boundaries = []
    for name, colour, layer in layers:
        ai = name == "AI search"
        grow = seg(P["ai"], 0.45, 1.0) if ai else bars
        shade = colour if ai or name == "baseline" else sx.lerp_color(colour, C.paper, 0.55 * focus)
        for i in range(n):
            hh = layer[i] * scale * grow
            y0 = base - acc[i]
            acc[i] += hh
            if hh < 1.5:
                continue
            sx.rect(cx + i * bw + 1.5, y0 - hh + 0.6, bw - 3, hh - 1.2, radius=1.2, fill=shade,
                    stroke=C.hair if name == "baseline" else (C.forest if ai and focus > 0.5 else None),
                    width=1.2 if ai else 0.8)
        boundaries.append((name, colour, ai))
    tops = np.cumsum([layer for _, _, layer in layers], axis=0)
    for (name, colour, ai), top_line in zip(boundaries, tops):
        if name == "baseline":
            continue
        phase = seg(P["ai"], 0.0, 0.55) if ai else seg(m, 0.0, 0.5)
        settle = P["ai"] if ai else m
        if phase <= 0 or settle >= 1:
            continue
        final = np.c_[xs, base - top_line * scale]
        pts = []
        for i, fp in enumerate(final):
            li = seg(phase, i / n * 0.5, i / n * 0.5 + 0.5)
            if li <= 0:
                break
            pts.append(exit_pt + (fp - exit_pt) * li)
        if len(pts) > 1:
            sx.polyline(np.array(pts), stroke=colour, width=1.8, fill=None)
    sx.line(cx, base, cx + cw, base, stroke=C.hair, width=1)
    ai_top = base - total[-1] * scale
    ai_bot = ai_top + layers[-1][2][-1] * scale
    bx = cx + cw + 6
    sx.rect(cx, base + 9, 8, 8, radius=2, fill=C.paper, stroke=C.hair, width=0.8)
    t("baseline", cx + 12, base + 16, 7.5, C.muted)
    t("weeks", cx + cw, base + 16, 7.5, C.muted, "right")
    if P["ai"] >= 0.95:
        sx.polyline([[bx - 3, ai_top + 1], [bx, ai_top + 1], [bx, ai_bot - 1], [bx - 3, ai_bot - 1]],
                    stroke=C.combine, width=1.2, fill=None)
        t("its own", bx + 5, (ai_top + ai_bot) / 2 - 1, 7.5, C.combine, weight="semibold")
        t("share", bx + 5, (ai_top + ai_bot) / 2 + 9, 7.5, C.combine, weight="semibold")

    ry0 = CY + 318
    if P["roi"] <= 0:
        return
    fade = seg(P["roi"], 0.0, 0.25)
    ink, muted = sx.lerp_color(C.paper, C.ink, fade), sx.lerp_color(C.paper, C.muted, fade)
    t("Return per dollar", x + 14, ry0, 9, ink, weight="semibold")
    roas = (0.9, 2.4, 1.6, 1.9)
    lx, tx0 = x + 14, x + 14 + 70
    tw = w - 28 - 70
    scale_x = tw / 4.0
    rows_y = [ry0 + 16 + j * 15 for j in range(4)]
    for j, ((name, fill), v, yy) in enumerate(zip(CHANNELS, roas, rows_y)):
        key = fill == "combine"
        g = seg(P["roi"], 0.15 + j * 0.12, 0.55 + j * 0.12)
        sx.rect(tx0, yy - 4.5, tw, 9, radius=4.5, fill=C.wash, stroke=None)
        t(name, lx, yy + 2.5, 8, ink, weight="semibold" if key else "regular")
        bar = channel_colour(fill) if key else sx.lerp_color(channel_colour(fill), C.paper, 0.55 * focus)
        if g > 0:
            sx.rect(tx0, yy - 4.5, max(v * scale_x * g, 9), 9, radius=4.5, fill=bar, stroke=None)
    sx.line(tx0 + scale_x, ry0 + 9, tx0 + scale_x, rows_y[-1] + 8, stroke=C.muted, width=0.8, dash=[2, 2])
    t("break-even", tx0 + scale_x + 3, ry0 + 6, 7, muted)


def lit(i):
    return FOCUS is None or FOCUS == i or (FOCUS == "volume" and i == 1)


def draw_all():
        shown = (True, True, True) if FOCUS is not None else (P["topic"] > 0, P["joint1"] >= 1, P["joint2"] >= 1)
        if shown[0]:
            with greyed(not lit(0)):
                band(CARDS[0][0], CARDS[0][0] + CARDS[0][1], "EARNED", C.combine)
        if shown[1]:
            with greyed(not (lit(1) or lit(2))):
                band(CARDS[1][0], CARDS[2][0] + CARDS[2][1], "MEASURED", C.panela)
        for i, ((x, w, title), on, draw) in enumerate(zip(CARDS, shown, (earn, count, prove))):
            if not on:
                continue
            with greyed(not lit(i)):
                card(x, w, title, NOTES[title], ghost=not lit(i))
                draw()
        for i, (key, ((x, w, _), (nx, _, _))) in enumerate(zip(("joint1", "joint2"), zip(CARDS, CARDS[1:]))):
            if P[key] <= 0:
                continue
            y = CY + CH / 2
            with greyed(not (lit(i) and lit(i + 1))):
                sx.line(x + w, y, x + w + (nx - x - w) * P[key], y, stroke=C.combine, width=1.3)
                sx.circle(x + w, y, 3, fill=C.combine, stroke=None)
                if P[key] >= 1:
                    sx.circle(nx, y, 3, fill=C.combine, stroke=None)



def build():
    global FOCUS
    with figure("investable-channel", W, H):
        draw_all()
    for FOCUS, name in ((0, "earn"), ("volume", "volume"), (1, "count"), (2, "prove")):
        with figure(f"investable-channel-{name}", W, H):
            draw_all()
    FOCUS = None


if __name__ == "__main__":
    build()
