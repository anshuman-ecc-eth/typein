"""ASCII hot mug of coffee: a still mug with rising steam.

The mug is one hand-drawn block on the 100x30 character grid.  The steam is a
handful of wisps: each is three characters marching upward along a sine, aged so
the character changes as it rises (`~` near the cup, `(` `)` , then `'`).
The wisp cycle is 49 frames and the clip is one cycle (5 pulses at 182 BPM),
so the steam loops exactly.

    python projects/faith-in-a-box/clips/coffee.py
    python tools/ascii_clip.py --module projects/faith-in-a-box/clips/coffee.py
"""

from __future__ import annotations

import math

COLS, ROWS = 100, 30
FPS = 30
BPM = 182.0                 # RetroFuture-Clean pulse (2x its 91 BPM beat)
BEAT = 60.0 / BPM
CHOREO = 2                  # one choreography beat = 2 pulses
BEATS = 5                   # a third of the old 16 pulses
CYCLE = 49                  # frames for one wisp to cross the steam column
TOTAL_FRAMES = CYCLE        # one exact wisp cycle
TOTAL_BEATS = BEATS

MUG_X, MUG_Y = 34, 12

MUG = r"""
        __________________
       |                  |___
       |                  |   \
       |    ~ ~ ~ ~ ~     |    |
       |                  |    |
       |                  |    |
       |                  |    |
       |                  |    |
       |                  |    |
       |                  |    |
       |                  |    |
       |                  |    |
       |                  |    /
       |                  |___/
       |                  |
        \________________/
""".strip("\n").split("\n")

# wisp: start column, phase (radians), vertical offset in frames, speed
WISPS = [
    (42.0, 0.0),
    (47.0, 2.1),
    (52.0, 4.2),
]

TOP_ROW = 1.0
BOTTOM_ROW = MUG_Y + 1.0


def _wisp_char(age: float) -> str:
    t = age / CYCLE
    if t < 0.30:
        return "~"
    if t < 0.55:
        return "("
    if t < 0.78:
        return ")"
    return "'"


def compose(index: int, cols=COLS, rows=ROWS):
    g = [[" "] * cols for _ in range(rows)]
    col = [[7] * cols for _ in range(rows)]

    for yy, line in enumerate(MUG):
        for xx, ch in enumerate(line):
            if ch != " ":
                gx, gy = MUG_X + xx, MUG_Y + yy
                if 0 <= gx < cols and 0 <= gy < rows:
                    g[gy][gx] = ch

    # steam: a continuous wavy trail per wisp, texture scrolling upward.
    # Both the sway and the texture use index/TOTAL_FRAMES so the clip loops.
    turn = 2 * math.pi * index / TOTAL_FRAMES
    for x0, phase in WISPS:
        for gy in range(int(TOP_ROW), int(BOTTOM_ROW)):
            u = (BOTTOM_ROW - gy) / (BOTTOM_ROW - TOP_ROW)   # 0 at the cup
            gx = int(round(x0 + 2.0 * math.sin(u * 5.0 + phase + 2 * turn)))
            # thin the trail out as it rises
            if u > 0.55 and (gy + int(x0)) % 3 == 0:
                continue
            if u > 0.85 and (gy + int(x0)) % 2 == 0:
                continue
            t = (u * 2.2 + index / TOTAL_FRAMES * 12.0) % 1.0
            ch = "~" if t < 0.45 else ("(" if t < 0.75 else ")")
            if 0 <= gx < cols and 0 <= gy < rows:
                g[gy][gx] = ch

    return ["".join(r) for r in g], col


def render_frame(index: int, raster=None):
    from typein.ascii_stage import Raster

    if raster is None:
        raster = Raster(COLS, ROWS)
    plain, colours = compose(index)
    return raster.render(plain, [[(c, 0, 0) for c in row] for row in colours])


if __name__ == "__main__":
    from PIL import Image

    from typein.ascii_stage import Raster

    print("total", TOTAL_FRAMES, "frames", round(TOTAL_FRAMES / FPS, 3), "s")
    raster = Raster(COLS, ROWS)
    times = [0.0, 0.7, 1.4, 2.1, 2.8, 3.5]
    sheet = Image.new("RGB", (1920, 1080), (0, 0, 0))
    for i, t in enumerate(times):
        img = render_frame(int(t * FPS), raster)
        sheet.paste(img.resize((640, 360), Image.LANCZOS), ((i % 3) * 640, (i // 3) * 360))
    sheet.save("/tmp/opencode/coffee_sheet.png")
    print("wrote /tmp/opencode/coffee_sheet.png")
