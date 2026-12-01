"""Cosine similarity, as the method uses it: two messages are arrows from the origin and only their direction counts;
the cosine of the angle between them is the shadow one unit arrow casts on the other; a message's length doesn't
change it; an unrelated message points away; a cone of cos >= 0.85 marks what counts as close; and ranking messages
by their cosine against the prompt picks the candidates.

`scene(1)` is also the static figure.
"""
import math
import os
import sys

import numpy as np
from splinx import draw as sx

from look import C, EDGE, OUT, padded, set_theme, star, t

W, H = 380, 340
DURATION = 24.7

# the unit circle (screen y down: a direction at d degrees is at OX + r cos d, OY - r sin d)
OX, OY, R = 126.0, 184.0, 100.0
PROMPT = 10.0                          # the tracked prompt, "free carry-on bags"
CLOSE = 14.0                           # "free cabin bags": cos 14 deg = 0.97
FAR = 70.0                             # "hotels in Rome": cos 70 deg = 0.34
CUT = math.degrees(math.acos(0.85))    # the cone's half angle, 31.8 deg
OTHERS = (-58.0, -41.0, -24.0, -9.0, 27.0, 46.0, 88.0)   # other messages, degrees from the prompt
GX0, GX1, GY = 28.0, 356.0, 312.0      # the cosine scale, 0 to 1

# the phases, in seconds: (start, end) of each move
P = {
    "circle": (0.0, 1.0), "prompt": (1.0, 1.8), "message": (1.8, 2.6),
    "angle": (3.2, 4.3),
    "shadow": (5.5, 7.1), "scale": (7.1, 8.0),
    "long": (8.9, 9.9), "short": (10.3, 11.3), "back": (11.7, 12.4),
    "far": (12.8, 14.6),
    "cone": (15.8, 17.1), "dots": (17.1, 18.5),
    "rank": (19.9, 22.3),
}
# the steps a reader can name, for the page's <Motion steps>: (label, first phase, end of its hold)
STEPS = (("Two directions", "circle", 3.2), ("Angle", "angle", 5.5), ("Shadow", "shadow", 8.9),
         ("Length", "long", 12.8), ("Far message", "far", 15.8), ("Cone", "cone", 19.9), ("Ranking", "rank", DURATION))


def seg(u, a, b):
    if u <= a:
        return 0.0
    if u >= b:
        return 1.0
    v = (u - a) / (b - a)
    return v * v * (3 - 2 * v)


def at(sec, name):
    return seg(sec, *P[name])


def fade(colour, opacity):
    """A colour faded toward the background, for LaTeX labels (which take no opacity)."""
    v = opacity / 100
    return colour if v >= 1 else C.paper if v <= 0 else sx.lerp_color(C.paper, colour, v)


def pt(deg, r=R):
    a = math.radians(deg)
    return np.array([OX + r * math.cos(a), OY - r * math.sin(a)])


def arc(d0, d1, r, n=64):
    return np.array([pt(d0 + (d1 - d0) * k / (n - 1), r) for k in range(n)])


def gx(c):
    return GX0 + (GX1 - GX0) * min(1.0, max(0.0, c))


