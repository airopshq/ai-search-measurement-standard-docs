"""Results charts for the synthetic category: months, weeks, topics, credits, smoothing and top prompts."""
import numpy as np
from splinx import draw as sx

from look import C, INK, bf, eyebrow, figure, it, math, t
from synthetic import (ALPHA_NEU, ALPHA_POS, LAUNCH_WEEK, MELTDOWN_WEEKS, MONTHS, OUTAGE, POLICY_WEEK, UPDATE_WEEKS,
                       credit_grid, generate)

W = 760
D = generate()


def fmt(v):
    return f"{v / 1e6:.1f}M" if v >= 1e6 else f"{v / 1e3:.0f}k"


def month_of_weeks():
    return np.array([ws.month - 1 for ws in D["week_starts"]])


def monthly_scores():
    mw = month_of_weeks()
    th = D["theta"]
    vol = D["monthly"]
    rec, mixed = [], []
    for m in range(8):
        cols = mw == m
        mean_th = np.nanmean(th[:, cols], axis=1)
        mean_th = np.nan_to_num(mean_th)
        r = (vol[:, m] * mean_th[:, 0]).sum()
        x = (vol[:, m] * (mean_th[:, 0] + ALPHA_POS * mean_th[:, 1] + ALPHA_NEU * mean_th[:, 2])).sum()
        rec.append(r)
        mixed.append(x)
    v = vol.sum(0)
    return v, np.array(rec), np.array(mixed)


def axis_months(x0, w, y, n=8, size=9):
    step = w / n
    for m in range(n):
        t(MONTHS[m][0], x0 + step * (m + 0.5), y, size, C.muted, "center")


def monthly():
    H = 270
    v, rec, mixed = monthly_scores()
    with figure("results-monthly", W, H):
        pw, top, base = 210, 46, 214
        xs = (0, 275, 550)
        titles = ("Prompt volume", "Volume-weighted score", "AI Search Impressions")
        for x0, title in zip(xs, titles):
            eyebrow(title, x0, 14)
            sx.line(x0, base, x0 + pw, base, stroke=C.hair, width=1)
        step = pw / 8
        vmax = 6e6
        for m in range(8):
            h = v[m] / vmax * (base - top)
            sx.rect(xs[0] + m * step + 4, base - h, step - 8, h, radius=2, fill=C.grey, stroke=None)
        t(fmt(v.max()), xs[0] + np.argmax(v) * step + step / 2, base - v.max() / vmax * (base - top) - 6, 9, INK, "center")
        smax = 0.3
        Y = lambda s: base - s / smax * (base - top)
        for series, col, w_ in ((rec / v, INK, 1.4), (mixed / v, C.leaf, 2)):
            pts = [[xs[1] + step * (m + 0.5), Y(series[m])] for m in range(8)]
            sx.polyline(pts, stroke=col, width=w_, fill=None)
            sx.dots(pts, 2.6, col)
        t(f"{(mixed / v)[-1]:.2f}", xs[1] + pw + 6, Y((mixed / v)[-1]) + 4, 9, C.forest, weight="semibold")
        t(f"{(rec / v)[-1]:.2f}", xs[1] + pw + 6, Y((rec / v)[-1]) + 4, 9, INK)
        for g in (0.1, 0.2):
            sx.line(xs[1], Y(g), xs[1] + pw, Y(g), stroke=C.hair, width=0.6, dash=[2, 3])
            t(f"{g:.1f}", xs[1] - 4, Y(g) + 3, 8.5, C.muted, "right")
        umax = 1.6e6
        for m in range(8):
            hr = rec[m] / umax * (base - top)
            hm = (mixed[m] - rec[m]) / umax * (base - top)
            x = xs[2] + m * step + 4
            sx.rect(x, base - hr, step - 8, hr, radius=1, fill=C.forest, stroke=None)
            sx.rect(x, base - hr - hm, step - 8, hm, radius=1, fill=C.leaf, stroke=None)
        t(fmt(mixed.max()), xs[2] + np.argmax(mixed) * step + step / 2, base - mixed.max() / umax * (base - top) - 6, 9, INK, "center")
        for x0 in xs:
            axis_months(x0, pw, base + 14)
        t("×", 242, 130, 20, C.muted, "center")
        t("=", 517, 130, 20, C.muted, "center")
        sx.rect(0, 246, 10, 10, radius=2, fill=C.forest, stroke=None)
        t("recommendations", 16, 255, 10)
        sx.rect(130, 246, 10, 10, radius=2, fill=C.leaf, stroke=None)
        t("with mention credit (0.25 positive, 0.10 neutral)", 146, 255, 10)
        it("Volume rises into the summer travel season; the score dips in July (engine update, cancellations).", 0, 268, 9.5)


