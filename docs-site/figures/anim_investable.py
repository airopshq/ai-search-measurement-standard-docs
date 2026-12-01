"""The investable-channel figure built step by step for a 16:9 slide: topics condense out of the question space,
answers earn the brand its place, people become counted impressions, and AI search joins the marketing mix model."""
import os
import sys

from splinx import draw as sx

import investable_channel as ic
from look import C, EDGE, OUT, padded, set_theme

W, H = 1040, 585
TIMELINE = (("topic", 0.02, 0.15), ("docs", 0.15, 0.19), ("answers", 0.19, 0.27), ("share", 0.26, 0.33),
            ("joint1", 0.33, 0.36), ("people", 0.36, 0.43), ("seen", 0.42, 0.46), ("bars", 0.46, 0.52), ("joint2", 0.52, 0.55),
            ("inputs", 0.55, 0.60), ("model", 0.60, 0.63), ("flow", 0.63, 0.73), ("revenue", 0.73, 0.83),
            ("ai", 0.83, 0.89), ("focus", 0.88, 0.93), ("roi", 0.89, 0.98))


def scene(u):
    for key, a, b in TIMELINE:
        ic.P[key] = ic.seg(u, a, b)
    with sx.view(center=(ic.W / 2, ic.H / 2), zoom=1):
        ic.draw_all()


def render(dark):
    set_theme(dark)
    name = "investable-channel-animated" + ("-dark" if dark else "")
    sx.Anim(name, W + 2 * EDGE, H + 2 * EDGE, scene, duration=22, fps=30, loop=False).mp4(scale=4, bg=C.paper,
                                                                                         workers=6)


def render_docs(dark, seconds=10.0, hold=1.2):
    total = seconds + hold

    def scene(u):
        v = min(1.0, u * total / seconds)
        for key, a, b in TIMELINE:
            ic.P[key] = ic.seg(v, a, b)
        ic.P["focus"] = 0.0
        ic.draw_all()

    set_theme(dark)
    name = "investable-channel-docs-animated" + ("-dark" if dark else "")
    sx.Anim(name, ic.W + 2 * EDGE, ic.H + 2 * EDGE, padded(scene, ic.W, ic.H), duration=total, fps=30,
            loop=False).mp4(scale=2, bg=C.paper, workers=4)


if __name__ == "__main__":
    if "--docs" in sys.argv:
        sx.OUT = os.path.join(OUT, "..", "motion")
        for dark in (False, True):
            render_docs(dark)
        sys.exit()
    sx.OUT = os.path.join(OUT, "..", "motion")
    for dark in ([False, True] if "--both" in sys.argv else [True] if "--dark" in sys.argv else [False]):
        render(dark)
