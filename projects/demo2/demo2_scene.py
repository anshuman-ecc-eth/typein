"""Demo2 -- the cue-board essay: type-in sentences with animated diagrams.

The cues in ``script.txt`` are prose descriptions of a diagram transformation.
Each one is matched, after normalisation, to a registered implementation in
this module or in the shared :mod:`diagrams` example module.  A cue with no
implementation is a hard error.

Render::

    python -m typein render projects/demo2
"""

from __future__ import annotations

import math
import os
import sys

import numpy as np
from manim import *

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
for _p in (ROOT, os.path.join(ROOT, "vendor"),
           os.path.join(ROOT, "projects", "common")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import typein.style  # noqa: F401,E402  (configures the frame, registers the font)
from typein import style  # noqa: E402
from typein.board import *  # noqa: F401,F403,E402
from typein.config import load  # noqa: E402
from diagrams import *  # noqa: F401,F403,E402  (registers the shared example cues)
from typein.scene import CueScene  # noqa: E402
from typein.style import config  # noqa: E402

PROJECT = load(os.path.join(HERE, "project.toml"))
PROJECT.apply_text_overrides()
config.max_files_cached = PROJECT.data["render"]["partials"]

SCRIPT = str(PROJECT.script)

def place_board(b, x, top):
    b.group.move_to([x, top - b.group.height / 2, 0])
    b.center_x = b.group.get_center()[0]
    b.top = b.border.get_top()[1]


def make_dot(center, color, radius=0.09):
    return Circle(
        radius=radius, fill_color=color, fill_opacity=1, stroke_width=0
    ).move_to(center)


def add_pulse(scene, dot, phase):
    center = dot.get_center().copy()
    base = dot.width

    def upd(m, dt):
        s = 1 + 0.22 * math.sin(2 * math.pi * (scene.time / 1.4 + phase))
        m.set_width(base * s)
        m.set_height(base * s)
        m.move_to(center)

    dot.add_updater(upd)


def make_glow(center):
    return Circle(
        radius=0.22, fill_color=YELLOW, fill_opacity=0.22, stroke_width=0
    ).move_to(center)


def yellow_dot(scene, dot, glow, run_time):
    scene.play(
        dot.animate.set_fill(YELLOW, 1),
        FadeIn(glow, scale=0.5),
        run_time=run_time,
    )
    glow.add_updater(lambda m, dt: m.set_opacity(0.14 + 0.14 * math.sin(scene.time * 4)))


# --------------------------------------------------------------------------
# Cue 5: the first single filter


@cue(
    "Animate five little pulsing cyan dots inside the box Random Meaningful "
    "Objects. Animate 3 pink pulsing dots inside the box Legal Semantics. Draw a "
    "straight vertical dashed line between Random Meaningful Objects and Legal "
    'Semantics. Label this line "The Sources". The label should be horizontal and '
    "it should sit above the vertical line. Animate five lines that start from "
    "each of the cyan dots and move towards Legal Semantics. But two of them stop "
    "at the vertical dashed line. Three of them get through and meet each one of "
    "the pink pulsing dots. When the line from the cyan dots reaches the pink "
    "dots, the latter become glowing yellow dots."
)
def cue_sources(scene, state):
    left = state["board"]
    right = state["right"]
    random_box = state["random"]

    fade_in_boards(scene, [left, right, random_box], 0.28 * CUE_SLOW)

    x_line = 0.0
    y_top = right.border.get_top()[1]
    y_bot = random_box.border.get_bottom()[1]
    dash_group = make_dashes([x_line, y_top, 0], [x_line, y_bot, 0], 0.09, 0.09)
    for d in dash_group:
        d.set_z_index(1)
    scene.play(
        LaggedStart(*[Create(d) for d in dash_group], lag_ratio=0.1),
        run_time=0.20 * CUE_SLOW,
    )
    scene.add(dash_group)

    label = Text("The Sources", font=FONT, font_size=10)
    label.move_to([x_line, y_top + 0.17, 0])
    label.set_z_index(2)
    scene.play(FadeIn(label, shift=DOWN * 0.05), run_time=0.15 * CUE_SLOW)

    cyan_left = random_box.border.get_left()[0]
    cyan_right = random_box.border.get_right()[0]
    cyan_y = random_box.border.get_bottom()[1] + 0.32
    cyan_dots = VGroup(
        *[
            make_dot(
                [cyan_left + (cyan_right - cyan_left) * (i + 0.5) / 5, cyan_y, 0],
                CYAN,
                0.09,
            )
            for i in range(5)
        ]
    )
    pink_y = right.border.get_bottom()[1] + 0.55
    pink_dots = VGroup(
        *[
            make_dot([x, pink_y, 0], PINK, 0.10)
            for x in (-5.2, -4.3, -3.4)
        ]
    )
    for d in list(cyan_dots) + list(pink_dots):
        d.set_z_index(3)

    scene.play(
        LaggedStart(*[GrowFromCenter(d) for d in cyan_dots], lag_ratio=0.2),
        run_time=0.35 * CUE_SLOW,
    )
    scene.play(
        LaggedStart(*[GrowFromCenter(d) for d in pink_dots], lag_ratio=0.25),
        run_time=0.30 * CUE_SLOW,
    )
    for i, d in enumerate(cyan_dots):
        add_pulse(scene, d, i * 0.18)
    for i, d in enumerate(pink_dots):
        add_pulse(scene, d, 0.5 + i * 0.2)

    blocked = []
    for i in (1, 3):
        y = cyan_dots[i].get_center()[1]
        line = Line(
            cyan_dots[i].get_center(), [x_line, y, 0], stroke_width=2, color=WHITE
        )
        line.set_z_index(2)
        blocked.append(line)
    scene.play(*[Create(l) for l in blocked], run_time=0.30 * CUE_SLOW)

    passing, glows = [], []
    for ci, pi in ((0, 0), (2, 1), (4, 2)):
        line = Line(
            cyan_dots[ci].get_center(),
            pink_dots[pi].get_center(),
            stroke_width=2,
            color=WHITE,
        )
        line.set_z_index(2)
        scene.play(Create(line), run_time=0.25 * CUE_SLOW)
        passing.append(line)
        glow = make_glow(pink_dots[pi])
        glow.set_z_index(2)
        scene.add(glow)
        yellow_dot(scene, pink_dots[pi], glow, 0.18 * CUE_SLOW)
        glows.append(glow)

    effects = [
        dash_group,
        label,
        *cyan_dots,
        *pink_dots,
        *blocked,
        *passing,
        *glows,
    ]
    background = [
        left.group,
        right.group,
        random_box.group,
        cyan_dots,
        pink_dots,
        *blocked,
        *passing,
        *glows,
    ]
    base = [left.group, right.group, random_box.group, *effects]
    state["dash_group"] = dash_group
    state["dash_label"] = label
    state["y_top"] = y_top
    state["y_bot"] = y_bot
    state["line_center_y"] = (y_top + y_bot) / 2
    state["background_mobjects"] = background
    state["background_captured"] = capture_opacities(background)
    state["filter_base_mobjects"] = base
    state["filter_base_captured"] = capture_opacities(base)
    state["active_group"] = VGroup(*base)
    state["remove_list"] = base


# --------------------------------------------------------------------------
# Cue 6: green Sources line + parallel purple line


@cue(
    "Change the colour of the the Sources dashed line to green. Also change the "
    "colour of the label. Add another dashed line parallel to it, next to it. "
    "It's colour should be purple. Leave it unlabelled for now."
)
def cue_two_lines(scene, state):
    fade_in_captured(
        scene, state["filter_base_mobjects"], state["filter_base_captured"],
        0.25 * CUE_SLOW,
    )
    dash = state["dash_group"]
    label = state["dash_label"]
    y_top, y_bot = state["y_top"], state["y_bot"]

    scene.play(
        *[
            d.animate.shift(LEFT * 0.22).set_stroke(GREEN_SPIRAL)
            for d in dash
        ],
        label.animate.set_color(GREEN_SPIRAL),
        run_time=0.18 * CUE_SLOW,
    )

    purple = make_dashes([0.22, y_top, 0], [0.22, y_bot, 0], 0.09, 0.09)
    for d in purple:
        d.set_stroke(PURPLE_SPIRAL)
        d.set_z_index(1)
    scene.play(
        LaggedStart(*[Create(d) for d in purple], lag_ratio=0.1),
        run_time=0.20 * CUE_SLOW,
    )
    scene.add(purple)

    base = state["filter_base_mobjects"] + [purple]
    state["dash_group_purple"] = purple
    state["filter_base_mobjects"] = base
    state["filter_base_captured"] = capture_opacities(base)
    state["active_group"] = VGroup(*base)
    state["remove_list"] = base


# --------------------------------------------------------------------------
# Cue 7: dual-colour net


@cue(
    "Make all other objects apart from the Sources line and the purple line next "
    "to it, 70% transparent. Expand and transform the two dashed lines into a "
    "dual coloured neural net that spreads across the screen. Make sure green and "
    "purple signals are randomly passing between different nodes of this net."
)
def cue_dual_net(scene, state):
    fade_in_captured(
        scene, state["filter_base_mobjects"], state["filter_base_captured"], 0.25 * CUE_SLOW
    )
    fade_factor_captured(scene, state["background_captured"], 1.0, 0.3, 0.15 * CUE_SLOW)

    positions, edges, adjacency = build_web_graph()
    edge_mobs, node_mobs = {}, []
    for i, j in edges:
        color = GREEN_SPIRAL if (i + j) % 2 == 0 else PURPLE_SPIRAL
        edge_mobs[(i, j)] = Line(
            positions[i], positions[j], stroke_width=1.2, stroke_opacity=0.5, color=color
        )
    for i, p in enumerate(positions):
        color = GREEN_SPIRAL if i % 2 == 0 else PURPLE_SPIRAL
        node_mobs.append(
            Circle(
                radius=0.075 if i % 4 == 0 else 0.05,
                fill_color=color,
                fill_opacity=0.9,
                stroke_width=0,
            ).move_to(p)
        )

    green_axis = state["dash_group"].copy()
    green_axis.rotate(PI / 2)
    green_axis.stretch_to_fit_width(13.4)
    green_axis.move_to(ORIGIN)

    purple_axis = state["dash_group_purple"].copy()
    purple_axis.stretch_to_fit_height(7.4)
    purple_axis.move_to(ORIGIN)

    scene.play(
        Transform(state["dash_group"], green_axis),
        Transform(state["dash_group_purple"], purple_axis),
        FadeOut(state["dash_label"]),
        run_time=0.45 * CUE_SLOW,
    )
    axes_group = VGroup(state["dash_group"], state["dash_group_purple"])

    web_group = VGroup(*edge_mobs.values(), *node_mobs)
    web_group.scale(0.01, about_point=ORIGIN)
    web_group.set_opacity(0)
    scene.add(web_group)
    scene.play(
        web_group.animate.scale(100, about_point=ORIGIN).set_opacity(1),
        run_time=0.75 * CUE_SLOW,
    )

    signals = []
    states = []
    for k in range(10):
        color = GREEN_SPIRAL if k % 2 == 0 else PURPLE_SPIRAL
        dot = make_dot([0, 0, 0], color, 0.055)
        dot.set_z_index(4)
        sig = Signal(dot, positions, adjacency, random.Random(8100 + k))
        signals.append(dot)
        states.append(sig)
    scene.play(
        LaggedStart(*[GrowFromCenter(s) for s in signals], lag_ratio=0.1),
        run_time=0.25 * CUE_SLOW,
    )
    for s, sig in zip(signals, states):
        s.add_updater(sig.update)
    signal_group = VGroup(*signals)
    scene.add(signal_group)

    web_mobjects = state["background_mobjects"] + [
        axes_group,
        web_group,
        signal_group,
    ]
    state["axes_group"] = axes_group
    state["web_group"] = web_group
    state["signal_group"] = signal_group
    state["signals"] = signals
    state["web_mobjects"] = web_mobjects
    state["web_captured"] = capture_opacities(web_mobjects)
    state["active_group"] = VGroup(*web_mobjects)
    state["remove_list"] = web_mobjects


# --------------------------------------------------------------------------
# Cue 8: back to the three boxes + The Officials


@cue(
    "Reverse the last transformation. From the complex purple and green web "
    "return to the three boxes with full opacity and the dashed line without "
    "spirals. Below the purple dashed line, add the label: The Officials."
)
def cue_officials(scene, state):
    fade_in_captured(scene, state["web_mobjects"], state["web_captured"], 0.25 * CUE_SLOW)
    for s in state["signals"]:
        s.clear_updaters()

    scene.play(
        state["web_group"].animate.scale(0.01, about_point=ORIGIN).set_opacity(0),
        *[s.animate.set_opacity(0) for s in state["signals"]],
        run_time=0.55 * CUE_SLOW,
    )

    y_bot = state["y_bot"]
    green_target = make_dashes([-0.22, 1.6, 0], [-0.22, y_bot, 0], 0.09, 0.09)
    purple_target = make_dashes([0.22, 1.6, 0], [0.22, y_bot, 0], 0.09, 0.09)
    for d in green_target:
        d.set_stroke(GREEN_SPIRAL)
    for d in purple_target:
        d.set_stroke(PURPLE_SPIRAL)

    sources = Text("The Sources", font=FONT, font_size=10)
    sources.set_color(GREEN_SPIRAL)
    sources.move_to([0.0, 1.72, 0])
    officials = Text("The Officials", font=FONT, font_size=12)
    officials.set_color(PURPLE_SPIRAL)
    officials.move_to([0.0, y_bot - 0.25, 0])

    scene.play(
        Transform(state["dash_group"], green_target),
        Transform(state["dash_group_purple"], purple_target),
        FadeIn(sources),
        FadeIn(officials),
        run_time=0.45 * CUE_SLOW,
    )

    fade_factor_captured(
        scene, state["background_captured"], 0.3, 1.0, 0.25 * CUE_SLOW
    )
    scene.remove(state["web_group"], state["signal_group"])

    layout = state["background_mobjects"] + [
        state["dash_group"],
        state["dash_group_purple"],
        sources,
        officials,
    ]
    state["lprod3"] = state["board"]
    state["sem3"] = state["right"]
    state["rand3"] = state["random"]
    state["officials_label"] = officials
    state["layout3_mobjects"] = layout
    state["layout3_captured"] = capture_opacities(layout)
    state["active_group"] = VGroup(*layout)
    state["remove_list"] = layout


# --------------------------------------------------------------------------
# Cue 9: Automation box


@cue(
    'Add the word "Automation" to the diagram, in some empty space near the box '
    "legal productivity tools. Add it as a separate box title. Then draw a "
    "straight line from the edge of legal productivity tools to automation. "
    'Include the items, "Search, Summarisation, Formatting, Drafting, etc. in '
    "this box."
)
def cue_automation(scene, state):
    fade_in_captured(
        scene, state["layout3_mobjects"], state["layout3_captured"],
        0.25 * CUE_SLOW,
    )

    automation = Board(
        "Automation",
        width=6.0,
        title_size=16,
        item_size=14,
        pad=0.25,
        title_gap=0.20,
        item_gap=0.14,
    )
    for text in ("Search", "Summarisation", "Formatting"):
        automation.add_static(text)
    automation.add_static("Drafting", "etc.")
    place_board(automation, 3.5, 3.90)

    for item in automation.items:
        item.set_opacity(0)
    scene.add(automation.group)
    scene.play(
        Create(automation.border),
        Create(automation.divider),
        FadeIn(automation.title, shift=DOWN * 0.05),
        run_time=0.25 * CUE_SLOW,
    )
    scene.play(
        LaggedStart(
            *[item.animate.set_opacity(1) for item in automation.items],
            lag_ratio=0.5,
        ),
        run_time=0.40 * CUE_SLOW,
    )

    lprod = state["lprod3"]
    link = Line(
        [lprod.border.get_right()[0], 2.60, 0],
        [automation.border.get_left()[0], 2.60, 0],
        stroke_width=2,
        color=WHITE,
    )
    scene.play(Create(link), run_time=0.20 * CUE_SLOW)

    state["automation"] = automation
    state["auto_link"] = link
    all_mobjects = state["layout3_mobjects"] + [automation.group, link]
    state["active_group"] = VGroup(*all_mobjects)
    state["remove_list"] = all_mobjects


# --------------------------------------------------------------------------
# Cue 10: title-only four-box layout


@cue(
    "Bring the Legal Productivity Box on the right side, below the Random "
    "Meanings box. Shrink all the boxes to just their titles to make space. Keep "
    "the dashed label line in the middle. Shift the legal Semantics box to the "
    "top left."
)
def cue_relayout(scene, state):
    old = state.get("remove_list") or state.get("active_group")
    if old:
        scene.play(VGroup(*old).animate.set_opacity(0), run_time=0.25 * CUE_SLOW)
        scene.remove(*old)

    sem = Board(
        "Legal Semantics",
        width=6.0,
        title_size=16,
        pad=0.28,
        title_gap=0.25,
        min_height=1.60,
    )
    automation = Board(
        "Automation",
        width=6.0,
        title_size=16,
        pad=0.28,
        title_gap=0.25,
        min_height=1.60,
    )
    random_box = Board(
        "Random Meaningful Objects",
        width=6.0,
        title_size=16,
        pad=0.28,
        title_gap=0.25,
    )
    productivity = Board(
        "Legal Productivity Tools",
        width=6.0,
        title_size=16,
        pad=0.28,
        title_gap=0.25,
    )

    place_board(sem, -3.5, 3.0)
    place_board(automation, 3.5, 3.0)
    place_board(random_box, 3.5, 1.15)
    place_board(productivity, 3.5, 0.0)

    green = make_dashes([-0.25, 3.0, 0], [-0.25, -1.0, 0], 0.09, 0.09)
    purple = make_dashes([0.25, 3.0, 0], [0.25, -1.0, 0], 0.09, 0.09)
    for d in green:
        d.set_stroke(GREEN_SPIRAL)
    for d in purple:
        d.set_stroke(PURPLE_SPIRAL)

    sources = Text("The Sources", font=FONT, font_size=12)
    sources.move_to([0.0, 3.22, 0])
    sources.set_color(GREEN_SPIRAL)
    officials = Text("The Officials", font=FONT, font_size=12)
    officials.move_to([0.0, -1.25, 0])
    officials.set_color(PURPLE_SPIRAL)

    boards = [sem, automation, random_box, productivity]
    for b in boards:
        scene.add(b.group)
        b.border.set_stroke(opacity=0)
        b.title.set_opacity(0)
        b.divider.set_stroke(opacity=0)

    scene.play(
        *[b.border.animate.set_stroke(opacity=1) for b in boards],
        *[b.title.animate.set_opacity(1) for b in boards],
        *[b.divider.animate.set_stroke(opacity=1) for b in boards],
        *[Create(d) for d in green],
        *[Create(d) for d in purple],
        FadeIn(sources),
        FadeIn(officials),
        run_time=0.35 * CUE_SLOW,
    )

    layout = [
        sem.group,
        automation.group,
        random_box.group,
        productivity.group,
        *green,
        *purple,
        sources,
        officials,
    ]
    state["sem"] = sem
    state["automation"] = automation
    state["random2"] = random_box
    state["productivity"] = productivity
    state["green_line"] = green
    state["purple_line"] = purple
    state["sources_label"] = sources
    state["officials2_label"] = officials
    state["layout2_mobjects"] = layout
    state["layout2_captured"] = capture_opacities(layout)
    state["active_group"] = VGroup(*layout)
    state["remove_list"] = layout


# --------------------------------------------------------------------------
# Cue 11: second filter between Automation and Legal Semantics


@cue(
    "Animate five little pulsing cyan dots inside the box Automation box. Animate "
    "3 pink pulsing dots inside the box Legal Semantics. Draw a straight vertical "
    'dashed line between Automation and Legal Semantics. Label this line "Legal '
    'Sources". Animate five lines that start from each of the cyan dots and move '
    "towards Legal Semantics. But two of them stop at the vertical dashed line. "
    "Three of them get through and meet each one of the pink pulsing dots. When "
    "the line from the cyan dots reaches the pink dots, the latter become glowing "
    "yellow dots."
)
def cue_second_filter(scene, state):
    fade_in_captured(
        scene, state["layout2_mobjects"], state["layout2_captured"], 0.25 * CUE_SLOW
    )
    sources = state["sources_label"]
    new_label = Text("Legal Sources", font=FONT, font_size=12)
    new_label.move_to([0.0, 3.22, 0])
    new_label.set_color(GREEN_SPIRAL)
    scene.play(FadeOut(sources), FadeIn(new_label), run_time=0.15 * CUE_SLOW)

    sem = state["sem"]
    auto = state["automation"]
    cyan_dots = VGroup(
        *[
            make_dot([x, y, 0], CYAN, 0.09)
            for x, y in (
                (1.4, 2.10),
                (2.4, 1.80),
                (3.4, 2.00),
                (4.4, 1.60),
                (5.4, 1.90),
            )
        ]
    )
    pink_dots = VGroup(
        *[
            make_dot([x, y, 0], PINK, 0.10)
            for x, y in ((-5.2, 2.05), (-4.3, 1.70), (-3.4, 1.95))
        ]
    )
    for d in list(cyan_dots) + list(pink_dots):
        d.set_z_index(3)

    scene.play(
        LaggedStart(*[GrowFromCenter(d) for d in cyan_dots], lag_ratio=0.2),
        run_time=0.30 * CUE_SLOW,
    )
    scene.play(
        LaggedStart(*[GrowFromCenter(d) for d in pink_dots], lag_ratio=0.25),
        run_time=0.25 * CUE_SLOW,
    )
    for i, d in enumerate(cyan_dots):
        add_pulse(scene, d, i * 0.18)
    for i, d in enumerate(pink_dots):
        add_pulse(scene, d, 0.5 + i * 0.2)

    blocked = []
    for i in (1, 3):
        y = cyan_dots[i].get_center()[1]
        line = Line(
            cyan_dots[i].get_center(), [-0.25, y, 0], stroke_width=2, color=WHITE
        )
        line.set_z_index(2)
        blocked.append(line)
    scene.play(*[Create(l) for l in blocked], run_time=0.25 * CUE_SLOW)

    passing, glows = [], []
    for ci, pi in ((0, 0), (2, 1), (4, 2)):
        line = Line(
            cyan_dots[ci].get_center(),
            pink_dots[pi].get_center(),
            stroke_width=2,
            color=WHITE,
        )
        line.set_z_index(2)
        scene.play(Create(line), run_time=0.22 * CUE_SLOW)
        passing.append(line)
        glow = make_glow(pink_dots[pi])
        glow.set_z_index(2)
        scene.add(glow)
        yellow_dot(scene, pink_dots[pi], glow, 0.16 * CUE_SLOW)
        glows.append(glow)

    effects = [
        new_label,
        *cyan_dots,
        *pink_dots,
        *blocked,
        *passing,
        *glows,
    ]
    all_mobjects = state["layout2_mobjects"] + effects
    state["active_group"] = VGroup(*all_mobjects)
    state["remove_list"] = all_mobjects


# --------------------------------------------------------------------------
# Cue 12: final two-box filter


@cue(
    "Finally, transform all existing objects into two boxes separated by a "
    "vertical dashed line. The left box is called Legal Semantics. The Right box "
    "is called Automated Outputs. Many cyan pulsing dots throughout the box "
    "(around 17-21), scattered about, not in neat lines. Fewer pulsing pink dots "
    "in the semantics box (around 7-9). Lines start from the cyan dots, some are "
    "interrupted, some pass through. Those that pass through meet the pink dots "
    "and become yellow. Same aesthetic as earlier."
)
def cue_final(scene, state):
    old = state.get("remove_list") or state.get("active_group")
    if old:
        scene.play(VGroup(*old).animate.set_opacity(0), run_time=0.30 * CUE_SLOW)
        scene.remove(*old)

    sem = Board(
        "Legal Semantics",
        width=5.8,
        title_size=16,
        pad=0.40,
        title_gap=0.35,
        min_height=4.40,
    )
    auto = Board(
        "Automated Outputs",
        width=5.8,
        title_size=16,
        pad=0.40,
        title_gap=0.35,
        min_height=4.40,
    )
    place_board(sem, -3.1, 2.40)
    place_board(auto, 3.1, 2.40)

    line = make_dashes([0.0, 2.40, 0], [0.0, -2.00, 0], 0.10, 0.10)
    filter_label = Text(
        "A Complex Sociological Filter", font=FONT, font_size=14
    )
    filter_label.move_to([0.0, -2.32, 0])
    filter_subtitle = Text(
        "(aka The Layer of Official Interpretations)",
        font=FONT,
        font_size=12,
    )
    filter_subtitle.move_to([0.0, -2.62, 0])
    scene.play(
        *[Create(b.border) for b in (sem, auto)],
        *[Create(b.divider) for b in (sem, auto)],
        *[FadeIn(b.title) for b in (sem, auto)],
        *[Create(d) for d in line],
        FadeIn(filter_label),
        FadeIn(filter_subtitle),
        run_time=0.45 * CUE_SLOW,
    )
    scene.add(sem.group, auto.group, line)

    rng = random.Random(1234)
    pink_dots = []
    for _ in range(8):
        pink_dots.append(
            make_dot(
                [rng.uniform(-5.55, -0.65), rng.uniform(-1.55, 1.25), 0],
                PINK,
                0.095,
            )
        )
    cyan_dots = []
    for _ in range(19):
        cyan_dots.append(
            make_dot(
                [rng.uniform(0.65, 5.55), rng.uniform(-1.55, 1.25), 0],
                CYAN,
                0.075,
            )
        )
    for d in pink_dots + cyan_dots:
        d.set_z_index(3)

    scene.play(
        LaggedStart(*[GrowFromCenter(d) for d in pink_dots], lag_ratio=0.1),
        run_time=0.25 * CUE_SLOW,
    )
    scene.play(
        LaggedStart(*[GrowFromCenter(d) for d in cyan_dots], lag_ratio=0.05),
        run_time=0.35 * CUE_SLOW,
    )
    for i, d in enumerate(pink_dots):
        add_pulse(scene, d, i * 0.15)
    for i, d in enumerate(cyan_dots):
        add_pulse(scene, d, 0.4 + i * 0.07)

    chosen = rng.sample(cyan_dots, 8)
    blocked_sources = [d for d in cyan_dots if d not in chosen][:5]
    blocked = []
    for d in blocked_sources:
        y = d.get_center()[1]
        line_b = Line(d.get_center(), [0, y, 0], stroke_width=1.5, color=WHITE)
        line_b.set_z_index(2)
        blocked.append(line_b)
    scene.play(*[Create(l) for l in blocked], run_time=0.30 * CUE_SLOW)

    passing, glows = [], []
    for dot, pink in zip(chosen, pink_dots):
        line_p = Line(dot.get_center(), pink.get_center(), stroke_width=1.5, color=WHITE)
        line_p.set_z_index(2)
        scene.play(Create(line_p), run_time=0.18 * CUE_SLOW)
        passing.append(line_p)
        glow = make_glow(pink)
        glow.set_z_index(2)
        scene.add(glow)
        yellow_dot(scene, pink, glow, 0.14 * CUE_SLOW)
        glows.append(glow)

    all_mobjects = [
        sem.group,
        auto.group,
        line,
        filter_label,
        filter_subtitle,
        *pink_dots,
        *cyan_dots,
        *blocked,
        *passing,
        *glows,
    ]
    state["active_group"] = VGroup(*all_mobjects)
    state["remove_list"] = all_mobjects


class Demo2(CueScene):
    script_path = SCRIPT
    PHRASE = PROJECT.data["text"]["highlight"]
    BPM = PROJECT.data["timing"]["bpm"]
    MIN_HOLD = PROJECT.data["timing"]["min_hold"]
