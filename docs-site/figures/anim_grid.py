"""Coverage map of the example topic: the 40 buyer questions placed by question area (rows) and funnel stage (columns).
Each dot is one question; empty cells are recorded as gaps rather than filled.

`scene(1)` is also the static figure.
"""
import json
import os
import sys

from splinx import draw as sx

from look import C, EDGE, OUT, padded, set_theme, t

W, H = 760, 336
STAGES = ("Awareness", "Consideration", "Evaluation", "Purchase")
DATA = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "data",
                                   "synthetic-category.json")))
AREAS = list(dict.fromkeys(p["topic"] for p in DATA["prompts"]))
GX0, CWD, RY0, RH = 186, 128, 66, 30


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
    return sx.lerp_color(C.topicstint, C.topics, 0.25 + 0.25 * i)


CELLS = {}
for _p in DATA["prompts"]:
    CELLS.setdefault((AREAS.index(_p["topic"]), STAGES.index(_p["stage"])), []).append(_p["id"])


def scene(u):
    axes = seg(u, 0.00, 0.10)
    fill = seg(u, 0.14, 0.70)
    gaps = seg(u, 0.76, 0.88)
    totals = seg(u, 0.88, 0.96)

    o = 100 * axes
    t("Coverage of the air travel topic", 0, 14, 9.5, fade(C.topics, o), weight="semibold")
    t("40 buyer questions by question area and funnel stage; each dot is one question", 0, 32, 10, fade(C.muted, o))
    for i, name in enumerate(STAGES):
        x = GX0 + i * CWD
        sx.rect(x + 3, RY0 - 26, CWD - 6, 18, radius=4, fill=fade(stage_fill(i), o), stroke=None)
        t(name, x + CWD / 2, RY0 - 13, 9, fade(C.paper if i >= 2 else C.ink, o), "center", weight="semibold")
    order = 0
    n = len(DATA["prompts"])
    for r, area in enumerate(AREAS):
        y = RY0 + r * RH
        t(area, GX0 - 12, y + 19, 10, fade(C.ink, o), "right")
        for i in range(4):
            x = GX0 + i * CWD
            sx.rect(x + 3, y + 3, CWD - 6, RH - 6, radius=5, fill=fade(C.wash, o), stroke=None)
            ids = CELLS.get((r, i), [])
            if not ids and gaps > 0:
                sx.rect(x + 3, y + 3, CWD - 6, RH - 6, radius=5, fill=None, stroke=fade(C.accent, 100 * gaps), width=1,
                        dash=[3, 2.5])
                t("gap", x + CWD / 2, y + 19, 8.5, fade(C.accent, 100 * gaps), "center")
            for k, pid in enumerate(ids):
                g = seg(fill, order / n * 0.8, order / n * 0.8 + 0.2)
                order += 1
                if g <= 0:
                    continue
                cx = x + CWD / 2 + (k - (len(ids) - 1) / 2) * 16
                sx.circle(cx, y + RH / 2, 5.4 * (0.4 + 0.6 * g), fill=fade(stage_fill(i), 100 * g), stroke=None)
    if totals > 0:
        o = 100 * totals
        y = RY0 + len(AREAS) * RH + 18
        for i in range(4):
            count = sum(len(v) for (r, s), v in CELLS.items() if s == i)
            t(f"{count} questions", GX0 + i * CWD + CWD / 2, y, 9, fade(C.muted, o), "center")


def render(dark):
    set_theme(dark)
    name = "grid-animated" + ("-dark" if dark else "")
    sx.Anim(name, W + 2 * EDGE, H + 2 * EDGE, padded(scene, W, H), duration=12, fps=30, loop=False).mp4(
        scale=2, bg=C.paper, workers=4)


if __name__ == "__main__":
    sx.OUT = os.path.join(OUT, "..", "motion")
    for dark in ([True] if "--dark" in sys.argv else [False] if "--light" in sys.argv else [False, True]):
        render(dark)
