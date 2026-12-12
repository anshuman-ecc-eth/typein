"""Version update (hyvmind.app, 0.22.0) -- a type-in changelog with inserts.

The script has seven ``{{ insert clip N }}`` cues; they split the text into
eight type-in pieces (``UpdateA`` ... ``UpdateH``).  Each piece is a separate
Manim scene with its own partial-movie cache, so a text edit only rebuilds the
piece it lands in.  The 30 fps copies of the clips are listed in
``project.toml``.

Render everything::

    ./render_version_update.sh
"""

import json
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
EXPECTED_CUES = tuple(f"insert clip {i}" for i in range(1, 8))
assert tuple(CUES) == EXPECTED_CUES, CUES
assert len(SEGMENTS) == len(EXPECTED_CUES) + 1, [len(s) for s in SEGMENTS]
assert all(SEGMENTS), [len(s) for s in SEGMENTS]

BLOCKS = {
    f"Update{chr(ord('A') + i)}": segment
    for i, segment in enumerate(SEGMENTS)
}


class VersionScene(TypeInScene):
    """A piece of the changelog: frame-snapped type-in on the 108 BPM grid."""

    PHRASE = PROJECT.data["text"]["highlight"]
    THOUGHT = style.THOUGHT
    BPM = PROJECT.data["timing"]["bpm"]
    MIN_HOLD = PROJECT.data["timing"]["min_hold"]
    SNAP_FRAMES = True
    LAST_TARGET = None          # hold the last screen to this pulse count
    END_WITH_CURSOR_FADE = False


class UpdateA(VersionScene):
    LINES = BLOCKS["UpdateA"]


class UpdateB(VersionScene):
    LINES = BLOCKS["UpdateB"]


class UpdateC(VersionScene):
    LINES = BLOCKS["UpdateC"]


class UpdateD(VersionScene):
    LINES = BLOCKS["UpdateD"]


class UpdateE(VersionScene):
    LINES = BLOCKS["UpdateE"]


class UpdateF(VersionScene):
    LINES = BLOCKS["UpdateF"]


class UpdateG(VersionScene):
    LINES = BLOCKS["UpdateG"]


class UpdateH(VersionScene):
    LINES = BLOCKS["UpdateH"]


def piece_key(name: str) -> str:
    """What a rendered piece depends on, for the render staleness stamp."""
    return "|".join([
        "\n".join(BLOCKS[name]),
        json.dumps(PROJECT.data["text"], sort_keys=True),
        json.dumps(PROJECT.data["timing"], sort_keys=True),
    ])


if __name__ == "__main__":
    from typein.text import build_screens, screen_stats

    for name, lines in BLOCKS.items():
        stats = screen_stats(build_screens(lines, phrase=VersionScene.PHRASE))
        print(f"{name}: {stats['screens']} screens | rows max {stats['rows_max']} | "
              f"scaled {stats['scaled']} | maxw {stats['max_w']:.2f}")
    print("cues:", CUES)
