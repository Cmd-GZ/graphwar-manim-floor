"""Chapter 1: What is Graphwar, how shots work, allowed operators, and the two subquestions.

Authentic 3Blue1Brown minimalism: pure #000000 black, Computer Modern LaTeX typography,
zero boxes/pills/sidebars, exact 1:1 isotropic Graphwar geometry, driven by standalone subtitles.
"""

from __future__ import annotations

import numpy as np
from manim import (
    Arrow,
    Circle,
    Create,
    DashedVMobject,
    DOWN,
    Dot,
    FadeIn,
    FadeOut,
    Flash,
    GrowFromCenter,
    LaggedStart,
    LEFT,
    Line,
    ORIGIN,
    ReplacementTransform,
    RIGHT,
    Transform,
    UP,
    VGroup,
    Write,
    linear,
)

from src.beats import CueScene
from src.components import (
    make_axes,
    make_blue_grid,
    make_exact_floor_segments,
    make_graphwar_plane,
    make_sampled_curve,
    make_section_heading,
    plot_continuous_curve,
)
from src.math_utils import simulate_gw1_normal
from src.style import (
    BG_COLOR,
    BLUE,
    GOLD,
    GRAY_AXIS,
    GRAY_DIM,
    GRAY_LIGHT,
    GREEN,
    RED,
    TEAL,
    WHITE,
    YELLOW,
    code_text,
    mtex,
    serif,
)


