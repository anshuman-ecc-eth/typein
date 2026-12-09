"""Horizontal (16:9) type-in video: one script line per screen, Press Start 2P.

Render:
    ./.mamba/envs/.menv/bin/manim legal_semantics.py LegalSemantics

Everything (resolution, frame, font) is configured here, so no CLI quality
flags are needed -- passing -ql/-qh would override the 1080x1920 frame.
"""

import math
import os
import re
import unicodedata

import manimpango
from manim import *

# --- frame: 1920x1080, 16:9 world units -------------------------------------
config.pixel_width = 1920
config.pixel_height = 1080
config.frame_width = 14.222
config.frame_height = 8.0
config.frame_rate = 30

# --- font -------------------------------------------------------------------
HERE = os.path.dirname(os.path.abspath(__file__))
manimpango.register_font(os.path.join(HERE, "fonts", "PressStart2P-Regular.ttf"))
FONT = "Press Start 2P"

# --- look & pacing ----------------------------------------------------------
FONT_SIZE = 34
MAX_W = 12.4          # usable width in world units
MAX_H = 7.0           # usable height in world units
ROW_BUFF = 0.32      # gap between wrapped rows
CPS = 30.0           # characters per second
FADE_OUT = 0.14
GAP = 0.10           # cursor distance from the last typed glyph

# --- music sync -------------------------------------------------------------
# Measured from media/audios/Kevin-MacLeod-Investigations(chosic.com).mp3
# via spectral-flux comb search: 95.0 BPM, downbeat at 0.6s.
BPM = 95.0
BEAT = 60.0 / BPM
MIN_HOLD = 0.90      # never flash a screen for less than this


def _normalize(raw: str) -> str:
    """Fold smart punctuation to ASCII and drop markdown emphasis."""
    s = unicodedata.normalize("NFKD", raw.strip())
    s = (
        s.replace("\u2018", "'").replace("\u2019", "'")
        .replace("\u201c", '"').replace("\u201d", '"')
        .replace("\u2014", "--").replace("\u2013", "-")
        .replace("\u2026", "...")
    )
    s = s.replace("*", "")          # markdown italics/bold markers
    s = re.sub(r"^[-*]\s+", "", s)  # tolerate pasted "- bullet" lines
    s = "".join(ch for ch in s if ch.isascii())
    return " ".join(s.split())


def load_lines(path: str = os.path.join(HERE, "script.txt")) -> list[str]:
    with open(path, encoding="utf-8") as fh:
        lines = [_normalize(ln) for ln in fh]
    return [ln for ln in lines if ln]


PHRASE = "legal semantics"
HILITE = YELLOW       # colour for every unquoted mention of the phrase


def _tokens(text: str) -> list[str]:
    """Split into words, but keep the highlighted phrase atomic so that a line
    break can never fall in the middle of it."""
    words = text.split()
    merged, k = [], 0
    while k < len(words):
        if k + 1 < len(words) and f"{words[k]} {words[k + 1]}".lower() == PHRASE:
            merged.append(f"{words[k]} {words[k + 1]}")
            k += 2
        else:
            merged.append(words[k])
            k += 1
    return merged


def hilite_spans(line: str) -> list[tuple[int, int]]:
    """Character ranges of phrase mentions that are NOT wrapped in quotes."""
    spans = []
    for m in re.finditer(r"legal\s+semantics", line, re.IGNORECASE):
        before = line[m.start() - 1] if m.start() else ""
        after = line[m.end()] if m.end() < len(line) else ""
        if before in "\"'" and after in "\"'":
            continue                      # quoted -> stays white
        spans.append((m.start(), m.end()))
    return spans


def wrap(text: str, max_chars: int) -> list[str]:
    """Balanced word wrap: minimum raggedness (squared slack) via DP."""
    words = _tokens(text)
    n = len(words)
    best = [float("inf")] * (n + 1)
    best[0] = 0.0
    cut = [0] * (n + 1)

    for j in range(1, n + 1):
        for i in range(j - 1, -1, -1):
            row = " ".join(words[i:j])
            forced = i == j - 1          # a single over-long word still fits
            if len(row) > max_chars and not forced:
                break
            slack = max(0, max_chars - len(row)) ** 2
            if j == n:               # don't punish a short final row
                slack = 0
            cost = best[i] + slack
            if cost < best[j]:
                best[j], cut[j] = cost, i

    rows, j = [], n
    while j > 0:
        rows.append(" ".join(words[cut[j]:j]))
        j = cut[j]
    return rows[::-1]