def weekly():
    H = 280
    parts = D["units_parts"].sum(0)
    with figure("results-weekly", W, H):
        eyebrow("Weekly AI Search Impressions for the brand", 0, 14)
        x0, top, base, w = 34, 54, 220, 726
        n = parts.shape[0]
        step = w / n
        umax = 400_000
        for g in (100_000, 200_000, 300_000, 400_000):
            y = base - g / umax * (base - top)
            sx.line(x0, y, x0 + w, y, stroke=C.hair, width=0.6, dash=[2, 3])
            t(fmt(g), x0 - 6, y + 3, 8.5, C.muted, "right")
        cols = (C.forest, C.leaf, C.mint)
        for i in range(n):
            y = base
            for j, c in enumerate(cols):
                h = parts[i, j] / umax * (base - top)
                sx.rect(x0 + i * step + 2, y - h, step - 4, h, fill=c, stroke=C.forest if j == 2 else None, width=0.4)
                y -= h
        sx.line(x0, base, x0 + w, base, stroke=C.hair, width=1)
        for ws_i, ws in enumerate(D["week_starts"]):
            if ws.day <= 7:
                t(MONTHS[ws.month - 1], x0 + ws_i * step + 2, base + 16, 9, C.muted)
        events = ((POLICY_WEEK, "free carry-on", 34, "left"), (OUTAGE[1], "collection outage", 50, "right"),
                  (LAUNCH_WEEK, "Europe routes launch", 34, "left"), (UPDATE_WEEKS[0], "engine update", 50, "right"),
                  (MELTDOWN_WEEKS[0], "mass cancellations", 34, "left"))
        for wk, label, ly, side in events:
            x = x0 + wk * step + step / 2
            sx.line(x, 58, x, base, stroke=C.accent, width=0.9, dash=[3, 2.5])
            t(label, x + (4 if side == "left" else -4), ly, 9.5, C.accent, side, weight="medium")
        legend = (("recommendations", C.forest, None), ("positive mentions × 0.25", C.leaf, None),
                  ("neutral mentions × 0.10", C.mint, C.forest))
        lx = 0
        for label, c, s in legend:
            sx.rect(lx, 252, 10, 10, radius=2, fill=c, stroke=s, width=0.6)
            lx += 16 + t(label, lx + 16, 261, 10) + 22
        it("Weekly demand × smoothed score, summed over 40 prompts.", 0, 278, 9.5)


LABELS = {
    "Cheap flights": (0, -30, "center"),
    "Seat comfort": (-24, 4, "right"),
    "Family travel": (0, 34, "center"),
    "Delays and cancellations": (0, 42, "center"),
    "Pets and assistance": (0, 24, "center"),
}


