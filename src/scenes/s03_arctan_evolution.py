"""Chapter 3: The arctan(cot(pi x)) exact identity & 3 generations of arctan approximations.

Pure 3Blue1Brown style: #000000 black, Computer Modern LaTeX typography, zero boxes/pills,
single-VMobject in-place curve morphs, driven 1-to-1 by standalone subtitles.
"""

from __future__ import annotations

import numpy as np
from manim import (
    Arrow,
    Create,
    Cross,
    DashedVMobject,
    DOWN,
    FadeIn,
    FadeOut,
    LEFT,
    Line,
    RIGHT,
    ReplacementTransform,
    Transform,
    UP,
    VGroup,
    Write,
)

from src.beats import CueScene
from src.components import (
    make_axes,
    make_blue_grid,
    make_exact_floor_segments,
    make_screenshot,
    plot_continuous_curve,
    plot_discontinuous_curve,
)
from src.math_utils import (
    arctan_iq,
    arctan_numerical_best,
    arctan_try1,
    arctan_try2,
    cot_exact,
    floor_from_arctan,
)
from src.style import (
    BLUE,
    GOLD,
    GRAY_AXIS,
    GRAY_DIM,
    GRAY_LIGHT,
    GREEN,
    PURPLE,
    RED,
    TEAL,
    WHITE,
    YELLOW,
    mtex,
    serif,
)


