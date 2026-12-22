"""Chapter 6 (DLC 1): ODE Mode (y' Dirac delta trains, optimize/Function source, & y'' dipoles).

Pure 3Blue1Brown style: #000000 black, Computer Modern LaTeX typography, zero boxes/pills,
1:1 equal-aspect staircase plots, real Function.java source comparison, Discord Lorentzian pop-in.
"""

from __future__ import annotations

import numpy as np
from manim import (
    Arrow,
    Create,
    DOWN,
    FadeIn,
    FadeOut,
    LEFT,
    Line,
    LaggedStart,
    UpdateFromAlphaFunc,
    ManimColor,
    interpolate_color,
    RIGHT,
    SurroundingRectangle,
    Transform,
    UP,
    VGroup,
    VMobject,
    Write,
)

from shared.components import (
    make_axes,
    make_blue_grid,
    make_exact_floor_segments,
    make_java_function_snippet,
    make_screenshot,
    make_sampled_curve,
    plot_continuous_curve,
)
from shared.graphwar_engine import simulate_gw1_rk4, simulate_gw1_rk42
from shared.style import (
    BLUE,
    GOLD,
    GRAY_AXIS,
    GRAY_DIM,
    GRAY_LIGHT,
    GREEN,
    MAROON,
    PURPLE,
    RED,
    WHITE,
    YELLOW,
    code_text,
    mtex,
    serif,
)
from shared.transitions import local_match
from videos.floor.formulae import ODE_INPUT, launch
from videos.floor.math_utils import (
    ode_y1_box,
    ode_y1_gaussian,
    ode_y1_lorentzian,
    ode_y1_sech2,
    ode_y2_gaussian,
)
from videos.floor.scenes import FloorScene


def _uniform_curve(
    ax, xs: np.ndarray, ys: np.ndarray, x_min: float, x_max: float, y_clamp: tuple[float, float],
    color: str, stroke_width: float = 2.8, samples: int = 1200,
) -> VMobject:
    """Put adaptive RK4 samples on a common x grid before clipping."""
    grid = np.linspace(x_min, x_max, samples)
    return make_sampled_curve(ax, grid, np.interp(grid, xs, ys), color, stroke_width, y_clamp)


