"""Chapter 3: The arctan(cot(pi x)) exact identity & 3 generations of arctan approximations.

Pure 3Blue1Brown style: #000000 black, Computer Modern LaTeX typography, zero boxes/pills,
single-VMobject in-place curve morphs, driven 1-to-1 by standalone subtitles.
"""

from __future__ import annotations

import numpy as np
from manim import (
    Create,
    Cross,
    DashedVMobject,
    DOWN,
    FadeIn,
    FadeOut,
    LEFT,
    Line,
    RIGHT,
    ManimColor,
    UpdateFromAlphaFunc,
    interpolate_color,
    Transform,
    UP,
    VGroup,
    Write,
)

from shared.components import (
    make_axes,
    make_blue_grid,
    make_sampled_curve,
    make_screenshot,
    plot_continuous_curve,
)
from shared.style import (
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
from shared.transitions import local_match
from videos.floor.formulae import atan_path, first_try, fit, error_readout
from videos.floor.math_utils import (
    arctan_iq,
    arctan_numerical_best,
    arctan_try1,
    arctan_try2,
    cot_exact,
)
from videos.floor.scenes import FloorScene


class S03ArctanEvolution(FloorScene):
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
        eq_top, eq_atan, eq_saw, eq_floor = atan_path()
        for eq in (eq_top, eq_atan, eq_saw, eq_floor):
            eq.move_to([0, 3.18, 0])

        # Preserve the abscissa of every point, including branches which move
        # out of the viewport. The NaNs mark breaks, never vertical connectors.
        xs = np.concatenate([
            np.r_[np.linspace(max(k + 0.001, -3.4), min(k + 0.999, 3.4), 201), np.nan]
            for k in range(-4, 4)
        ])
        cot_y = cot_exact(np.pi * xs)
        atan_y = np.arctan(cot_y)
        saw_y = atan_y / np.pi
        floor_y = saw_y + xs - 0.5
        cot_curve = make_sampled_curve(ax, xs, cot_y, color=PURPLE, stroke_width=3.0)

        def morph(start, end, col1, col2):
            def update(curve, alpha):
                y = start + alpha * (end - start)
                color = interpolate_color(ManimColor(col1), ManimColor(col2), alpha)
                curve.set_points(make_sampled_curve(ax, xs, y).points).set_color(color)
            return UpdateFromAlphaFunc(cot_curve, update)

        with self.cue("s03_02"):
            self.play(Write(eq_top), FadeIn(grid), Create(ax), run_time=1.1)
            self.play(Create(cot_curve), run_time=1.4)

        with self.cue("s03_03"):
            self.sync_to_word(["apply"], fallback=0.56)
            self.play(local_match(eq_top, eq_atan), morph(cot_y, atan_y, PURPLE, BLUE), run_time=1.65)
            self.sync_to_word(["straightens"], fallback=6.80, lead=0.26)
            slope = mtex(r"\text{slope}=-\pi", font_size=24, color=GOLD).move_to(ax.c2p(1.9, 2.12))
            segment = Line(ax.c2p(0, np.pi / 2), ax.c2p(1, -np.pi / 2), color=GOLD, stroke_width=3.2)
            self.play(FadeIn(slope), Create(segment), run_time=0.8)

        with self.cue("s03_04"):
            self.play(FadeOut(slope), FadeOut(segment), local_match(eq_atan, eq_saw),
                      morph(atan_y, saw_y, BLUE, TEAL), run_time=1.4)

        diag = DashedVMobject(
            plot_continuous_curve(
                ax, lambda x: x - 0.5, x_min=-2.1, x_max=3.1, samples=300, color=GRAY_AXIS, stroke_width=1.8
            ),
            num_dashes=34,
        )
        with self.cue("s03_05"):
            self.play(Create(diag), run_time=0.85)
            self.sync_to_word(["cancel"], fallback=5.45, lead=0.43)
            self.play(local_match(eq_saw, eq_floor), morph(saw_y, floor_y, TEAL, GOLD), run_time=1.35)

        # Call out missing arctan right when narration hits "except"
        atan_part = eq_floor.get_part_by_tex(r"\arctan")
        atan_cross = Cross(atan_part, stroke_color=RED, stroke_width=3.2)
        with self.cue("s03_06"):
            self.sync_to_word(["except"], min_t=2.5, fallback=3.7, lead=0.10)
            self.play(atan_part.animate.set_color(RED), Create(atan_cross), run_time=0.9)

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

        linearization = mtex(r"\arcsin(t)\approx\frac{\pi}{2}t",
                             font_size=32, color=GRAY_LIGHT).move_to([0, 0.95, 0])
        d2, plus_c, d4, g1_eq = first_try()
        d4.move_to([0, -0.35, 0])
        for eq in (d2, plus_c):
            eq.move_to([0, -0.35, 0])
            eq.align_to(d4, LEFT)
        plus_c.get_part_by_tex("c").set_color(YELLOW)
        g1_eq.move_to([0, 3.18, 0])
        d2_note = mtex(r"f(\pm\infty)=\pm\frac{\pi}{2}", r"\qquad f'(0)=\frac{\pi}{2}\ne 1",
                       font_size=28, color=GRAY_LIGHT).move_to([0, -1.70, 0])

        with self.cue("s03_09"):
            self.play(Write(linearization), run_time=0.9)
            self.sync_to_word(["with"], fallback=2.40)
            self.play(Write(d2), run_time=1.25)
            self.sync_to_word(["asymptotes"], fallback=6.46)
            self.play(FadeIn(d2_note[0]), run_time=0.6)
            self.sync_to_word(["wrong"], fallback=10.3)
            self.play(FadeIn(d2_note[1]), run_time=0.6)

        d3 = mtex(r"f'(0)=\frac{\pi/2}{1+c}=1", r"\quad\Longrightarrow\quad c=\frac{\pi}{2}-1",
                  font_size=31, color=YELLOW).move_to([0, -1.70, 0])
        with self.cue("s03_10"):
            self.sync_to_word(["constant"], fallback=1.34)
            self.play(FadeOut(d2_note), local_match(d2, plus_c), run_time=1.05)
            self.sync_to_word(["requiring"], fallback=3.94)
            self.play(Write(d3[0]), run_time=0.95)
            self.sync_to_word(["fixes"], fallback=6.56)
            self.play(Write(d3[1]), run_time=0.9)
            self.sync_to_word(["pi"], min_t=7.5, fallback=8.42)
            self.play(local_match(plus_c, d4), run_time=1.1)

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

        approx_c = plot_continuous_curve(u_ax, arctan_try1, samples=900, color=BLUE, stroke_width=2.8)
        err_c = plot_continuous_curve(
            e_ax, lambda u: arctan_try1(u) - np.arctan(u), samples=900, color=RED, stroke_width=2.8, y_clamp=(-0.016, 0.016)
        )

        with self.cue("s03_11"):
            self.play(
                FadeOut(VGroup(d1, linearization, d3)),
                local_match(d4, g1_eq),
                run_time=0.9,
            )
            self.play(
                FadeIn(u_grid), Create(u_ax), FadeIn(u_lbl), Create(true_atan), Create(approx_c),
                FadeIn(e_grid), Create(e_ax), FadeIn(e_lbl), FadeIn(e_ticks), Create(err_c),
                run_time=1.0,
            )

        err_readout = error_readout("0.0133", "0.004", RED)
        err_readout.next_to(e_ax, DOWN, buff=0.22)

        with self.cue("s03_12"):
            self.sync_to_word(["maximum"], fallback=2.12)
            self.play(FadeIn(err_readout), run_time=0.8)

        g2_template, set_a, set_b, g2_solved, g3_eq = fit()
        for eq in (g2_template, set_a, set_b, g2_solved, g3_eq):
            eq.move_to([0, 3.18, 0])
        dc_f2 = make_screenshot("discord_finnley_atan2.png", max_width=6.6,
                                max_height=2.3).move_to([0, 0.20, 0])
        previous = serif(r"Plots below show the first try", font_size=22, color=BLUE)
        previous.next_to(u_ax, DOWN, buff=0.40)
        with self.cue("s03_13"):
            self.play(FadeOut(g1_eq), FadeIn(dc_f2, scale=0.94), FadeIn(previous), run_time=0.70)
            self.sync_to_word(["template"], fallback=1.86)
            self.play(FadeIn(g2_template), run_time=0.75)

        conditions = mtex(
            r"f'(0)=1", r"\qquad f(1)=\frac{\pi}{4}", r"\qquad\lim_{x\to\infty}f(x)=\frac{\pi}{2}",
            font_size=23, color=GRAY_LIGHT,
        ).move_to([0, 2.36, 0])
        with self.cue("s03_14"):
            self.play(FadeOut(dc_f2), run_time=0.65)
            for term, keyword, t in zip(conditions, ("prime", "f", "limit"), (3.68, 5.68, 8.96)):
                self.sync_to_word([keyword], min_t=t - 0.55, fallback=t, lead=0.25)
                self.play(FadeIn(term, shift=UP * 0.08), run_time=0.55)
            self.sync_to_word(["uniquely"], fallback=11.30, lead=0.05)
            self.play(local_match(g2_template, set_a), conditions[2].animate.set_color(YELLOW), run_time=1.0)
            self.sync_to_word(["b"], min_t=12, fallback=13.1)
            self.play(local_match(set_a, set_b), conditions[1].animate.set_color(YELLOW), run_time=1.0)
            self.sync_to_word(["c"], min_t=15, fallback=16.36)
            self.play(local_match(set_b, g2_solved), conditions[0].animate.set_color(YELLOW), run_time=1.0)

        approx_c2 = plot_continuous_curve(u_ax, arctan_try2, samples=900, color=YELLOW, stroke_width=2.8)
        err_c2 = plot_continuous_curve(
            e_ax, lambda u: arctan_try2(u) - np.arctan(u), samples=900, color=YELLOW, stroke_width=2.8, y_clamp=(-0.016, 0.016)
        )
        err_readout2 = error_readout("0.0021", "0.0007", YELLOW)
        err_readout2.next_to(e_ax, DOWN, buff=0.22)

        with self.cue("s03_15"):
            self.sync_to_word(["shrink"], fallback=1.04, lead=0.35)
            self.play(
                FadeOut(previous),
                Transform(approx_c, approx_c2),
                Transform(err_c, err_c2),
                local_match(err_readout, err_readout2),
                run_time=1.4,
            )
            err_readout = err_readout2

        # 3rd Try: Inigo Quilez
        approx_c3 = plot_continuous_curve(u_ax, arctan_iq, samples=900, color=GREEN, stroke_width=2.8)
        err_c3 = plot_continuous_curve(
            e_ax, lambda u: arctan_iq(u) - np.arctan(u), samples=900, color=GREEN, stroke_width=2.8, y_clamp=(-0.016, 0.016)
        )

        with self.cue("s03_16"):
            second_note = serif("Plots below show the second try", font_size=22, color=YELLOW)
            second_note.move_to(previous)
            self.sync_to_word(["inigo"], fallback=3.32)
            self.play(FadeOut(conditions), FadeIn(second_note), local_match(g2_solved, g3_eq), run_time=1.05)

        err_readout3 = error_readout("0.001525", "0.000485", GREEN)
        err_readout3.next_to(e_ax, DOWN, buff=0.22)
        with self.cue("s03_17"):
            self.sync_to_word(["drops", "further"], min_t=3.5, fallback=5.2, lead=0.15)
            self.play(
                FadeOut(second_note), Transform(approx_c, approx_c3),
                Transform(err_c, err_c3),
                local_match(err_readout, err_readout3),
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
