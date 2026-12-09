"""All aboard the anti-hype train -- a type-in essay with generated inserts.

The script has six ``{{ insert ... }}`` cues; they split the text into five
type-in pieces (``FaithA`` ... ``FaithE``).  Each piece is a separate Manim
scene with its own partial-movie cache, so a text edit only rebuilds the piece
it lands in.  The clips between them are listed in ``project.toml``.

Render everything::

    python -m typein render projects/faith-in-a-box
"""

import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
for _p in (ROOT, os.path.join(ROOT, "vendor")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import typein.style  # noqa: F401,E402  (configures the frame, registers the font)
from typein import style  # noqa: E402
from typein.config import load  # noqa: E402
from typein.scene import TypeInScene  # noqa: E402
from typein.style import config  # noqa: E402
from typein.text import load_script  # noqa: E402

PROJECT = load(os.path.join(HERE, "project.toml"))
PROJECT.apply_text_overrides()

config.max_files_cached = PROJECT.data["render"]["partials"]

ITEMS = load_script(PROJECT.script)
CUES = [value for kind, value in ITEMS if kind == "cue"]


def split_segments() -> list[list[str]]:
    segments, current = [], []
    for kind, value in ITEMS:
        if kind == "cue":
            segments.append(current)
            current = []
        else:
            current.append(value)
    segments.append(current)
    return segments


SEGMENTS = split_segments()
EXPECTED_CUES = (
    "insert intro_noise",
    "insert coffee ascii animation",
    "insert salesman",
    "insert salesman_rag",
    "insert images",
    "insert faith fire text",
)
assert tuple(CUES) == EXPECTED_CUES, CUES
# one text block between consecutive inserts; both edge blocks are empty
assert len(SEGMENTS) == len(EXPECTED_CUES) + 1, [len(s) for s in SEGMENTS]
assert not SEGMENTS[0] and not SEGMENTS[-1], [len(s) for s in SEGMENTS]

TEXTS_A = SEGMENTS[1]   # after intro_noise, before the coffee
TEXTS_B = SEGMENTS[2]   # after coffee, before the salesman
TEXTS_C = SEGMENTS[3]   # after salesman, before salesman_rag
TEXTS_D = SEGMENTS[4]   # after salesman_rag, before the images
TEXTS_E = SEGMENTS[5]   # after the images, before the closing fire

BLOCKS = {"FaithA": TEXTS_A, "FaithB": TEXTS_B, "FaithC": TEXTS_C,
          "FaithD": TEXTS_D, "FaithE": TEXTS_E}


class FaithScene(TypeInScene):
    """A piece of the essay: frame-snapped type-in on the 182 BPM pulse."""

    PHRASE = PROJECT.data["text"]["highlight"]
    THOUGHT = style.THOUGHT
    BPM = PROJECT.data["timing"]["bpm"]
    MIN_HOLD = PROJECT.data["timing"]["min_hold"]
    SNAP_FRAMES = True
    LAST_TARGET = None          # hold the last screen to this pulse count
    END_WITH_CURSOR_FADE = False


class FaithA(FaithScene):
    LINES = TEXTS_A


class FaithB(FaithScene):
    LINES = TEXTS_B


class FaithC(FaithScene):
    LINES = TEXTS_C


class FaithD(FaithScene):
    LINES = TEXTS_D


class FaithE(FaithScene):
    LINES = TEXTS_E


def piece_key(name: str) -> str:
    """What a rendered piece depends on, for the render staleness stamp."""
    body = "\n".join(BLOCKS[name])
    return "|".join([
        body,
        str(PROJECT.data["timing"]["bpm"]),
        str(PROJECT.data["timing"]["min_hold"]),
        str(PROJECT.data["text"]["cps"]),
        str(style.frames(PROJECT.data["text"]["fade_out"])),
    ])


if __name__ == "__main__":
    from typein.text import build_screens, screen_stats

    for name, lines in BLOCKS.items():
        stats = screen_stats(build_screens(lines, phrase=FaithScene.PHRASE))
        print(f"{name}: {stats['screens']} screens | rows max {stats['rows_max']} | "
              f"scaled {stats['scaled']} | maxw {stats['max_w']:.2f}")
    print("cues:", CUES)
