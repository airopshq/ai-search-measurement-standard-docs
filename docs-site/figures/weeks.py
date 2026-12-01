"""Months to weeks: daily spreading across a month boundary, and shrinking a noisy curve toward even."""
import numpy as np
from splinx import draw as sx

from look import C, INK, bf, cross, eyebrow, figure, it, math, t

W = 760


def boundary():
    H = 250
    with figure("weeks-boundary", W, H):
        cw, base, unit = 27, 150, 0.045
        days = [("Jan", d, 1000) for d in range(22, 32)] + [("Feb", d, 2000) for d in range(1, 12)]
        eyebrow("Even daily split", 0, 12)
        t("January: 31,000 ÷ 31 days = 1,000 a day", 0, 32, 10.5, C.muted)
        t("February: 56,000 ÷ 28 days = 2,000 a day", 300, 32, 10.5, C.muted)
        for i, (m, d, v) in enumerate(days):
            x = i * cw
            week = i // 7
            fill = C.forest if week == 1 else C.mint
            stroke = None if week == 1 else C.forest
            sx.rect(x + 3, base - v * unit, cw - 6, v * unit, radius=2, fill=fill, stroke=stroke, width=0.7)
            t(str(d), x + cw / 2, base + 14, 9, C.muted, "center")
        bx = 10 * cw
        sx.line(bx, 46, bx, base + 4, stroke=INK, width=1, dash=[3, 2.5])
        t("Jan", bx - 6, 58, 10, INK, "right", weight="semibold")
        t("Feb", bx + 6, 58, 10, INK, weight="semibold")
        totals = [("Jan 22–28", "7,000"), ("Jan 29–Feb 4", "3 × 1,000 + 4 × 2,000 = 11,000"), ("Feb 5–11", "14,000")]
        for wk, (label, total) in enumerate(totals):
            x0, x1 = wk * 7 * cw + 3, (wk + 1) * 7 * cw - 3
            y = base + 26
            col = C.forest if wk == 1 else C.muted
            sx.polyline([[x0, y], [x0, y + 5], [x1, y + 5], [x1, y]], stroke=col, width=1, fill=None)
            t(label, (x0 + x1) / 2, y + 22, 10, col, "center", weight="semibold" if wk == 1 else "regular")
            t(total, (x0 + x1) / 2, y + 38, 10.5 if wk == 1 else 10, INK if wk == 1 else C.muted, "center",
              weight="semibold" if wk == 1 else "regular")
        x0 = 600
        bf("Monthly total ÷ 4", x0, 76, 11.5, C.accent)
        t("31,000 ÷ 4 = 7,750", x0, 102, 10.5, C.muted)
        t("56,000 ÷ 4 = 14,000", x0, 122, 10.5, C.muted)
        cross(x0 + 150, 112, 5)
        it("Neither matches the 11,000", x0, 152, 10)
        it("for this week.", x0, 167, 10)


def shrink():
    H = 220
    with figure("weeks-shrink", W, H):
        rng = np.random.default_rng(4)
        n = 31
        pattern = np.array([1.25 if d % 7 not in (5, 6) else 0.55 for d in range(n)])
        noisy = pattern * rng.uniform(0.6, 1.5, n)
        q = noisy / noisy.sum()
        even = np.full(n, 1 / n)
        lam = 0.5
        a = (1 - lam) * even + lam * q
        eyebrow("Daily allocation shares, one month", 0, 12)
        x0, base, cw, scale = 0, 176, 15.6, 2600
        for d in range(n):
            x = x0 + d * cw
            sx.rect(x + 2, base - a[d] * scale, cw - 4, a[d] * scale, radius=1.5, fill=C.forest, stroke=None)
            sx.circle(x + cw / 2, base - q[d] * scale, 2.6, fill=C.paper, stroke=C.accent, width=1.2)
        sx.line(x0, base - scale / n, x0 + n * cw, base - scale / n, stroke=C.muted, width=1, dash=[4, 3])
        sx.line(x0, base, x0 + n * cw, base, stroke=C.hair, width=1)
        t("day 1", x0, base + 16, 9.5, C.muted)
        t("day 31", x0 + n * cw, base + 16, 9.5, C.muted, "right")
        lx = 510
        sx.line(lx, 52, lx + 22, 52, stroke=C.muted, width=1, dash=[4, 3])
        t("even split, 1/31 a day", lx + 30, 56, 10.5)
        sx.circle(lx + 11, 80, 3, fill=C.paper, stroke=C.accent, width=1.2)
        t("category curve, noisy", lx + 30, 84, 10.5)
        sx.rect(lx + 5, 102, 12, 14, radius=1.5, fill=C.forest, stroke=None)
        t("blend used, λ = 0.5", lx + 30, 113, 10.5, weight="semibold")
        math(r"$\lambda=\frac{N^{\mathrm{eff}}}{N^{\mathrm{eff}}+h}$", lx, 156, 14)
        it("λ rises with the effective count", lx, 184, 10)


def build():
    import anim_seoweeks

    boundary()
    import anim_shrink

    with figure("weeks-shrink", anim_shrink.W, anim_shrink.H):
        anim_shrink.scene(1.0)
    with figure("weeks-search", anim_seoweeks.W, anim_seoweeks.H):
        anim_seoweeks.scene(1.0)


if __name__ == "__main__":
    build()