def topics():
    H = 360
    names, vol, imp = [], [], []
    for name in dict.fromkeys(D["topics"]):
        idx = [k for k in range(D["n"]) if D["topics"][k] == name]
        names.append(name)
        vol.append(D["weekly_volume"][idx].sum())
        imp.append(D["units_parts"][idx].sum())
    vol, imp = np.array(vol), np.array(imp)
    score = imp / vol
    with figure("results-topics", W, H):
        eyebrow("Impressions by topic", 0, 14)
        it("Horizontal: demand. Vertical: score. Circle area: AI Search Impressions.", 0, 32, 10.5)
        x0, x1, y0, y1 = 50, 740, 316, 66
        X = lambda v: x0 + (v - 1e6) / (12.6e6 - 1e6) * (x1 - x0)
        Y = lambda s: y0 - s / 0.6 * (y0 - y1)
        for s in (0.1, 0.2, 0.3, 0.4, 0.5, 0.6):
            sx.line(x0, Y(s), x1, Y(s), stroke=C.hair, width=0.6, dash=[2, 3])
            t(f"{s:.1f}", x0 - 6, Y(s) + 3, 8.5, C.muted, "right")
        for v in (4e6, 6e6, 8e6, 10e6):
            t(fmt(v), X(v), y0 + 16, 8.5, C.muted, "center")
        sx.line(x0, y0, x1, y0, stroke=C.hair, width=1)
        t("score", x0 - 6, y1 - 14, 9, C.muted, "right")
        t("demand, Jan–Aug", x1, y0 + 30, 9, C.muted, "right")
        avg = imp.sum() / vol.sum()
        sx.line(x0, Y(avg), x1, Y(avg), stroke=C.forest, width=0.8, dash=[5, 3])
        t(f"category average {avg:.2f}", x1, Y(avg) - 5, 9, C.forest, "right", bg=C.paper)
        order = np.argsort(-imp)
        for k in order:
            r = np.sqrt(imp[k]) / 52
            cx, cy = X(vol[k]), Y(score[k])
            hot = names[k] == "Cheap flights"
            sx.circle(cx, cy, r, fill=C.accent if hot else C.leaf, stroke=C.paper, width=1.5)
        for k in range(len(names)):
            r = np.sqrt(imp[k]) / 52
            cx, cy = X(vol[k]), Y(score[k])
            hot = names[k] == "Cheap flights"
            dx, dy, anchor = LABELS.get(names[k], (0, -r - 6, "center"))
            if names[k] == "Baggage":
                dx, dy, anchor = r + 6, 4, "left"
            if names[k] == "Flights to Europe":
                dx -= 22
            t(names[k], cx + dx, cy + dy, 9.5, C.accent if hot else INK, anchor, weight="semibold" if hot else "medium", bg=C.paper)
            if r > 16:
                t(fmt(imp[k]), cx, cy + 4, 9, C.paper, "center", weight="semibold", bg=C.accent if hot else C.leaf)
        nf = names.index("Cheap flights")
        it("highest demand, lowest score", X(vol[nf]) - 34, Y(score[nf]) + 4, 9.5, C.accent, anchor="right", bg=C.paper)


def credits():
    H = 316
    levels, grid = credit_grid(D)
    base = grid[2, 1]
    with figure("credit-grid", W, H):
        eyebrow("Total impressions by mention credit", 0, 14)
        it("Jan–Aug, same demand and answers in every cell", 0, 32, 10.5)
        x0, y0, cw, ch = 110, 62, 84, 38
        lo, hi = grid.min(), grid.max()
        stops = np.array([[0xE2, 0xF1, 0xE8], [0x2F, 0xB3, 0x6D], [0x23, 0x62, 0x47]]) / 255

        def colour(v):
            u = (v - lo) / (hi - lo)
            a = stops[0] + (stops[1] - stops[0]) * min(u * 2, 1) if u < 0.5 else stops[1] + (stops[2] - stops[1]) * (u - 0.5) * 2
            return "#%02X%02X%02X" % tuple(int(round(c * 255)) for c in a)

        for i, ap in enumerate(levels):
            t(f"{ap:g}", x0 - 10, y0 + i * ch + ch / 2 + 4, 10, INK, "right")
            for j, a0 in enumerate(levels):
                x, y = x0 + j * cw, y0 + i * ch
                if a0 > ap:
                    sx.rect(x + 2, y + 2, cw - 4, ch - 4, radius=4, fill=C.wash, stroke=C.hair, width=0.8, dash=[3, 2])
                    continue
                v = grid[i, j]
                fill = colour(v)
                dark = (v - lo) / (hi - lo) > 0.45
                sx.rect(x + 2, y + 2, cw - 4, ch - 4, radius=4, fill=fill, stroke=None)
                t(fmt(v), x + cw / 2, y + ch / 2 + 4, 10.5, "#FFFFFF" if dark else INK, "center",
                  weight="semibold" if (i, j) == (2, 1) else "regular")
        sx.rect(x0 + 1 * cw, y0 + 2 * ch, cw, ch, radius=6, fill=None, stroke=C.accent, width=2)
        for j, a0 in enumerate(levels):
            t(f"{a0:g}", x0 + j * cw + cw / 2, y0 + 5 * ch + 16, 10, INK, "center")
        t("neutral mention credit", x0 + 2.5 * cw, y0 + 5 * ch + 34, 10, C.muted, "center")
        t("positive", x0 - 46, y0 - 14, 10, C.muted, "right" if False else "left")
        t("credit", x0 - 46, y0 - 2, 10, C.muted)
        rx = x0 + 5 * cw + 24
        bf("Chosen: 0.25 and 0.10", rx, 80, 11, C.accent)
        t(f"{fmt(base)} impressions", rx, 98, 10.5)
        t("Recommendations only:", rx, 128, 10.5, C.muted)
        t(f"{fmt(grid[0, 0])}, {grid[0, 0] / base:.0%} of that", rx, 144, 10.5)
        t("Full credit for any mention:", rx, 174, 10.5, C.muted)
        t(f"{fmt(grid[4, 4])}, {grid[4, 4] / base:.1f}\u00d7 as much", rx, 190, 10.5)
        it("Dashed: neutral credit above", rx, 226, 9.5)
        it("positive credit, not allowed.", rx, 239, 9.5)
        it("Only the credits differ between cells.", 0, 312, 9.5)


