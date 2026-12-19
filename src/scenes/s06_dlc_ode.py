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
    ReplacementTransform,
    RIGHT,
    SurroundingRectangle,
    Transform,
    UP,
    VGroup,
    VMobject,
    Write,
)

from src.beats import CueScene
from src.components import (
    make_axes,
    make_blue_grid,
    make_exact_floor_segments,
    make_java_function_snippet,
    make_screenshot,
    plot_continuous_curve,
)
from src.math_utils import (
    ode_y1_box,
    ode_y1_gaussian,
    ode_y1_lorentzian,
    ode_y1_sech2,
    ode_y2_gaussian,
    simulate_gw1_rk4,
    simulate_gw1_rk42,
)
from src.style import (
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


def _uniform_curve(
    ax, xs: np.ndarray, ys: np.ndarray, x_min: float, x_max: float, y_clamp: tuple[float, float],
    color: str, stroke_width: float = 2.8, samples: int = 1200,
) -> VMobject:
    """Resample an adaptive RK4 trajectory strictly inside y_clamp (ZERO flat clamped border shelves!)."""
    dense_x = np.linspace(x_min, x_max, samples * 4)
    dense_y = np.interp(dense_x, xs, ys)
    inside = (dense_y >= y_clamp[0]) & (dense_y <= y_clamp[1])
    idx = np.flatnonzero(inside)
    if len(idx) >= 2:
        lo_x = float(dense_x[idx[0]])
        hi_x = float(dense_x[idx[-1]])
    else:
        lo_x, hi_x = x_min, x_max
    grid_x = np.linspace(lo_x, hi_x, samples)
    grid_y = np.clip(np.interp(grid_x, xs, ys), y_clamp[0], y_clamp[1])
    pts = [ax.c2p(float(xv), float(yv)) for xv, yv in zip(grid_x, grid_y)]
    m = VMobject(color=color, stroke_width=stroke_width)
    m.set_points_as_corners(pts)
    return m


class S06DlcOde(CueScene):
    scene_id = "s06_dlc_ode"

    def construct(self) -> None:
        # ------------------------------------------------------------------
        # Opener: Beyond Normal Mode -> DLC 1 (ODE Mode)
        # ------------------------------------------------------------------
        h1 = serif("Beyond Normal Mode", font_size=48, color=WHITE).move_to([0, 0.85, 0])
        ul1 = Line(LEFT * 3.0, RIGHT * 3.0, color=GRAY_AXIS, stroke_width=1.4).next_to(h1, DOWN, buff=0.22)
        sub1 = serif("Three extra mathematical paths", font_size=28, color=GOLD).next_to(ul1, DOWN, buff=0.35)

        with self.cue("s06_01"):
            self.play(Write(h1), Create(ul1), FadeIn(sub1), run_time=1.4)

        h2 = serif("DLC 1: Differential Equations", font_size=46, color=WHITE).move_to([0, 0.85, 0])
        ul2 = Line(LEFT * 3.4, RIGHT * 3.4, color=GRAY_AXIS, stroke_width=1.4).next_to(h2, DOWN, buff=0.22)
        sub2 = serif(r"Graphwar $y'$ and $y''$ modes (4th-order Runge-Kutta)", font_size=28, color=BLUE).next_to(ul2, DOWN, buff=0.35)

        with self.cue("s06_02"):
            self.play(
                ReplacementTransform(h1, h2),
                Transform(ul1, ul2),
                ReplacementTransform(sub1, sub2),
                run_time=1.1,
            )

        self.clear_stage(run_time=0.5)

        # ------------------------------------------------------------------
        # Intuition: Derivative of a 1:1 staircase = periodic Dirac delta train
        # ------------------------------------------------------------------
        top_ax = make_axes((-4.2, 4.2, 1), (-2.4, 2.4, 1), x_length=8.8, y_length=2.35, equal_aspect=True, font_size=17)
        top_ax.move_to([0, 1.70, 0])
        top_grid = make_blue_grid(top_ax)
        top_floor = make_exact_floor_segments(top_ax, -4.2, 4.2, color=GOLD, dashed=False, stroke_width=3.0)
        top_lbl = mtex(r"y = \lfloor x \rfloor", font_size=28, color=GOLD).next_to(top_ax, UP, buff=0.12)

        bot_ax = make_axes((-4.2, 4.2, 1), (0, 2.0, 1), x_length=top_ax.x_length, y_length=1.45, equal_aspect=False, include_numbers=False)
        bot_ax.move_to([0, -1.25, 0])
        bot_grid = make_blue_grid(bot_ax)
        bot_zero = Line(bot_ax.c2p(-4.2, 0), bot_ax.c2p(4.2, 0), color=MAROON, stroke_width=2.6)
        spikes = VGroup(*[
            Arrow(
                bot_ax.c2p(k, 0), bot_ax.c2p(k, 1.85),
                buff=0, color=MAROON, stroke_width=3.0, max_tip_length_to_length_ratio=0.18,
            )
            for k in range(-4, 5)
        ])
        bot_lbl = mtex(r"y' = \sum_{k\in\mathbb{Z}} \delta(x - k)", font_size=26, color=MAROON).next_to(bot_ax, UP, buff=0.12)

        with self.cue("s06_03"):
            self.play(
                FadeIn(top_grid), Create(top_ax), Create(top_floor), FadeIn(top_lbl),
                FadeIn(bot_grid), Create(bot_ax), FadeIn(bot_lbl),
                run_time=1.2,
            )
            self.play(Create(bot_zero), Create(spikes), run_time=1.3)

        self.clear_stage(run_time=0.5)

        # ------------------------------------------------------------------
        # Dirac delta composition proof on pure black
        # ------------------------------------------------------------------
        d_rule = mtex(
            r"\delta(\psi(x)) = \sum_{\psi(r) = 0} \frac{\delta(x - r)}{|\psi'(r)|}",
            font_size=42, color=WHITE,
        ).move_to([0, 2.05, 0])

        with self.cue("s06_04"):
            self.play(Write(d_rule), run_time=1.4)

        d_sub = mtex(
            r"\psi(x) = \sin(\pi x) \quad\Longrightarrow\quad r = k \in \mathbb{Z},\quad |\psi'(k)| = \pi",
            font_size=32, color=BLUE,
        ).move_to([0, 0.50, 0])
        d_res = mtex(
            r"\pi\,\delta(\sin(\pi x)) = \sum_{k\in\mathbb{Z}} \delta(x - k)",
            font_size=42, color=YELLOW,
        ).move_to([0, -1.00, 0])

        with self.cue("s06_05"):
            self.play(Write(d_sub), run_time=1.2)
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
        y_ax.move_to([3.25, -0.75, 0])
        y_grid = make_blue_grid(y_ax)
        y_lbl = mtex(r"y(x) = \int y'(x)\,dx", font_size=23, color=BLUE).next_to(y_ax, UP, buff=0.08)
        y_exact = make_exact_floor_segments(y_ax, -3.2, 3.2, color=GOLD, dashed=True, stroke_width=1.8)

        dy_ax = make_axes((-3.2, 3.2, 1), (0, 28, 10), x_length=y_ax.x_length, y_length=1.45, equal_aspect=False, include_numbers=False)
        dy_ax.move_to([3.25, 1.95, 0])
        dy_grid = make_blue_grid(dy_ax)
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
            self.play(Write(ivp_sol), Create(dy_cur), Create(y_cur), run_time=1.6)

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
                items.append(serif(extra, font_size=25, color=YELLOW))
            grp = VGroup(*items).arrange(DOWN, buff=0.25)
            grp.move_to([-3.45, 0.55, 0])
            return grp

        k1_info = _make_kernel_info(
            "Gaussian",
            r"y' = \frac{\sqrt{\pi}}{a}\,e^{-\left(\frac{\sin\pi x}{a}\right)^2}",
            "sqrt(pi)/a*e^(-(sin(pix)/a)^2)",
            MAROON,
        )
        with self.cue("s06_07"):
            ivp_grp = VGroup(ivp, ivp_sol)
            self.remove(ivp, ivp_sol)
            self.add(ivp_grp)
            self.play(ReplacementTransform(ivp_grp, k1_info), run_time=1.1)

        k2_info = _make_kernel_info(
            "Lorentzian",
            r"y' = \frac{a}{\sin^2(\pi x) + a^2}",
            "a/(sin(pix)^2+a^2)",
            GREEN,
            extra="Only 18 characters!",
        )
        dc_short = make_screenshot(
            "discord_ode_lorentz_short.png",
            max_width=4.6,
            max_height=3.6,
        ).move_to([-3.45, 0.45, 0])

        dy_lor = plot_continuous_curve(
            dy_ax, lambda x: ode_y1_lorentzian(x, a=0.06), samples=1400, color=GREEN, stroke_width=2.6, y_clamp=(0, 28)
        )
        xs_l, ys_l = simulate_gw1_rk4(lambda x, y: ode_y1_lorentzian(x, a=0.06), -3.2, -4.0, x_max=3.2)
        y_lor = _uniform_curve(y_ax, xs_l, ys_l, -3.2, 3.2, (-2.4, 2.4), color=GREEN, stroke_width=2.8)

        with self.cue("s06_08"):
            self.play(
                ReplacementTransform(k1_info, k2_info),
                Transform(dy_cur, dy_lor),
                Transform(y_cur, y_lor),
                run_time=1.2,
            )
            self.wait(1.8)
            self.play(FadeOut(k2_info), FadeIn(dc_short, scale=0.95), run_time=0.7)
            k_cur = dc_short

        k3_info = _make_kernel_info(
            r"$\operatorname{sech}^2$ Kernel",
            r"y' = \frac{\pi}{2a}\operatorname{sech}^2\!\left(\frac{\sin\pi x}{a}\right)",
            "2*pi/a*e^(-2abs(sin(pix)/a))/(1+e^(...))^2",
            GOLD,
        )
        dy_s2 = plot_continuous_curve(
            dy_ax, lambda x: ode_y1_sech2(x, a=0.08), samples=1400, color=GOLD, stroke_width=2.6, y_clamp=(0, 28)
        )
        xs_s, ys_s = simulate_gw1_rk4(lambda x, y: ode_y1_sech2(x, a=0.08), -3.2, -4.0, x_max=3.2)
        y_s2 = _uniform_curve(y_ax, xs_s, ys_s, -3.2, 3.2, (-2.4, 2.4), color=GOLD, stroke_width=2.8)

        k4_info = _make_kernel_info(
            "Rectangular Box",
            r"y' = \frac{1}{2a}\cdot\frac{1}{1 + e^{-M(\cos 2\pi x - \cos 2\pi a)}}",
            "1/(2*a)/(1+e^(-M*(cos(2pix)-cos(2*pi*a))))",
            PURPLE,
        )
        dy_box = plot_continuous_curve(
            dy_ax, lambda x: ode_y1_box(x, a=0.04, M=300.0), samples=1400, color=PURPLE, stroke_width=2.6, y_clamp=(0, 28)
        )
        xs_b, ys_b = simulate_gw1_rk4(lambda x, y: ode_y1_box(x, a=0.04, M=300.0), -3.2, -4.0, x_max=3.2)
        y_box = _uniform_curve(y_ax, xs_b, ys_b, -3.2, 3.2, (-2.4, 2.4), color=PURPLE, stroke_width=2.8)

        with self.cue("s06_09"):
            self.play(
                FadeOut(k_cur, scale=0.90),
                FadeIn(k3_info, scale=0.95),
                Transform(dy_cur, dy_s2),
                Transform(y_cur, y_s2),
                run_time=1.0,
            )
            self.wait(0.8)
            self.play(
                ReplacementTransform(k3_info, k4_info),
                Transform(dy_cur, dy_box),
                Transform(y_cur, y_box),
                run_time=1.0,
            )

        self.clear_stage(run_time=0.6)

        # ------------------------------------------------------------------
        # Real optimize/Function Function.java callback + GW I Gaussian & Lorentzian shots!
        # ------------------------------------------------------------------
        code_block, code_lines = make_java_function_snippet(font_size=12.4)
        code_block.move_to([-3.35, 0.85, 0])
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
            self.play(Create(hl_ode), FadeIn(ode_note), FadeIn(g_shot), FadeIn(l_shot), run_time=1.2)

        self.clear_stage(run_time=0.6)

        # ------------------------------------------------------------------
        # Second-Order y'' Mode: Dipoles & 1:1 Launch-Angle Tilt
        # ------------------------------------------------------------------
        y2_top = mtex(
            r"y'' = \pi^2\cos(\pi x)\,\delta'(\sin\pi x) = \sum_{k\in\mathbb{Z}}\delta'(x - k)",
            font_size=32, color=PURPLE,
        ).move_to([0, 3.18, 0])

        d2_ax = make_axes((-2.2, 2.2, 1), (-180, 180, 90), x_length=5.4, y_length=2.15, equal_aspect=False, include_numbers=False)
        d2_ax.move_to([-3.30, 0.85, 0])
        d2_grid = make_blue_grid(d2_ax)
        d2_lbl = serif(r"$y''(x)$ positive/negative dipoles", font_size=22, color=PURPLE).next_to(d2_ax, UP, buff=0.10)
        d2_curve = plot_continuous_curve(
            d2_ax, lambda x: ode_y2_gaussian(x, a=0.18), samples=1200, color=PURPLE, stroke_width=2.6, y_clamp=(-180, 180)
        )
        y2_gauss = mtex(
            r"y''_{\text{Gauss}} = -\frac{2\pi^2\cos(\pi x)\sin(\pi x)}{\sqrt{\pi}\,a^3}e^{-\left(\frac{\sin\pi x}{a}\right)^2}",
            font_size=23, color=GRAY_LIGHT,
        ).move_to([-3.30, -1.25, 0])

        with self.cue("s06_11"):
            self.play(Write(y2_top), run_time=1.2)
            self.play(FadeIn(d2_grid), Create(d2_ax), FadeIn(d2_lbl), Create(d2_curve), FadeIn(y2_gauss), run_time=1.4)

        t_ax = make_axes((-2.4, 2.4, 1), (-2.6, 2.6, 1), x_length=5.4, y_length=3.40, equal_aspect=True, font_size=16)
        t_ax.move_to([3.30, -0.15, 0])
        t_grid = make_blue_grid(t_ax)
        t_exact = make_exact_floor_segments(t_ax, -2.4, 2.4, color=GOLD, dashed=True, stroke_width=1.8)

        slope_eq = mtex(
            r"y'(x) = \tan\theta + \sum_{k}\delta(x - k)",
            font_size=23, color=YELLOW,
        ).next_to(t_ax, UP, buff=0.50)

        def _rk42_uniform(theta_deg: float, col: str) -> VMobject:
            xs2, ys2, _ = simulate_gw1_rk42(
                lambda x, y, dy: ode_y2_gaussian(x, a=0.10),
                x0=-2.4, y0=-3.0, theta=np.deg2rad(theta_deg), x_max=2.4, step_size=0.004,
            )
            return _uniform_curve(t_ax, xs2, ys2, -2.4, 2.4, (-2.6, 2.6), color=col, stroke_width=2.9)

        t_cur = _rk42_uniform(0.0, GREEN)
        ang_lbl = serif(r"Launch angle $\theta = 0^\circ$ (flat staircase)", font_size=21, color=GREEN)
        ang_lbl.next_to(t_ax, UP, buff=0.10)

        with self.cue("s06_12"):
            self.play(
                Write(slope_eq),
                FadeIn(t_grid), Create(t_ax), Create(t_exact),
                FadeIn(ang_lbl), Create(t_cur),
                run_time=1.5,
            )

        with self.cue("s06_13"):
            for deg, text_s, col in [
                (18.0, r"Launch angle $\theta = +18^\circ$ (tilted $+\tan\theta$)", GOLD),
                (-20.0, r"Launch angle $\theta = -20^\circ$ (tilted $-\tan\theta$)", RED),
                (0.0, r"Launch angle $\theta = 0^\circ$ (level floor)", GREEN),
            ]:
                new_c = _rk42_uniform(deg, col)
                new_l = serif(text_s, font_size=21, color=col).next_to(t_ax, UP, buff=0.10)
                self.play(Transform(t_cur, new_c), ReplacementTransform(ang_lbl, new_l), run_time=1.1)
                ang_lbl = new_l
                self.wait(0.75)

        self.clear_stage(run_time=0.7)
