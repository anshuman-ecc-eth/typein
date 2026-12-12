"""Example diagram cues for the cue-board projects.

These implement a vocabulary of outlined cards that open, split and stack,
filters made of pulsing dots, spiral and web transformations, and a final
two-box filter.  A project can reuse them as-is or register its own with
:func:`typein.board.cue`.

A cue is matched to its script line by normalised prose, so the wording in the
script and the wording in the decorator must agree.
"""

from __future__ import annotations

import math
import random

import numpy as np
from manim import *

from typein.board import *  # noqa: F401,F403

LEGAL_SEM_TOP = 1.6

@cue(
    'Create a central 2d box with the title Legal Productivity Tools. '
    'Inside it, centralised animated text, generate "Databases, Plugins, '
    'Dashboards, Casemaps etc."'
)
def cue_productivity(scene, state):
    board = Board("Legal Productivity Tools")
    board.add_static("Databases")
    board.add_static("Plugins")
    board.add_static("Dashboards")
    board.add_static("Casemaps", "etc.")

    for item in board.items:
        item.shift(DOWN * ITEM_LIFT)
        item.set_opacity(0)
    scene.add(board.group)

    scene.play(
        Create(board.border),
        Create(board.divider),
        FadeIn(board.title, shift=DOWN * 0.05),
        run_time=0.25 * CUE_SLOW,
    )
    scene.play(
        LaggedStart(
            *[
                i.animate.shift(UP * ITEM_LIFT).set_opacity(1)
                for i in board.items
            ],
            lag_ratio=0.5,
        ),
        run_time=0.60 * CUE_SLOW,
    )

    state["board"] = board
    state["active_group"] = board.group


@cue('Add "Legal AI" below Dashboards, Casemaps')
def cue_add_legal_ai(scene, state):
    board = state["board"]
    board.fade_in(scene)
    board.add_animated(scene, "Legal AI")
    state["active_group"] = board.group


@cue(
    "Shrink the existing Legal Productivity Tools box to the left. It's contents "
    "can be erased to make space. Just keep the title. Add a new box to the right "
    'titled Legal Semantics. Inside this second box write "Legal-Meaning-Making".'
)
def cue_split_semantics(scene, state):
    left = state["board"]
    left.fade_in(scene)
    left.erase_items(scene, 0.18 * CUE_SLOW)

    compact_left = Board(
        "Legal Productivity Tools",
        width=COMPACT_W,
        title_size=COMPACT_TITLE_SIZE,
        item_size=COMPACT_ITEM_SIZE,
        pad=0.40,
        title_gap=0.40,
    )
    right = Board(
        "Legal Semantics",
        width=COMPACT_W,
        title_size=COMPACT_TITLE_SIZE,
        item_size=COMPACT_ITEM_SIZE,
        pad=0.40,
        title_gap=0.40,
    )
    right.add_static("Legal-Meaning-Making")
    right.group.move_to([SPLIT_X, SPLIT_Y, 0])
    compact_left.group.align_to(right.group, UP)
    compact_left.group.set_x(-SPLIT_X)

    # Keep the board's own coordinate frame in sync so later cues can add to it.
    for b in (compact_left, right):
        b.center_x = b.group.get_center()[0]
        b.top = b.border.get_top()[1]

    for item in right.items:
        item.set_opacity(0)

    scene.play(
        Transform(left.group, compact_left.group),
        run_time=0.22 * CUE_SLOW,
    )
    scene.remove(left.group)
    scene.add(compact_left.group)

    scene.add(right.group)
    scene.play(
        Create(right.border),
        Create(right.divider),
        FadeIn(right.title, shift=DOWN * 0.05),
        run_time=0.25 * CUE_SLOW,
    )
    scene.play(
        *[item.animate.set_opacity(1) for item in right.items],
        run_time=0.18 * CUE_SLOW,
    )

    state["board"] = compact_left
    state["right"] = right
    state["active_group"] = VGroup(compact_left.group, right.group)