def build_screens():
    """One VGroup of rows per script line, plus the text of each row."""
    char_w = Text("0" * 100, font=FONT, font_size=FONT_SIZE).width / 100
    max_chars = max(8, int(MAX_W / char_w))

    lines = load_lines()
    offset = int(os.environ.get("OFFSET", "0"))
    limit = int(os.environ.get("LIMIT", "0"))
    if offset:
        lines = lines[offset:]
    if limit:
        lines = lines[:limit]

    screens = []
    for line in lines:
        rows = wrap(line, max_chars)
        spans = hilite_spans(line)
        texts, offset = [], 0
        for r in rows:
            t = Text(r, font=FONT, font_size=FONT_SIZE)
            for s, e in spans:
                if s >= offset and e <= offset + len(r):
                    a, b = s - offset, e - offset
                    # Text drops space glyphs, so map char index -> glyph index
                    t[a - r[:a].count(" ") : b - r[:b].count(" ")].set_color(HILITE)
            texts.append(t)
            offset += len(r) + 1
        group = VGroup(*texts)
        group.arrange(DOWN, buff=ROW_BUFF, aligned_edge=LEFT)
        group.move_to(ORIGIN)
        scale = min(1.0, MAX_W / group.width, MAX_H / group.height)
        if scale < 1.0:
            group.scale(scale)
        screens.append((rows, group, scale))
    return screens


class LegalSemantics(Scene):
    def construct(self):
        self.camera.background_color = BLACK
        screens = build_screens()

        state = {"row": None, "tracker": None, "scale": 1.0}

        # one character cell: a block that blinks twice a second
        char_w = Text("0" * 100, font=FONT, font_size=FONT_SIZE).width / 100
        cell_h = Text("H", font=FONT, font_size=FONT_SIZE).height
        cursor = Rectangle(
            width=char_w,
            height=cell_h,
            stroke_width=0,
            fill_color=WHITE,
            fill_opacity=1,
        )

        def cursor_update(m, dt):
            row, tracker = state["row"], state["tracker"]
            if row is None or tracker is None:
                m.set_opacity(0)
                return
            k = int(round(tracker.get_value()))
            scale = state["scale"]
            w, h = char_w * scale, cell_h * scale
            if k <= 0:
                x = row[:1].get_left()[0] - w / 2
            else:
                x = row[:k].get_right()[0] + w / 2
            m.set_width(w)
            m.set_height(h)
            m.move_to([x, row.get_center()[1], 0])
            m.set_opacity(1.0 if int(self.time / 0.5) % 2 == 0 else 0.0)

        cursor.add_updater(cursor_update)
        self.add(cursor)

        for rows, group, scale in screens:
            group.set_opacity(0)
            self.add(group)
            state["scale"] = scale

            for row, text in zip(group, rows):
                tracker = ValueTracker(0)
                state["row"], state["tracker"] = row, tracker

                def reveal(m, tracker=tracker):
                    limit = int(round(tracker.get_value()))
                    for i, glyph in enumerate(m):
                        glyph.set_opacity(1.0 if i < limit else 0.0)

                row.add_updater(reveal)
                self.play(
                    tracker.animate.set_value(len(text)),
                    run_time=len(text) / CPS,
                    rate_func=linear,
                )
                row.clear_updaters()
                row.set_opacity(1)

            # hold the text until the next beat boundary, so the fade-out lands
            # exactly on the beat and the next screen starts typing on the beat
            now = self.time
            target = (math.floor((now + FADE_OUT + MIN_HOLD) / BEAT) + 1) * BEAT
            self.wait(max(0.05, target - FADE_OUT - now))
            state["row"] = None          # cursor off during the fade
            self.play(
                group.animate.set_opacity(0),
                run_time=FADE_OUT,
            )
            self.remove(group)

        self.play(FadeOut(cursor), run_time=0.2)
