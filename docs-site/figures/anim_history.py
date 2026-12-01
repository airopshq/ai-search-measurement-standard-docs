"""Freezing prompts and the period, animated: a prompt's identity across a wording edit, and choosing a reporting
window the answer history supports. `versions(1)` and `window(1)` are also the static figures.
"""
import os
import sys

from splinx import draw as sx

from look import C, EDGE, OUT, check, cross, padded, set_theme, t

W = 760
WEEKS, WINDOW, EDIT = 24, 12, 10
OLD = "Which airline loyalty program is best?"
NEW = "Which airline loyalty program is best for occasional flyers?"


def seg(u, a, b):
    if u <= a:
        return 0.0
    if u >= b:
        return 1.0
    v = (u - a) / (b - a)
    return v * v * (3 - 2 * v)


def lerp(a, b, v):
    return a + (b - a) * v


def fade(colour, opacity):
    v = opacity / 100
    return colour if v >= 1 else C.paper if v <= 0 else sx.lerp_color(C.paper, colour, v)


# Prompt versions ----------------------------------------------------------------------------------------------------

VH = 210
TX0, TX1 = 96, 740
STEP = (TX1 - TX0) / WEEKS


def versions(u):
    grow_old = seg(u, 0.04, 0.38)
    edit = seg(u, 0.44, 0.58)
    grow_new = seg(u, 0.62, 0.90)
    note = seg(u, 0.92, 0.98)

    t("Prompt identity", 0, 14, 9.5, C.topics, weight="semibold")
    sx.rect(0, 26, W, 40, radius=8, fill=C.wash, stroke=C.hair, width=1)
    t("wording", 14, 50, 9, C.muted)
    base = "“Which airline loyalty program is best"
    bw = t(base, 72, 51, 12, C.ink)
    gap = 3.6
    added = "for occasional flyers"
    aw = sx.textw(added, 12, font="Inter") + gap
    if edit > 0.5:
        t(added, 72 + bw + gap, 51, 12, fade(C.accent, 100 * seg(edit, 0.5, 1)))
    t("?”", 72 + bw + aw * seg(edit, 0, 0.5), 51, 12, C.ink)

    rows = ((92, "k = 14", OLD, 0, EDIT, C.leaf, grow_old), (146, "k = 27", NEW, EDIT, WEEKS, C.forest, grow_new))
    for y, kid, _, a, b, colour, g in rows:
        on = g > 0 or (kid == "k = 14")
        t(kid, 0, y + 9, 11, C.ink if on else fade(C.ink, 25), weight="semibold")
        if g > 0 or a == 0:
            for w in range(a, b):
                sx.rect(TX0 + w * STEP + 1, y, STEP - 2, 12, radius=2.5, fill=None, stroke=C.hair, width=0.6)
        shown = (b - a) * g
        for w in range(a, b):
            f = max(0.0, min(1.0, shown - (w - a)))
            if f > 0:
                sx.rect(TX0 + w * STEP + 1, y, STEP - 2, 12, radius=2.5, fill=fade(colour, 100 * f), stroke=None)
    for w in (0, 6, 12, 18):
        t(f"week {w + 1}", TX0 + w * STEP + 1, 184, 8.5, C.muted)

    if edit > 0:
        ex = TX0 + EDIT * STEP
        sx.line(ex, 84, ex, lerp(84, 168, edit), stroke=C.accent, width=1.4, dash=[3, 2.5])
        t("wording edited", ex + 6, 80, 9.5, fade(C.accent, 100 * edit), weight="semibold")
        t("series stops here", ex + 6, 106, 9, fade(C.muted, 100 * edit))
    if grow_new > 0:
        t("new identity, new history", TX0 + EDIT * STEP - 6, 160, 9, fade(C.forest, 100 * grow_new), "right")
    if note > 0:
        t("Another run with the same wording and setup adds to the same series.", 0, 204, 9.5, fade(C.muted, 100 * note))


# Reporting window ---------------------------------------------------------------------------------------------------

WH = 420
GX, GY, CW, RH = 40, 64, 20, 14
START = WEEKS - WINDOW


