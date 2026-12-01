"""The topic-mapping idea at a glance, for the framework overview: buyer signals pass a relevance gate, become
questions inside one topic (category within scope, question areas by funnel stage), and each question becomes a few
tracked prompts that are repeated and frozen for the period."""
import math

import numpy as np
from splinx import draw as sx

from look import C, figure, t

W, H = 760, 400
STAGES = ("Awareness", "Consideration", "Evaluation", "Purchase")
AREAS = ("Baggage", "Loyalty", "Europe", "Families")
FILLED = {(0, 0), (0, 2), (0, 3), (1, 0), (1, 1), (1, 3), (2, 1), (2, 2), (3, 1), (3, 2), (3, 3), (2, 0)}
HOT = (0, 2)
SOURCES = (("Panel queries", "demand"), ("Search keywords", "forest"), ("People also ask", "leaf"))
GATE = 172
TX, TY, TW, TH = 232, 26, 352, 320
GX0, CW, RY0, RH = TX + 72, 68, TY + 166, 38
PX = 606


def stage_fill(i):
    return sx.lerp_color(C.topicstint, C.topics, 0.22 + 0.26 * i)


def chevron(x, y, w, h, notch, first):
    left = [[x, y], [x, y + h]] if first else [[x, y], [x + notch, y + h / 2], [x, y + h]]
    return np.array(left[:1] + [[x + w - notch, y], [x + w, y + h / 2], [x + w - notch, y + h]] + left[1:][::-1])


def bez(p0, p1, p2, p3, n=40):
    out = []
    for i in range(n + 1):
        u = i / n
        a, b, c, d = (1 - u) ** 3, 3 * (1 - u) ** 2 * u, 3 * (1 - u) * u * u, u ** 3
        out.append((a * p0[0] + b * p1[0] + c * p2[0] + d * p3[0], a * p0[1] + b * p1[1] + c * p2[1] + d * p3[1]))
    return out


NODE = (GATE, TY + TH / 2)


def signals():
    rng = np.random.default_rng(3)
    t("Buyer signals", 0, 40, 10, C.topics, weight="semibold")
    for k, (name, col) in enumerate(SOURCES):
        cy = 104 + k * 84
        colour = getattr(C, col)
        for _ in range(18):
            x = 22 + float(np.clip(rng.normal(0, 9), -16, 16))
            y = cy + float(np.clip(rng.normal(0, 7), -13, 13))
            sx.circle(x, y, 2.3, fill=colour, stroke=None)
        t(name, 0, cy + 30, 9.5, C.ink)
        sx.poly(bez((44, cy), (100, cy), (NODE[0] - 70, NODE[1]), (NODE[0] - 42, NODE[1])),
                stroke=sx.lerp_color(C.paper, colour, 0.7), width=1.4, fill=None)


def gate():
    x, y = NODE
    sx.rect(x - 42, y - 15, 84, 30, radius=15, fill=C.topicstint, stroke=C.topics, width=1.2)
    t("relevance", x, y - 1, 9, C.topics, "center", weight="semibold")
    t("check", x, y + 10, 9, C.topics, "center", weight="semibold")
    sx.line(x + 42, y, TX, y, stroke=C.topics, width=1.4)
    sx.circle(TX, y, 3.2, fill=C.topics, stroke=None)
    sx.line(x, y + 15, x, y + 58, stroke=C.accent, width=1.1, dash=[3, 2.5])
    sx.circle(x, y + 64, 4.5, fill=C.grey, stroke=None)
    sx.line(x - 3, y + 61, x + 3, y + 67, stroke=C.accent, width=1.4)
    sx.line(x - 3, y + 67, x + 3, y + 61, stroke=C.accent, width=1.4)
    t("off-topic", x, y + 84, 8.5, C.accent, "center")


def topic():
    sx.rect(TX, TY, TW, TH, radius=12, fill=C.wash, stroke=C.topics, width=1.4)
    t("Topic", TX + 16, TY + 24, 10, C.topics, weight="semibold")
    cx, cy, r = TX + 176, TY + 62, 24
    sx.circle(cx - 14, cy, r, fill=C.topicstint, stroke=C.topics, width=1, opacity=85)
    sx.circle(cx + 14, cy, r, fill=C.paper, stroke=C.topics, width=1, opacity=70)
    lens = []
    for a in range(-55, 56, 5):
        lens.append((cx - 14 + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))))
    for a in range(125, 236, 5):
        lens.append((cx + 14 + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))))
    sx.poly(lens, closed=True, fill=C.topics, stroke=None)
    t("category", cx - 46, cy + 4, 9, C.ink, "right")
    t("scope", cx + 46, cy + 4, 9, C.ink)
    for i, name in enumerate(STAGES):
        x = GX0 + i * CW
        sx.poly(chevron(x, RY0 - 46, CW + (6 if i < 3 else 0), 20, 7, i == 0), closed=True, fill=stage_fill(i),
                stroke=None)
        t(name, x + CW / 2 + (2 if i else -2), RY0 - 32, 8, C.paper if i >= 2 else C.ink, "center", weight="semibold")
    for r_, area in enumerate(AREAS):
        y = RY0 + r_ * RH
        t(area, TX + 16, y + 4, 9.5, C.ink)
        for i in range(4):
            x = GX0 + i * CW + CW / 2
            filled = (r_, i) in FILLED
            sx.rect(x - CW / 2 + 3, y - 13, CW - 6, 26, radius=5, fill=C.paper if filled else C.wash,
                    stroke=None if filled else C.hair, width=0.8, dash=None if filled else [2.5, 2])
            if filled:
                hot = (r_, i) == HOT
                sx.circle(x, y, 6.2 if hot else 4.8, fill=stage_fill(i), stroke=C.accent if hot else None, width=1.6)
    t("empty cells stay visible as gaps", TX + 16, TY + TH - 12, 8.5, C.muted)


