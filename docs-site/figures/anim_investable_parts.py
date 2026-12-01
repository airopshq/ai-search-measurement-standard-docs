"""Each framework page's part of the investable-channel figure, animated on its own while the rest stays greyed."""
import os
import sys

from splinx import draw as sx

import investable_channel as ic
from look import C, EDGE, OUT, padded, set_theme

HOLD = 1.5
PARTS = {
    "earn": (0, 6.0, (("topic", 0.0, 0.35), ("docs", 0.3, 0.45), ("answers", 0.45, 0.75), ("share", 0.7, 1.0))),
    "volume": ("volume", 3.0, (("people", 0.0, 1.0),)),
    "count": (1, 6.0, (("people", 0.0, 0.35), ("seen", 0.38, 0.58), ("bars", 0.6, 1.0))),
    "prove": (2, 7.0, (("inputs", 0.0, 0.15), ("model", 0.12, 0.25), ("flow", 0.25, 0.5), ("revenue", 0.5, 0.75),
                       ("ai", 0.7, 0.85), ("roi", 0.8, 1.0))),
}


def render(part, dark):
    focus, seconds, timeline = PARTS[part]
    total = seconds + HOLD

    def scene(u):
        ic.FOCUS = focus
        for key in ic.P:
            ic.P[key] = 1.0
        ic.P["focus"] = 0.0
        v = min(1.0, u * total / seconds)
        for key, a, b in timeline:
            ic.P[key] = ic.seg(v, a, b)
        ic.draw_all()

    set_theme(dark)
    name = f"investable-{part}-animated" + ("-dark" if dark else "")
    sx.Anim(name, ic.W + 2 * EDGE, ic.H + 2 * EDGE, padded(scene, ic.W, ic.H), duration=total, fps=30,
            loop=False).mp4(scale=2, bg=C.paper, workers=4)


if __name__ == "__main__":
    sx.OUT = os.path.join(OUT, "..", "motion")
    parts = [a for a in sys.argv[1:] if a in PARTS] or list(PARTS)
    for part in parts:
        for dark in (False, True):
            render(part, dark)