def history():
    out = []
    for i in range(18):
        age = 24 - (i // 3) * 4
        row = []
        for w in range(WEEKS):
            if w < WEEKS - age:
                row.append(0)
            elif i % 3 == 1 and w == 21:
                row.append(0)
            elif i % 3 == 2 and w % 5 == 0:
                row.append(3)
            else:
                row.append(7)
        out.append(row)
    return out


ROWS = history()


def window(u):
    fill = seg(u, 0.03, 0.30)
    frame = seg(u, 0.34, 0.44)
    first = seg(u, 0.48, 0.58)
    one = seg(u, 0.62, 0.74)
    five = seg(u, 0.78, 0.90)

    t("Usable answers per prompt and week", 0, 14, 9.5, C.topics, weight="semibold")
    t("18 tracked prompts over 24 weeks", 0, 32, 10.5, C.muted)
    wx = GX + START * CW
    if frame > 0:
        left = lerp(GX + WEEKS * CW, wx - 3, frame)
        sx.rect(left, GY - 14, GX + WEEKS * CW + 1 - left, 18 * RH + 18, radius=6, fill=C.wash, stroke=C.topics,
                width=1.3)
        t("last 12 weeks", wx + WINDOW * CW / 2, GY - 20, 10, fade(C.topics, 100 * seg(frame, 0.6, 1)), "center",
          weight="semibold")

    col_shown = fill * WEEKS
    for i, row in enumerate(ROWS):
        y = GY + i * RH
        first_week = next((w for w, n in enumerate(row) if n > 0), WEEKS)
        late = first_week > START
        dim = 0.65 * first if late else 0
        t(f"Q{i + 1:02d}", GX - 8, y + 9, 8.5, fade(C.muted, 100 * (1 - dim)), "right")
        for w, n in enumerate(row):
            x = GX + w * CW
            a = max(0.0, min(1.0, col_shown - w))
            if a <= 0:
                sx.rect(x + 1.5, y + 1.5, CW - 3, RH - 3, radius=2, fill=None, stroke=C.hair, width=0.5)
                continue
            if n >= 5:
                fillc, stroke = C.leaf, None
            elif n > 0:
                fillc, stroke = C.mint, C.forest
            else:
                fillc, stroke = C.paper, C.hair
            o = 100 * a * (1 - dim)
            sx.rect(x + 1.5, y + 1.5, CW - 3, RH - 3, radius=2, fill=fade(fillc, o), stroke=fade(stroke, o) if stroke else None,
                    width=0.6)
            inside = w >= START and not late
            if inside and n == 0 and one > 0:
                sx.rect(x + 0.5, y + 0.5, CW - 1, RH - 1, radius=2.5, fill=None, stroke=fade(C.accent, 100 * one), width=1.4)
            if inside and 0 < n < 5 and five > 0:
                sx.rect(x + 0.5, y + 0.5, CW - 1, RH - 1, radius=2.5, fill=None, stroke=fade(C.accent, 100 * five), width=1.4)
        cx = GX + WEEKS * CW + 22
        if late:
            t("starts inside the window", cx, y + 9.5, 8.5, fade(C.muted, 100 * first))
            continue
        for j, (minimum, g) in enumerate(((1, one), (5, five))):
            r = seg(g, i / 18 * 0.6, i / 18 * 0.6 + 0.4)
            if r <= 0:
                continue
            ok = all(n >= minimum for n in row[START:])
            mark = check if ok else cross
            mark(cx + 8 + j * 46, y + 6.5, (3.6 if ok else 3) * r, C.forest if ok else C.accent, 1.4)

    hx = GX + WEEKS * CW + 22
    if one > 0:
        t("every week", hx, GY - 30, 9, fade(C.muted, 100 * one))
        sx.tex(r"$\geq 1$", hx + 8, GY - 14, 9, color=fade(C.ink, 100 * one), anchor="center")
    if five > 0:
        sx.tex(r"$\geq 5$", hx + 54, GY - 14, 9, color=fade(C.ink, 100 * five), anchor="center")
    t("24 weeks ago", GX, GY + 18 * RH + 16, 9, fade(C.muted, 100 * fill))
    t("last week", GX + WEEKS * CW, GY + 18 * RH + 16, 9, fade(C.muted, 100 * fill), "right")

    ly = GY + 18 * RH + 44
    legend = ((C.leaf, None, "7 answers"), (C.mint, C.forest, "3 answers"), (C.paper, C.hair, "none"))
    lx = 0
    for fillc, stroke, label in legend:
        o = 100 * fill
        sx.rect(lx, ly - 9, 14, 10, radius=2, fill=fade(fillc, o), stroke=fade(stroke, o) if stroke else None, width=0.6)
        lx += 20 + t(label, lx + 20, ly, 10, fade(C.ink, o)) + 16

    by = ly + 26
    stats = ((first, 12, "have a first answer at least 12 weeks ago"), (one, 8, "have at least 1 answer every week"),
             (five, 4, "have at least 5 answers every week"))
    for k, (g, n, text) in enumerate(stats):
        if g <= 0:
            continue
        x = k * 252
        t(str(int(round(n * g))), x, by + 6, 18, fade(C.topics, 100 * g), weight="semibold")
        t(text, x + 26, by + 1, 9.5, fade(C.ink, 100 * g), maxw=220)


def render(dark):
    set_theme(dark)
    suffix = "-dark" if dark else ""
    sx.Anim("versions-animated" + suffix, W + 2 * EDGE, VH + 2 * EDGE, padded(versions, W, VH), duration=14, fps=30,
            loop=False).mp4(scale=2, bg=C.paper, workers=4)
    sx.Anim("window-animated" + suffix, W + 2 * EDGE, WH + 2 * EDGE, padded(window, W, WH), duration=18, fps=30,
            loop=False).mp4(scale=2, bg=C.paper, workers=4)


if __name__ == "__main__":
    sx.OUT = os.path.join(OUT, "..", "motion")
    for dark in ([True] if "--dark" in sys.argv else [False] if "--light" in sys.argv else [False, True]):
        render(dark)
