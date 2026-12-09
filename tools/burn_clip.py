"""Burn the held line with TerminalTextEffects, in colour, at the type-in layout.

The burn has to start from exactly where Manim left the line, so the glyph grid
is derived from `faith_scene.build_screens` (same font size, same left edge, same
row centres) and each character is drawn per cell in Press Start 2P -- flame
characters (Unicode blocks) fall back to DejaVu Sans Mono.

    python tools/burn_clip.py [out.mp4]
"""
from __future__ import annotations

import os
import random
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "vendor"))

from PIL import Image, ImageDraw, ImageFont

import faith_scene as F

W, H = 1920, 1080
FPS = 30
SEED = 20241207
SOURCE_FRAMES = 100          # the ignite phase; the effect reforms the text after
SGR = re.compile(r"\x1b\[38;2;(\d+);(\d+);(\d+)m(.)\x1b\[0m")
ASCII_ONLY = re.compile(r"[\x20-\x7e]")

PS2P = ImageFont.truetype(os.path.join(HERE, "fonts", "PressStart2P-Regular.ttf"), 64)
MONO = ImageFont.truetype(os.path.join(HERE, "fonts", "DejaVuSansMono-Regular.ttf"), 64)


def w2p(x: float, y: float) -> tuple[float, float]:
    fw, fh = F.config.frame_width, F.config.frame_height
    return (x + fw / 2) / fw * W, (fh / 2 - y) / fh * H


def layout():
    rows, held, _ = F.build_screens([F.TEXTS_D[-1]])[0]
    x0, _ = w2p(held.get_left()[0], 0)
    ys = [w2p(0, r.get_center()[1])[1] for r in held]
    char_w = F.Text("0" * 100, font=F.L.FONT, font_size=F.L.FONT_SIZE).width / 100
    return rows, x0, ys, char_w / F.config.frame_width * W


def burn_cells(rows, n):
    from terminaltexteffects.effects.effect_burn import Burn
    from terminaltexteffects.utils.graphics import Color

    random.seed(SEED)
    e = Burn("\n".join(rows))
    e.effect_config.starting_color = Color("#ffffff")   # match the typed text
    for k, v in (("frame_rate", 0), ("ignore_terminal_dimensions", True),
                 ("canvas_width", max(len(r) for r in rows) + 3),
                 ("canvas_height", len(rows)),
                 ("anchor_text", "c"), ("anchor_canvas", "c")):
        setattr(e.terminal_config, k, v)

    frames = []
    for raw in list(e)[:SOURCE_FRAMES]:
        grid = []
        for line in raw.split("\n"):
            cells = [(m.group(4), (int(m.group(1)), int(m.group(2)), int(m.group(3))))
                     for m in SGR.finditer(line)]
            grid.append(cells)
        frames.append(grid)

    idx = [round(i * (len(frames) - 1) / (n - 1)) for i in range(n)]
    return [frames[i] for i in idx]


def render(grid, rows, x0, ys, char_w, lead):
    img = Image.new("RGB", (W, H), (0, 0, 0))
    d = ImageDraw.Draw(img)
    for r, cells in enumerate(grid):
        if r >= len(ys):
            break
        for c, (ch, col) in enumerate(cells):
            x = x0 + (c - lead + 0.5) * char_w
            font = PS2P if ASCII_ONLY.match(ch) else MONO
            d.text((x, ys[r]), ch, font=font, fill=col, anchor="mm")
    return img


def main(out="media/ascii/burn.mp4"):
    rows, x0, ys, char_w = layout()
    n = round(5 * 60.0 / 182.0 * FPS)          # 5 pulses at 182
    frames = burn_cells(rows, n)

    lead = min((c for grid in frames for cells in grid
                for c, (ch, _) in enumerate(cells) if ch != " "), default=0)
    print(f"rows {len(rows)} | x0 {x0:.1f}px | char_w {char_w:.2f}px | lead col {lead} | "
          f"{n} frames = {n / FPS:.2f}s")

    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo",
                          "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-an", "-c:v", "libx264", "-preset", "medium", "-crf", "18",
                          "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for grid in frames:
        p.stdin.write(render(grid, rows, x0, ys, char_w, lead).tobytes())
    p.stdin.close()
    p.wait()
    print("wrote", out)


if __name__ == "__main__":
    main(*sys.argv[1:])
