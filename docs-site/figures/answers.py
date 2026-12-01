"""Brand answers: six states, the score and its smoothing, and multiplying before adding."""
from splinx import draw as sx

from look import C, INK, arrow, bf, card, cross, eyebrow, figure, it, math, t

W = 760
STATE = {
    "R": (C.forest, C.paper, None, "Recommendation", "1"),
    "P": (C.leaf, C.paper, None, "Positive mention", "0.25"),
    "N": (C.mint, INK, C.forest, "Neutral mention", "0.10"),
    "D": (C.paper, C.accent, C.accent, "Negative mention", "0"),
    "X": (C.paper, C.muted, C.grey, "Unknown sentiment", "0"),
    "O": (C.wash, C.muted, C.hair, "Absent", "0"),
}


def chip(s, x, y, size=22):
    fill, colour, stroke, *_ = STATE[s]
    sx.rect(x, y, size, size, radius=5, fill=fill, stroke=stroke, width=1 if stroke else 0)
    t(s, x + size / 2, y + size / 2 + 4, 11, colour, "center", weight="semibold")


def outcome(s, count, x, y, w=150):
    _, _, _, name, credit = STATE[s]
    card(x, y - 17, w, 34, fill=C.paper, stroke=C.hair, radius=8)
    chip(s, x + 7, y - 11)
    t(name, x + 36, y - 1, 10.5, INK, weight="medium")
    t(f"{count} of 20 · credit {credit}", x + 36, y + 12, 9.5, C.muted)


def question(text, x, y, w=176):
    sx.rect(x, y - 16, w, 32, radius=16, fill=C.mint, stroke=C.forest, width=1)
    t(text, x + w / 2, y + 4, 11, INK, "center", weight="medium")


def states():
    H = 270
    with figure("answer-states", W, H):
        eyebrow("Answer states", 0, 12)
        for k in range(3):
            sx.rect(4 + k * 6, 40 + k * 6, 70, 54, radius=6, fill=C.paper, stroke=C.hair, width=1)
        for j, w in enumerate((44, 34, 40, 26)):
            sx.line(22, 64 + j * 8, 22 + w, 64 + j * 8, stroke=C.grey, width=1.8)
        t("20 answers", 46, 124, 10.5, INK, "center", weight="medium")
        qx = 140
        rows = (60, 140, 220)
        arrow((92, 66), (qx - 4, rows[0]), C.muted, 1, 5)
        question("Recommends the brand?", qx, rows[0])
        question("Mentions the brand?", qx, rows[1])
        question("What sentiment?", qx, rows[2])
        for y0, y1 in ((rows[0], rows[1]), (rows[1], rows[2])):
            arrow((qx + 88, y0 + 17), (qx + 88, y1 - 19), C.muted, 1, 5)
        t("no", qx + 96, rows[0] + 44, 10, C.muted)
        t("yes", qx + 96, rows[1] + 44, 10, C.forest, weight="semibold")
        ox = 372
        arrow((qx + 180, rows[0]), (ox - 4, rows[0]), C.forest, 1.2, 5)
        t("yes", qx + 196, rows[0] - 6, 10, C.forest, weight="semibold")
        outcome("R", 6, ox, rows[0])
        arrow((qx + 180, rows[1]), (ox - 4, rows[1]), C.muted, 1, 5)
        t("no", qx + 196, rows[1] - 6, 10, C.muted)
        outcome("O", 7, ox, rows[1])
        arrow((qx + 180, rows[2]), (ox - 4, rows[2]), C.muted, 1, 5)
        for i, (s, n) in enumerate((("P", 4), ("N", 2), ("D", 1), ("X", 0))):
            x = ox + i * 97
            chip(s, x, rows[2] - 11)
            t(STATE[s][3].split()[0], x + 28, rows[2] - 1, 10.5, INK, weight="medium")
            t(f"{n} · credit {STATE[s][4]}", x + 28, rows[2] + 12, 9.5, C.muted)
        it("Recommendation is checked first, so each answer has exactly one state.", 0, 262, 10.5)