@cue(
    "Shrink the existing two boxes and stack them vertically. By now they should "
    "only have their titles, and no content, i.e. Legal Productivity Tools and "
    'Legal Semantics. Add a third box titled "Random Meaningful Objects" with the '
    'content "Atoms, Sandpaper, Mitochondria, Glass, Paperclips etc."'
)
def cue_stack_boxes(scene, state):
    left = state["board"]
    right = state["right"]
    fade_in_boards(scene, [left, right], 0.28 * CUE_SLOW)
    right.erase_items(scene, 0.18 * CUE_SLOW)

    new_left = Board(
        "Legal Productivity Tools",
        width=STACK_W,
        title_size=STACK_TITLE_SIZE,
        pad=0.28,
        title_gap=0.25,
    )
    new_right = Board(
        "Legal Semantics",
        width=STACK_W,
        title_size=STACK_TITLE_SIZE,
        pad=0.28,
        title_gap=0.25,
        min_height=1.80,
    )
    h_left = new_left.group.height
    h_right = new_right.group.height
    left_center = [STACK_X, LEGAL_SEM_TOP + STACK_GAP + h_left / 2, 0]
    right_center = [STACK_X, LEGAL_SEM_TOP - h_right / 2, 0]
    new_left.group.move_to(left_center)
    new_right.group.move_to(right_center)

    scene.play(
        Transform(left.group, new_left.group),
        Transform(right.group, new_right.group),
        run_time=0.22 * CUE_SLOW,
    )
    scene.remove(left.group, right.group)
    scene.add(new_left.group, new_right.group)
    left, right = new_left, new_right
    state["board"] = new_left
    state["right"] = new_right

    random_box = Board(
        "Random Meaningful Objects",
        width=STACK_W,
        title_size=STACK_TITLE_SIZE,
        item_size=STACK_ITEM_SIZE,
        pad=0.28,
        title_gap=0.25,
        item_gap=0.16,
        min_height=3.10,
    )
    for text in ("Atoms", "Sandpaper", "Mitochondria", "Glass"):
        random_box.add_static(text)
    random_box.add_static("Paperclips", "etc.")
    random_box.group.align_to(right.group, UP)
    random_box.group.set_x(RIGHT_X)
    random_box.center_x = random_box.group.get_center()[0]
    random_box.top = random_box.border.get_top()[1]

    for item in random_box.items:
        item.set_opacity(0)
    scene.add(random_box.group)
    scene.play(
        Create(random_box.border),
        Create(random_box.divider),
        FadeIn(random_box.title, shift=DOWN * 0.05),
        run_time=0.25 * CUE_SLOW,
    )
    scene.play(
        LaggedStart(
            *[item.animate.set_opacity(1) for item in random_box.items],
            lag_ratio=0.5,
        ),
        run_time=0.45 * CUE_SLOW,
    )

    state["random"] = random_box
    state["active_group"] = VGroup(left.group, right.group, random_box.group)


