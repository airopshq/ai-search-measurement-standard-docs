"""Render every figure to public/figures/<name>.svg and <name>-dark.svg: python figures/build.py [name ...]."""
import importlib
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from look import DARK, INK, LIGHT, OUT  # noqa: E402

DARK_INK = "#E3EEE5"

MODULES = ["matching", "correction", "weeks", "answers", "results", "topics", "topic_overview", "volume_overview", "impressions_overview", "history", "panels", "anim_validation", "overview", "investable_channel"]


def finish(path):
    svg = open(path).read()
    svg = re.sub(r"<\?xml[^>]*\?>\s*", "", svg)
    svg = re.sub(r"\s*<title>.*?</title>", "", svg)
    svg = re.sub(r'\s(id|data-name)="[^"]*"', "", svg)
    svg = re.sub(r"(\d+\.\d{2})\d+", r"\1", svg)
    for palette, ink, out in ((LIGHT, INK, path), (DARK, DARK_INK, path[:-4] + "-dark.svg")):
        themed = re.sub(r"var\(--c-([a-z]+)\)", lambda m: palette[m.group(1)], svg)
        themed = themed.replace("currentColor", ink)
        open(out, "w").write(themed)


def main(names):
    for name in names or MODULES:
        importlib.import_module(name).build()
    for f in os.listdir(OUT):
        path = os.path.join(OUT, f)
        if f.endswith(".svg") and "var(--c-" in open(path).read():
            finish(path)
    for f in os.listdir(OUT):
        if f.endswith(".pdf"):
            os.remove(os.path.join(OUT, f))


if __name__ == "__main__":
    main(sys.argv[1:])
