"""Collecting buyer signals: evidence from panel queries, SEO keywords and People also ask questions; a relevance check
drops what does not belong to the topic; the rest groups into question areas by meaning; inside one area, records that
ask the same thing become one brand-neutral buyer question that cites them.

`scene(1)` is also the static figure.
"""
import os
import sys

import numpy as np
from splinx import draw as sx

from look import C, EDGE, OUT, padded, set_theme, t

W, H = 760, 330
SOURCES = (("Panel queries", "panel"), ("SEO keywords", "seo"), ("People also ask", "paa"))
AREAS = (((86, 112), "Baggage"), ((250, 100), "Loyalty programs"), ((96, 256), "Family travel"),
         ((252, 250), "Flights to Europe"), ((172, 180), "Delays"))
FOCUS = 0
PER = 14
OFF_TOPIC = (("travel insurance", 320, 58), ("hotel deals", 28, 306), ("car rental", 330, 306))
X0, CW = 386, 374
RECORDS = (("panel", "do airlines charge for carry on bags"), ("seo", "free carry on airlines · 9.9k searches a month"),
           ("paa", "Which airlines let you bring a carry-on for free?"), ("panel", "cheapest airline with free hand luggage"))
QUESTION = "Which airlines allow a free carry-on bag?"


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


def source_colour(kind):
    return {"panel": C.demand, "seo": C.forest, "paa": C.leaf}[kind]


rng = np.random.default_rng(5)
START = np.c_[rng.uniform(16, 344, PER * 5), rng.uniform(52, 312, PER * 5)]
END = np.vstack([np.c_[rng.normal(cx, 20, PER), rng.normal(cy, 12, PER)] for (cx, cy), _ in AREAS])
KIND = rng.choice(["panel", "seo", "paa"], PER * 5)


def scene(u):
    appear = seg(u, 0.00, 0.14)
    relevance = seg(u, 0.18, 0.32)
    group = seg(u, 0.36, 0.58)
    zoom = seg(u, 0.62, 0.74)
    write = seg(u, 0.80, 0.94)

    o = 100 * appear
    t("Buyer signals, positioned by meaning", 0, 14, 9.5, fade(C.topics, o), weight="semibold")
    lx = 0
    for name, kind in SOURCES:
        sx.circle(lx + 4, 31, 3.2, fill=fade(source_colour(kind), o), stroke=None)
        lx += 12 + t(name, lx + 12, 35, 9.5, fade(C.ink, o)) + 18

    for i, (s0, s1, kind) in enumerate(zip(START, END, KIND)):
        a = seg(appear, i / len(START) * 0.6, i / len(START) * 0.6 + 0.4)
        if a <= 0:
            continue
        x, y = lerp(s0[0], s1[0], group), lerp(s0[1], s1[1], group)
        hot = i // PER == FOCUS
        dim = 1 - 0.55 * zoom * (not hot)
        sx.circle(x, y, 2.4, fill=fade(source_colour(kind), 100 * a * dim), stroke=None)
    for name, x, y in OFF_TOPIC:
        a = 100 * appear * (1 - seg(relevance, 0.5, 1))
        if a <= 0:
            continue
        sx.circle(x, y, 2.6, fill=fade(C.grey, a), stroke=None)
        if relevance > 0:
            g = 100 * seg(relevance, 0, 0.4) * (1 - seg(relevance, 0.6, 1))
            right = x > 200
            t(name, x - 8 if right else x + 8, y + 4, 8.5, fade(C.accent, g), "right" if right else "left")
            sx.line(x - 3, y - 3, x + 3, y + 3, stroke=fade(C.accent, g), width=1.2)
            sx.line(x - 3, y + 3, x + 3, y - 3, stroke=fade(C.accent, g), width=1.2)

    if group > 0.5:
        o = 100 * seg(group, 0.5, 1)
        for k, ((cx, cy), name) in enumerate(AREAS):
            hot = k == FOCUS and zoom > 0
            t(name, cx, cy - 30, 9.5, fade(C.topics if hot else C.muted, o), "center",
              weight="semibold" if hot else "regular", bg=C.paper)
    if zoom > 0:
        cx, cy = AREAS[FOCUS][0]
        sx.circle(cx, cy, 40 * zoom, fill=None, stroke=C.topics, width=1.2, dash=[4, 3])
        link = seg(zoom, 0.5, 1)
        if link > 0:
            sx.line(cx + 40, cy - 6, lerp(cx + 40, X0 - 4, link), lerp(cy - 6, 60, link), stroke=C.topics, width=1.1)

    if zoom <= 0:
        return
    o = 100 * zoom
    sx.rect(X0, 22, CW, 300, radius=10, fill=fade(C.paper, o), stroke=fade(C.hair, o), width=1)
    t("Baggage: records that ask the same thing", X0 + 16, 46, 9.5, fade(C.topics, o), weight="semibold")
    for i, (kind, text) in enumerate(RECORDS):
        r = seg(zoom, 0.3 + i * 0.12, 0.6 + i * 0.12)
        y = 80 + i * 36
        sx.rect(X0 + 16, y - 15, CW - 32, 26, radius=6, fill=fade(C.wash, 100 * r), stroke=None)
        sx.circle(X0 + 29, y - 2, 3.2, fill=fade(source_colour(kind), 100 * r), stroke=None)
        t(text, X0 + 40, y + 2, 9.5, fade(C.ink, 100 * r), maxw=CW - 70)
    if write > 0:
        o = 100 * write
        y = 232
        sx.line(X0 + CW / 2, 80 + 3 * 36 + 13, X0 + CW / 2, y - 6, stroke=fade(C.topics, o), width=1.1)
        sx.poly([(X0 + CW / 2 - 4, y - 11), (X0 + CW / 2, y - 4), (X0 + CW / 2 + 4, y - 11)], fill=fade(C.topics, o),
                stroke=None)
        sx.rect(X0 + 16, y, CW - 32, 76, radius=8, fill=fade(C.topicstint, o), stroke=fade(C.topics, o), width=1.2)
        t("Buyer question", X0 + 30, y + 20, 9, fade(C.topics, o), weight="semibold")
        t(QUESTION, X0 + 30, y + 43, 12, fade(C.ink, o), weight="semibold")
        t("area: Baggage  ·  stage: Evaluation  ·  cites 4 records", X0 + 30, y + 62, 9, fade(C.muted, o))


def render(dark):
    set_theme(dark)
    name = "clusters-animated" + ("-dark" if dark else "")
    sx.Anim(name, W + 2 * EDGE, H + 2 * EDGE, padded(scene, W, H), duration=14, fps=30, loop=False).mp4(
        scale=2, bg=C.paper, workers=4)


if __name__ == "__main__":
    sx.OUT = os.path.join(OUT, "..", "motion")
    for dark in ([True] if "--dark" in sys.argv else [False] if "--light" in sys.argv else [False, True]):
        render(dark)
