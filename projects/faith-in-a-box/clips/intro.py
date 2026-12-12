"""Intro card: static resolving into the title through TTE's rings.

The title is a *character grid* drawn in Press Start 2P, not a bitmap, because
TerminalTextEffects moves the letters themselves: they break out of the static,
form spinning rings, and settle back into "All Aboard / the Anti-Hype Train".
Press Start 2P advances exactly one em per character, so the grid is square and
each glyph fills its cell.

    python projects/faith-in-a-box/clips/intro.py           # contact sheet
    python tools/ascii_clip.py --module projects/faith-in-a-box/clips/intro.py
"""

from __future__ import annotations

import math
import os
import random
import re
import sys
from random import choice, random as rand

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
VENDOR = os.path.join(ROOT, "vendor")
if VENDOR not in sys.path:
    sys.path.insert(0, VENDOR)

PRESS_START = os.path.join(ROOT, "fonts", "PressStart2P-Regular.ttf")

COLS, ROWS = 21, 11
WIDTH, HEIGHT = 1920, 1080
FPS = 30
BPM = 182.0                 # RetroFuture-Clean pulse (2x its 91 BPM beat)
BEAT = 60.0 / BPM
CHOREO = 2                  # one choreography beat = 2 pulses

LINE1 = "All Aboard"
LINE2 = "the Anti-Hype Train"
TEXT_SIZE = 91              # advance = size for Press Start 2P
CELL_W = WIDTH / COLS
CELL_H = HEIGHT / ROWS

# the clip keeps the 24-pulse length the assembly expects
# the title lands on frame 330 = 11.0 s; the rings run at their natural speed
# (60 fps source -> every other frame) up to that point
NOISE_FRAMES = 40
RING_FRAMES = 290
HOLD_FRAMES = 66          # title held from 11.0 s to the cut at 13.2 s
TOTAL_FRAMES = NOISE_FRAMES + RING_FRAMES + HOLD_FRAMES
TOTAL_BEATS = 40

SEED = 20241207
POOL = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789#$%&*+-=<>/?!"
ANSI = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]")

_rings = None
_font = None
_dx = None


def _glyph_font():
    global _font
    if _font is None:
        _font = ImageFont.truetype(PRESS_START, TEXT_SIZE)
    return _font


def ring_grids() -> list[str]:
    """The tail of TTE's Rings, sampled to RING_FRAMES grids.

    The effect opens on the finished text, disperses it and re-forms; only the
    last settle is wanted, because the static supplies the entrance.
    """
    global _rings
    if _rings is not None:
        return _rings

    from terminaltexteffects.effects.effect_rings import Rings

    random.seed(SEED)
    effect = Rings(f"{LINE1}\n{LINE2}")
    effect.terminal_config.frame_rate = 0
    effect.terminal_config.no_color = True
    effect.terminal_config.ignore_terminal_dimensions = True
    effect.terminal_config.canvas_width = COLS
    effect.terminal_config.canvas_height = ROWS
    effect.terminal_config.anchor_text = "c"
    effect.terminal_config.anchor_canvas = "c"
    raw = [ANSI.sub("", frame) for frame in effect]

    # the effect settles twice: on the opening text and at the end.  Play the
    # closing settle, taking the 2 * RING_FRAMES frames before it so the rings
    # run at their own speed when every other frame is dropped.
    target = [LINE1, LINE2]
    settled = [[l.strip() for l in f.split("\n") if l.strip()] == target
               for f in raw]
    last = next(i for i in range(len(raw) - 1, -1, -1) if settled[i])
    while last > 0 and settled[last - 1]:
        last -= 1
    first = max(0, last - 2 * RING_FRAMES + 1)
    # sample explicitly so the last frame taken is the settled one
    idx = [first + round(i * (last - first) / (RING_FRAMES - 1))
           for i in range(RING_FRAMES)]
    _rings = [raw[i] for i in idx]
    _rings[-1] = raw[last]
    return _rings


def _colour(x: float, y: float, heat: float) -> tuple[int, int, int]:
    """White at rest, warm towards the edges while the letters are in motion."""
    d = math.hypot(x / WIDTH - 0.5, (y / HEIGHT - 0.5) * (HEIGHT / WIDTH))
    t = min(1.0, d / 0.55) * heat
    return (255, int(255 - 140 * t), int(255 - 235 * t))


def _offset() -> float:
    """TTE's anchoring leaves the title a cell off-centre; correct it once."""
    global _dx
    if _dx is None:
        cols = [c for row in ring_grids()[-1].split("\n")
                for c, ch in enumerate(row) if ch != " "]
        _dx = WIDTH / 2 - ((min(cols) + max(cols) + 1) / 2) * CELL_W
    return _dx


def _draw(img: Image.Image, grid: str, heat: float) -> Image.Image:
    draw = ImageDraw.Draw(img)
    font = _glyph_font()
    dx = _offset()
    for r, row in enumerate(grid.split("\n")):
        for c, ch in enumerate(row):
            if ch == " ":
                continue
            x = (c + 0.5) * CELL_W + dx
            y = (r + 0.5) * CELL_H
            draw.text((x, y), ch, font=font, fill=_colour(x, y, heat), anchor="mm")
    return img


def _noise_grid(k: int) -> str:
    density = 0.26 * (1.0 - k / NOISE_FRAMES)
    return "\n".join(
        "".join(choice(POOL) if rand() < density else " " for _ in range(COLS))
        for _ in range(ROWS)
    )


def render_frame(index: int, raster=None):
    img = Image.new("RGB", (WIDTH, HEIGHT), (0, 0, 0))
    if index < NOISE_FRAMES:
        return _draw(img, _noise_grid(index), 0.0)

    rings = ring_grids()
    k = index - NOISE_FRAMES
    if k < len(rings):
        return _draw(img, rings[k], 1.0 - k / max(1, len(rings) - 1))
    return _draw(img, rings[-1], 0.0)


if __name__ == "__main__":
    from PIL import Image as _Image

    print("total", TOTAL_FRAMES, "frames", round(TOTAL_FRAMES / FPS, 3), "s",
          "|", TOTAL_BEATS, "pulses")
    print("grid", COLS, "x", ROWS, "cells,", round(CELL_W, 2), "x",
          round(CELL_H, 2), "px |", TEXT_SIZE, "px Press Start 2P")
    times = [0.3, 1.0, 4.0, 7.0, 10.0, 11.2, 12.6, 13.1]
    sheet = _Image.new("RGB", (1920, 1080), (0, 0, 0))
    for i, tt in enumerate(times):
        img = render_frame(min(int(tt * FPS), TOTAL_FRAMES - 1))
        sheet.paste(img.resize((480, 270), _Image.LANCZOS),
                    ((i % 4) * 480, (i // 4) * 270))
    sheet.save("/tmp/opencode/intro_sheet.png")
    print("wrote /tmp/opencode/intro_sheet.png")
