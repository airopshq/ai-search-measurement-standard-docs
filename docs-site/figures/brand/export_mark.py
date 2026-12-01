"""Write the D7 halftone mark (light dots on a forest tile) as dot data for the site header and as the favicon."""
import json
import math
import os

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
C1, C2 = (0.38, 0.58), (0.62, 0.40)
COLOURS = ("#5FD9DE", "#B6E07F", "#FFFFFF")
TILE = "#1D5B3B"
N, SIZE, DMIN, DMAX = 13, 64, 0.6, 1.9


def hexmix(a, b, t):
    ca = [int(a[i:i + 2], 16) for i in (1, 3, 5)]
    cb = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * t):02X}" for x, y in zip(ca, cb))


def dots():
    out = []
    for i in range(N):
        for j in range(N):
            x, y = (i + 0.5) / N, (j + 0.5) / N
            if not (0.04 < x < 0.96 and 0.04 < y < 0.96):
                continue
            a = math.exp(-((x - C1[0]) ** 2 + (y - C1[1]) ** 2) / 0.03)
            b = math.exp(-((x - C2[0]) ** 2 + (y - C2[1]) ** 2) / 0.025)
            v = min(1.0, a + b)
            if v < 0.06:
                continue
            col = COLOURS[2] if a > 0.35 and b > 0.35 else hexmix(COLOURS[0], COLOURS[1], b / (a + b + 1e-9))
            out.append((round(x * SIZE, 2), round(y * SIZE, 2), round(DMIN + (DMAX - DMIN) * v, 2), col))
    return out


D = dots()
with open(os.path.join(ROOT, "src", "lib", "brand-dots.ts"), "w") as f:
    f.write("export const BRAND_TILE = '%s';\n\n" % TILE)
    f.write("export const BRAND_DOTS: readonly (readonly [number, number, number, string])[] = %s;\n" % json.dumps(D))
circles = "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>' for x, y, r, c in D)
svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="16" fill="{TILE}"/>{circles}</svg>\n'
with open(os.path.join(ROOT, "src", "app", "icon.svg"), "w") as f:
    f.write(svg)
print(len(D), "dots")
