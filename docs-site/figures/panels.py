"""Combining panels: the two panels' age mix against the target, and the animated figures' still frames."""
from splinx import draw as sx

from look import C, figure, t

W = 760
BANDS = ("18–44", "45+")
ROWS = (("Panel A", "panela", (800, 200), (96, 8)), ("Panel B", "panelb", (200, 800), (12, 80)),
        ("Target", "ink", (0.6, 0.4), None))
BX, BW = 96, 500


def mix_figure():
    H = 190
    with figure("panel-mix", W, H):
        t("Share of eligible messages by age band", 0, 14, 9.5, C.demand, weight="semibold")
        lx = BX
        for b, fill in enumerate((C.demand, C.demandtint)):
            sx.rect(lx, 31, 11, 11, radius=2.5, fill=fill, stroke=None)
            lx += 17 + t(BANDS[b], lx + 17, 40, 9.5, C.ink) + 16
        t("messages and the question's share within each band", lx + 8, 40, 9, C.muted)
        t("unweighted", W, 40, 9, C.muted, "right")
        t("question share", W, 54, 9, C.muted, "right")
        for i, (name, colour, mass, hits) in enumerate(ROWS):
            y = 70 + i * 40
            t(name, 0, y + 17, 11, getattr(C, colour), weight="semibold")
            total = sum(mass)
            x = BX
            for b, m in enumerate(mass):
                w = BW * m / total
                dark = b == 0
                sx.rect(x, y, w - 2, 26, radius=4, fill=C.demand if dark else C.demandtint, stroke=None)
                ink = C.paper if dark else C.ink
                if hits:
                    t(f"{m:,}", x + 10, y + 17, 10, ink)
                    t(f"{hits[b] / m:.0%}", x + w - 12, y + 17, 10.5, ink, "right", weight="semibold")
                else:
                    t(f"{m:.0%}", x + 10, y + 17, 10, ink, weight="semibold")
                x += w
            if hits:
                t(f"{sum(hits) / total:.1%}", W, y + 17, 11, C.ink, "right", weight="semibold")
            else:
                t("no data", W, y + 17, 10, C.muted, "right")


def build():
    import anim_estimators
    import anim_ipf
    import anim_pool

    mix_figure()
    with figure("panel-estimators", anim_estimators.W, anim_estimators.H):
        anim_estimators.scene(1.0)
    with figure("panel-pool", anim_pool.W, anim_pool.H):
        anim_pool.scene(1.0)
    with figure("panel-ipf", anim_ipf.W, anim_ipf.H):
        anim_ipf.scene(1.0)


if __name__ == "__main__":
    build()
