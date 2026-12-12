"""Cue demo -- the short cue-board cut, built from the shared example cues."""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
for _p in (ROOT, os.path.join(ROOT, "vendor"),
           os.path.join(ROOT, "projects", "common")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import typein.style  # noqa: F401,E402
from typein.config import load  # noqa: E402
from diagrams import *  # noqa: F401,F403,E402  (registers the shared example cues)
from typein.scene import CueScene  # noqa: E402
from typein.style import config  # noqa: E402

PROJECT = load(os.path.join(HERE, "project.toml"))
PROJECT.apply_text_overrides()
config.max_files_cached = PROJECT.data["render"]["partials"]


class CueDemo(CueScene):
    script_path = str(PROJECT.script)
    PHRASE = PROJECT.data["text"]["highlight"]
    BPM = PROJECT.data["timing"]["bpm"]
    MIN_HOLD = PROJECT.data["timing"]["min_hold"]
