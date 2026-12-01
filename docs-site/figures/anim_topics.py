"""A topic is a category within an explicit scope. Inside it, buyer questions sit in question areas, and each question
carries one of four fixed funnel stages, so one topic covers the whole buyer journey.

`scene(1)` is also the static figure.
"""
import os
import sys

import numpy as np
from splinx import draw as sx

from look import C, EDGE, OUT, padded, set_theme, t

W, H = 760, 320
STAGES = ("Awareness", "Consideration", "Evaluation", "Purchase")
TX, TY, TW, TH = 196, 22, 564, 290
AX = TX + 16
GX0, GW, GG = TX + 116, 100, 8
BAR_Y = TY + 44
ROW_Y = (TY + 96, TY + 150, TY + 204, TY + 258)
AREAS = (
    ("Baggage", {0: ("Why do airlines", "charge for bags?"), 2: ("Which airlines allow", "a free carry-on?"),
                 3: ("How much is a", "checked bag?")}),
    ("Loyalty programs", {0: ("How do airline", "miles work?"), 1: ("Which loyalty", "program is best?"),
                          3: ("How do I book a", "flight with miles?")}),
    ("Flights to Europe", {1: ("Who flies nonstop", "to Lisbon?"), 2: ("Best airline to", "Europe from the US?")}),
    ("Family travel", {2: ("Which airlines are", "best for kids?"), 3: ("Can I bring a car", "seat on board?")}),
)


def seg(u, a, b):
    if u <= a:
        return 0.0
    if u >= b:
        return 1.0
    v = (u - a) / (b - a)
    return v * v * (3 - 2 * v)


def mix(a, b, v):
    return a if v <= 0 else b if v >= 1 else sx.lerp_color(a, b, v)


def fade(colour, opacity):
    return mix(C.paper, colour, opacity / 100)


def stage_fill(i):
    return sx.lerp_color(C.topicstint, C.topics, 0.2 + 0.26 * i)


def col_x(i):
    return GX0 + i * (GW + GG)


def chevron(x, y, w, h, notch, first):
    left = [[x, y], [x, y + h]] if first else [[x, y], [x + notch, y + h / 2], [x, y + h]]
    return np.array(left[:1] + [[x + w - notch, y], [x + w, y + h / 2], [x + w - notch, y + h]] + left[1:][::-1])


def scene(u):
    cat = seg(u, 0.00, 0.12)
    scope = seg(u, 0.14, 0.28)
    topic = seg(u, 0.30, 0.42)
    areas = seg(u, 0.46, 0.70)
    stages = seg(u, 0.74, 0.94)

    o = 100 * cat
    sx.rect(0, 40, 166, 96, radius=10, fill=fade(C.topicstint, o), stroke=fade(C.topics, o), width=1.2)
    t("Category", 14, 62, 9.5, fade(C.topics, o), weight="semibold")
    t("Air travel", 14, 88, 15, fade(C.ink, o), weight="semibold")
    t("no brand names", 14, 108, 9.5, fade(C.muted, o))
    t("not one airline's product", 14, 122, 9.5, fade(C.muted, o))

    o = 100 * scope
    sx.rect(0, 152, 166, 120, radius=10, fill=fade(C.paper, o), stroke=fade(C.topics, o), width=1.2)
    t("Scope", 14, 174, 9.5, fade(C.topics, o), weight="semibold")
    for k, line in enumerate(("United States", "English", "ChatGPT")):
        t(line, 14, 198 + k * 17, 11, fade(C.ink, o))
    t("excluded: other markets", 14, 258, 9.5, fade(C.muted, o))
    sx.tex(r"$\times$", 83, 144, 13, color=fade(C.ink, 100 * min(cat, scope)), anchor="center", valign="middle")

    if topic <= 0:
        return
    o = 100 * topic
    sx.line(170, 156, TX - 4, 156, stroke=fade(C.topics, o), width=1.3)
    sx.poly([(TX - 10, 151), (TX - 3, 156), (TX - 10, 161)], fill=fade(C.topics, o), stroke=None)
    sx.rect(TX, TY, TW, TH, radius=12, fill=fade(C.wash, o), stroke=fade(C.topics, o), width=1.4)
    t("Topic", AX, TY + 20, 9.5, fade(C.topics, o), weight="semibold")
    t("air travel  ×  United States, English, ChatGPT", AX + 40, TY + 20, 10.5, fade(C.ink, o))

    for i, name in enumerate(STAGES):
        x = col_x(i)
        g = seg(stages, i * 0.18, 0.46 + i * 0.18)
        fill = mix(fade(C.hair, o), stage_fill(i), g)
        sx.poly(chevron(x, BAR_Y, GW + (GG if i < 3 else 0), 22, 8, i == 0), closed=True, fill=fill, stroke=None)
        t(name, x + GW / 2 + (2 if i else -2), BAR_Y + 15, 9, mix(fade(C.muted, o), C.paper if i >= 2 else C.ink, g),
          "center", weight="semibold" if g > 0.5 else "regular")
    t("funnel stage", AX, BAR_Y + 15, 9, fade(C.muted, o))

    for r, (area, cells) in enumerate(AREAS):
        a = seg(areas, r * 0.18, 0.46 + r * 0.18)
        if a <= 0:
            continue
        y = ROW_Y[r]
        t(area, AX, y + 4, 10.5, fade(C.ink, 100 * a), weight="semibold")
        sx.line(AX, y + 26, TX + TW - 16, y + 26, stroke=fade(C.hair, 100 * a), width=0.6)
        for i, lines in cells.items():
            x = col_x(i)
            g = seg(stages, i * 0.18, 0.46 + i * 0.18)
            edge = mix(C.hair, stage_fill(i), g)
            sx.rect(x, y - 15, GW, 36, radius=6, fill=fade(C.paper, 100 * a), stroke=fade(edge, 100 * a), width=1)
            sx.rect(x, y - 15, 3, 36, radius=1.5, fill=fade(mix(C.grey, stage_fill(i), g), 100 * a), stroke=None)
            for k, line in enumerate(lines):
                t(line, x + 10, y + k * 13, 8.5, fade(C.ink, 100 * a))


def render(dark):
    set_theme(dark)
    name = "topics-animated" + ("-dark" if dark else "")
    sx.Anim(name, W + 2 * EDGE, H + 2 * EDGE, padded(scene, W, H), duration=13, fps=30, loop=False).mp4(
        scale=2, bg=C.paper, workers=4)


if __name__ == "__main__":
    sx.OUT = os.path.join(OUT, "..", "motion")
    for dark in ([True] if "--dark" in sys.argv else [False] if "--light" in sys.argv else [False, True]):
        render(dark)
