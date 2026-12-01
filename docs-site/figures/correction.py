"""Matching correction: review samples from both sides of the verifier."""
from splinx import draw as sx

from look import C, INK, arrow, bf, card, eyebrow, figure, it, math, t

W, H = 760, 262


def grid(x, y, hits, hit_fill, hit_stroke, miss_fill, miss_stroke, step=12.5, r=4.4):
    for i in range(100):
        cx, cy = x + (i % 10) * step + r, y + (i // 10) * step + r
        hit = i < hits
        sx.circle(cx, cy, r, fill=hit_fill if hit else miss_fill, stroke=hit_stroke if hit else miss_stroke, width=1)


def side(x, title, total, hits, hit_label, miss_label, rate, result, hit_fill, miss_fill, miss_stroke):
    eyebrow(title, x, 12)
    bf(total, x, 34, 13)
    it("review a sample of 100", x, 52, 10.5)
    grid(x, 66, hits, hit_fill, None, miss_fill, miss_stroke)
    tx = x + 140
    sx.circle(tx + 5, 76, 4.4, fill=hit_fill, stroke=None)
    t(hit_label, tx + 15, 80, 10.5)
    sx.circle(tx + 5, 96, 4.4, fill=miss_fill, stroke=miss_stroke, width=1)
    t(miss_label, tx + 15, 100, 10.5, C.muted)
    t(rate, tx, 134, 10.5, C.forest, weight="semibold")
    t(result, tx, 154, 10.5, INK)


def build():
    import anim_pr
    import anim_review

    with figure("correction-review", anim_review.W, anim_review.H):
        anim_review.scene(1.0)
    with figure("correction-pr", anim_pr.W, anim_pr.H):
        anim_pr.scene(1.0)


if __name__ == "__main__":
    build()
