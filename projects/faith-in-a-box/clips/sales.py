"""ASCII salesman: hand-drawn character art + typed speech bubbles.

The reference (asciinema 569727 -- the asciimation.co.nz Star Wars cast) is a
67x13 terminal playing hand-drawn character art with captions beside it: a
handful of drawings swapped on a beat, no tweening inside a frame.  This
follows that idea at video size.

The character is one ASCII drawing, 26x26 cells.  Poses are complete drawings
too (the same body with the arm raised), so "movement" is a frame swap plus a
small vertical offset -- exactly how the reference animates.  The bubble's box
is part of the character grid; its text is drawn in pixels on top with Pixelify
Sans at video size, typed in one character at a time.

    python projects/faith-in-a-box/clips/sales.py           # contact sheet
    python tools/ascii_clip.py --module projects/faith-in-a-box/clips/sales.py
"""

from __future__ import annotations

import os
from math import ceil

from PIL import ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

COLS, ROWS = 100, 30
FPS = 30
BPM = 182.0                 # RetroFuture-Clean pulse (2x its 91 BPM beat)
BEAT = 60.0 / BPM
CHOREO = 2                  # one choreography beat = 2 pulses

WHITE = 7
YELLOW = 7            # white: the clips are monochrome

# sprite placement
SPRITE_X, SPRITE_Y = 2, 4
SPRITE_W = 26

# dialog is drawn in pixels on top of the character grid: Pixelify Sans at
# video size, so the bubble reads like a speech bubble rather than a terminal
# box.  The box itself is still ASCII.
BUBBLE_X, BUBBLE_CY = 36, 11
TEXT_FONT = os.path.join(ROOT, "fonts", "PixelifySans.ttf")
TEXT_SIZE = 84
TEXT_PAD_X, TEXT_PAD_Y = 44, 36
TEXT_GAP = 10
CELL_W, CELL_H = 1920 / COLS, 1080 / ROWS

_FONT = None


def text_font(size: int = TEXT_SIZE):
    global _FONT
    if _FONT is None:
        _FONT = ImageFont.truetype(TEXT_FONT, size)
    return _FONT

# The standing pose.  '||' is the tie (recoloured), '\\__/' is the mouth.
STAND = r"""
          .------.
         /        \
        |   _  _   |
        |   o  o   |
        |    __    |
        |   \__/   |
         \  ____  /
          '------'
            _||_
      _____/    \_____
     /   /  ||  \   \
    /   /   ||   \   \
   /   /    ||    \   \
  |   |     ||     |   |
  |   |            |   |
  |   |            |   |
  |   |            |   |
   \   \          /   /
    \   \________/   /
     '---'--------'---'
          |      |
          |      |
          |      |
          |      |
        __|      |__
       |___|    |___|
""".strip("\n").split("\n")

# The same body with the right arm up.  Swapping this in for a beat reads as a
# wave; the body, legs and tie are identical, so the cut is invisible.
WAVE = r"""
          .------.          ___
         /        \        /   \
        |   _  _   |      |     |
        |   o  o   |      |     |
        |    __    |       \    |
        |   \__/   |        |   |
         \  ____  /         |   |
          '------'          |   |
            _||_           /   /
      _____/    \_____    /   /
     /   /  ||  \   \____/   /
    /   /   ||   \          /
   /   /    ||    \        /
  |   |     ||     |      /
  |   |            |     /
  |   |            |    /
  |   |            |   /
   \   \          /   /
    \   \________/   /
     '---'--------'---'
          |      |
          |      |
          |      |
          |      |
        __|      |__
       |___|    |___|
""".strip("\n").split("\n")


def _spans(art, needle):
    for y, row in enumerate(art):
        i = row.find(needle)
        if i >= 0:
            return y, i
    return None, None