@cue(
    "Animate five little pulsing cyan dots inside the box Random Meaningful "
    "Objects. Animate 3 pink pulsing dots inside the box Legal Semantics. Draw a "
    "straight vertical dashed line between Random Meaningful Objects and Legal "
    'Semantics. Label this line "Legal Sources". Animate five lines that start '
    "from each of the cyan dots and move towards Legal Semantics. But two of them "
    "stop at the vertical dashed line. Three of them get through and meet each "
    "one of the pink pulsing dots. When the line from the cyan dots reaches the "
    "pink dots, the latter become glowing yellow dots."
)
def cue_filter(scene, state):
    left = state["board"]
    right = state["right"]
    random_box = state["random"]

    fade_in_boards(scene, [left, right, random_box], 0.28 * CUE_SLOW)

    x_line = 0.0
    y_top = right.border.get_top()[1]
    y_bot = random_box.border.get_bottom()[1]
    dash_group = make_dashes(
        [x_line, y_top, 0],
        [x_line, y_bot, 0],
        dash_length=0.09,
        gap=0.09,
    )
    for d in dash_group:
        d.set_z_index(1)
    scene.play(
        LaggedStart(*[Create(d) for d in dash_group], lag_ratio=0.1),
        run_time=0.20 * CUE_SLOW,
    )
    scene.add(dash_group)

    label = Text("Legal Sources", font=FONT, font_size=14).rotate(PI / 2)
    label.move_to([x_line + 0.50, y_top - 0.12 - label.height / 2, 0])
    label.set_z_index(2)
    scene.play(FadeIn(label, shift=LEFT * 0.05), run_time=0.15 * CUE_SLOW)

    cyan_x = random_box.border.get_left()[0] + 0.35
    cyan_y0 = random_box.border.get_top()[1] - 0.85
    cyan_dots = VGroup(
        *[
            Circle(
                radius=0.09,
                fill_color=CYAN,
                fill_opacity=1,
                stroke_width=0,
            ).move_to([cyan_x, cyan_y0 - i * 0.55, 0])
            for i in range(5)
        ]
    )

    pink_y = right.border.get_bottom()[1] + 0.55
    pink_dots = VGroup(
        *[
            Circle(
                radius=0.10,
                fill_color=PINK,
                fill_opacity=1,
                stroke_width=0,
            ).move_to([x, pink_y, 0])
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

    def add_pulse(dot, phase):
        center = dot.get_center().copy()
        base = dot.width

        def upd(m, dt):
            s = 1 + 0.22 * math.sin(2 * math.pi * (scene.time / 1.4 + phase))
            m.set_width(base * s)
            m.set_height(base * s)
            m.move_to(center)

        dot.add_updater(upd)

    for i, d in enumerate(cyan_dots):
        add_pulse(d, i * 0.18)
    for i, d in enumerate(pink_dots):
        add_pulse(d, 0.5 + i * 0.2)

    blocked_lines = []
    for i in (1, 3):
        y = cyan_dots[i].get_center()[1]
        line = Line(
            cyan_dots[i].get_center(),
            [x_line, y, 0],
            stroke_width=2,
            color=WHITE,
        )
        line.set_z_index(2)
        blocked_lines.append(line)
    scene.play(
        *[Create(l) for l in blocked_lines],
        run_time=0.30 * CUE_SLOW,
    )

    passing_lines = []
    glows = []
    for ci, pi in ((0, 0), (2, 1), (4, 2)):
        line = Line(
            cyan_dots[ci].get_center(),
            pink_dots[pi].get_center(),
            stroke_width=2,
            color=WHITE,
        )
        line.set_z_index(2)
        scene.play(Create(line), run_time=0.25 * CUE_SLOW)
        passing_lines.append(line)

        glow = Circle(
            radius=0.22,
            fill_color=YELLOW,
            fill_opacity=0.22,
            stroke_width=0,
        ).move_to(pink_dots[pi])
        glow.set_z_index(2)
        scene.add(glow)
        scene.play(
            pink_dots[pi].animate.set_fill(YELLOW, 1),
            FadeIn(glow, scale=0.5),
            run_time=0.18 * CUE_SLOW,
        )

        def glow_upd(m, dt):
            m.set_opacity(0.14 + 0.14 * math.sin(scene.time * 4))

        glow.add_updater(glow_upd)
        glows.append(glow)

    effects = [
        dash_group,
        label,
        *cyan_dots,
        *pink_dots,
        *blocked_lines,
        *passing_lines,
        *glows,
    ]
    background = [
        left.group,
        right.group,
        random_box.group,
        cyan_dots,
        pink_dots,
        *blocked_lines,
        *passing_lines,
        *glows,
    ]
    base = [left.group, right.group, random_box.group, *effects]
    state["dash_group"] = dash_group
    state["dash_label"] = label
    state["line_center_y"] = (y_top + y_bot) / 2
    state["background_mobjects"] = background
    state["background_captured"] = capture_opacities(background)
    state["filter_base_mobjects"] = base
    state["filter_base_captured"] = capture_opacities(base)
    state["active_group"] = VGroup(*base)
    state["remove_list"] = base


def make_spiral(dash, offset, color, turns=2.4, amp=0.10):
    """A small spring-like coil around one dash."""
    c = dash.get_center()
    h = dash.height

    def fn(t):
        y = c[1] + (0.5 - t) * (h + 0.06)
        x = c[0] + offset + amp * math.sin(2 * math.pi * turns * t)
        return np.array([x, y, 0])

    glow = ParametricFunction(
        fn, t_range=[0, 1], stroke_width=7, stroke_opacity=0.20, color=color
    )
    line = ParametricFunction(fn, t_range=[0, 1], stroke_width=2, color=color)
    return VGroup(glow, line)


@cue(
    "Draw green springlike spirals around each dash in the vertical dashed line, "
    "i.e. Legal Sources. Start from the top and go down the line. When this "
    "spiral animation finishes, start from the bottom dashes and draw purple "
    "spirals going upward. When both animations are over the dashed line should "
    "be covered by two non-overlapping, visually distinct glowing spirals, one "
    "green and the other purple."
)
def cue_spirals(scene, state):
    fade_in_captured(
        scene,
        state["filter_base_mobjects"],
        state["filter_base_captured"],
        0.25 * CUE_SLOW,
    )
    dashes = list(state["dash_group"])
    greens = [make_spiral(d, -0.11, GREEN_SPIRAL) for d in dashes]
    purples = [make_spiral(d, 0.11, PURPLE_SPIRAL) for d in dashes]

    scene.play(
        LaggedStart(*[Create(g) for g in greens], lag_ratio=0.35),
        run_time=0.35 * CUE_SLOW,
    )
    scene.play(
        LaggedStart(*[Create(p) for p in reversed(purples)], lag_ratio=0.35),
        run_time=0.35 * CUE_SLOW,
    )

    green_group = VGroup(*greens)
    purple_group = VGroup(*purples)
    spirals = [green_group, purple_group]
    all_mobjects = state["filter_base_mobjects"] + spirals

    state["spiral_green"] = green_group
    state["spiral_purple"] = purple_group
    state["filter_spiral_mobjects"] = all_mobjects
    state["filter_spiral_captured"] = capture_opacities(all_mobjects)
    state["active_group"] = VGroup(*all_mobjects)
    state["remove_list"] = all_mobjects


class Signal:
    def __init__(self, mob, positions, adjacency, rng):
        self.mob = mob
        self.positions = positions
        self.adjacency = adjacency
        self.rng = rng
        self.a = rng.randrange(len(positions))
        self.b = rng.choice(adjacency[self.a])
        self.t = rng.random()
        self.speed = rng.uniform(0.8, 1.5)
        self.place()

    def place(self):
        p = self.positions[self.a]
        q = self.positions[self.b]
        self.mob.move_to(p + (q - p) * self.t)

    def update(self, m, dt):
        p = self.positions[self.a]
        q = self.positions[self.b]
        length = max(float(np.linalg.norm(q - p)), 1e-3)
        self.t += dt * self.speed / length
        while self.t >= 1.0:
            self.t -= 1.0
            nbrs = [n for n in self.adjacency[self.b] if n != self.a]
            if not nbrs:
                nbrs = self.adjacency[self.b]
            self.a, self.b = self.b, self.rng.choice(nbrs)
            p = self.positions[self.a]
            q = self.positions[self.b]
            length = max(float(np.linalg.norm(q - p)), 1e-3)
        m.move_to(p + (q - p) * self.t)


def build_web_graph(seed=11, n_nodes=34):
    rng = random.Random(seed)
    positions = [
        np.array([rng.uniform(-6.5, 6.5), rng.uniform(-3.4, 3.4), 0.0])
        for _ in range(n_nodes)
    ]
    adjacency = [set() for _ in range(n_nodes)]
    for i, p in enumerate(positions):
        order = sorted(
            (float(np.linalg.norm(p - q)), j)
            for j, q in enumerate(positions)
            if j != i
        )
        for _, j in order[:2]:
            adjacency[i].add(j)
            adjacency[j].add(i)
    for i in range(0, n_nodes, 5):
        j = rng.randrange(n_nodes)
        if j != i:
            adjacency[i].add(j)
            adjacency[j].add(i)
    edges = sorted(
        {tuple(sorted((i, j))) for i in range(n_nodes) for j in adjacency[i]}
    )
    return positions, edges, [list(a) for a in adjacency]


@cue(
    "Make all other objects apart from the Legal Sources line 70% transparent. "
    "Transform the dashed line into a dashed box with the same title. "
    "Simultaneously transform the purple and green spirals into a complex web "
    "that extends throughout the screen to the edges. Like a dual coloured "
    "neural net. Make sure signals are randomly passing between different nodes "
    "of this net once the transformation is complete."
)
def cue_web(scene, state):
    fade_in_captured(
        scene,
        state["filter_spiral_mobjects"],
        state["filter_spiral_captured"],
        0.25 * CUE_SLOW,
    )
    fade_factor_captured(
        scene, state["background_captured"], 1.0, 0.3, 0.15 * CUE_SLOW
    )

    frame = make_dashed_rect(13.6, 7.5, dash=0.16, gap=0.12)
    frame_title = Text("Legal Sources", font=FONT, font_size=20)
    frame_title.move_to([0, 3.40, 0])
    frame_dashes = [d for side in frame for d in side]

    positions, edges, adjacency = build_web_graph()
    edge_mobs = {}
    node_mobs = []
    for i, j in edges:
        color = GREEN_SPIRAL if (i + j) % 2 == 0 else PURPLE_SPIRAL
        edge_mobs[(i, j)] = Line(
            positions[i],
            positions[j],
            stroke_width=1.2,
            stroke_opacity=0.5,
            color=color,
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

    def dist(p):
        return float(np.linalg.norm(p))

    edge_order = sorted(edges, key=lambda e: min(dist(positions[e[0]]), dist(positions[e[1]])))
    node_order = sorted(range(len(positions)), key=lambda i: dist(positions[i]))
    web_anims = [Create(edge_mobs[e]) for e in edge_order] + [
        GrowFromCenter(node_mobs[i]) for i in node_order
    ]

    scene.play(
        FadeOut(state["spiral_green"]),
        FadeOut(state["spiral_purple"]),
        FadeOut(state["dash_group"]),
        FadeOut(state["dash_label"]),
        *[Create(d) for d in frame_dashes],
        FadeIn(frame_title),
        LaggedStart(*web_anims, lag_ratio=0.2),
        run_time=0.55 * CUE_SLOW,
    )
    scene.add(frame)

    web_group = VGroup(*edge_mobs.values(), *node_mobs)
    scene.add(web_group)

    signals = []
    signal_states = []
    for k in range(9):
        dot = Circle(
            radius=0.05,
            fill_color=WHITE,
            fill_opacity=0.95,
            stroke_width=0,
        )
        dot.set_z_index(4)
        sig = Signal(dot, positions, adjacency, random.Random(7000 + k))
        signals.append(dot)
        signal_states.append(sig)
    scene.play(
        LaggedStart(*[GrowFromCenter(s) for s in signals], lag_ratio=0.1),
        run_time=0.25 * CUE_SLOW,
    )
    for s, sig in zip(signals, signal_states):
        s.add_updater(sig.update)
    signal_group = VGroup(*signals)
    scene.add(signal_group)

    web_mobjects = (
        state["background_mobjects"]
        + [frame, frame_title, web_group, signal_group]
    )
    state["frame_group"] = VGroup(frame, frame_title)
    state["web_group"] = web_group
    state["signal_group"] = signal_group
    state["signals"] = signals
    state["web_mobjects"] = web_mobjects
    state["web_captured"] = capture_opacities(web_mobjects)
    state["active_group"] = VGroup(*web_mobjects)
    state["remove_list"] = web_mobjects


@cue(
    "Reverse the last transformation. From the complex purple and green web "
    "return to the three boxes with full opacity and the dashed line without "
    "spirals. On top of the dashed line, add the label: The Officials."
)
def cue_reverse(scene, state):
    fade_in_captured(
        scene, state["web_mobjects"], state["web_captured"], 0.25 * CUE_SLOW
    )
    for s in state["signals"]:
        s.clear_updaters()

    center_y = state["line_center_y"]
    scene.play(
        state["web_group"].animate.scale(0.02).move_to([0, center_y, 0]).set_opacity(0),
        state["frame_group"].animate.scale(0.02).move_to([0, center_y, 0]).set_opacity(0),
        *[s.animate.set_opacity(0) for s in state["signals"]],
        run_time=0.45 * CUE_SLOW,
    )
    fade_factor_captured(
        scene, state["background_captured"], 0.3, 0.0, 0.18 * CUE_SLOW
    )
    scene.remove(*state["web_mobjects"])

    fade_in_captured(
        scene,
        state["filter_base_mobjects"],
        state["filter_base_captured"],
        0.25 * CUE_SLOW,
    )

    y_bot = state["random"].border.get_bottom()[1]
    officials = Text("The Officials", font=FONT, font_size=14).rotate(PI / 2)
    officials.move_to([-0.50, y_bot + 0.12 + officials.height / 2, 0])
    officials.set_z_index(2)
    scene.play(FadeIn(officials, shift=LEFT * 0.05), run_time=0.15 * CUE_SLOW)

    final_mobjects = state["filter_base_mobjects"] + [officials]
    state["active_group"] = VGroup(*final_mobjects)
    state["remove_list"] = final_mobjects


