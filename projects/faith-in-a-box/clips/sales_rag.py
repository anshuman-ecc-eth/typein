"""Second salesman clip: the RAG pitch.

Same character, same stage as ``sales_scene`` -- different script.  Each entry
in BUBBLES is one speech bubble, already broken into lines; BEATS is how long
that bubble holds (typing runs at the shared 42 cps).

    python projects/faith-in-a-box/clips/sales_rag.py
    python tools/ascii_clip.py --module projects/faith-in-a-box/clips/sales_rag.py
"""

from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

from sales import BEAT, BPM, COLS, FPS, ROWS, SalesScene

BUBBLES = [
    ["If legal semantics is", "all about identifying", "relevant Sources..."],
    ["then we can dump all", "of them into the", "context window..."],
    ["and ask the model to", "reason from that..."],
    ["which is what RAG is", "in a way, right?"],
    ["Letsgoo Moonboys!"],
]

BEATS = [5, 5, 4, 4, 4]

SCENE = SalesScene(BUBBLES, beats=BEATS)
TOTAL_BEATS = SCENE.total_pulses
TOTAL_FRAMES = SCENE.total_frames


def compose(index: int, cols=COLS, rows=ROWS):
    return SCENE.compose(index, cols, rows)


def render_frame(index: int, raster=None):
    return SCENE.render_frame(index, raster)


if __name__ == "__main__":
    import sys

    from PIL import Image

    ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
    sys.path.insert(0, ROOT)
    from typein.ascii_stage import Raster

    print("total", TOTAL_FRAMES, "frames", round(TOTAL_FRAMES / FPS, 3), "s",
          "|", TOTAL_BEATS, "beats")
    raster = Raster(COLS, ROWS)
    times = [0.4, 3.0, 5.5, 8.5, 12.0, 16.5]
    sheet = Image.new("RGB", (1920, 1080), (0, 0, 0))
    for i, tt in enumerate(times):
        img = render_frame(min(int(tt * FPS), TOTAL_FRAMES - 1), raster)
        sheet.paste(img.resize((960, 540), Image.LANCZOS), ((i % 2) * 960, (i // 2) * 540))
    sheet.save("/tmp/opencode/rag_sheet.png")
    print("wrote /tmp/opencode/rag_sheet.png")