def scene(u):
    sec = u * DURATION
    circle, prompt, message = at(sec, "circle"), at(sec, "prompt"), at(sec, "message")
    angle, shadow, scale = at(sec, "angle"), at(sec, "shadow"), at(sec, "scale")
    long_, short, back = at(sec, "long"), at(sec, "short"), at(sec, "back")
    far, cone, dots, rank = at(sec, "far"), at(sec, "cone"), at(sec, "dots"), at(sec, "rank")
    length = 1 + 0.55 * long_ - 0.95 * short + 0.4 * back      # 1 -> 1.55 -> 0.6 -> 1
    length_note = long_ * (1 - back)
    normal = np.array([math.sin(math.radians(PROMPT)), math.cos(math.radians(PROMPT))])

    # axes and the unit circle
    if circle > 0:
        sx.line(OX, OY, OX + R + 18, OY, stroke=C.hair, width=0.8)
        sx.line(OX, OY, OX, OY - R - 18, stroke=C.hair, width=0.8)
        sx.poly(arc(-60, -60 + 250 * circle, R), stroke=C.hair, width=1.0, dash=[3, 3])
        t("unit circle:", 10, OY + 44, 8.5, C.muted, opacity=100 * circle)
        t("every direction, length 1", 10, OY + 56, 8.5, C.muted, opacity=100 * circle)

    # the cone of cos >= 0.85 round the prompt
    if cone > 0:
        half = CUT * cone
        sx.poly(np.vstack([[OX, OY], arc(PROMPT - half, PROMPT + half, R)]), True, fill=C.demand, stroke=None,
                opacity=14 * cone)
        lab = pt(PROMPT + half + 4, R + 14)
        sx.tex(r"$\cos\gamma\geq 0.85$", lab[0], lab[1], 9.5, color=fade(C.demand, 100 * cone))

    # the far message, "hotels in Rome"
    far_dir = PROMPT + FAR
    if far > 0:
        sx.arrow((OX, OY), pt(far_dir, R * far), C.muted, w=1.6, head=6)
        if far > 0.6:
            lp = pt(far_dir, R * 0.62)
            t("“hotels in Rome”", lp[0] - 16, lp[1], 8.5, C.muted, "right", opacity=100 * (far - 0.6) / 0.4)

    # the prompt
    if prompt > 0:
        tip = pt(PROMPT, R * prompt)
        sx.poly([(OX, OY), tip], stroke=C.forest, width=2.2)
        if prompt >= 1:
            star(tip[0], tip[1], 6.5)
            t("prompt", tip[0] + 9, tip[1] + 14, 9, C.forest, weight="semibold")
            t("“free carry-on bags”", tip[0] + 9, tip[1] + 25, 8, C.muted)

    # the close message, "free cabin bags": stretched and shrunk, its direction (and cosine) stay
    msg_dir = PROMPT + CLOSE
    if message > 0:
        if abs(length - 1) > 0.01:
            sx.arrow((OX, OY), pt(msg_dir), C.demand, w=1.0, head=5)
        sx.arrow((OX, OY), pt(msg_dir, R * message * length), C.demand, w=1.8, head=6.5)
        if message > 0.6:
            # beside its unit arrow's tip (where it points, whatever its length)
            lp = pt(msg_dir)
            t("“free cabin bags”", lp[0] - 10, lp[1] - 8, 8.5, C.demand, "right", opacity=100 * (message - 0.6) / 0.4)

    # the angles
    if angle > 0:
        sx.poly(arc(PROMPT, PROMPT + CLOSE * angle, 26), stroke=C.ink, width=0.9)
        tp = pt(PROMPT + CLOSE * 0.5, 34)
        sx.tex(r"$\gamma$", tp[0], tp[1], 9, color=fade(C.ink, 100 * angle), anchor="center", valign="middle")
    if far > 0.3:
        g = (far - 0.3) / 0.7
        sx.poly(arc(PROMPT, PROMPT + FAR * g, 16), stroke=C.muted, width=0.8, dash=[2, 2])

    # the shadow: the message's unit arrow dropped onto the prompt; its length is cos gamma, read on a 0-1 ruler
    if shadow > 0:
        u_tip = pt(msg_dir)
        foot = pt(PROMPT, R * math.cos(math.radians(CLOSE)))
        drop = u_tip + (foot - u_tip) * min(1.0, shadow * 1.6)
        sx.line(u_tip[0], u_tip[1], drop[0], drop[1], stroke=C.demand, width=0.8, dash=[2.5, 2])
        if shadow > 0.5:
            r = (shadow - 0.5) / 0.5
            end = pt(PROMPT, R * math.cos(math.radians(CLOSE)) * r)
            sx.poly([(OX, OY), end], stroke=C.demand, width=5.5, opacity=45)
            # the ruler: 0 at the origin, 1 at the prompt's tip (the star)
            for k in (0.0, 0.5, 1.0):
                tk = pt(PROMPT, R * k)
                a1, a2 = tk + normal * 3, tk - normal * 3
                sx.line(a1[0], a1[1], a2[0], a2[1], stroke=C.forest, width=0.8, opacity=100 * r)
            lt = pt(PROMPT, 0) + normal * 11
            t("0", lt[0] + 3, lt[1] + 3, 7.5, C.forest, "center", opacity=100 * r)
            mid = pt(PROMPT, R * 0.55) + normal * 22
            sx.tex(r"$\text{shadow}=\cos\gamma$", mid[0], mid[1] + 3, 9.5, color=fade(C.demand, 100 * r), anchor="center")

    # the readouts
    if angle > 0:
        t("close in meaning", W, 62, 8.5, C.muted, "right", opacity=100 * angle)
        sx.decimal(math.cos(math.radians(CLOSE * angle)), W, 84, 17, digits=2, color=fade(C.demand, 100 * angle), anchor="right",
                   prefix=r"$\cos\gamma=$")
        if length_note > 0:
            sx.decimal(length, W, 101, 9.5, digits=2, color=fade(C.muted, 100 * length_note), anchor="right", prefix=r"$\lVert b\rVert=$")
            t("cosine unchanged", W, 112, 8.5, C.demand, "right", weight="semibold", opacity=100 * length_note)
    if far > 0.3:
        g = (far - 0.3) / 0.7
        t("far in meaning", W, 134, 8.5, C.muted, "right", opacity=100 * g)
        sx.decimal(math.cos(math.radians(FAR * g)), W, 156, 17, digits=2, color=fade(C.muted, 100 * g), anchor="right",
                   prefix=r"$\cos\gamma=$")

    # the cosine scale: where each message falls, and the 0.85 cut
    if scale > 0:
        sx.line(GX0, GY, GX0 + (GX1 - GX0) * scale, GY, stroke=C.grey, width=1.2)
        for k in (0.0, 0.5, 1.0):
            if gx(k) <= GX0 + (GX1 - GX0) * scale + 0.5:
                sx.line(gx(k), GY - 3, gx(k), GY + 3, stroke=C.grey, width=0.8)
                t(f"{k:g}", gx(k), GY + 14, 7.5, C.muted, "center")
        t("cosine with the prompt", GX0, GY - 10, 8, C.muted, opacity=100 * scale)
        if angle > 0 and scale > 0.85:
            sx.circle(gx(math.cos(math.radians(CLOSE * angle))), GY, 3.4 * seg(scale, 0.85, 1), fill=C.demand, stroke=None)
        if far > 0.3:
            g = (far - 0.3) / 0.7
            sx.circle(gx(math.cos(math.radians(FAR * g))), GY, 3.4, fill=C.muted, stroke=None, opacity=100 * scale * g)
    if cone > 0:
        x85 = gx(0.85)
        sx.rect(x85, GY - 6, GX1 - x85, 12, fill=C.demand, stroke=None, opacity=16 * cone)
        sx.line(x85, GY - 7, x85, GY + 5, stroke=C.demand, width=1.0, opacity=100 * cone)
        t("0.85", x85, GY + 14, 7.5, C.demand, "center", weight="semibold", opacity=100 * cone)

    # the other messages: on the circle, then each dropped onto the scale at its cosine (ranked)
    if dots > 0:
        for i, off in enumerate(OTHERS):
            show = min(1.0, max(0.0, dots * len(OTHERS) - i))
            if show <= 0:
                continue
            colour = C.demand if abs(off) <= CUT else C.muted
            start = pt(PROMPT + off)
            k = min(1.0, max(0.0, rank * 1.8 - i * 0.12))
            k = k * k * (3 - 2 * k)
            end = np.array([gx(math.cos(math.radians(off))), GY])
            p = start + (end - start) * k
            p[1] -= math.sin(math.pi * k) * 18
            sx.circle(p[0], p[1], 3.6, fill=colour, stroke=C.paper, width=1.0, opacity=100 * show)
        if rank > 0.55:
            t("ranked by cosine: candidates", GX1, GY - 10, 8, C.demand, "right", weight="semibold",
              opacity=100 * min(1.0, (rank - 0.55) / 0.3))


def steps():
    """The `steps` for the page's <Motion>: each step from its first phase to the end of its hold."""
    return [{"label": label, "at": round(P[first][0], 1), "until": round(end - 0.2, 1)} for label, first, end in STEPS]


def render(dark):
    set_theme(dark)
    name = "cosine-animated" + ("-dark" if dark else "")
    sx.Anim(name, W + 2 * EDGE, H + 2 * EDGE, padded(scene, W, H), duration=DURATION, fps=30, loop=False).mp4(
        scale=2, bg=C.paper, workers=4)


if __name__ == "__main__":
    sx.OUT = os.path.join(OUT, "..", "motion")
    for dark in ([True] if "--dark" in sys.argv else [False] if "--light" in sys.argv else [False, True]):
        render(dark)
    print(steps())