def tiles(x, y, states, size=20, gap=4, per_row=10, ghost=False):
    for i, s in enumerate(states):
        fill, _, stroke, *_ = STATE[s]
        tx, ty = x + (i % per_row) * (size + gap), y + (i // per_row) * (size + gap)
        sx.rect(tx, ty, size, size, radius=4, fill=fill, stroke=stroke if not ghost else C.forest,
                width=1 if (stroke or ghost) else 0, dash=[2.5, 2] if ghost else None, opacity=45 if ghost else 100)


def score():
    H = 290
    answers = ["R"] * 6 + ["P"] * 4 + ["N"] * 2 + ["D"] + ["O"] * 7
    with figure("answer-score", W, H):
        eyebrow("Score", 0, 12)
        it("20 answers this month", 0, 32, 10.5)
        tiles(0, 44, answers)
        math(r"$C=\frac{6\times1\;+\;4\times0.25\;+\;2\times0.10}{20}$", 0, 128, 15)
        t("=", 250, 124, 18, C.forest)
        t("0.36", 270, 126, 24, C.forest, weight="semibold")
        legend = (("R", "1"), ("P", "0.25"), ("N", "0.10"), ("O", "0"))
        for i, (s, credit) in enumerate(legend):
            x = i * 84
            chip(s, x, 156, 18)
            t(f"credit {credit}", x + 24, 169, 10, C.muted)
        it("Negative, unknown and absent answers all earn 0.", 0, 200, 10)

        x0 = 392
        sx.line(x0 - 20, 6, x0 - 20, 280, stroke=C.hair, width=1)
        eyebrow("Smooth", x0, 12)
        it("τ = 10 pseudo-answers drawn from the prompt's other periods", x0, 32, 10.5)
        tiles(x0, 44, answers, size=14, gap=3.5)
        prior = ["R"] * 2 + ["P"] * 2 + ["N"] + ["O"] * 5
        tiles(x0, 44 + 2 * 17.5 + 6, prior, size=14, gap=3.5, ghost=True)
        t("20 real", x0 + 180, 66, 10, INK)
        t("10 from the prior", x0 + 180, 98, 10, C.muted)
        math(r"$\widetilde\theta_R=\frac{6+10\times0.20}{20+10}=0.267$", x0, 146, 14)
        ny, X0, X1 = 206, x0 + 14, x0 + 346
        X = lambda v: X0 + (v - 0.15) / 0.2 * (X1 - X0)
        sx.line(X0, ny, X1, ny, stroke=C.hair, width=1.5)
        for v in (0.15, 0.20, 0.25, 0.30, 0.35):
            sx.line(X(v), ny - 3, X(v), ny + 3, stroke=C.hair, width=1)
            t(f"{v:.2f}", X(v), ny + 18, 9, C.muted, "center")
        sx.circle(X(0.20), ny, 6, fill=C.grey, stroke=None)
        sx.circle(X(0.30), ny, 6, fill=C.paper, stroke=C.forest, width=1.6)
        arrow((X(0.30) - 9, ny), (X(0.267) + 9, ny), C.forest, 1.4, 5)
        sx.circle(X(0.267), ny, 6.5, fill=C.forest, stroke=None)
        t("prior 0.20", X(0.20), ny - 14, 10, C.muted, "center")
        t("this month 0.30", X(0.30) + 4, ny - 14, 10, C.muted)
        t("smoothed 0.267", X(0.267), ny + 38, 10.5, C.forest, "center", weight="semibold")
        it("Weight on the prior: τ / (n + τ) = 10 / 30.", x0, 274, 10)


def aggregate():
    H = 260
    with figure("aggregate-order", W, H):
        k, base = 0.026, 214
        hs = 170
        eyebrow("Per prompt, then summed", 0, 12)
        it("width = demand, height = score, area = impressions", 0, 32, 10.5)
        ax, aw, ah = 0, 10000 * k, 0.36 * hs
        sx.rect(ax, base - ah, aw, ah, radius=2, fill=C.forest, stroke=None, opacity=85)
        t("10,000 × 0.36 = 3,600", ax + aw / 2, base - ah / 2 + 4, 11, C.paper, "center", weight="semibold")
        bx, bw, bh = aw + 10, 1000 * k, 0.80 * hs
        sx.rect(bx, base - bh, bw, bh, radius=2, fill=C.leaf, stroke=None)
        t("1,000 × 0.80", bx + bw + 6, base - bh + 12, 10.5, INK)
        t("= 800", bx + bw + 6, base - bh + 27, 10.5, INK)
        sx.line(0, base, 360, base, stroke=C.hair, width=1)
        bf("3,600 + 800 = 4,400", 0, base + 30, 13, C.forest)

        x0 = 410
        sx.line(x0 - 24, 6, x0 - 24, 250, stroke=C.hair, width=1)
        eyebrow("Average score × total demand", x0, 12, C.accent)
        it("mean of 0.36 and 0.80, applied to all 11,000", x0, 32, 10.5)
        cw, chh = 11000 * k, 0.58 * hs
        sx.rect(x0, base - chh, cw, chh, radius=2, fill=C.accent, stroke=C.accent, width=1.2, dash=[4, 3], opacity=14)
        sx.rect(x0, base - ah, aw, ah, radius=2, fill=None, stroke=C.forest, width=1, dash=[2, 2])
        t("0.58 × 11,000 = 6,380", x0 + cw / 2, base - chh + 22, 11, C.accent, "center", weight="semibold")
        sx.line(x0, base, x0 + 330, base, stroke=C.hair, width=1)
        t("6,380", x0, base + 30, 13, C.accent, weight="semibold")
        cross(x0 + 54, base + 25, 5)
        it("45% above 4,400", x0 + 70, base + 30, 10.5, C.accent)


def build():
    import anim_frame
    import anim_states

    with figure("answer-frame", anim_frame.W, anim_frame.H):
        anim_frame.scene(1.0)
    with figure("answer-states", anim_states.W, anim_states.H):
        anim_states.scene(1.0)
    score()
    aggregate()


if __name__ == "__main__":
    build()
