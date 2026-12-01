# Figures

Methodology figures are drawn with Splinx and exported as SVG to `public/figures/`. The build adds a 6 pt margin around every figure, and animations render through `padded()`, so strokes on the canvas edge aren't clipped. Colors from `look.py` become CSS variables, so the figures follow the site's light and dark themes; `<Figure name="..." />` inlines them.

```text
SPLINX_CLI=/path/to/splinx-cli PYTHONPATH=/path/to/splinx/clients/python python figures/build.py [name ...]
```

## Animations

Every animation on the site uses the same pattern, so readers always get the same controls:

- A scene script in `figures/anim_<name>.py` draws one frame as a function of progress `u` in [0, 1), built from named phases (`seg(u, start, end)`). It renders a light and a dark MP4 to `public/motion/<name>-animated.mp4` and `<name>-animated-dark.mp4` (`set_theme(dark)` switches the palette).
- Each phase is one step a reader can name. Keep a short hold at the end of each phase so a step can stop on a readable frame.
- The last frame is a complete picture that works on its own, like a static figure: no fade-out at the end. The animation plays once when it scrolls into view, then stops on that frame; the play button replays it from the start.
- The page uses `<Motion name="<name>-animated" still="<static figure>" width={…} height={…} alt="…" steps={[…]} />`. `steps` is required: one `{ label, at, until }` per phase, in seconds. Clicking a step plays only that phase and holds.
- `still` is the static figure shown when the reader prefers reduced motion, so every animation needs a matching static figure that carries the same information.

```text
SPLINX_CLI=/path/to/splinx-cli PYTHONPATH=/path/to/splinx/clients/python python figures/anim_<name>.py
```