def sprite(art, *, mouth_open: bool):
    """Copy of an art with the mouth swapped and the tie marked yellow."""
    rows = [list(r) for r in art]
    my, mx = _spans(art, "\\__/")
    if my is None:
        my, mx = _spans(art, "'--'")
    if my is not None:
        mouth = "\\__/" if mouth_open else "'--'"
        for k, ch in enumerate(mouth):
            if mx + k < len(rows[my]):
                rows[my][mx + k] = ch
    return rows


def tie_cells(art):
    """Every cell of the tie strip, so the caller can colour it."""
    out = []
    for y, row in enumerate(art):
        i = row.find("||")
        if i >= 0:
            out.append((y, i))
            out.append((y, i + 1))
    return out


# --- speech bubbles ---------------------------------------------------------
def bubble_layout(lines, font, width):
    ascent, descent = font.getmetrics()
    line_h = ascent + descent + TEXT_GAP
    block_h = (len(lines) - 1) * line_h + ascent + descent
    height = ceil((block_h + 2 * TEXT_PAD_Y) / CELL_H) + 2
    return height, line_h


def draw_box(g, col, x, y, width, height):
    def put(xx, yy, ch, colour=WHITE):
        if 0 <= yy < len(g) and 0 <= xx < len(g[yy]):
            g[yy][xx] = ch
            col[yy][xx] = colour

    put(x, y, ".")
    for i in range(1, width - 1):
        put(x + i, y, "-")
    put(x + width - 1, y, ".")
    for i in range(1, height):
        put(x, y + i, "(")
        put(x + width - 1, y + i, ")")
    put(x, y + height, "'")
    for i in range(1, width - 1):
        put(x + i, y + height, "-")
    put(x + width - 1, y + height, "'")
    # short comic tail hanging under the bottom-left corner
    put(x + 2, y + height + 1, "/")
    put(x + 1, y + height + 2, "/")


def _reveal(lines, n):
    out = []
    for line in lines:
        out.append(line[:max(0, n)])
        n -= len(line)
    return out