class S06DlcOde(FloorScene):
    scene_id = "s06_dlc_ode"

    def construct(self) -> None:
        # ------------------------------------------------------------------
        # Opener: Beyond Normal Mode -> DLC 1 (ODE Mode)
        # ------------------------------------------------------------------
        h1 = serif("Beyond Normal Mode", font_size=48, color=WHITE).move_to([0, 0.85, 0])
        ul1 = Line(LEFT * 3.0, RIGHT * 3.0, color=GRAY_AXIS, stroke_width=1.4).next_to(h1, DOWN, buff=0.22)
        sub1 = serif("Three extra mathematical paths", font_size=28, color=GOLD).next_to(ul1, DOWN, buff=0.35)

        with self.cue("s06_01"):
            self.play(Write(h1), Create(ul1), run_time=1.4)
            self.sync_to_word(["three"], fallback=5.04, lead=0.35)
            self.play(FadeIn(sub1), run_time=0.7)

        h2 = serif("DLC 1: Differential Equations", font_size=46, color=WHITE).move_to([0, 0.85, 0])
        ul2 = Line(LEFT * 3.4, RIGHT * 3.4, color=GRAY_AXIS, stroke_width=1.4).next_to(h2, DOWN, buff=0.22)
        both = serif(r"Graphwar I \& II \quad $y'=f(x,y)$", font_size=28, color=BLUE)
        both.next_to(ul2, DOWN, buff=0.32)
        first = serif(r"Graphwar I only \quad $y''=f(x,y,y')$", font_size=28, color=PURPLE)
        first.next_to(both, DOWN, buff=0.26)
        rk4 = serif(r"Fourth-order Runge--Kutta", font_size=24, color=GRAY_LIGHT)
        rk4.next_to(first, DOWN, buff=0.38)
        with self.cue("s06_02"):
            self.play(FadeOut(h1), Transform(ul1, ul2), FadeOut(sub1), run_time=0.50)
            self.play(FadeIn(h2), run_time=0.65)
            self.sync_to_word(["both"], fallback=4.76, lead=0.32)
            self.play(FadeIn(both), run_time=0.65)
            self.sync_to_word(["only"], fallback=7.06, lead=0.32)
            self.play(FadeIn(first), run_time=0.65)
            self.sync_to_word(["fourth", "4th"], fallback=11.80, lead=0.27)
            self.play(FadeIn(rk4), run_time=0.55)

        self.clear_stage(run_time=0.5)

        # ------------------------------------------------------------------
        # Intuition: Derivative of a 1:1 staircase = periodic Dirac delta train
        # ------------------------------------------------------------------
        top_ax = make_axes((-3.2, 3.2, 1), (-4.25, 3.25, 1), x_length=6.6, y_length=2.4,
                           equal_aspect=False, include_numbers=False)
        top_ax.move_to([0, 1.70, 0])
        top_grid = make_blue_grid(top_ax)
        top_floor = make_exact_floor_segments(top_ax, -3.2, 3.2, color=GOLD, dashed=False, stroke_width=3.0)
        top_lbl = mtex(r"y = \lfloor x \rfloor", font_size=28, color=GOLD).next_to(top_ax, UP, buff=0.12)

        bot_ax = make_axes((-3.2, 3.2, 1), (0, 2.0, 1), x_length=top_ax.x_length, y_length=1.45, equal_aspect=False, include_numbers=False)
        bot_ax.move_to([0, -1.25, 0])
        bot_grid = make_blue_grid(bot_ax)
        bot_zero = Line(bot_ax.c2p(-3.2, 0), bot_ax.c2p(3.2, 0), color=MAROON, stroke_width=2.6)
        spikes = VGroup(*[
            Arrow(
                bot_ax.c2p(k, 0), bot_ax.c2p(k, 1.85),
                buff=0, color=MAROON, stroke_width=3.0, max_tip_length_to_length_ratio=0.18,
            )
            for k in range(-3, 4)
        ])
        bot_lbl = mtex(r"y' = \sum_{k\in\mathbb{Z}} \delta(x - k)", font_size=26, color=MAROON).next_to(bot_ax, UP, buff=0.12)

        with self.cue("s06_03"):
            self.play(
                FadeIn(top_grid), Create(top_ax), Create(top_floor), FadeIn(top_lbl),
                run_time=1.2,
            )
            self.sync_to_word(["zero", "0"], fallback=4.94, lead=0.22)
            self.play(FadeIn(bot_grid), Create(bot_ax), Create(bot_zero), run_time=0.9)
            self.sync_to_word(["dirac"], fallback=8.14, lead=0.25)
            self.play(FadeIn(bot_lbl), LaggedStart(*[Create(s) for s in spikes], lag_ratio=0.14),
                      run_time=1.45)

        self.clear_stage(run_time=0.5)

        # ------------------------------------------------------------------
        # Dirac delta composition proof on pure black
        # ------------------------------------------------------------------
        d_rule = mtex(
            r"\delta(\psi(x))", r"= \sum_{\psi(r) = 0} \frac{\delta(x - r)}{|\psi'(r)|}",
            font_size=42, color=WHITE,
        ).move_to([0, 2.05, 0])

        simple = mtex(r"\text{Simple roots}\qquad \psi(r)=0\ \Longrightarrow\ \psi'(r)\ne0",
                      font_size=25, color=GRAY_LIGHT).move_to([0, 3.12, 0])
        with self.cue("s06_04"):
            self.sync_to_word(["dirac"], fallback=1.44, lead=0.48)
            self.play(Write(d_rule[0]), run_time=1.35)
            self.sync_to_word(["roots"], fallback=5.26, lead=0.36)
            self.play(Write(simple), run_time=1.0)
            self.sync_to_word(["places"], fallback=7.10)
            self.play(Write(d_rule[1]), run_time=2.60)

        d_sub = mtex(
            r"\psi(x) = \sin(\pi x)", r"\quad\Longrightarrow\quad r = k \in \mathbb{Z},", r"\quad |\psi'(k)| = \pi",
            font_size=32, color=BLUE,
        ).move_to([0, 0.50, 0])
        d_res = mtex(
            r"\pi\,\delta(\sin(\pi x)) = \sum_{k\in\mathbb{Z}} \delta(x - k)",
            font_size=42, color=YELLOW,
        ).move_to([0, -1.00, 0])

        with self.cue("s06_05"):
            self.play(Write(d_sub[0]), run_time=1.4)
            self.sync_to_word(["roots"], fallback=4.83, lead=0.25)
            self.play(Write(d_sub[1]), run_time=1.2)
            self.sync_to_word(["where"], fallback=7.05)
            self.play(Write(d_sub[2]), run_time=1.3)
            self.sync_to_word(["multiplying"], fallback=11.98)
            self.play(Write(d_res), run_time=1.3)

        self.clear_stage(run_time=0.5)

        # ------------------------------------------------------------------
        # Dual synchronized RK4 plots (1:1 staircase!) + 4 Dirac kernels
        # ------------------------------------------------------------------
        ivp = mtex(
            r"\begin{cases} y'(x) = \pi\,\delta(\sin(\pi x)) \\ y(x_0) = y_0 \end{cases}",
            font_size=34, color=WHITE,
        ).move_to([-3.45, 1.25, 0])
        ivp_sol = mtex(
            r"y(x) = \lfloor x \rfloor + y_0 - \lfloor x_0 \rfloor",
            font_size=31, color=BLUE,
        ).move_to([-3.45, -0.45, 0])

        y_ax = make_axes((-3.2, 3.2, 1), (-2.4, 2.4, 1), x_length=5.8, y_length=2.75, equal_aspect=True, font_size=16)
        y_ax.move_to([3.25, -0.88, 0])
        y_grid = make_blue_grid(y_ax)
        y_lbl = mtex(r"y(x) = y_0 + \int_{x_0}^x y'(t)\,dt", font_size=23, color=BLUE)
        y_exact = make_exact_floor_segments(y_ax, -3.2, 3.2, color=GOLD, dashed=True, stroke_width=1.8)

        dy_ax = make_axes((-3.2, 3.2, 1), (0, 28, 10), x_length=y_ax.x_length, y_length=1.45, equal_aspect=False, include_numbers=False)
        dy_ax.move_to([3.25, 2.13, 0])
        dy_ax.shift((y_ax.c2p(0, 0)[0] - dy_ax.c2p(0, 0)[0]) * RIGHT)
        dy_grid = make_blue_grid(dy_ax)
        # Center the integral (including both limits) in the gap between plots.
        y_lbl.move_to((dy_ax.get_bottom() + y_ax.get_top()) / 2)
        dy_lbl = mtex(r"y'(x) \approx \pi\,\delta_a(\sin\pi x)", font_size=23, color=MAROON).next_to(dy_ax, UP, buff=0.08)

        dy_cur = plot_continuous_curve(
            dy_ax, lambda x: ode_y1_gaussian(x, a=0.08), samples=1400, color=MAROON, stroke_width=2.6, y_clamp=(0, 28)
        )
        xs_g, ys_g = simulate_gw1_rk4(lambda x, y: ode_y1_gaussian(x, a=0.08), -3.2, -4.0, x_max=3.2)
        y_cur = _uniform_curve(y_ax, xs_g, ys_g, -3.2, 3.2, (-2.4, 2.4), color=BLUE, stroke_width=2.8)

        with self.cue("s06_06"):
            self.play(
                Write(ivp),
                FadeIn(dy_grid), Create(dy_ax), FadeIn(dy_lbl),
                FadeIn(y_grid), Create(y_ax), FadeIn(y_lbl), Create(y_exact),
                run_time=1.2,
            )
            self.sync_to_word(["crosses"], fallback=4.12, lead=0.62)
            self.play(Create(dy_cur), Create(y_cur), run_time=3.35)
            self.sync_to_word(["reproducing"], fallback=7.74)
            self.play(Write(ivp_sol), run_time=1.55)

        def _make_kernel_info(name: str, eq_str: str, code_str: str, color: str, extra: str = "") -> VGroup:
            t = serif(name, font_size=33, color=color)
            ul = Line(LEFT * 2.1, RIGHT * 2.1, color=GRAY_AXIS, stroke_width=1.2)
            eq = mtex(eq_str, font_size=33, color=WHITE)
            if eq.width > 5.6:
                eq.scale_to_fit_width(5.6)
            cd = code_text(code_str, font_size=15, color=color)
            if cd.width > 5.6:
                cd.scale_to_fit_width(5.6)
            items = [t, ul, eq, cd]
            if extra:
                items.append(serif(extra, font_size=22, color=GRAY_LIGHT))
            grp = VGroup(*items).arrange(DOWN, buff=0.25)
            grp.move_to([-3.45, 0.55, 0])
            return grp

        k1_info = _make_kernel_info(
            "Gaussian",
            r"y' = \frac{\sqrt{\pi}}{a}\,e^{-\left(\frac{\sin\pi x}{a}\right)^2}",
            "sqrt(pi)/.08*e^(-((sin(pix)/.08)^2))",
            MAROON, extra=r"$a=0.08$",
        )
        unit_mass = mtex(r"\int_{-\infty}^{\infty}\delta_a(u)\,du=1", font_size=36, color=YELLOW)
        unit_mass.move_to([-3.45, 0.55, 0])
        with self.cue("s06_07"):
            ivp_grp = VGroup(ivp, ivp_sol)
            self.sync_to_word(["kernel"], fallback=3.41, lead=0.22)
            self.play(FadeOut(ivp_grp), run_time=0.55)
            self.sync_to_word(["unit"], fallback=4.38, lead=0.48)
            self.play(Write(unit_mass), run_time=0.86)
            self.sync_to_word(["gaussian"], fallback=6.93, lead=0.85)
            self.play(FadeOut(unit_mass), run_time=0.40)
            self.play(FadeIn(k1_info), run_time=0.90)

        k2_info = _make_kernel_info(
            "Lorentzian",
            r"y' = \frac{a}{\sin^2(\pi x) + a^2}",
            "a/(sin(pix)^2+a^2)",
            GREEN,
            extra=r"Plot with $a=0.06\quad \Delta y_{\rm period}=1/\sqrt{1+a^2}$",
        )
        dc_short = make_screenshot(
            "discord_ode_lorentz_short.png",
            max_width=4.9,
            max_height=3.35,
        ).move_to([-3.45, 0.03, 0])

        dy_lor = plot_continuous_curve(
            dy_ax, lambda x: ode_y1_lorentzian(x, a=0.06), samples=1400, color=GREEN, stroke_width=2.6, y_clamp=(0, 28)
        )
        xs_l, ys_l = simulate_gw1_rk4(lambda x, y: ode_y1_lorentzian(x, a=0.06), -3.2, -4.0, x_max=3.2)
        y_lor = _uniform_curve(y_ax, xs_l, ys_l, -3.2, 3.2, (-2.4, 2.4), color=GREEN, stroke_width=2.8)

        short_label = serif(r"18-character template", font_size=25, color=YELLOW)
        short_label.next_to(k2_info, DOWN, buff=0.24)
        input_ode = code_text(ODE_INPUT, font_size=18, color=GREEN)
        input_ode.next_to(dc_short, DOWN, buff=0.16)
        with self.cue("s06_08"):
            self.sync_to_word(["swap"], fallback=0.78, lead=0.10)
            self.play(FadeOut(k1_info), run_time=0.42)
            self.play(FadeIn(k2_info), Transform(dy_cur, dy_lor), Transform(y_cur, y_lor), run_time=1.0)
            self.sync_to_word(["just"], fallback=10.41, lead=0.16)
            self.play(FadeIn(short_label), run_time=0.5)
            self.sync_to_word(["where", "were"], min_t=11.0, fallback=12.49, lead=0.39)
            self.play(FadeOut(VGroup(k2_info[0], k2_info[1], k2_info[3], short_label)),
                      k2_info[2].animate.move_to([-3.45, 3.01, 0]),
                      k2_info[4].animate.move_to([-3.45, 2.19, 0]), run_time=0.50)
            self.play(FadeIn(dc_short), run_time=0.6)
            self.sync_to_word(["zero", "0", "01"], min_t=13.0, fallback=13.57, lead=0.27)
            self.play(FadeIn(input_ode), run_time=0.55)

        k3_info = _make_kernel_info(
            r"$\operatorname{sech}^2$ Kernel",
            r"y' = \frac{\pi}{2a}\operatorname{sech}^2\!\left(\frac{\sin\pi x}{a}\right)",
            "2pi/.08*e^(-25sin(pix))/(1+e^(-25sin(pix)))^2",
            GOLD, extra=r"$a=0.08$",
        )
        dy_s2 = plot_continuous_curve(
            dy_ax, lambda x: ode_y1_sech2(x, a=0.08), samples=1400, color=GOLD, stroke_width=2.6, y_clamp=(0, 28)
        )
        xs_s, ys_s = simulate_gw1_rk4(lambda x, y: ode_y1_sech2(x, a=0.08), -3.2, -4.0, x_max=3.2)
        y_s2 = _uniform_curve(y_ax, xs_s, ys_s, -3.2, 3.2, (-2.4, 2.4), color=GOLD, stroke_width=2.8)

        k4_info = _make_kernel_info(
            "Rectangular Box",
            r"y' = \frac{1}{2a}\cdot\frac{1}{1 + e^{-M(\cos 2\pi x - \cos 2\pi a)}}",
            "12.5/(1+e^(-300(cos(2pix)-cos(.08pi))))",
            PURPLE, extra=r"$a=0.04,\quad M=300$",
        )
        dy_box = plot_continuous_curve(
            dy_ax, lambda x: ode_y1_box(x, a=0.04, M=300.0), samples=1400, color=PURPLE, stroke_width=2.6, y_clamp=(0, 28)
        )
        xs_b, ys_b = simulate_gw1_rk4(lambda x, y: ode_y1_box(x, a=0.04, M=300.0), -3.2, -4.0, x_max=3.2)
        y_box = _uniform_curve(y_ax, xs_b, ys_b, -3.2, 3.2, (-2.4, 2.4), color=PURPLE, stroke_width=2.8)

        with self.cue("s06_09"):
            self.play(
                FadeOut(VGroup(k2_info[2], k2_info[4])), FadeOut(dc_short), FadeOut(input_ode),
                FadeIn(k3_info, scale=0.95),
                Transform(dy_cur, dy_s2),
                Transform(y_cur, y_s2),
                run_time=1.0,
            )
            self.sync_to_word(["rectangular"], fallback=2.82, lead=0.30)
            self.play(
                FadeOut(k3_info), FadeIn(k4_info),
                Transform(dy_cur, dy_box),
                Transform(y_cur, y_box),
                run_time=1.0,
            )

        self.clear_stage(run_time=0.6)

        # ------------------------------------------------------------------
        # Real optimize/Function Function.java callback + GW I Gaussian & Lorentzian shots!
        # ------------------------------------------------------------------
        code_block, code_lines = make_java_function_snippet(font_size=12.4)
        code_block.move_to([-3.35, 1.08, 0])
        hl_ode = SurroundingRectangle(VGroup(code_lines[6], code_lines[7]), color=GREEN, buff=0.06, stroke_width=1.8)
        ode_note = serif(
            r"In ODE mode ($y'$ / $y''$), \texttt{endFunc} stays \texttt{false}",
            font_size=22, color=GREEN,
        ).next_to(code_block, DOWN, buff=0.35)
        mid_div = Line([0.25, 3.15, 0], [0.25, -2.10, 0], color=GRAY_DIM, stroke_width=1.2)

        g_shot = make_screenshot(
            "gw1_ode_y1_gaussian.png",
            caption="Gaussian in Graphwar I",
            max_width=4.6,
            max_height=2.25,
        ).move_to([3.50, 1.85, 0])

        l_shot = make_screenshot(
            "gw1_ode_y1_lorentzian.png",
            caption="Lorentzian in Graphwar I",
            max_width=4.6,
            max_height=2.25,
        ).move_to([3.50, -0.95, 0])

        with self.cue("s06_10"):
            self.play(FadeIn(code_block), Create(mid_div), run_time=0.9)
            self.sync_to_word(["only"], fallback=4.30, lead=0.25)
            self.play(Create(hl_ode), run_time=0.72)
            self.sync_to_word(["ode"], fallback=7.05, lead=0.32)
            self.play(FadeIn(ode_note), run_time=0.64)
            self.sync_to_word(["both"], fallback=9.00, lead=0.50)
            self.play(FadeIn(g_shot), FadeIn(l_shot), run_time=1.0)

        self.clear_stage(run_time=0.6)

        # ------------------------------------------------------------------
        # Second-Order y'' Mode: Dipoles & 1:1 Launch-Angle Tilt
        # ------------------------------------------------------------------
        # Hold the same y'' and version label through the question, the
        # derivative of the spike train and its chain-rule expansion.
        def second_order(*rhs):
            return mtex(r"\text{Graphwar I}\qquad", r"y'' =", *rhs,
                        font_size=32, color=PURPLE).move_to([0, 3.18, 0])

        question = second_order("?")
        derivative = second_order(r"\frac{d}{dx}\big[\pi\,\delta(\sin\pi x)\big]")
        y2_top = second_order(
            r"\pi^2\cos(\pi x)\,\delta'(\sin\pi x)", r"= \sum_{k\in\mathbb{Z}}\delta'(x - k)",
        )

        d2_ax = make_axes((-2.2, 2.2, 1), (-180, 180, 90), x_length=5.4, y_length=2.15, equal_aspect=False, include_numbers=False)
        d2_ax.move_to([-3.30, 0.85, 0])
        d2_grid = make_blue_grid(d2_ax)
        # Two scales on purpose. Both plots have the same x coordinates
        # and data resolution, with an unnumbered vertical axis.
        spike_ax = make_axes((-2.2, 2.2, 1), (-12, 12, 6), x_length=5.4, y_length=2.15,
                             equal_aspect=False, include_numbers=False).move_to(d2_ax)
        spikes = plot_continuous_curve(
            spike_ax, lambda x: ode_y1_gaussian(x, a=0.18), samples=1200, color=MAROON, stroke_width=2.6,
        )
        spike_label = serif(r"Gaussian spikes $\quad a=0.18$", font_size=22, color=MAROON)
        spike_label.next_to(d2_ax, UP, buff=0.10)
        d2_lbl = serif(r"Gaussian dipoles $\quad a=0.18$", font_size=22, color=PURPLE).next_to(d2_ax, UP, buff=0.10)
        d2_curve = plot_continuous_curve(
            d2_ax, lambda x: ode_y2_gaussian(x, a=0.18), samples=1200, color=PURPLE, stroke_width=2.6, y_clamp=(-180, 180)
        )
        y2_gauss = mtex(
            r"y''_{\text{Gauss}} = -\frac{2\pi^2\cos(\pi x)\sin(\pi x)}{\sqrt{\pi}\,a^3}e^{-\left(\frac{\sin\pi x}{a}\right)^2}",
            font_size=23, color=GRAY_LIGHT,
        ).move_to([-3.30, -1.25, 0])

        with self.cue("s06_11"):
            self.play(Write(question), run_time=1.0)
            self.play(FadeIn(d2_grid), Create(d2_ax), FadeIn(spike_label), Create(spikes), run_time=1.30)
            self.sync_to_word(["differentiate"], fallback=3.74, lead=0.26)
            self.play(local_match(question, derivative), run_time=1.06)
            self.sync_to_word(["positive"], fallback=5.36, lead=0.30)
            self.play(Transform(spikes, d2_curve), FadeOut(spike_label), FadeIn(d2_lbl), run_time=1.55)
            self.sync_to_word(["y"], min_t=7.5, fallback=8.04)
            self.play(local_match(derivative, y2_top), run_time=1.58)
            self.sync_to_word(["delta"], min_t=11, fallback=12.00)
            self.play(Write(y2_gauss), run_time=1.15)

        t_ax = make_axes((-2.4, 2.4, 1), (-2.6, 2.6, 1), x_length=5.4, y_length=3.40, equal_aspect=True, font_size=16)
        t_ax.move_to([3.30, -0.15, 0])
        t_grid = make_blue_grid(t_ax)
        t_exact = make_exact_floor_segments(t_ax, -2.4, 2.4, color=GOLD, dashed=True, stroke_width=1.8)

        slope_eq = mtex(
            r"y'(x) = \tan\theta + \sum_{k}\delta(x - k)",
            font_size=23, color=YELLOW,
        ).next_to(t_ax, UP, buff=0.50)

        def trajectory(angle):
            xs, ys, _ = simulate_gw1_rk42(
                lambda x, y, dy: ode_y2_gaussian(x, a=0.18),
                x0=-2.4, y0=-3.0, theta=np.deg2rad(angle), x_max=2.4, step_size=0.01,
            )
            return np.interp(domain, xs, ys)

        domain = np.linspace(-2.4, 2.4, 1401)
        heights = {angle: trajectory(angle) for angle in (0, 18, -20)}
        t_cur = make_sampled_curve(t_ax, domain, heights[0], GREEN, 2.9)
        ang_lbl = launch("0", GREEN).next_to(t_ax, UP, buff=0.10)
        with self.cue("s06_12"):
            self.play(
                Write(slope_eq), FadeIn(t_grid), Create(t_ax), Create(t_exact),
                FadeIn(ang_lbl), Create(t_cur), run_time=1.5,
            )

        def launch_animation(a0, a1, c0, c1):
            # At fixed x this solution is affine in the initial slope. Clip
            # the whole polyline after interpolation, including re-entries.
            def update(curve, alpha):
                values = (1 - alpha) * heights[a0] + alpha * heights[a1]
                curve.set_points(make_sampled_curve(t_ax, domain, values).points)
                curve.set_color(interpolate_color(ManimColor(c0), ManimColor(c1), alpha))
            return UpdateFromAlphaFunc(t_cur, update)

        with self.cue("s06_13"):
            last_deg, last_col = 0, GREEN
            for deg, col, keyword, onset in [
                (18, GOLD, "upward", 0.24),
                (-20, RED, "downward", 1.06),
                (0, GREEN, "aim", 5.93),
            ]:
                new_l = launch(f"{deg:+d}" if deg else "0", col).move_to(ang_lbl, aligned_edge=LEFT)
                self.sync_to_word([keyword], min_t=max(0, onset - 0.48), fallback=onset)
                self.play(launch_animation(last_deg, deg, last_col, col),
                          local_match(ang_lbl, new_l), run_time=0.76 if deg else 1.05)
                ang_lbl, last_deg, last_col = new_l, deg, col

        self.clear_stage(run_time=0.7)
