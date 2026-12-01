"""Freeze prompts and period: weekly answer history with a reporting window, and prompt versions."""
from splinx import draw as sx

from look import C, INK, bf, check, cross, eyebrow, figure, it, t

W = 760
WEEKS = 24
WINDOW = 12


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


def window():
    import anim_history

    with figure("history-window", anim_history.W, anim_history.WH):
        anim_history.window(1.0)


def versions():
    import anim_history

    with figure("history-versions", anim_history.W, anim_history.VH):
        anim_history.versions(1.0)


def build():
    window()
    versions()


if __name__ == "__main__":
    build()