class S03ArctanEvolution(CueScene):
    scene_id = "s03_arctan_evolution"

    def construct(self) -> None:
        # ------------------------------------------------------------------
        # Exact identity: floor(x) = x - 1/2 + (1/pi)*arctan(cot(pi x))
        # ------------------------------------------------------------------
        with self.cue("s03_01"):
            heading = serif("The Arctangent Path", font_size=48, color=WHITE).move_to([0, 0.7, 0])
            ul = Line(LEFT * 2.8, RIGHT * 2.8, color=GRAY_AXIS, stroke_width=1.4).next_to(heading, DOWN, buff=0.2)
            preview = mtex(r"\arctan(\cot(x))", font_size=44, color=BLUE).next_to(ul, DOWN, buff=0.45)
            self.play(Write(heading), Create(ul), Write(preview), run_time=1.5)

        self.clear_stage(run_time=0.5)

        ax = make_axes((-3.4, 3.4, 1), (-2.6, 2.6, 1), x_length=9.2, y_length=4.55, font_size=19)
        ax.move_to([0, 0.08, 0])
        grid = make_blue_grid(ax)
        ints = [-3, -2, -1, 0, 1, 2, 3]

        eq_top = mtex(r"y = \cot(\pi x) = \frac{1}{\tan(\pi x)}", font_size=34, color=PURPLE).move_to([0, 3.18, 0])
        cot_curve = plot_discontinuous_curve(
            ax, lambda x: cot_exact(np.pi * x), discontinuities=ints, disc_pad=0.015,
            color=PURPLE, stroke_width=2.8, y_bounds=(-2.6, 2.6),
        )

        with self.cue("s03_02"):
            self.play(Write(eq_top), FadeIn(grid), Create(ax), run_time=1.1)
            self.play(Create(cot_curve), run_time=1.4)

        eq_atan = mtex(r"y = \arctan(\cot(\pi x))", font_size=34, color=BLUE).move_to([0, 3.18, 0])
        atan_cot_curve = plot_discontinuous_curve(
            ax, lambda x: np.arctan(cot_exact(np.pi * x)), discontinuities=ints, disc_pad=0.008,
            color=BLUE, stroke_width=3.0, y_bounds=(-2.6, 2.6),
        )

        with self.cue("s03_03"):
            self.play(ReplacementTransform(eq_top, eq_atan), Transform(cot_curve, atan_cot_curve), run_time=1.5)
            eq_top = eq_atan

        eq_saw = mtex(
            r"\frac{1}{\pi}\arctan(\cot(\pi x)) = -x + \frac{1}{2} + k,\quad x\in(k, k+1)",
            font_size=31, color=TEAL,
        ).move_to([0, 3.18, 0])
        saw_curve = plot_discontinuous_curve(
            ax, lambda x: np.arctan(cot_exact(np.pi * x)) / np.pi, discontinuities=ints, disc_pad=0.008,
            color=TEAL, stroke_width=3.0, y_bounds=(-2.6, 2.6),
        )

        with self.cue("s03_04"):
            self.play(ReplacementTransform(eq_top, eq_saw), Transform(cot_curve, saw_curve), run_time=1.4)
            eq_top = eq_saw

        diag = DashedVMobject(
            plot_continuous_curve(
                ax, lambda x: x - 0.5, x_min=-2.1, x_max=3.1, samples=300, color=GRAY_AXIS, stroke_width=1.8
            ),
            num_dashes=34,
        )
        eq_floor = mtex(
            r"\lfloor x \rfloor = x - \frac{1}{2} + \frac{1}{\pi}",
            r"\arctan",
            r"(\cot(\pi x)),\quad x\notin\mathbb{Z}",
            font_size=32, color=WHITE,
        ).move_to([0, 3.18, 0])
        eq_floor[0].set_color(GOLD)
        floor_exact_curve = plot_discontinuous_curve(
            ax, lambda x: floor_from_arctan(x, np.arctan), discontinuities=ints, disc_pad=0.008,
            color=GOLD, stroke_width=3.2, y_bounds=(-2.6, 2.6),
        )

        with self.cue("s03_05"):
            self.play(Create(diag), run_time=0.7)
            self.play(ReplacementTransform(eq_top, eq_floor), Transform(cot_curve, floor_exact_curve), run_time=1.4)
            eq_top = eq_floor

        # Call out missing arctan
        atan_cross = Cross(eq_floor[1], stroke_color=RED, stroke_width=3.2)
        with self.cue("s03_06"):
            self.play(eq_floor[1].animate.set_color(RED), Create(atan_cross), run_time=0.9)

        goal_eq = mtex(r"\arctan(x) \approx \; ?", font_size=50, color=YELLOW).move_to([0, 0.4, 0])
        with self.cue("s03_07"):
            self.play(
                FadeOut(VGroup(grid, ax, diag, cot_curve, eq_floor, atan_cross)),
                Write(goal_eq),
                run_time=1.1,
            )

        # ------------------------------------------------------------------
        # Step-by-step derivation of 1st Try on pure black
        # ------------------------------------------------------------------
        self.play(FadeOut(goal_eq), run_time=0.4)

        d1 = mtex(r"\arctan(x) = \arcsin\!\left(\frac{x}{\sqrt{1 + x^2}}\right)", font_size=38, color=WHITE).move_to([0, 2.1, 0])
        with self.cue("s03_08"):
            self.play(Write(d1), run_time=1.3)

        d2 = mtex(
            r"\arcsin(t) \approx \frac{\pi}{2} t \quad\Longrightarrow\quad \arctan(x) \approx \frac{\pi}{2}\frac{x}{\sqrt{1 + x^2}}",
            font_size=34, color=BLUE,
        ).move_to([0, 0.65, 0])
        d2_note = serif(r"matches asymptotes $\pm\frac{\pi}{2}$, but $f'(0) = \frac{\pi}{2} \neq 1$", font_size=26, color=GRAY_LIGHT).next_to(d2, DOWN, buff=0.22)

        with self.cue("s03_09"):
            self.play(Write(d2), FadeIn(d2_note), run_time=1.4)

        d3 = mtex(
            r"\text{Add } c \text{ to denominator, set } \frac{\pi}{2}f'(0) = 1 \;\Longrightarrow\; c = \frac{\pi}{2} - 1",
            font_size=30, color=YELLOW,
        ).move_to([0, -0.75, 0])
        d4 = mtex(
            r"\arctan(x) \approx \frac{\pi}{2}\frac{x}{\sqrt{1 + x^2} + \frac{\pi}{2} - 1}",
            font_size=38, color=BLUE,
        ).move_to([0, -1.95, 0])

        with self.cue("s03_10"):
            self.play(Write(d3), run_time=1.2)
            self.play(Write(d4), run_time=1.1)

        # ------------------------------------------------------------------
        # Dual-plot race: 1:1 arctan(u) on left, magnified stretched error on right
        # ------------------------------------------------------------------
        u_ax = make_axes((-4.6, 4.6, 2), (-2.0, 2.0, 1), x_length=5.8, y_length=3.3, equal_aspect=True, font_size=18)
        u_ax.move_to([-3.25, 0.10, 0])
        u_grid = make_blue_grid(u_ax)
        u_lbl = serif(r"$\arctan(u)$ vs approximation", font_size=23, color=GRAY_LIGHT).next_to(u_ax, UP, buff=0.14)
        true_atan = plot_continuous_curve(u_ax, np.arctan, samples=800, color=GOLD, stroke_width=2.4)

        e_ax = make_axes((-4.6, 4.6, 2), (-0.016, 0.016, 0.008), x_length=5.8, y_length=3.1, equal_aspect=False, include_numbers=False)
        e_ax.move_to([3.25, 0.10, 0])
        e_grid = make_blue_grid(e_ax)
        e_lbl = serif(r"Magnified error: $f(u) - \arctan(u)$", font_size=23, color=RED).next_to(e_ax, UP, buff=0.14)
        e_ticks = VGroup(
            mtex(r"+0.016", font_size=18, color=GRAY_AXIS).next_to(e_ax.c2p(0, 0.016), RIGHT, buff=0.08),
            mtex(r"-0.016", font_size=18, color=GRAY_AXIS).next_to(e_ax.c2p(0, -0.016), RIGHT, buff=0.08),
        )

        g1_eq = mtex(
            r"\text{1st try:}\quad \arctan(x) \approx \frac{\pi}{2}\frac{x}{\sqrt{1 + x^2} + \frac{\pi}{2} - 1}",
            font_size=31, color=BLUE,
        ).move_to([0, 3.18, 0])

        approx_c = plot_continuous_curve(u_ax, arctan_try1, samples=900, color=BLUE, stroke_width=2.8)
        err_c = plot_continuous_curve(
            e_ax, lambda u: arctan_try1(u) - np.arctan(u), samples=900, color=RED, stroke_width=2.8, y_clamp=(-0.016, 0.016)
        )

        with self.cue("s03_11"):
            self.play(
                FadeOut(VGroup(d1, d2, d2_note, d3)),
                ReplacementTransform(d4, g1_eq),
                run_time=0.9,
            )
            self.play(
                FadeIn(u_grid), Create(u_ax), FadeIn(u_lbl), Create(true_atan),
                FadeIn(e_grid), Create(e_ax), FadeIn(e_lbl), FadeIn(e_ticks),
                run_time=1.0,
            )

        err_readout = serif(r"$\max|\text{err}| = 0.0133 \quad (\text{floor err} \approx 0.004)$", font_size=23, color=RED)
        err_readout.next_to(e_ax, DOWN, buff=0.22)

        with self.cue("s03_12"):
            self.play(Create(approx_c), Create(err_c), FadeIn(err_readout), run_time=1.3)

        # 2nd Try: Pop in Finnley's Discord message briefly, then transform directly into formula!
        g2_template = mtex(
            r"\text{2nd try (Finnley):}\quad f(x) = \frac{ax}{b + \sqrt{c + x^2}}",
            font_size=31, color=YELLOW,
        ).move_to([0, 3.18, 0])
        dc_f2 = make_screenshot(
            "discord_finnley_atan2.png",
            max_width=6.6,
            max_height=2.3,
        ).move_to([0, 0.20, 0])

        with self.cue("s03_13"):
            self.play(ReplacementTransform(g1_eq, g2_template), FadeIn(dc_f2, scale=0.94), run_time=1.0)

        g2_solved = mtex(
            r"\arctan(x) \approx \frac{\pi}{2}\frac{x}{0.620 + \sqrt{0.903 + x^2}}",
            font_size=32, color=YELLOW,
        ).move_to([0, 3.20, 0])
        cond_sub = mtex(
            r"f'(0)=1,\;\; f(1)=\frac{\pi}{4},\;\; \lim_{x\to\infty}f(x)=\frac{\pi}{2}",
            font_size=22, color=GRAY_LIGHT,
        ).next_to(g2_solved, DOWN, buff=0.10)

        with self.cue("s03_14"):
            self.play(
                FadeOut(dc_f2, scale=0.88, shift=UP * 0.25),
                FadeIn(cond_sub, shift=DOWN * 0.10),
                ReplacementTransform(g2_template, g2_solved),
                run_time=1.1,
            )

        approx_c2 = plot_continuous_curve(u_ax, arctan_try2, samples=900, color=YELLOW, stroke_width=2.8)
        err_c2 = plot_continuous_curve(
            e_ax, lambda u: arctan_try2(u) - np.arctan(u), samples=900, color=YELLOW, stroke_width=2.8, y_clamp=(-0.016, 0.016)
        )
        err_readout2 = serif(r"$\max|\text{err}| = 0.0021 \quad (\text{floor err} \approx 0.0007)$", font_size=23, color=YELLOW)
        err_readout2.next_to(e_ax, DOWN, buff=0.22)

        with self.cue("s03_15"):
            self.play(
                Transform(approx_c, approx_c2),
                Transform(err_c, err_c2),
                ReplacementTransform(err_readout, err_readout2),
                run_time=1.4,
            )
            err_readout = err_readout2

        # 3rd Try: Inigo Quilez
        g3_eq = mtex(
            r"\text{3rd try (Inigo Quilez):}\quad \arctan(x) \approx \frac{\pi^2 x}{4 + \sqrt{34 + (2\pi x)^2}}",
            font_size=31, color=GREEN,
        ).move_to([0, 3.18, 0])
        approx_c3 = plot_continuous_curve(u_ax, arctan_iq, samples=900, color=GREEN, stroke_width=2.8)
        err_c3 = plot_continuous_curve(
            e_ax, lambda u: arctan_iq(u) - np.arctan(u), samples=900, color=GREEN, stroke_width=2.8, y_clamp=(-0.016, 0.016)
        )

        with self.cue("s03_16"):
            self.play(FadeOut(cond_sub), ReplacementTransform(g2_solved, g3_eq), run_time=0.9)

        err_readout3 = serif(r"$\max|\text{err}| = 0.001525 \quad (\text{floor err} \approx 0.000485)$", font_size=23, color=GREEN)
        err_readout3.next_to(e_ax, DOWN, buff=0.22)
        with self.cue("s03_17"):
            self.sync_to_word(["drops", "further"], min_t=3.5, fallback=5.2, lead=0.15)
            self.play(
                Transform(approx_c, approx_c3),
                Transform(err_c, err_c3),
                ReplacementTransform(err_readout, err_readout3),
                run_time=1.3,
            )
            err_readout = err_readout3

        # Bonus easter egg: Numerical minimax from arctrig.md
        err_num = plot_continuous_curve(
            e_ax, lambda u: arctan_numerical_best(u) - np.arctan(u), samples=900, color=PURPLE, stroke_width=2.4, y_clamp=(-0.016, 0.016)
        )
        num_note = serif(r"Bonus (numerical minimax): $0.000431$", font_size=22, color=PURPLE).next_to(u_ax, DOWN, buff=0.22)

        with self.cue("s03_18"):
            self.play(Create(err_num), FadeIn(num_note), run_time=1.0)

        self.clear_stage(run_time=0.6)

        iq_shot = make_screenshot(
            "discord_iq_arctan.png",
            caption="Graphwar Discord, August 11, 2026",
            max_width=8.4,
            max_height=4.2,
        ).move_to([0, 0.65, 0])

        with self.cue("s03_19"):
            self.play(FadeIn(iq_shot), run_time=0.9)

        self.clear_stage(run_time=0.6)

        # Final Subquestion 1 result on clean pure black
        s1_done = serif("Subquestion 1 Solved", font_size=34, color=GREEN).move_to([0, 2.0, 0])
        s1_ul = Line(LEFT * 2.4, RIGHT * 2.4, color=GRAY_DIM, stroke_width=1.3).next_to(s1_done, DOWN, buff=0.14)
        final_iq = mtex(
            r"\lfloor x \rfloor \approx x - \frac{1}{2} + \frac{\pi\cot(\pi x)}{4 + \sqrt{34 + (2\pi\cot(\pi x))^2}}",
            font_size=40, color=WHITE,
        ).move_to([0, 0.25, 0])

        with self.cue("s03_20"):
            self.play(FadeIn(s1_done), Create(s1_ul), Write(final_iq), run_time=1.6)

        self.clear_stage(run_time=0.7)