class S01Intro(CueScene):
    scene_id = "s01_intro"

    def construct(self) -> None:
        # ------------------------------------------------------------------
        # Opening: pure black, exact floor staircase + crisp title
        # ------------------------------------------------------------------
        ax_intro = make_axes((-4.4, 4.4, 1), (-2.8, 2.8, 1), x_length=10.8, y_length=5.2, include_numbers=False)
        ax_intro.move_to([0, 0.45, 0])
        grid_intro = make_blue_grid(ax_intro, major_opacity=0.45, minor_opacity=0.22)
        floor_intro = make_exact_floor_segments(
            ax_intro, -4.0, 4.0, color=GOLD, dashed=False, stroke_width=3.2, show_endpoints=True
        )

        with self.cue("s01_01"):
            self.play(FadeIn(grid_intro), Create(ax_intro), run_time=0.9)
            self.play(Create(floor_intro), run_time=1.8)

        title = VGroup(
            serif("Constructing", font_size=56, color=WHITE),
            mtex(r"\lfloor x \rfloor", font_size=66, color=BLUE),
            serif("in Graphwar", font_size=56, color=WHITE),
        ).arrange(RIGHT, buff=0.28).move_to([0, 0.55, 0])
        title_line = Line(LEFT * 3.8, RIGHT * 3.8, color=GRAY_AXIS, stroke_width=1.4)
        title_line.next_to(title, DOWN, buff=0.26)

        with self.cue("s01_02"):
            self.play(
                grid_intro.animate.set_stroke(opacity=0.12),
                ax_intro.animate.set_stroke(opacity=0.18),
                floor_intro.animate.set_opacity(0.18),
                Write(title),
                Create(title_line),
                run_time=1.6,
            )

        self.clear_stage(run_time=0.7)

        # ------------------------------------------------------------------
        # Graphwar battlefield (EXACT 1:1 isotropic scaling: 9.0 x 5.4 for 50 x 30!)
        # ------------------------------------------------------------------
        shooter = (-19.0, -3.5)
        target = (16.5, 8.62)
        obstacles = [
            (-12.0, 6.2, 3.6),   # upper-left
            (-2.0, 1.0, 3.6),    # center — Shot 1 hits this directly
            (7.5, -5.8, 3.6),    # lower-right
            (11.0, 11.5, 2.8),   # upper-right
        ]

        gw = make_graphwar_plane(
            x_length=8.4,
            x_range=(-25, 25, 5),
            y_range=(-15, 15, 5),
            obstacles=obstacles,
            shooter=shooter,
            targets=[target],
            center=(0.0, 0.45, 0.0),
        )
        ax = gw["axes"]
        gw_title = serif("Graphwar", font_size=40, color=WHITE).move_to([0, 3.45, 0])

        with self.cue("s01_03"):
            self.play(Write(gw_title), FadeIn(gw["grid"]), Create(gw["frame"]), run_time=1.2)

        with self.cue("s01_04"):
            self.play(
                Create(ax),
                FadeIn(gw["edge_lbls"]),
                run_time=1.4,
            )

        s_lbl = serif("You", font_size=24, color=YELLOW).next_to(gw["shooter"], DOWN, buff=0.14)
        e_lbl = serif("Enemy", font_size=24, color=RED).next_to(gw["targets"][0], DOWN, buff=0.14)

        with self.cue("s01_05"):
            self.play(
                GrowFromCenter(gw["shooter"]),
                FadeIn(s_lbl),
                GrowFromCenter(gw["targets"][0]),
                FadeIn(e_lbl),
                LaggedStart(*[GrowFromCenter(o) for o in gw["obstacles"]], lag_ratio=0.18),
                run_time=1.8,
            )

        # Show raw unshifted function y = 0.25 x first, then visually shift through (x0, y0)!
        f1 = lambda x: 0.25 * x
        eq_top = mtex(r"f(x) = 0.25\,x", font_size=34, color=BLUE).move_to([0, 3.45, 0])
        raw_line = DashedVMobject(
            plot_continuous_curve(ax, f1, x_min=-24.5, x_max=24.5, samples=300, color=GRAY_AXIS, stroke_width=2.0),
            num_dashes=42,
        )

        with self.cue("s01_06"):
            self.play(ReplacementTransform(gw_title, eq_top), Create(raw_line), run_time=1.2)

        # Shift raw_line vertically by dy = y0 - f1(x0) = -3.5 - (-4.75) = +1.25
        shift_dy = shooter[1] - f1(shooter[0])
        shifted_full = DashedVMobject(
            plot_continuous_curve(
                ax, lambda x: f1(x) + shift_dy, x_min=-24.5, x_max=24.5, samples=300, color=BLUE, stroke_width=2.0
            ),
            num_dashes=42,
        )
        shift_eq = mtex(r"f_{\text{real}}(x) = f(x) + y_0 - f(x_0)", font_size=32, color=YELLOW).move_to([0, 3.45, 0])
        shift_arrow = Arrow(
            ax.c2p(shooter[0], f1(shooter[0])),
            ax.c2p(shooter[0], shooter[1]),
            buff=0.05,
            color=YELLOW,
            stroke_width=2.5,
            max_tip_length_to_length_ratio=0.28,
        )

        with self.cue("s01_07"):
            self.play(
                ReplacementTransform(eq_top, shift_eq),
                Transform(raw_line, shifted_full),
                Create(shift_arrow),
                run_time=1.4,
            )

        # Fade out left-of-shooter preview; keep only right-going shot preview
        right_ray_preview = DashedVMobject(
            plot_continuous_curve(
                ax, lambda x: f1(x) + shift_dy, x_min=shooter[0], x_max=24.5, samples=200, color=BLUE, stroke_width=2.0
            ).set_opacity(0.45),
            num_dashes=32,
        )
        with self.cue("s01_08"):
            self.play(FadeOut(shift_arrow), ReplacementTransform(raw_line, right_ray_preview), run_time=0.9)

        # Shot 1: ACTUALLY hits obstacle #2 and carves a black crater!
        xs1, ys1, _ = simulate_gw1_normal(f1, shooter[0], shooter[1], x_max=24.5, obstacles=obstacles)
        shot1 = make_sampled_curve(ax, xs1, ys1, color=RED, stroke_width=3.2)
        impact_pt = ax.c2p(float(xs1[-1]), float(ys1[-1]))
        crater = Circle(radius=0.22, fill_color=BG_COLOR, fill_opacity=1.0, stroke_color=RED, stroke_width=1.4).move_to(impact_pt)

        with self.cue("s01_09"):
            self.play(FadeOut(right_ray_preview), Create(shot1), run_time=1.4, rate_func=linear)
            self.play(
                Flash(impact_pt, color=RED, line_length=0.28, num_lines=10),
                GrowFromCenter(crater),
                run_time=0.6,
            )

        # Shot 2: Dodge every obstacle, pierce THROUGH the enemy, and continue to the battlefield edge!
        f2 = lambda x: 0.20 * x - 6.2 * np.sin(0.115 * (x + 19.0))
        eq_shot2 = mtex(r"f(x) = 0.20\,x - 6.2\sin(0.115(x + 19))", font_size=32, color=BLUE).move_to([0, 3.45, 0])
        xs2, ys2, _ = simulate_gw1_normal(f2, shooter[0], shooter[1], x_max=24.8, obstacles=obstacles)
        hit_idx = int(np.searchsorted(xs2, target[0]))
        hit_idx = max(2, min(len(xs2) - 2, hit_idx))
        shot2_pre = make_sampled_curve(ax, xs2[: hit_idx + 1], ys2[: hit_idx + 1], color=BLUE, stroke_width=3.2)
        shot2_post = make_sampled_curve(ax, xs2[hit_idx:], ys2[hit_idx:], color=BLUE, stroke_width=3.2)

        with self.cue("s01_10"):
            self.play(
                FadeOut(shot1),
                crater.animate.set_stroke(opacity=0),
                ReplacementTransform(shift_eq, eq_shot2),
                run_time=0.8,
            )
            self.play(Create(shot2_pre), run_time=1.8, rate_func=linear)
            self.play(
                Create(shot2_post, rate_func=linear),
                Flash(gw["targets"][0].get_center(), color=YELLOW, line_length=0.32, num_lines=12),
                gw["targets"][0].animate.set_opacity(0.25),
                e_lbl.animate.set_opacity(0.25),
                run_time=0.65,
            )

        self.clear_stage(run_time=0.7)

        # ------------------------------------------------------------------
        # Allowed vs Not Allowed — Pure 3B1B minimalism (NO boxes, NO pills!)
        # ------------------------------------------------------------------
        with self.cue("s01_11"):
            q_hook = serif(r"Can we fire $\lfloor x \rfloor$ in Graphwar?", font_size=44, color=WHITE).move_to([0, 0.5, 0])
            self.play(Write(q_hook), run_time=1.1)

        self.play(FadeOut(q_hook), run_time=0.45)

        left_hdr = serif("Allowed", font_size=36, color=GREEN).move_to([-3.3, 2.85, 0])
        left_ul = Line(LEFT * 2.2, RIGHT * 2.2, color=GRAY_DIM, stroke_width=1.3).next_to(left_hdr, DOWN, buff=0.14)
        divider = Line([0, 3.05, 0], [0, -2.10, 0], color=GRAY_DIM, stroke_width=1.2)

        allowed_rows = VGroup(
            mtex(r"+ \quad - \quad \times \quad \div", font_size=40, color=WHITE),
            mtex(r"x^y \qquad \sqrt{x} \qquad |x|", font_size=38, color=WHITE),
            mtex(r"\ln x \qquad \log x \qquad e^x", font_size=38, color=WHITE),
            mtex(r"\sin x \qquad \cos x \qquad \tan x", font_size=38, color=WHITE),
            serif(r"(plus constants $\pi$ and $e$)", font_size=26, color=GRAY_AXIS),
        ).arrange(DOWN, buff=0.40).move_to([-3.3, 0.15, 0])

        with self.cue("s01_12"):
            self.play(FadeIn(left_hdr), Create(left_ul), Create(divider), run_time=0.7)
            self.sync_to_word(["arithmetic"], min_t=1.5, fallback=2.6)
            self.play(FadeIn(allowed_rows[0], shift=UP * 0.12), run_time=0.55)
            self.sync_to_word(["powers", "square"], min_t=2.8, fallback=3.9)
            self.play(FadeIn(allowed_rows[1], shift=UP * 0.12), run_time=0.55)
            self.sync_to_word(["logarithms", "log"], min_t=4.5, fallback=5.8)
            self.play(FadeIn(allowed_rows[2], shift=UP * 0.12), run_time=0.55)
            self.sync_to_word(["sine", "sin"], min_t=6.5, fallback=8.0)
            self.play(FadeIn(allowed_rows[3], shift=UP * 0.12), FadeIn(allowed_rows[4], shift=UP * 0.10), run_time=0.65)

        right_hdr = serif("Not Allowed", font_size=36, color=RED).move_to([3.3, 2.85, 0])
        right_ul = Line(LEFT * 2.2, RIGHT * 2.2, color=GRAY_DIM, stroke_width=1.3).next_to(right_hdr, DOWN, buff=0.14)

        forb_items = [
            mtex(r"\lfloor x \rfloor", font_size=38, color=RED),
            mtex(r"\operatorname{mod}(x, 1)", font_size=36, color=RED),
            mtex(r"\arctan x,\;\; \arcsin x", font_size=36, color=RED),
            mtex(r"\operatorname{sgn}(x)", font_size=36, color=RED),
            serif(r"piecewise \texttt{if}", font_size=34, color=RED),
        ]
        forb_col = VGroup(*forb_items).arrange(DOWN, buff=0.40).move_to([3.3, 0.20, 0])
        slashes = VGroup(
            *[
                Line(
                    item.get_left() + LEFT * 0.15,
                    item.get_right() + RIGHT * 0.15,
                    color=RED,
                    stroke_width=2.0,
                ).set_opacity(0.7)
                for item in forb_col
            ]
        )

        with self.cue("s01_13"):
            self.play(FadeIn(right_hdr), Create(right_ul), run_time=0.6)
            self.play(LaggedStart(*[FadeIn(f) for f in forb_col], lag_ratio=0.18), run_time=1.4)
            self.play(LaggedStart(*[Create(s) for s in slashes], lag_ratio=0.12), run_time=0.9)

        self.clear_stage(run_time=0.7)

        # ------------------------------------------------------------------
        # Breakpoints of exact floor(x) & The Two Subquestions
        # ------------------------------------------------------------------
        f_ax = make_axes((-3.2, 3.2, 1), (-2.6, 2.6, 1), x_length=8.2, y_length=4.7, font_size=20)
        f_ax.move_to([0, 0.35, 0])
        f_grid = make_blue_grid(f_ax)
        f_exact = make_exact_floor_segments(
            f_ax, -3.0, 3.0, color=GOLD, dashed=False, stroke_width=3.2, show_endpoints=True
        )
        f_lbl = mtex(r"y = \lfloor x \rfloor", font_size=36, color=GOLD).next_to(f_ax, UP, buff=0.14)

        with self.cue("s01_14"):
            self.play(FadeIn(f_grid), Create(f_ax), Write(f_lbl), run_time=1.0)
            self.play(Create(f_exact), run_time=1.4)

        jump_lines = VGroup(
            *[
                DashedVMobject(
                    Line(f_ax.c2p(k, k - 1), f_ax.c2p(k, k), color=RED, stroke_width=2.6),
                    num_dashes=6,
                )
                for k in range(-2, 3)
            ]
        )
        jump_rings = VGroup(
            *[Circle(radius=0.16, color=RED, stroke_width=2.2).move_to(f_ax.c2p(k, k - 0.5)) for k in range(-2, 3)]
        )

        with self.cue("s01_15"):
            self.play(
                LaggedStart(*[Create(jl) for jl in jump_lines], lag_ratio=0.12),
                LaggedStart(*[GrowFromCenter(jr) for jr in jump_rings], lag_ratio=0.12),
                run_time=1.3,
            )

        # Shift plot cleanly to the left; write plain 3B1B prose questions on the right (NO boxes!)
        plot_grp = VGroup(f_grid, f_ax, f_exact, f_lbl, jump_lines, jump_rings)
        q_title = serif("Two Subquestions", font_size=36, color=WHITE).move_to([3.3, 2.35, 0])
        q_ul = Line(LEFT * 2.3, RIGHT * 2.3, color=GRAY_DIM, stroke_width=1.3).next_to(q_title, DOWN, buff=0.14)

        with self.cue("s01_16"):
            self.play(
                plot_grp.animate.scale(0.84).move_to([-3.3, 0.25, 0]),
                FadeIn(q_title),
                Create(q_ul),
                run_time=1.1,
            )

        q1_txt = serif(
            r"\textbf{1.} Approximate $\lfloor x \rfloor$ using only\\Graphwar's 13 allowed operators.",
            font_size=30,
            color=BLUE,
            tex_environment="flushleft",
        ).move_to([3.3, 0.85, 0])

        with self.cue("s01_17"):
            self.play(Write(q1_txt), run_time=1.3)

        q2_txt = serif(
            r"\textbf{2.} Further process it so the curve\\actually survives Graphwar's engine.",
            font_size=30,
            color=YELLOW,
            tex_environment="flushleft",
        ).move_to([3.3, -0.85, 0])

        with self.cue("s01_18"):
            self.play(Write(q2_txt), run_time=1.3)

        self.clear_stage(run_time=0.8)
