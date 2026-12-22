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
    LaggedStart,
    ManimColor,
    UpdateFromAlphaFunc,
    interpolate_color,
    SurroundingRectangle,
    Transform,
    UP,
    VGroup,
    Write,
    linear,
)

from shared.components import (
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
from shared.graphwar_engine import simulate_gw1_normal
from shared.style import (
    BLUE,
    GOLD,
    GRAY_DIM,
    GRAY_LIGHT,
    GREEN,
    PURPLE,
    RED,
    WHITE,
    YELLOW,
    mtex,
    serif,
)
from shared.transitions import local_match
from videos.floor.formulae import halving, regularized_cot, slope_readout
from videos.floor.math_utils import arctan_iq, cot_continuous, floor_from_arctan, floor_cot_continuous
from videos.floor.scenes import FloorScene


class S04BreakpointsCot(FloorScene):
    scene_id = "s04_breakpoints_cot"

    def construct(self) -> None:
        # ------------------------------------------------------------------
        # Firing IQ cot(pi x) in Graphwar I -> dies at the first integer!
        # ------------------------------------------------------------------
        gw = make_graphwar_plane(
            x_length=7.35,
            x_range=(-7.5, 7.5, 1),
            y_range=(-4.5, 4.5, 1),
            obstacles=[],
            shooter=(-5.5, -3.5),
            targets=[(3.5, 2.5)],
            center=(0.0, 0.22, 0.0),
        )
        ax = gw["axes"]
        eq_fire = mtex(
            r"y = x - \frac{1}{2} + \frac{\pi\cot(\pi x)}{4 + \sqrt{34 + (2\pi\cot(\pi x))^2}}",
            font_size=27, color=BLUE,
        ).move_to([0, 3.42, 0])

        with self.cue("s04_01"):
            self.play(Write(eq_fire), FadeIn(gw["plane"]), run_time=1.3)

        xs_die, ys_die, _ = simulate_gw1_normal(
            lambda x: floor_from_arctan(x, arctan_iq),
            x0=-5.5, y0=-3.5, x_max=6.5, y_bounds=(-4.5, 4.5),
        )
        traj_die = make_sampled_curve(ax, xs_die, ys_die, color=RED, stroke_width=3.2)
        stop_pt = ax.c2p(float(xs_die[-1]), float(ys_die[-1]))
        stop_x = Cross(scale_factor=0.22, stroke_color=RED, stroke_width=3.8).move_to(stop_pt)
        die_lbl = serif(r"Stopped just before $x=-5$", font_size=25, color=RED).next_to(stop_x, RIGHT, buff=0.22)

        with self.cue("s04_02"):
            self.play(Create(traj_die), run_time=1.0, rate_func=linear)
            self.play(Flash(stop_pt, color=RED, line_length=0.25), Create(stop_x), FadeIn(die_lbl), run_time=0.8)

        self.clear_stage(run_time=0.6)

        # ------------------------------------------------------------------
        # Inside real Function.java (optimize/Function) + Visual Step-Halving
        # ------------------------------------------------------------------
        code_block, code_lines = make_java_function_snippet(font_size=12.6)
        code_block.move_to([-3.30, 1.16, 0])
        divider = Line([0.35, 3.15, 0], [0.35, -2.15, 0], color=GRAY_DIM, stroke_width=1.2)

        with self.cue("s04_03"):
            self.play(Create(divider), FadeIn(code_block), run_time=1.3)

        # The last two plateaus, magnified horizontally. A trial step from
        # x = -5e-6 crosses the jump even after ten halvings.
        s_ax = make_axes((-0.006, 0.012, 0.003), (-0.71, 0.71, 0.25), x_length=5.3, y_length=3.2,
                         equal_aspect=False, include_numbers=False).move_to([3.65, 0.45, 0])
        s_grid = make_blue_grid(s_ax)
        cliff = VGroup(
            Line(s_ax.c2p(-0.006, -0.5), s_ax.c2p(0, -0.5), color=BLUE, stroke_width=3.0),
            Line(s_ax.c2p(0, 0.5), s_ax.c2p(0.012, 0.5), color=BLUE, stroke_width=3.0),
        )
        p0 = s_ax.c2p(-0.000005, -0.5)
        dot0 = Dot(p0, radius=0.06, color=YELLOW)
        caption = serif("One jump, horizontal zoom (schematic)", font_size=21,
                        color=GRAY_LIGHT).next_to(s_ax, UP, buff=0.15)
        chord = mtex(r"\ell^2=(\Delta x)^2+(\Delta y)^2", font_size=26,
                     color=WHITE).next_to(caption, UP, buff=0.18)

        def step_arrow(i):
            x = -0.000005 + 0.01 / 2**i
            return Arrow(p0, s_ax.c2p(x, 0.5), buff=0, color=RED, stroke_width=3.0,
                         max_tip_length_to_length_ratio=0.09)

        def highlight(i, j=None, color=YELLOW):
            return SurroundingRectangle(VGroup(*code_lines[i:(j or i) + 1]),
                                        color=color, buff=0.055, stroke_width=1.8)

        arr = step_arrow(0)
        hl = highlight(1)
        step, half, quarter, skipped, stopped = halving()
        for label in (step, half, quarter, skipped, stopped):
            label.next_to(s_ax, DOWN, buff=0.26)
        for label in (half, quarter, skipped):
            label.align_to(step, LEFT)

        with self.cue("s04_04"):
            self.sync_to_word(["to"], fallback=1.45, lead=0.32)
            self.play(FadeIn(s_grid), Create(s_ax), Create(cliff), FadeIn(caption), FadeIn(dot0), run_time=1.0)
            self.sync_to_word(["step"], fallback=5.40, lead=0.25)
            self.play(Create(hl), Create(arr), FadeIn(step[:3]), run_time=0.85)
            self.sync_to_word(["checks"], fallback=9.72, lead=0.22)
            self.play(Transform(hl, highlight(4)), Write(chord), run_time=1.05)

        with self.cue("s04_05"):
            self.sync_to_word(["exceeds"], fallback=1.92, lead=0.24)
            self.play(FadeIn(step[3:]), run_time=0.55)
            self.sync_to_word(["repeatedly"], fallback=5.10, lead=0.21)
            self.play(Transform(hl, highlight(10, 11, BLUE)), run_time=0.55)
            self.sync_to_word(["halves"], fallback=5.86, lead=0.27)
            self.play(Transform(arr, step_arrow(1)), local_match(step, half), run_time=0.76)
            self.play(Transform(arr, step_arrow(2)), local_match(half, quarter), run_time=0.76)

        limit = mtex(r"\Delta x", r"\le 10^{-5}", r"\quad", r"\ell^2 > 0.001",
                     font_size=21, color=YELLOW).move_to(step, aligned_edge=LEFT)
        with self.cue("s04_06"):
            self.sync_to_word(["shrinks"], fallback=1.08)
            self.play(Transform(arr, step_arrow(10)), local_match(quarter, skipped), run_time=1.1)
            self.sync_to_word(["ten", "10"], fallback=2.7)
            self.play(Transform(hl, highlight(5)), local_match(skipped, limit), run_time=0.8)
            self.sync_to_word(["sets"], min_t=6.0, fallback=7.99, lead=0.25)
            self.play(Transform(hl, highlight(6, 7, RED)), local_match(limit, stopped),
                      Flash(p0, color=RED, line_length=0.20), run_time=0.85)

        h_min = mtex(r"h=\frac{0.01}{2^{10}}\approx 9.766\times 10^{-6}",
                     font_size=25, color=YELLOW).move_to([-3.30, -1.80, 0])
        ceiling = mtex(r"h=0.01/2^{10},\quad |m|\le\sqrt{\frac{0.001}{h^2}-1}\approx 3238",
                       font_size=24, color=YELLOW).move_to(h_min)
        with self.cue("s04_07"):
            self.sync_to_word(["ten", "10"], fallback=2.11, lead=0.16)
            self.play(Write(h_min), run_time=1.1)
            self.sync_to_word(["steepest"], fallback=7.02, lead=0.37)
            self.play(FadeOut(h_min), run_time=0.3)
            self.play(Write(ceiling), run_time=1.1)

        jump = mtex(r"|\Delta y|\approx 1\gg\sqrt{0.001}", font_size=29, color=RED).move_to(ceiling)
        with self.cue("s04_08"):
            self.sync_to_word(["jumps"], fallback=1.51, lead=0.30)
            self.play(FadeOut(ceiling), run_time=0.25)
            self.play(FadeIn(jump, shift=UP * 0.08), arr.animate.set_color(YELLOW), run_time=0.55)
        self.clear_stage(run_time=0.6)

        # Isolate only the relation and the new denominator term. Anchor the
        # left edge before either formula is added to the scene.
        cot_id, cot_reg = regularized_cot()
        VGroup(cot_id, cot_reg).move_to([0, 1.2, 0])
        with self.cue("s04_09"):
            self.play(Write(cot_id[0]), run_time=0.85)
            self.sync_to_word(["half"], fallback=6.66)
            self.play(Write(cot_id[1:]), run_time=1.2)
        with self.cue("s04_10"):
            self.sync_to_word(["epsilon"], fallback=2.73, lead=0.45)
            self.play(local_match(cot_id, cot_reg, key_map={"=": r"\approx"}), run_time=0.95)

        # Dual plots: left cot(pi x) stretched for poles, right floor(x) strict 1:1 equal aspect!
        c_ax = make_axes((-1.6, 1.6, 1), (-6, 6, 3), x_length=5.4, y_length=3.35, equal_aspect=False, font_size=17)
        c_ax.move_to([-3.25, 0.15, 0])
        c_grid = make_blue_grid(c_ax)
        c_lbl = serif(r"Continuous $\cot(\pi x)$", font_size=23, color=PURPLE).next_to(c_ax, UP, buff=0.12)

        fl_ax = make_axes((-1.8, 1.8, 1), (-2.1, 1.6, 1), x_length=5.4, y_length=3.35, equal_aspect=True, font_size=17)
        fl_ax.move_to([3.25, 0.15, 0])
        fl_grid = make_blue_grid(fl_ax)
        fl_lbl = serif(r"$F_\varepsilon(x)\approx\lfloor x\rfloor$", font_size=23, color=BLUE).next_to(fl_ax, UP, buff=0.12)
        fl_exact = make_exact_floor_segments(fl_ax, -1.8, 1.8, color=GOLD, dashed=True, stroke_width=2.0)

        # Include both flanks of every steep crossing. A uniform grid skips
        # the centre entirely when epsilon is small.
        near = np.geomspace(1e-7, 0.06, 100)
        def sample_points(bound):
            return np.unique(np.r_[np.linspace(-bound, bound, 1601),
                                   np.concatenate([k + np.r_[-near, 0, near] for k in (-1, 0, 1)])])

        xs_c, xs_f = sample_points(1.6), sample_points(1.8)

        def curves(eps, col):
            return VGroup(
                make_sampled_curve(c_ax, xs_c, cot_continuous(np.pi * xs_c, eps), PURPLE, 2.8),
                make_sampled_curve(fl_ax, xs_f, floor_cot_continuous(xs_f, eps), col, 2.8),
            )

        plots = curves(0.25, YELLOW)
        with self.cue("s04_11"):
            self.play(cot_reg.animate.scale(0.74).move_to([0, 3.15, 0]), run_time=0.8)
            self.play(
                FadeIn(c_grid), Create(c_ax), FadeIn(c_lbl), Create(plots[0]),
                FadeIn(fl_grid), Create(fl_ax), FadeIn(fl_lbl), Create(fl_exact), Create(plots[1]),
                run_time=1.1,
            )

        eps = 0.25
        x_peak = np.arccos(1 / (1 + eps)) / (2 * np.pi)
        y_peak = 1 / np.sqrt(eps * (2 + eps))
        p_peak = c_ax.c2p(x_peak, y_peak)
        zero = Dot(c_ax.c2p(0, 0), radius=0.042, color=WHITE)
        peak = Dot(p_peak, radius=0.045, color=YELLOW)
        peak_arr = Arrow(c_ax.c2p(0.50, 4.3), p_peak, buff=0.055, color=YELLOW, stroke_width=2.2)
        peak_txt = mtex(r"y=\tfrac43", font_size=22, color=YELLOW).next_to(peak_arr.get_start(), RIGHT, buff=0.08)
        with self.cue("s04_12"):
            self.sync_to_word(["crosses"], fallback=6.28, lead=0.19)
            self.play(FadeIn(zero), Flash(zero, color=WHITE, line_length=0.14), run_time=0.60)
            self.sync_to_word(["smooth"], fallback=11.62, lead=0.12)
            self.play(Create(peak_arr), FadeIn(peak), FadeIn(peak_txt), run_time=0.85)
        self.play(FadeOut(VGroup(zero, peak, peak_arr, peak_txt)), run_time=0.35)

        def sweep(e0, e1, color0, color1):
            # Replot the actual intermediate functions. Interpolating the paths
            # directly connects out-of-frame parts when a pole leaves the plot.
            def update(group, alpha):
                eps = e0 * (e1 / e0)**alpha
                col = interpolate_color(ManimColor(color0), ManimColor(color1), alpha)
                for old, new in zip(group, curves(eps, col)):
                    old.set_points(new.points).set_color(new.get_color())
            return UpdateFromAlphaFunc(plots, update)

        def status(eps_s, color):
            eps = float(eps_s)
            slope = 1 + 2 * np.pi**2 / (eps * (4 + np.sqrt(34)))
            digits = f"{slope:.2f}" if slope < 1000 else f"{slope:.0f}"
            return slope_readout(eps_s, digits, color).move_to([-2.3, -2.04, 0])

        st, st_02, st_tiny, st_ok = (
            status("0.25", YELLOW), status("0.02", BLUE), status("0.0001", RED), status("0.0007", GREEN)
        )
        for label in (st, st_02, st_ok):
            label.align_to(st_tiny, LEFT)
        failed = serif(r"Graphwar I $\cdot$ stopped", font_size=23, color=RED).move_to([3.25, -2.04, 0])
        worked = serif(r"Graphwar I $\cdot$ passed", font_size=23, color=GREEN).move_to(failed)
        gw2_note = serif(r"Graphwar II sampler $\cdot$ passes down to $10^{-11}$",
                         font_size=21, color=GREEN).move_to(failed)
        with self.cue("s04_13"):
            self.sync_to_word(["25", "two", "rounded"], min_t=1.8, fallback=4.10)
            self.play(FadeIn(st), run_time=0.5)
            self.sync_to_word(["0", "02", "zero", "sharpen"], min_t=6.0, fallback=7.84)
            self.play(sweep(0.25, 0.02, YELLOW, BLUE), local_match(st, st_02), run_time=1.15)
        with self.cue("s04_14"):
            self.sync_to_word(["zero", "0", "one"], min_t=0.9, fallback=1.80, lead=0.11)
            self.play(sweep(0.02, 0.0001, BLUE, RED), local_match(st_02, st_tiny), run_time=1.35)
            self.sync_to_word(["stopping", "stops"], fallback=10.08, lead=0.25)
            self.play(FadeIn(failed), run_time=0.50)
        with self.cue("s04_15"):
            self.sync_to_word(["zero", "0"], min_t=1.0, fallback=1.46, lead=0.11)
            self.play(FadeOut(failed), sweep(0.0001, 0.0007, RED, GREEN),
                      local_match(st_tiny, st_ok), run_time=1.25)
            self.sync_to_word(["slipping", "under", "low"], fallback=7.44, lead=0.25)
            self.play(FadeIn(worked), run_time=0.5)
            self.sync_to_word(["while", "meanwhile"], fallback=10.64, lead=0.25)
            self.play(FadeOut(worked), run_time=0.28)
            self.play(FadeIn(gw2_note), run_time=0.6)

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
        x_note = serif(r"$x$ appears \textbf{5 times}", font_size=25, color=YELLOW)
        x_note.next_to(full_cot_eq, DOWN, buff=0.35)
        retune = mtex(r"\varepsilon:\quad 0.0007\ \longrightarrow\ 0.01",
                      font_size=26, color=YELLOW).next_to(gw1_shot, DOWN, buff=0.26)
        with self.cue("s04_17"):
            self.sync_to_word(["still"], fallback=3.44, lead=0.24)
            self.play(FadeIn(dc_retune, shift=UP * 0.15), run_time=0.7)
            self.sync_to_word(["retuning", "retune"], fallback=7.48, lead=0.22)
            self.play(Write(retune), run_time=0.8)
            self.play(FadeOut(dc_retune), run_time=0.3)
            self.play(FadeIn(full_cot_eq), run_time=0.55)
            self.sync_to_word(["replacing", "replace"], fallback=9.38, lead=0.18)
            self.play(LaggedStart(*[g.animate.set_color(YELLOW) for g in cot_xs],
                                  lag_ratio=0.34), run_time=0.80)
            self.sync_to_word(["five"], fallback=10.44, lead=0.25)
            self.play(FadeIn(x_note), run_time=0.5)
        self.clear_stage(run_time=0.7)
