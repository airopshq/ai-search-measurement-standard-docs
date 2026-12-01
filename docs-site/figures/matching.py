"""Matching: candidates by meaning, verification, and one prompt per message."""
import numpy as np
from splinx import draw as sx

from look import C, INK, arrow, bf, card, check, cross, eyebrow, figure, it, star, t

W = 760


def candidates():
    H = 312
    with figure("match-candidates", W, H):
        rng = np.random.default_rng(7)
        eyebrow("Retrieve", 0, 12)
        it("Panel messages, positioned by embedding similarity", 0, 30, 10.5)
        clusters = [((65, 92), "cooking"), ((335, 210), "hotels"), ((62, 210), "coding"), ((330, 88), "home and garden")]
        for (cx, cy), name in clusters:
            sx.dots(np.c_[rng.normal(cx, 24, 50), rng.normal(cy, 13, 50)], 2, C.grey)
            t(name, cx, cy - 30, 9.5, C.muted, "center")
        px, py = 200, 140
        sx.dots(np.c_[rng.normal(px, 34, 60), rng.normal(py, 24, 60)], 2, C.grey)
        near = np.c_[rng.normal(px, 13, 34), rng.normal(py, 11, 34)]
        near = near[np.hypot(near[:, 0] - px, near[:, 1] - py) < 36]
        sx.circle(px, py, 40, fill=C.paper, stroke=None)
        sx.dots(near, 2.4, C.leaf)
        sx.circle(px, py, 40, fill=None, stroke=C.forest, width=1.2, dash=[4, 3])
        star(px, py, 8)
        t("air travel", px, py - 50, 9.5, C.muted, "center")
        sx.line(px, py + 9, px, 250, stroke=C.muted, width=0.8)
        bf("Tracked prompt", px, 264, 10.5, anchor="center")
        it("Which airlines allow a free carry-on bag?", px, 280, 10, anchor="center")
        bf("Candidates:", 0, 304, 11, C.forest)
        it("the L messages closest to the prompt", 72, 304, 10.5)

        x0 = 410
        card(x0, 6, 350, 300, fill=C.paper, stroke=C.hair)
        eyebrow("Verify", x0 + 16, 28)
        it("Candidates sorted by similarity", x0 + 16, 46, 10.5)
        rows = [
            (0.92, "airlines that don't charge for a carry-on", True, ""),
            (0.90, "which airlines still have free cabin bags", True, ""),
            (0.87, "what about on international flights?", False, "follow-up, no context"),
            (0.85, "budget airlines with free hand luggage", True, ""),
            (0.82, "my bag was lost yesterday, what do I do", False, "different question"),
            (0.79, "free carry-on airlines for a weekend trip", True, ""),
            (0.75, "how much is a checked bag", False, "different question"),
        ]
        for i, (sim, text, ok, why) in enumerate(rows):
            y = 76 + i * 31
            sx.rect(x0 + 16, y - 8, 44 * (sim - 0.6) / 0.35, 8, radius=2, fill=C.leaf if ok else C.grey, stroke=None)
            t(f"{sim:.2f}", x0 + 66, y, 9.5, C.muted)
            t(f"“{text}”", x0 + 94, y, 10, INK if ok else C.muted, maxw=210)
            (check if ok else cross)(x0 + 330, y - 4, 4.2 if ok else 3.6)
            if why:
                t(why, x0 + 94, y + 13, 9, C.accent)
        t("Accepted: asks for the same information as the prompt", x0 + 16, 296, 10, C.forest, weight="medium")


def assign():
    H = 150
    with figure("match-assign", W, H):
        mx, my = 120, 76
        sx.rect(10, my - 30, 220, 60, radius=8, fill=C.paper, stroke=C.forest, width=1.1)
        t("“Which airline has a free carry-on", 24, my - 6, 10.5)
        t("and the most legroom?”", 24, my + 10, 10.5)
        a, b = (420, 28), (420, 124)
        sx.line(230, my, a[0] - 14, a[1], stroke=C.forest, width=1.6)
        sx.line(230, my, b[0] - 14, b[1], stroke=C.grey, width=1.2, dash=[4, 3])
        t("similarity 0.88", 310, 38, 10, C.forest, "center", weight="medium", bg=C.paper)
        t("similarity 0.83", 310, 122, 10, C.muted, "center", bg=C.paper)
        star(*a, 8)
        star(*b, 8)
        bf("Free carry-on", a[0] + 16, a[1] - 2, 11)
        it("verified, higher similarity: assigned", a[0] + 16, a[1] + 14, 10)
        check(a[0] + 118, a[1] - 6, 5)
        bf("Legroom in economy", b[0] + 16, b[1] - 2, 11, C.muted)
        it("verified, lower similarity: not assigned", b[0] + 16, b[1] + 14, 10)


def denominator():
    import anim_counts

    with figure("match-denominator", anim_counts.W, anim_counts.H):
        anim_counts.scene(1.0)


def build():
    candidates()
    assign()
    denominator()


if __name__ == "__main__":
    build()
