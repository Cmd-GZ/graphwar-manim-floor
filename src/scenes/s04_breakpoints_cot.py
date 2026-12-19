"""Chapter 4: Eliminating Breakpoints (optimize/Function Function.java & continuous cotangent).

Pure 3Blue1Brown style: #000000 black, zero boxes/pills, exact Graphwar I engine simulation,
real syntax-colored Function.java excerpt from optimize/Function next to visual step-halving,
single-VMobject eps sweep, and Discord pop-in.
"""

from __future__ import annotations

import numpy as np
from manim import (
    Arrow,
    Create,
    Cross,
    DOWN,
    Dot,
    FadeIn,
    FadeOut,
    Flash,
    LEFT,
    Line,
    RIGHT,
    ReplacementTransform,
    SurroundingRectangle,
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
    make_java_function_snippet,
    make_sampled_curve,
    make_screenshot,
    mtex_with_marked_x,
    plot_continuous_curve,
)
from src.math_utils import cot_continuous, floor_cot_continuous, simulate_gw1_normal
from src.style import (
    BLUE,
    GOLD,
    GRAY_DIM,
    GREEN,
    PURPLE,
    RED,
    WHITE,
    YELLOW,
    mtex,
    serif,
)


class S04BreakpointsCot(CueScene):
    scene_id = "s04_breakpoints_cot"

    def construct(self) -> None:
        # ------------------------------------------------------------------
        # Firing IQ cot(pi x) in Graphwar I -> dies at the first integer!
        # ------------------------------------------------------------------
        gw = make_graphwar_plane(
            x_length=8.4,
            x_range=(-7.5, 7.5, 1),
            y_range=(-4.5, 4.5, 1),
            obstacles=[],
            shooter=(-5.5, -3.5),
            targets=[(3.5, 2.5)],
            center=(0.0, 0.35, 0.0),
        )
        ax = gw["axes"]
        eq_fire = mtex(
            r"y = x - \frac{1}{2} + \frac{\pi\cot(\pi x)}{4 + \sqrt{34 + (2\pi\cot(\pi x))^2}}",
            font_size=28, color=BLUE,
        ).move_to([0, 3.42, 0])

        with self.cue("s04_01"):
            self.play(Write(eq_fire), FadeIn(gw["plane"]), run_time=1.3)

        xs_die, ys_die, _ = simulate_gw1_normal(
            lambda x: floor_cot_continuous(x, eps=1e-7),
            x0=-5.5, y0=-3.5, x_max=6.5, y_bounds=(-4.5, 4.5),
        )
        traj_die = make_sampled_curve(ax, xs_die, ys_die, color=RED, stroke_width=3.2)
        stop_pt = ax.c2p(float(xs_die[-1]), float(ys_die[-1]))
        stop_x = Cross(scale_factor=0.22, stroke_color=RED, stroke_width=3.8).move_to(stop_pt)
        die_lbl = serif(r"Terminated at $x = -5$", font_size=25, color=RED).next_to(stop_x, RIGHT, buff=0.22)

        with self.cue("s04_02"):
            self.play(Create(traj_die), run_time=1.0, rate_func=linear)
            self.play(Flash(stop_pt, color=RED, line_length=0.25), Create(stop_x), FadeIn(die_lbl), run_time=0.8)

        self.clear_stage(run_time=0.6)

        # ------------------------------------------------------------------
        # Inside real Function.java (optimize/Function) + Visual Step-Halving
        # ------------------------------------------------------------------
        code_block, code_lines = make_java_function_snippet(font_size=12.6)
        code_block.move_to([-3.30, 0.90, 0])
        divider = Line([0.35, 3.15, 0], [0.35, -2.15, 0], color=GRAY_DIM, stroke_width=1.2)

        with self.cue("s04_03"):
            self.play(Create(divider), FadeIn(code_block), run_time=1.3)

        # Right side: magnified steep cliff (stretched horizontally to show step halving clearly)
        s_ax = make_axes((-0.24, 0.24, 0.1), (-0.6, 0.6, 0.3), x_length=5.3, y_length=4.0, equal_aspect=False, include_numbers=False)
        s_ax.move_to([3.65, 0.65, 0])
        s_grid = make_blue_grid(s_ax)
        cliff = plot_continuous_curve(s_ax, lambda u: 0.5 * np.tanh(35.0 * u), samples=600, color=BLUE, stroke_width=3.0)

        u0 = -0.02
        p0 = s_ax.c2p(u0, float(0.5 * np.tanh(35.0 * u0)))
        dot0 = Dot(p0, radius=0.06, color=YELLOW)

        u1 = u0 + 0.14
        arr1 = Arrow(p0, s_ax.c2p(u1, float(0.5 * np.tanh(35.0 * u1))), buff=0.0, color=RED, stroke_width=3.2, max_tip_length_to_length_ratio=0.14)
        hl0 = SurroundingRectangle(code_lines[4], color=YELLOW, buff=0.05, stroke_width=1.6)
        step_lbl = mtex(r"\Delta x = 0.01 \implies \Delta x^2 + \Delta y^2 > 0.001", font_size=21, color=RED).next_to(s_ax, DOWN, buff=0.22)

        with self.cue("s04_04"):
            self.play(FadeIn(s_grid), Create(s_ax), Create(cliff), FadeIn(dot0), run_time=1.0)
            self.play(Create(hl0), Create(arr1), FadeIn(step_lbl), run_time=1.0)

        # Halving steps
        u2 = u0 + 0.07
        arr2 = Arrow(p0, s_ax.c2p(u2, float(0.5 * np.tanh(35.0 * u2))), buff=0.0, color=RED, stroke_width=3.2, max_tip_length_to_length_ratio=0.16)
        u3 = u0 + 0.035
        arr3 = Arrow(p0, s_ax.c2p(u3, float(0.5 * np.tanh(35.0 * u3))), buff=0.0, color=RED, stroke_width=3.2, max_tip_length_to_length_ratio=0.18)
        hl2 = SurroundingRectangle(code_lines[10], color=BLUE, buff=0.05, stroke_width=1.6)
        lbl_half = mtex(r"\Delta x \leftarrow \Delta x / 2 \quad \text{(still too long)}", font_size=21, color=YELLOW).next_to(s_ax, DOWN, buff=0.22)

        with self.cue("s04_05"):
            self.play(Transform(hl0, hl2), Transform(arr1, arr2), ReplacementTransform(step_lbl, lbl_half), run_time=1.0)
            self.play(Transform(arr1, arr3), run_time=0.8)
            step_lbl = lbl_half

        hl_kill = SurroundingRectangle(VGroup(code_lines[6], code_lines[7]), color=RED, buff=0.06, stroke_width=1.8)
        lbl_kill = mtex(r"\Delta x \le 10^{-5} \implies \texttt{endFunc = true}", font_size=21, color=RED).next_to(s_ax, DOWN, buff=0.22)

        with self.cue("s04_06"):
            self.play(Transform(hl0, hl_kill), ReplacementTransform(step_lbl, lbl_kill), Flash(p0, color=RED, line_length=0.2), run_time=1.0)
            step_lbl = lbl_kill

        ceiling_eq = mtex(
            r"|f'(x)|_{\max} \approx \frac{\sqrt{0.001}}{10^{-5}} \approx 3162",
            font_size=28, color=YELLOW,
        ).move_to([-3.30, -1.92, 0])

        with self.cue("s04_07"):
            self.play(Write(ceiling_eq), run_time=1.2)

        with self.cue("s04_08"):
            self.wait(0.6)

        self.clear_stage(run_time=0.6)

        # ------------------------------------------------------------------
        # Continuous Cotangent Derivation & Live Epsilon Sweep
        # ------------------------------------------------------------------
        cot_id = mtex(r"\cot(x) = \frac{\sin(2x)}{1 - \cos(2x)}", font_size=44, color=WHITE).move_to([0, 1.2, 0])
        with self.cue("s04_09"):
            self.play(Write(cot_id), run_time=1.3)

        cot_reg = mtex(
            r"\cot(x) \approx \frac{\sin(2x)}{1 - \cos(2x) + ",
            r"\varepsilon",
            r"}",
            font_size=44, color=WHITE,
        ).move_to([0, 1.2, 0])
        cot_reg[1].set_color(YELLOW)
        with self.cue("s04_10"):
            self.play(ReplacementTransform(cot_id, cot_reg), run_time=1.0)

        # Dual plots: left cot(pi x) stretched for poles, right floor(x) strict 1:1 equal aspect!
        c_ax = make_axes((-1.6, 1.6, 1), (-6, 6, 3), x_length=5.4, y_length=3.35, equal_aspect=False, font_size=17)
        c_ax.move_to([-3.25, 0.15, 0])
        c_grid = make_blue_grid(c_ax)
        c_lbl = serif(r"Continuous $\cot(\pi x)$", font_size=23, color=PURPLE).next_to(c_ax, UP, buff=0.12)

        fl_ax = make_axes((-1.8, 1.8, 1), (-2.1, 1.6, 1), x_length=5.4, y_length=3.35, equal_aspect=True, font_size=17)
        fl_ax.move_to([3.25, 0.15, 0])
        fl_grid = make_blue_grid(fl_ax)
        fl_lbl = serif(r"Resulting $\lfloor x \rfloor$ approximation", font_size=23, color=BLUE).next_to(fl_ax, UP, buff=0.12)
        fl_exact = make_exact_floor_segments(fl_ax, -1.8, 1.8, color=GOLD, dashed=True, stroke_width=2.0)

        cot_cur = plot_continuous_curve(
            c_ax, lambda x: cot_continuous(np.pi * x, 0.25), samples=1200, color=PURPLE, stroke_width=2.8, y_clamp=(-6, 6)
        )
        fl_cur = plot_continuous_curve(
            fl_ax, lambda x: floor_cot_continuous(x, 0.25), samples=1200, color=YELLOW, stroke_width=2.8, y_clamp=(-2.1, 1.6)
        )

        with self.cue("s04_11"):
            self.play(cot_reg.animate.scale(0.74).move_to([0, 3.15, 0]), run_time=0.8)
            self.play(
                FadeIn(c_grid), Create(c_ax), FadeIn(c_lbl), Create(cot_cur),
                FadeIn(fl_grid), Create(fl_ax), FadeIn(fl_lbl), Create(fl_exact), Create(fl_cur),
                run_time=1.1,
            )

        peak_arr = Arrow(c_ax.c2p(0.55, 4.2), c_ax.c2p(0.08, 3.4), buff=0.05, color=YELLOW, stroke_width=2.2)
        peak_txt = serif("finite smooth peak", font_size=21, color=YELLOW).next_to(peak_arr.get_start(), RIGHT, buff=0.06)
        with self.cue("s04_12"):
            self.play(Create(peak_arr), FadeIn(peak_txt), run_time=0.9)

        self.play(FadeOut(VGroup(peak_arr, peak_txt)), run_time=0.35)

        def _make_status(eps_s: str, msg: str, col: str):
            return serif(rf"$\varepsilon = {eps_s}$\qquad {msg}", font_size=24, color=col).move_to([0, -2.08, 0])

        st = _make_status("0.25", r"max slope $\approx 8$ (rounded corners)", YELLOW)
        with self.cue("s04_13"):
            self.sync_to_word(["25", "two", "rounded"], min_t=1.8, fallback=2.5)
            self.play(FadeIn(st), run_time=0.5)
            self.sync_to_word(["0", "02", "zero", "sharpen"], min_t=6.0, fallback=7.8)
            cot_02 = plot_continuous_curve(c_ax, lambda x: cot_continuous(np.pi * x, 0.02), samples=1200, color=PURPLE, stroke_width=2.8, y_clamp=(-6, 6))
            fl_02 = plot_continuous_curve(fl_ax, lambda x: floor_cot_continuous(x, 0.02), samples=1200, color=BLUE, stroke_width=2.8, y_clamp=(-2.1, 1.6))
            st_02 = _make_status("0.02", r"max slope $\approx 100$ (sharper steps)", BLUE)
            self.play(Transform(cot_cur, cot_02), Transform(fl_cur, fl_02), ReplacementTransform(st, st_02), run_time=1.15)
            st = st_02

        cot_tiny = plot_continuous_curve(c_ax, lambda x: cot_continuous(np.pi * x, 0.0001), samples=1400, color=PURPLE, stroke_width=2.6, y_clamp=(-6, 6))
        fl_tiny = plot_continuous_curve(fl_ax, lambda x: floor_cot_continuous(x, 0.0001), samples=1400, color=RED, stroke_width=2.8, y_clamp=(-2.1, 1.6))
        st_tiny = _make_status("0.0001", r"max slope $\approx 20{,}080 > 3162$ (stopped in GW I)", RED)
        with self.cue("s04_14"):
            self.play(Transform(cot_cur, cot_tiny), Transform(fl_cur, fl_tiny), ReplacementTransform(st, st_tiny), run_time=1.2)
            st = st_tiny

        cot_ok = plot_continuous_curve(c_ax, lambda x: cot_continuous(np.pi * x, 0.0007), samples=1400, color=PURPLE, stroke_width=2.6, y_clamp=(-6, 6))
        fl_ok = plot_continuous_curve(fl_ax, lambda x: floor_cot_continuous(x, 0.0007), samples=1400, color=GREEN, stroke_width=2.8, y_clamp=(-2.1, 1.6))
        st_ok = _make_status("0.0007", r"max slope $\approx 2868 < 3162$ (GW I sweet spot; GW II: $10^{-11}$)", GREEN)
        with self.cue("s04_15"):
            self.play(Transform(cot_cur, cot_ok), Transform(fl_cur, fl_ok), ReplacementTransform(st, st_ok), run_time=1.2)
            st = st_ok

        self.clear_stage(run_time=0.6)

        # ------------------------------------------------------------------
        # Real Graphwar I Test: floor(2*sin(x)) + Discord retune pop-in -> 5 x's
        # ------------------------------------------------------------------
        gw1_shot = make_screenshot(
            "gw1_floor_2sinx.png",
            caption=r"$\lfloor 2\sin(x) \rfloor$ firing inside Graphwar I",
            max_width=5.8,
            max_height=3.9,
        ).move_to([-3.25, 0.65, 0])

        with self.cue("s04_16"):
            self.play(FadeIn(gw1_shot), run_time=1.0)

        dc_retune = make_screenshot(
            "discord_2sinx_retune.png",
            max_width=6.0,
            max_height=2.2,
        ).move_to([3.30, 0.85, 0])

        full_cot_eq, cot_xs = mtex_with_marked_x(
            r"@x - \frac{1}{2} + \frac{\pi\frac{\sin(2\pi @x)}{1-\cos(2\pi @x)+\varepsilon}}"
            r"{4+\sqrt{34+\left(2\pi\frac{\sin(2\pi @x)}{1-\cos(2\pi @x)+\varepsilon}\right)^2}}",
            font_size=25, color=WHITE,
        )
        full_cot_eq.move_to([3.30, 1.05, 0])
        x_note = serif(r"$x$ appears \textbf{5 times}, and $\varepsilon$ needs retuning", font_size=23, color=YELLOW).next_to(full_cot_eq, DOWN, buff=0.45)

        with self.cue("s04_17"):
            self.play(FadeIn(dc_retune, shift=UP * 0.15), run_time=0.7)
            self.wait(1.8)
            self.play(FadeOut(dc_retune, scale=0.90), FadeIn(full_cot_eq, scale=0.95), run_time=0.9)
            self.play(
                *[g.animate.set_color(YELLOW) for g in cot_xs],
                FadeIn(x_note),
                run_time=0.9,
            )

        self.clear_stage(run_time=0.7)
