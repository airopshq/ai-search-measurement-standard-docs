"""Setting the tracking variants: one buyer question becomes its tracked prompts. A short and a long-tail wording are
kept, persona variants are added because personas move the result, a situational rewording is not added because
phrasing style rarely changes the outcome, and every tracked prompt runs 10 times per period.

`scene(1)` is also the static figure.
"""
import os
import sys

from splinx import draw as sx

from look import C, EDGE, OUT, check, cross, padded, set_theme, t

W, H = 760, 340
QX, QY, QW = 0, 46, 228
PX, PW = 268, 380
ROWS = (
    ("Short", "Which airlines allow a free carry-on bag?", "kept", 0),
    ("Long-tail", "Which US airlines allow a free carry-on bag on basic economy fares?", "kept", 0),
    ("Persona: families", "As a family of four, which airlines allow a free carry-on bag?", "kept", 1),
    ("Persona: students", "As a student on a budget, which airlines allow a free carry-on bag?", "kept", 1),
    ("Persona: business", "I fly for work every week. Which airlines allow a free carry-on bag?", "kept", 1),
    ("Situational", "I'm packing for a trip. Which airlines let me bring a carry-on for free?", "dropped", 2),
)
REASON = ("wording form: short and long-tail both tracked", "personas move the result: tracked",
          "same information, reworded: not tracked")


def seg(u, a, b):
    if u <= a:
        return 0.0
    if u >= b:
        return 1.0
    v = (u - a) / (b - a)
    return v * v * (3 - 2 * v)


def mix(a, b, v):
    return a if v <= 0 else b if v >= 1 else sx.lerp_color(a, b, v)


def fade(colour, opacity):
    return mix(C.paper, colour, opacity / 100)


def scene(u):
    q = seg(u, 0.00, 0.10)
    phases = (seg(u, 0.14, 0.34), seg(u, 0.38, 0.62), seg(u, 0.66, 0.80))
    runs = seg(u, 0.84, 0.95)

    o = 100 * q
    t("One buyer question", QX, 14, 9.5, fade(C.topics, o), weight="semibold")
    sx.rect(QX, QY, QW, 92, radius=10, fill=fade(C.topicstint, o), stroke=fade(C.topics, o), width=1.2)
    t("Which airlines allow", QX + 16, QY + 30, 12.5, fade(C.ink, o), weight="semibold")
    t("a free carry-on bag?", QX + 16, QY + 48, 12.5, fade(C.ink, o), weight="semibold")
    t("Baggage  ·  Evaluation", QX + 16, QY + 74, 9.5, fade(C.muted, o))

    t("Tracked prompts", PX, 14, 9.5, fade(C.topics, 100 * phases[0]), weight="semibold")
    kept = 0
    for i, (label, text, state, phase) in enumerate(ROWS):
        g = seg(phases[phase], (i - [0, 2, 5][phase]) * 0.25, (i - [0, 2, 5][phase]) * 0.25 + 0.5)
        if g <= 0:
            continue
        y = 42 + i * 44
        dropped = state == "dropped"
        o = 100 * g
        sx.line(QX + QW, QY + 46, PX - 8, y + 16, stroke=fade(C.hair, o * (0.5 if dropped else 1)), width=0.8,
                dash=[3, 2.5] if dropped else None)
        sx.rect(PX, y, PW, 34, radius=7, fill=fade(C.wash if dropped else C.paper, o),
                stroke=fade(C.accent if dropped else C.hair, o), width=1, dash=[3, 2.5] if dropped else None)
        sx.rect(PX, y + 6, 3, 22, radius=1.5, fill=fade(C.accent if dropped else (C.topics if phase else C.leaf), o),
                stroke=None)
        t(label, PX + 12, y + 14, 8.5, fade(C.accent if dropped else C.topics, o), weight="semibold")
        t(text, PX + 12, y + 28, 9.5, fade(C.muted if dropped else C.ink, o), maxw=PW - 24)
        mark = cross if dropped else check
        mark(PX + PW + 14, y + 17, 3.6 if dropped else 4.2, fade(C.accent if dropped else C.forest, o), 1.6)
        if not dropped:
            kept += 1
        if runs > 0 and not dropped:
            t("× 10", PX + PW + 40, y + 21, 9.5, fade(C.ink, 100 * runs), "right" if False else "left", weight="semibold")
    for k, text in enumerate(REASON):
        g = phases[k]
        if g <= 0:
            continue
        t(text, QX, QY + 120 + k * 22, 9, fade(C.accent if k == 2 else C.muted, 100 * g))
    if runs > 0:
        o = 100 * runs
        t("5 tracked prompts  ×  10 runs each  =  50 answers per period", QX, H - 8, 10, fade(C.forest, o),
          weight="semibold")


def render(dark):
    set_theme(dark)
    name = "filters-animated" + ("-dark" if dark else "")
    sx.Anim(name, W + 2 * EDGE, H + 2 * EDGE, padded(scene, W, H), duration=12, fps=30, loop=False).mp4(
        scale=2, bg=C.paper, workers=4)


if __name__ == "__main__":
    sx.OUT = os.path.join(OUT, "..", "motion")
    for dark in ([True] if "--dark" in sys.argv else [False] if "--light" in sys.argv else [False, True]):
        render(dark)