def prompts():
    hx = GX0 + HOT[1] * CW + CW / 2
    hy = RY0 + HOT[0] * RH
    ry = RY0 - 19
    qy = 54
    sx.line(hx, hy - 7, hx, ry, stroke=C.accent, width=1, dash=[2, 2])
    sx.line(hx, ry, TX + TW, ry, stroke=C.accent, width=1, dash=[2, 2])
    sx.circle(TX + TW, ry, 3.2, fill=C.topics, stroke=None)
    sx.poly(bez((TX + TW, ry), (TX + TW + 14, ry), (PX - 18, qy + 22), (PX, qy + 22)), stroke=C.accent, width=1,
            fill=None, dash=[2, 2])

    t("One question", PX, 40, 10, C.topics, weight="semibold")
    sx.rect(PX, qy, W - PX, 44, radius=8, fill=C.topicstint, stroke=C.accent, width=1.3)
    t("Which airlines allow", PX + 10, qy + 19, 9.5, C.ink, weight="semibold")
    t("a free carry-on?", PX + 10, qy + 33, 9.5, C.ink, weight="semibold")

    t("becomes tracked prompts", PX, qy + 66, 9, C.muted)
    spine = PX + 8
    rows = (("short", "Free carry-on airlines?", True),
            ("long-tail", "…basic economy to Lisbon?", True),
            ("as a family", "As a family, which…", True),
            ("as a student", "As a student, which…", True),
            ("reworded", "I'm packing, which…", False))
    y0 = qy + 78
    last = y0 + (len(rows) - 1) * 42 + 17
    sx.line(spine, qy + 74, spine, last, stroke=C.hair, width=1.2)
    sx.line(spine, qy + 44, spine, qy + 52, stroke=C.hair, width=1.2)
    for k, (label, text, kept) in enumerate(rows):
        y = y0 + k * 42
        cx0 = PX + 20
        sx.line(spine, y + 17, cx0, y + 17, stroke=C.hair if kept else C.accent, width=1.2, dash=None if kept else [2.5, 2])
        sx.rect(cx0, y, W - cx0, 34, radius=6, fill=C.paper if kept else C.wash, stroke=C.hair if kept else C.accent,
                width=1, dash=None if kept else [3, 2.5])
        t(label, cx0 + 8, y + 13, 8.5, C.topics if kept else C.accent, weight="semibold")
        t(text, cx0 + 8, y + 26, 8.5, C.muted)
        if kept:
            for j in range(4):
                sx.rect(W - 26 + (j % 2) * 7, y + 6 + (j // 2) * 7, 4.5, 4.5, radius=1, fill=stage_fill(2), stroke=None)
        else:
            sx.line(W - 16, y + 9, W - 9, y + 16, stroke=C.accent, width=1.4)
            sx.line(W - 16, y + 16, W - 9, y + 9, stroke=C.accent, width=1.4)
    y = last + 32
    for j in range(4):
        sx.rect(PX + (j % 2) * 7, y - 9 + (j // 2) * 7, 4.5, 4.5, radius=1, fill=stage_fill(2), stroke=None)
    t("each run repeatedly", PX + 18, y + 2, 8.5, C.muted)
    lx = PX
    sx.rect(lx, y + 16, 12, 10, radius=2, fill=C.topics, stroke=None)
    sx.poly([(lx + 2.5 + 3.5 * (1 - math.cos(math.radians(a))), y + 16 - 5 * math.sin(math.radians(a)))
             for a in range(0, 181, 15)], stroke=C.topics, width=1.6, fill=None)
    t("frozen for the period", lx + 18, y + 25, 8.5, C.topics, weight="semibold")


def build():
    with figure("topic-mapping-overview", W, H):
        signals()
        gate()
        topic()
        prompts()


if __name__ == "__main__":
    build()