def smoothing():
    H = 260
    k = D["prompts"].index("Best airline to fly to Europe from the US")
    raw = D["raw"][k]
    th = D["theta"][k]
    credit = D["credit"]
    raw_s = (raw * credit).sum(1)
    sm_s = (th * credit).sum(1)
    with figure("smoothing-series", W, H):
        eyebrow("Weekly score, one prompt", 0, 14)
        t("“Best airline to fly to Europe from the US”, 7 answers a week", 0, 32, 10.5, C.muted)
        x0, top, base, w = 34, 54, 206, 726
        n = len(raw_s)
        step = w / (n - 1)
        smax = 0.8
        Y = lambda s: base - s / smax * (base - top)
        for g in (0.2, 0.4, 0.6, 0.8):
            sx.line(x0, Y(g), x0 + w, Y(g), stroke=C.hair, width=0.6, dash=[2, 3])
            t(f"{g:.1f}", x0 - 6, Y(g) + 3, 8.5, C.muted, "right")
        sx.line(x0, base, x0 + w, base, stroke=C.hair, width=1)
        lx = x0 + LAUNCH_WEEK * step
        sx.line(lx, top - 8, lx, base, stroke=C.accent, width=0.9, dash=[3, 2.5])
        t("the airline launches routes to Europe", lx + 5, top - 2, 9.5, C.accent, weight="medium")
        pts_raw = [[x0 + i * step, Y(s)] for i, s in enumerate(raw_s) if not np.isnan(s)]
        sx.polyline(pts_raw, stroke=C.grey, width=1.2, fill=None)
        sx.dots(pts_raw, 2.2, C.grey)
        pts_sm = [[x0 + i * step, Y(s)] for i, s in enumerate(sm_s) if not np.isnan(s)]
        sx.polyline(pts_sm, stroke=C.forest, width=2.2, fill=None)
        for ws_i, ws in enumerate(D["week_starts"]):
            if ws.day <= 7:
                t(MONTHS[ws.month - 1], x0 + ws_i * step, base + 16, 9, C.muted, "center")
        sx.line(0, 238, 18, 238, stroke=C.grey, width=1.2)
        t("raw weekly score", 24, 242, 10)
        sx.line(300, 238, 318, 238, stroke=C.forest, width=2.2)
        t("smoothed, τ = 3", 324, 242, 10)
        it("The prior uses this prompt's other weeks, so the series is retrospective.", 0, 258, 9.5)


def top_prompts():
    H = 330
    imp = D["units_parts"].sum((1, 2))
    order = np.argsort(-imp)[:10]
    total = imp.sum()
    with figure("results-top-prompts", W, H):
        eyebrow("Top 10 prompts by AI Search Impressions", 0, 14)
        x0, bw = 330, 330
        mx = imp[order[0]]
        for r, k in enumerate(order):
            y = 40 + r * 27
            t(D["prompts"][k], x0 - 10, y + 13, 10, INK, "right", maxw=320)
            w = imp[k] / mx * bw
            hot = D["topics"][k] == "Loyalty programs"
            sx.rect(x0, y + 2, w, 16, radius=3, fill=C.forest if hot else C.leaf, stroke=None)
            t(f"{fmt(imp[k])} · {imp[k] / total:.1%}", x0 + w + 6, y + 14, 9.5, C.muted)
        share = imp[order].sum() / total
        it(f"The top 10 of 40 prompts carry {share:.0%} of the total. Dark bars: loyalty programs, the airline's strongest topic.", 0, 322, 9.5)


