"""Topic mapping: topics by stage, dimensions, clustering, the prompt grid, slots and filters, and the audit."""
import numpy as np
from splinx import draw as sx

from look import C, INK, arrow, bf, card, check, cross, eyebrow, figure, it, math, t

W = 760
STAGES = ("Awareness", "Consideration", "Evaluation", "Purchase")
BQ = ("Which airline is best for long-haul comfort?", "Which airline has the best loyalty program?",
      "Which airline is most reliable on time?", "Which airline has the best value fares?",
      "Which airline handles disruptions best?", "Which airline is best for flying with a pet?")
AUD = ("Families", "Business", "Students", "Retirees")
CTX = ("International", "Short notice", "Overnight")
EXCLUDED = {(5, 1, 0), (5, 1, 1), (5, 1, 2), (5, 2, 0), (5, 2, 2), (1, 2, 1), (3, 1, 2), (4, 3, 1)}


def cells():
    included = [(b, a, c) for b in range(6) for a in range(4) for c in range(3) if (b, a, c) not in EXCLUDED]
    competitor = set(included[:22])
    return included, competitor


def structure():
    import anim_topics

    with figure("topic-structure", anim_topics.W, anim_topics.H):
        anim_topics.scene(1.0)


def dimensions():
    H = 250
    groups = (
        ("Audiences", "real groups of buyers, at most 6",
         ("Families with young children", "People who travel for work", "Students", "Retirees", "Travelers with disabilities",
          "Pet owners"),
         (("Existing loyalty members", "depends on the brand"), ("Budget-conscious travelers", "a preference, not a group"))),
        ("Contexts", "situations that change the shortlist, at most 6",
         ("Flying internationally", "Booking at short notice", "Flying overnight", "Connecting flights",
          "Traveling with lots of luggage", "Tight budget"),
         (("Prefers an aisle seat", "doesn't change which airlines fit"),)),
    )
    with figure("topic-dimensions", W, H):
        for gi, (title, sub, kept, rejected) in enumerate(groups):
            x0 = gi * 390
            eyebrow(title, x0, 12, C.topics)
            it(sub, x0, 30, 10)
            x, y = x0, 44
            for k in kept:
                w = sx.textw(k, 10.5, font="Inter") + 20
                if x + w > x0 + 370:
                    x, y = x0, y + 30
                sx.rect(x, y, w, 22, radius=11, fill=C.mint, stroke=C.forest, width=0.8)
                t(k, x + w / 2, y + 15, 10.5, INK, "center")
                x += w + 8
            y += 46
            t("Rejected", x0, y, 9.5, C.accent, weight="semibold")
            for j, (k, why) in enumerate(rejected):
                yy = y + 14 + j * 34
                w = sx.textw(k, 10.5, font="Inter") + 20
                sx.rect(x0, yy, w, 22, radius=11, fill=C.paper, stroke=C.accent, width=0.8, dash=[3, 2])
                t(k, x0 + w / 2, yy + 15, 10.5, C.muted, "center")
                it(why, x0 + w + 10, yy + 15, 10, C.accent)
        t("A value is kept only if it plausibly changes which airlines an answer recommends.", 0, 242, 10.5, C.topics,
          weight="medium")


def clusters():
    import anim_clusters

    with figure("topic-clusters", anim_clusters.W, anim_clusters.H):
        anim_clusters.scene(1.0)


def grid():
    import anim_grid

    with figure("topic-grid", anim_grid.W, anim_grid.H):
        anim_grid.scene(1.0)


def slots():
    import anim_filters

    with figure("topic-slots", anim_filters.W, anim_filters.H):
        anim_filters.scene(1.0)


def audit():
    H = 352
    rng = np.random.default_rng(5)
    demand = np.sort(rng.lognormal(11.2, 0.9, 25))[::-1].round(-2)
    uncovered = {9, 14, 17, 19, 21, 22, 24}
    cov = np.array([0 if i in uncovered else 1 for i in range(25)])
    qcov = 100 * cov.mean()
    dcov = 100 * (demand * cov).sum() / demand.sum()
    with figure("topic-audit", W, H):
        eyebrow("Topic audit against 25 reference questions", 0, 12, C.topics)
        it("Each bar is one reference question; its length is the question's estimated demand.", 0, 30, 10.5)
        x0, y0, bh, gap = 0, 46, 8, 2.8
        mx = demand.max()
        for i, v in enumerate(demand):
            y = y0 + i * (bh + gap)
            w = v / mx * 420
            if cov[i]:
                sx.rect(x0, y, w, bh, radius=2, fill=C.leaf, stroke=None)
            else:
                sx.rect(x0, y, w, bh, radius=2, fill=C.wash, stroke=C.accent, width=0.9)
        ly = y0 + 25 * (bh + gap) + 10
        sx.rect(0, ly, 12, 12, radius=2, fill=C.leaf, stroke=None)
        t("covered by the tracked prompts", 18, ly + 10, 10)
        sx.rect(220, ly, 12, 12, radius=2, fill=C.wash, stroke=C.accent, width=0.9)
        t("not covered", 238, ly + 10, 10)
        rx = 470
        card(rx, 46, 290, 120, fill=C.paper, stroke=C.hair, radius=10)
        eyebrow("Question coverage", rx + 16, 70, C.topics)
        t(f"{qcov:.0f}", rx + 16, 112, 30, C.topics, weight="semibold")
        t("18 of 25 questions", rx + 80, 104, 10.5, C.muted)
        math(r"$100\times\frac{\sum C_A(q)}{|Q_R|}$", rx + 80, 132, 11)
        card(rx, 178, 290, 120, fill=C.mint, stroke=C.topics, width=1.2, radius=10)
        eyebrow("Demand coverage", rx + 16, 202, C.topics)
        t(f"{dcov:.0f}", rx + 16, 244, 30, C.topics, weight="semibold")
        t("missing questions are mostly rare", rx + 80, 236, 10.5, C.muted)
        math(r"$100\times\frac{\sum V_q\,C_A(q)}{\sum V_q}$", rx + 80, 266, 11)
    return round(qcov), round(dcov)


def build():
    structure()
    clusters()
    grid()
    slots()
    cosine()


if __name__ == "__main__":
    build()


def cosine():
    import anim_cosine

    with figure("topic-cosine", anim_cosine.W, anim_cosine.H):
        anim_cosine.scene(1.0)
