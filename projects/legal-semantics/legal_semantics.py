"""Legal semantics cannot be automated -- a plain type-in essay.

Rendered from ``project.toml``::

    python -m typein render projects/legal-semantics

A preview of the first five screens without touching the master::

    LIMIT=5 manim projects/legal-semantics/legal_semantics.py LegalSemantics
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
for _p in (ROOT, os.path.join(ROOT, "vendor")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import typein.style  # noqa: F401,E402  (configures the frame, registers the font)
from typein.config import load  # noqa: E402
from typein.scene import TypeInScene  # noqa: E402
from typein.text import load_lines  # noqa: E402

PROJECT = load(os.path.join(HERE, "project.toml"))
PROJECT.apply_text_overrides()

LINES = load_lines(PROJECT.script)


class LegalSemantics(TypeInScene):
    LINES = LINES
    PHRASE = PROJECT.data["text"]["highlight"]
    BPM = PROJECT.data["timing"]["bpm"]
    MIN_HOLD = PROJECT.data["timing"]["min_hold"]