def delays():
    H = 296
    idx = [k for k in range(D["n"]) if D["topics"][k] == "Delays and cancellations"]
    c = D["counts"][idx].sum(0).astype(float)
    share = c / c.sum(1, keepdims=True)
    vol = D["weekly_volume"][idx].sum(0)
    imp = D["units_parts"][idx].sum((0, 2))
    with figure("results-delays", W, H):
        eyebrow("Delays and cancellations, week by week", 0, 14)
        it("Answer states across the topic's five prompts, and weekly impressions", 0, 32, 10.5)
        x0, w = 34, 726
        n = share.shape[0]
        step = w / n
        top, base = 50, 150
        cols = (C.forest, C.leaf, C.mint, C.accent, C.wash)
        for i in range(n):
            y = base
            for j, col in enumerate(cols):
                h = share[i, j] * (base - top)
                sx.rect(x0 + i * step + 1.5, y - h, step - 3, h, fill=col, stroke=C.hair if j == 4 else None, width=0.4)
                y -= h
        t("100%", x0 - 6, top + 4, 8.5, C.muted, "right")
        t("0%", x0 - 6, base + 3, 8.5, C.muted, "right")
        mx = x0 + MELTDOWN_WEEKS[0] * step
        sx.rect(mx, top - 6, step * len(MELTDOWN_WEEKS), 236 - top + 6, fill=None, stroke=C.accent, width=1.2, dash=[3, 2.5])
        t("mass cancellations", mx - 6, top + 2, 9.5, C.accent, "right", weight="medium")
        b2, t2 = 236, 170
        before = slice(MELTDOWN_WEEKS[0] - 8, MELTDOWN_WEEKS[0] - 4)
        score_before = imp[before].sum() / vol[before].sum()
        cf = vol * score_before
        imax = max(imp.max(), cf.max())
        pi = [[x0 + i * step + step / 2, b2 - imp[i] / imax * (b2 - t2)] for i in range(n)]
        pc = [[x0 + i * step + step / 2, b2 - cf[i] / imax * (b2 - t2)] for i in range(n)]
        sx.polyline(pc[MELTDOWN_WEEKS[0] - 1:], stroke=C.forest, width=1.4, fill=None, dash=[4, 3])
        sx.polyline(pi, stroke=C.forest, width=2.2, fill=None)
        t("impressions", x0 + 2, pi[0][1] - 10, 9.5, C.forest, weight="medium", bg=C.paper)
        t("at June's score", pc[-1][0] - 2, pc[-1][1] - 8, 9.5, C.forest, "right", bg=C.paper)
        sx.line(x0, b2, x0 + w, b2, stroke=C.hair, width=1)
        for ws_i, ws in enumerate(D["week_starts"]):
            if ws.day <= 7:
                t(MONTHS[ws.month - 1], x0 + ws_i * step + 2, b2 + 16, 9, C.muted)
        legend = (("recommendation", C.forest, None), ("positive", C.leaf, None), ("neutral", C.mint, None),
                  ("negative", C.accent, None), ("absent", C.wash, C.hair))
        lx = 0
        for label, col, st in legend:
            sx.rect(lx, 268, 10, 10, radius=2, fill=col, stroke=st, width=0.6)
            lx += 16 + t(label, lx + 16, 277, 10) + 16
        it("Negative mentions earn no credit, so impressions fall below what June's score would give.", 0, 290, 9.5)


def build():
    import anim_results as ar

    for name, (scene, w, h, _) in ar.SCENES.items():
        out = "results-top-prompts" if name == "top" else f"results-{name}"
        with figure(out, w, h):
            scene(1.0)
    import anim_credits
    import anim_smooth

    with figure("credit-grid", anim_credits.W, anim_credits.H):
        anim_credits.scene(1.0)
    with figure("smoothing-series", anim_smooth.W, anim_smooth.H):
        anim_smooth.scene(1.0)
    import anim_uncertainty

    with figure("score-uncertainty", anim_uncertainty.W, anim_uncertainty.H):
        anim_uncertainty.scene(1.0)


if __name__ == "__main__":
    build()
