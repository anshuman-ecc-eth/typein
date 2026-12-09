"""Full type-in video for the "All Aboard the Anti-Hype Train" script.

No diagrams: one line per screen, typed at the same 30 cps as the earlier
videos, with the schedule anchored to the RetroFuture-Clean bed.  That track's
measured pulse is 182.0 BPM (0.32967 s) -- twice its 91 BPM beat -- and the
cuts are quantised to the pulse, so every transition lands on a real onset.
The ASCII clips and the seven images sit between type-in pieces; each piece is
rendered separately (and cached separately) so a text edit only rebuilds the
piece it touches.

    ./.mamba/envs/.menv/bin/manim faith_scene.py FaithA
    ...
    ./.mamba/envs/.menv/bin/manim faith_scene.py FaithE

Pieces, in order:  intro_noise, FaithA, coffee, FaithB, salesman, FaithC,
salesman_rag, FaithD, images 1-7, FaithE, faith fire.
"""

import math
import os
import sys

import manimpango
from manim import *

HERE = os.path.dirname(os.path.abspath(__file__))
VENDOR = os.path.join(HERE, "vendor")
for _p in (HERE, VENDOR):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import legal_semantics as L  # noqa: E402  (also registers the font + config)

# --- frame: 1920x1080, 16:9 world units -------------------------------------
config.pixel_width = 1920
config.pixel_height = 1080
config.frame_width = 14.222
config.frame_height = 8.0
config.frame_rate = 30
# keep every partial movie file: 5 scenes x ~400 segments, so an edit later
# only rebuilds the screens it actually changes
config.max_files_cached = 4000

FONT = L.FONT
FONT_SIZE = L.FONT_SIZE
MAX_W, MAX_H = L.MAX_W, L.MAX_H
ROW_BUFF = L.ROW_BUFF
CPS = L.CPS
GAP = L.GAP

# Manim advances its clock by ceil(run_time * fps) frames, so an unaligned
# duration silently gains up to a frame per animation.  At 84 BPM that was ~1
# frame per screen; at 182 BPM it walks the cuts off the 0.3297 s grid (~2 s
# over a 66-screen piece).  Snap every duration to whole frames instead.
FPS = config.frame_rate


def _frames(t: float) -> float:
    """Round a duration to a whole number of frames."""
    return max(1, int(round(t * FPS + 1e-6))) / FPS


FADE_OUT = _frames(L.FADE_OUT)

BPM = 182.0
BEAT = 60.0 / BPM
MIN_HOLD = 1.071

HILITE = YELLOW
THOUGHT = GRAY          # the "[...]" asides


# --- script -----------------------------------------------------------------
SCRIPT = os.path.join(HERE, "script_faith.txt")


def load_items():
    """[(kind, text)] with cues kept, bullets stripped."""
    items = []
    with open(SCRIPT, encoding="utf-8") as fh:
        for raw in fh:
            s = raw.strip()
            if not s:
                continue
            if s.startswith("- "):
                s = s[2:].strip()
            if s.startswith("{{"):
                items.append(("cue", s.strip("{}").strip()))
            else:
                items.append(("text", L._normalize(s)))
    return items


ITEMS = load_items()
CUES = [value for kind, value in ITEMS if kind == "cue"]


def split_segments():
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


# --- screens ----------------------------------------------------------------
# --- wrapping ---------------------------------------------------------------
PHRASE = "legal semantics"


def _tokens(text):
    """Words, with every 'legal semantics' kept atomic -- including the
    punctuated forms ('semantics.'), which the shared tokeniser misses."""
    words = text.split()
    merged, k = [], 0
    while k < len(words):
        if (k + 1 < len(words) and words[k].lower() == "legal"
                and words[k + 1].lower().startswith("semantics")):
            merged.append(f"{words[k]} {words[k + 1]}")
            k += 2
        else:
            merged.append(words[k])
            k += 1
    return merged


def wrap(text, max_chars):
    """Balanced word wrap (minimum raggedness), phrase kept atomic."""
    words = _tokens(text)
    n = len(words)
    best = [float("inf")] * (n + 1)
    best[0] = 0.0
    cut = [0] * (n + 1)

    for j in range(1, n + 1):
        for i in range(j - 1, -1, -1):
            row = " ".join(words[i:j])
            forced = i == j - 1
            if len(row) > max_chars and not forced:
                break
            slack = 0 if j == n else max(0, max_chars - len(row)) ** 2
            cost = best[i] + slack
            if cost < best[j]:
                best[j], cut[j] = cost, i

    rows, j = [], n
    while j > 0:
        rows.append(" ".join(words[cut[j]:j]))
        j = cut[j]
    return rows[::-1]


def build_screens(lines):
    char_w = Text("0" * 100, font=FONT, font_size=FONT_SIZE).width / 100
    max_chars = max(8, int(MAX_W / char_w))

    screens = []
    for line in lines:
        rows = wrap(line, max_chars)
        spans = L.hilite_spans(line)
        thought = line.startswith("[")
        texts, offset = [], 0
        for r in rows:
            t = Text(r, font=FONT, font_size=FONT_SIZE)
            if thought:
                t.set_color(THOUGHT)
            for s, e in spans:
                if s >= offset and e <= offset + len(r):
                    a, b = s - offset, e - offset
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


class FaithScene(Scene):
    LINES: list[str] = []
    TEMPO: float = 182.0        # cut grid for this piece
    LAST_TARGET: int | None = None   # hold the last screen to this pulse count

    def construct(self):
        self.camera.background_color = BLACK
        screens = build_screens(self.LINES)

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
                    run_time=_frames(len(text) / CPS),
                    rate_func=linear,
                )
                row.clear_updaters()
                row.set_opacity(1)

            now = self.time
            beat_s = 60.0 / self.TEMPO
            if self.LAST_TARGET is not None and group is screens[-1][1]:
                target = self.LAST_TARGET * beat_s
            else:
                target = (math.floor((now + FADE_OUT + MIN_HOLD) / beat_s) + 1) * beat_s
            target = _frames(target)
            self.wait(max(1.0 / FPS, target - FADE_OUT - now))
            state["row"] = None          # cursor off during the fade
            self.play(group.animate.set_opacity(0), run_time=FADE_OUT)
            self.remove(group)

        # no cursor fade: the piece must end exactly on its last beat
        self.remove(cursor)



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
    """What a rendered piece depends on, for render_faith.sh's staleness stamp."""
    blocks = {"FaithA": TEXTS_A, "FaithB": TEXTS_B, "FaithC": TEXTS_C,
              "FaithD": TEXTS_D, "FaithE": TEXTS_E}
    body = "\n".join(blocks[name])
    return "|".join([body, str(BPM), str(MIN_HOLD), str(CPS), str(FADE_OUT)])


if __name__ == "__main__":
    total = 0.0
    for name, lines in (("A", TEXTS_A), ("B", TEXTS_B), ("C", TEXTS_C),
                        ("D", TEXTS_D), ("E", TEXTS_E)):
        screens = build_screens(lines)
        rows = max(len(r) for r, _, _ in screens)
        scaled = sum(1 for _, _, s in screens if s < 1.0)
        maxw = max(g.width for _, g, _ in screens)
        print(f"{name}: {len(lines)} screens | rows max {rows} | "
              f"scaled {scaled} | maxw {maxw:.2f}")
    print("cues:", CUES)