# --- timeline ---------------------------------------------------------------
class SalesScene:
    """One salesman clip: a list of bubbles and how many beats each holds."""

    def __init__(self, bubbles, *, beats=None, intro_beats=2, outro_beats=2,
                 type_cps=42.0):
        self.bubbles = [list(b) for b in bubbles]
        self.beats = list(beats) if beats is not None else [4] * len(self.bubbles)
        assert len(self.beats) == len(self.bubbles)
        self.intro_beats = intro_beats
        self.outro_beats = outro_beats
        self.type_cps = type_cps
        self.total_beats = intro_beats + sum(self.beats) + outro_beats
        self.total_pulses = self.total_beats * CHOREO
        self.total_frames = round(self.total_pulses * BEAT * FPS)
        self.width = self._bubble_width()

    def _bubble_width(self):
        font = text_font()
        widest = max(font.getlength(line)
                     for lines in self.bubbles for line in lines)
        return ceil((widest + 2 * TEXT_PAD_X) / CELL_W) + 1

    def locate(self, beat):
        """(bubble index, beats into it); index -1 during the intro."""
        t = beat - self.intro_beats
        if t < 0:
            return -1, 0.0
        for k, b in enumerate(self.beats):
            if t < b:
                return k, t
            t -= b
        return len(self.beats) - 1, self.beats[-1] + t

    def compose(self, index: int, cols=COLS, rows=ROWS):
        """Character grid + bubble box; returns (plain, colours, text plan)."""
        g = [[" "] * cols for _ in range(rows)]
        col = [[7] * cols for _ in range(rows)]
        t = index / FPS
        beat = t / BEAT / CHOREO
        k, local = self.locate(beat)

        # hop at every beat, bigger launch at each new bubble
        bob = 0 if int(beat) % 2 else -1
        jump = 0
        if k >= 0 and local < 0.8:
            jump = -2 if local < 0.45 else -1

        waving = beat < self.intro_beats or (k >= 0 and (local < 1.4 or bool(jump)))
        art = WAVE if waving else STAND
        mouth_open = int(index / 4) % 3 != 2   # talk two frames, close one
        y0 = SPRITE_Y + bob + jump

        for yy, row in enumerate(sprite(art, mouth_open=mouth_open)):
            for xx, ch in enumerate(row):
                if ch == " ":
                    continue
                gx, gy = SPRITE_X + xx, y0 + yy
                if 0 <= gx < cols and 0 <= gy < rows:
                    g[gy][gx] = ch

        if art is not STAND:
            for (yy, xx) in tie_cells(art):
                gx, gy = SPRITE_X + xx, y0 + yy
                if 0 <= gx < cols and 0 <= gy < rows:
                    col[gy][gx] = YELLOW

        text = None
        if k >= 0:
            font = text_font()
            lines = self.bubbles[k]
            width = self.width
            height, line_h = bubble_layout(lines, font, width)
            y = max(2, BUBBLE_CY - height // 2)
            draw_box(g, col, BUBBLE_X, y, width, height)
            text = {
                "full": lines,
                "shown": _reveal(lines, int(local * BEAT * CHOREO * self.type_cps)),
                "box": (BUBBLE_X * CELL_W, y * CELL_H,
                        width * CELL_W, height * CELL_H),
                "line_h": line_h,
            }

        return ["".join(r) for r in g], col, text

    def render_frame(self, index: int, raster=None):
        """Full 1920x1080 frame: ASCII grid + Pixelify Sans dialog."""
        from typein.ascii_stage import Raster

        plain, col, text = self.compose(index)
        if raster is None:
            raster = Raster(COLS, ROWS)
        img = raster.render(plain, [[(c, 0, 0) for c in row] for row in col])
        if text:
            draw = ImageDraw.Draw(img)
            font = text_font()
            ascent, descent = font.getmetrics()
            left, top, box_w, box_h = text["box"]
            block_h = (len(text["full"]) - 1) * text["line_h"] + ascent + descent
            inner_left = left + CELL_W
            inner_w = box_w - 2 * CELL_W
            y = top + CELL_H + ((box_h - 2 * CELL_H) - block_h) / 2 + ascent
            for i, (full, shown) in enumerate(zip(text["full"], text["shown"])):
                x = inner_left + (inner_w - font.getlength(full)) / 2
                if shown:
                    draw.text((x, y + i * text["line_h"]), shown,
                              font=font, fill=(255, 255, 255), anchor="ls")
        return img


BUBBLES = [
    ["Our chatbots can", "generate legal", "interpretations for you!"],
    ["Lawyers will become", "obsolete!"],
    ["Much savings,", "very wow!"],
    ["Stonks up,", "efforts down!"],
    ["Let's fry em,", "woohoo!"],
]
SCENE = SalesScene(BUBBLES)
TOTAL_BEATS = SCENE.total_pulses
TOTAL_FRAMES = SCENE.total_frames
TYPE_CPS = SCENE.type_cps


def compose(index: int, cols=COLS, rows=ROWS):
    return SCENE.compose(index, cols, rows)


def render_frame(index: int, raster=None):
    return SCENE.render_frame(index, raster)


if __name__ == "__main__":
    import sys

    from PIL import Image

    sys.path.insert(0, ROOT)
    from typein.ascii_stage import Raster

    print("total", TOTAL_FRAMES, "frames", round(TOTAL_FRAMES / FPS, 3), "s",
          "|", TOTAL_BEATS, "beats")
    raster = Raster(COLS, ROWS)
    times = [0.5, 3.0, 7.0, 11.0, 15.0, 16.4]
    sheet = Image.new("RGB", (1920, 1080), (0, 0, 0))
    for i, tt in enumerate(times):
        img = render_frame(min(int(tt * FPS), TOTAL_FRAMES - 1), raster)
        sheet.paste(img.resize((960, 540), Image.LANCZOS), ((i % 2) * 960, (i // 2) * 540))
    sheet.save("/tmp/opencode/sales_sheet.png")
    print("wrote /tmp/opencode/sales_sheet.png")
