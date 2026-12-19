"""Chapter 6 (DLC 1): ODE Mode (y' Dirac delta trains & y'' dipoles with launch-angle tilt).

Pure 3Blue1Brown style: #000000 black, Computer Modern LaTeX typography, zero boxes/pills,
single-VMobject in-place curve morphs, driven 1-to-1 by standalone subtitles.
"""

from __future__ import annotations

import numpy as np
from manim import (
    Arrow,
    Create,
    DOWN,
    FadeIn,
    FadeOut,
    FadeTransform,
    LEFT,
    Line,
    RIGHT,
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
    """Resample an adaptive RK4 trajectory onto a fixed uniform x-grid for smooth in-place Transform."""
    grid_x = np.linspace(x_min, x_max, samples)
    grid_y = np.interp(grid_x, xs, ys)
    grid_y = np.clip(grid_y, y_clamp[0], y_clamp[1])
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
        h1 = serif("Beyond Normal Mode", font_size=48, color=WHITE).move_to([0, 0.75, 0])
        ul1 = Line(LEFT * 3.0, RIGHT * 3.0, color=GRAY_AXIS, stroke_width=1.4).next_to(h1, DOWN, buff=0.22)
        sub1 = serif("Three extra mathematical paths", font_size=28, color=GOLD).next_to(ul1, DOWN, buff=0.35)

        with self.cue("s06_01"):
            self.play(Write(h1), Create(ul1), FadeIn(sub1), run_time=1.4)

        h2 = serif("DLC 1: Differential Equations", font_size=46, color=WHITE).move_to([0, 0.75, 0])
        ul2 = Line(LEFT * 3.4, RIGHT * 3.4, color=GRAY_AXIS, stroke_width=1.4).next_to(h2, DOWN, buff=0.22)
        sub2 = serif(r"Graphwar $y'$ and $y''$ modes (4th-order Runge-Kutta)", font_size=28, color=BLUE).next_to(ul2, DOWN, buff=0.35)

        with self.cue("s06_02"):
            self.play(
                FadeTransform(h1, h2),
                Transform(ul1, ul2),
                FadeTransform(sub1, sub2),
                run_time=1.1,
            )

        self.clear_stage(run_time=0.5)

        # ------------------------------------------------------------------
        # Intuition: Derivative of a staircase = periodic Dirac delta train
        # ------------------------------------------------------------------
        top_ax = make_axes((-2.5, 2.5, 1), (-3, 2.6, 1), x_length=8.8, y_length=2.15, font_size=18)
        top_ax.move_to([0, 1.45, 0])
        top_grid = make_blue_grid(top_ax)
        top_floor = make_exact_floor_segments(top_ax, -2.5, 2.5, color=GOLD, dashed=False, stroke_width=3.0)
        top_lbl = mtex(r"y = \lfloor x \rfloor", font_size=30, color=GOLD).next_to(top_ax, UP, buff=0.14)

        bot_ax = make_axes((-2.5, 2.5, 1), (0, 2.0, 1), x_length=8.8, y_length=1.75, include_numbers=False)
        bot_ax.move_to([0, -1.55, 0])
        bot_grid = make_blue_grid(bot_ax)
        bot_zero = Line(bot_ax.c2p(-2.5, 0), bot_ax.c2p(2.5, 0), color=MAROON, stroke_width=2.6)
        spikes = VGroup(*[
            Arrow(
                bot_ax.c2p(k, 0), bot_ax.c2p(k, 1.85),
                buff=0, color=MAROON, stroke_width=3.2, max_tip_length_to_length_ratio=0.16,
            )
            for k in [-2, -1, 0, 1, 2]
        ])
        bot_lbl = mtex(r"y' = \sum_{k\in\mathbb{Z}} \delta(x - k)", font_size=30, color=MAROON).next_to(bot_ax, UP, buff=0.14)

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
        ).move_to([0, 1.85, 0])

        with self.cue("s06_04"):
            self.play(Write(d_rule), run_time=1.4)

        d_sub = mtex(
            r"\psi(x) = \sin(\pi x) \quad\Longrightarrow\quad r = k \in \mathbb{Z},\quad |\psi'(k)| = \pi",
            font_size=32, color=BLUE,
        ).move_to([0, 0.30, 0])
        d_res = mtex(
            r"\pi\,\delta(\sin(\pi x)) = \sum_{k\in\mathbb{Z}} \delta(x - k)",
            font_size=42, color=YELLOW,
        ).move_to([0, -1.25, 0])

        with self.cue("s06_05"):
            self.play(Write(d_sub), run_time=1.2)
            self.play(Write(d_res), run_time=1.3)

        self.clear_stage(run_time=0.5)

        # ------------------------------------------------------------------
        # Dual synchronized RK4 plots + 4 Dirac kernels morphing cleanly
        # ------------------------------------------------------------------
        ivp = mtex(
            r"\begin{cases} y'(x) = \pi\,\delta(\sin(\pi x)) \\ y(x_0) = y_0 \end{cases}",
            font_size=34, color=WHITE,
        ).move_to([-3.45, 0.95, 0])
        ivp_sol = mtex(
            r"y(x) = \lfloor x \rfloor + y_0 - \lfloor x_0 \rfloor",
            font_size=32, color=BLUE,
        ).move_to([-3.45, -0.75, 0])

        dy_ax = make_axes((-2.5, 2.5, 1), (0, 28, 10), x_length=5.8, y_length=1.70, include_numbers=False)
        dy_ax.move_to([3.25, 1.35, 0])
        dy_grid = make_blue_grid(dy_ax)
        dy_lbl = mtex(r"y'(x) \approx \pi\,\delta_a(\sin\pi x)", font_size=24, color=MAROON).next_to(dy_ax, UP, buff=0.10)

        y_ax = make_axes((-2.5, 2.5, 1), (-3.0, 2.6, 1), x_length=5.8, y_length=2.15, font_size=16)
        y_ax.move_to([3.25, -1.45, 0])
        y_grid = make_blue_grid(y_ax)
        y_lbl = mtex(r"y(x) = \int y'(x)\,dx", font_size=24, color=BLUE).next_to(y_ax, UP, buff=0.10)
        y_exact = make_exact_floor_segments(y_ax, -2.5, 2.5, color=GOLD, dashed=True, stroke_width=1.8)

        dy_cur = plot_continuous_curve(
            dy_ax, lambda x: ode_y1_gaussian(x, a=0.08), samples=1200, color=MAROON, stroke_width=2.6, y_clamp=(0, 28)
        )
        xs_g, ys_g = simulate_gw1_rk4(lambda x, y: ode_y1_gaussian(x, a=0.08), -2.5, -3.0, x_max=2.5)
        y_cur = _uniform_curve(y_ax, xs_g, ys_g, -2.5, 2.5, (-3.0, 2.6), color=BLUE, stroke_width=2.8)

        with self.cue("s06_06"):
            self.play(
                Write(ivp),
                FadeIn(dy_grid), Create(dy_ax), FadeIn(dy_lbl),
                FadeIn(y_grid), Create(y_ax), FadeIn(y_lbl), Create(y_exact),
                run_time=1.2,
            )
            self.play(Write(ivp_sol), Create(dy_cur), Create(y_cur), run_time=1.6)

        def _make_kernel_info(name: str, eq_str: str, code_str: str, color: str, extra: str = "") -> VGroup:
            t = serif(name, font_size=34, color=color)
            ul = Line(LEFT * 2.1, RIGHT * 2.1, color=GRAY_AXIS, stroke_width=1.2)
            eq = mtex(eq_str, font_size=34, color=WHITE)
            if eq.width > 5.8:
                eq.scale_to_fit_width(5.8)
            cd = code_text(code_str, font_size=15, color=color)
            if cd.width > 5.8:
                cd.scale_to_fit_width(5.8)
            items = [t, ul, eq, cd]
            if extra:
                items.append(serif(extra, font_size=26, color=YELLOW))
            grp = VGroup(*items).arrange(DOWN, buff=0.28)
            grp.move_to([-3.45, 0.15, 0])
            return grp

        k1_info = _make_kernel_info(
            "Gaussian",
            r"y' = \frac{\sqrt{\pi}}{a}\,e^{-\left(\frac{\sin\pi x}{a}\right)^2}",
            "sqrt(pi)/a*e^(-(sin(pix)/a)^2)",
            MAROON,
        )
        with self.cue("s06_07"):
            self.play(FadeOut(VGroup(ivp, ivp_sol)), FadeIn(k1_info), run_time=1.1)

        k2_info = _make_kernel_info(
            "Lorentzian",
            r"y' = \frac{a}{\sin^2(\pi x) + a^2}",
            "a/(sin(pix)^2+a^2)",
            GREEN,
            extra="Only 18 characters!",
        )
        dy_lor = plot_continuous_curve(
            dy_ax, lambda x: ode_y1_lorentzian(x, a=0.06), samples=1200, color=GREEN, stroke_width=2.6, y_clamp=(0, 28)
        )
        xs_l, ys_l = simulate_gw1_rk4(lambda x, y: ode_y1_lorentzian(x, a=0.06), -2.5, -3.0, x_max=2.5)
        y_lor = _uniform_curve(y_ax, xs_l, ys_l, -2.5, 2.5, (-3.0, 2.6), color=GREEN, stroke_width=2.8)

        with self.cue("s06_08"):
            self.play(
                FadeTransform(k1_info, k2_info),
                Transform(dy_cur, dy_lor),
                Transform(y_cur, y_lor),
                run_time=1.3,
            )
            k_cur = k2_info

        k3_info = _make_kernel_info(
            r"$\operatorname{sech}^2$ Kernel",
            r"y' = \frac{\pi}{2a}\operatorname{sech}^2\!\left(\frac{\sin\pi x}{a}\right)",
            "2*pi/a*e^(-2abs(sin(pix)/a))/(1+e^(...))^2",
            GOLD,
        )
        dy_s2 = plot_continuous_curve(
            dy_ax, lambda x: ode_y1_sech2(x, a=0.08), samples=1200, color=GOLD, stroke_width=2.6, y_clamp=(0, 28)
        )
        xs_s, ys_s = simulate_gw1_rk4(lambda x, y: ode_y1_sech2(x, a=0.08), -2.5, -3.0, x_max=2.5)
        y_s2 = _uniform_curve(y_ax, xs_s, ys_s, -2.5, 2.5, (-3.0, 2.6), color=GOLD, stroke_width=2.8)

        k4_info = _make_kernel_info(
            "Rectangular Box",
            r"y' = \frac{1}{2a}\cdot\frac{1}{1 + e^{-M(\cos 2\pi x - \cos 2\pi a)}}",
            "1/(2*a)/(1+e^(-M*(cos(2pix)-cos(2*pi*a))))",
            PURPLE,
        )
        dy_box = plot_continuous_curve(
            dy_ax, lambda x: ode_y1_box(x, a=0.04, M=300.0), samples=1200, color=PURPLE, stroke_width=2.6, y_clamp=(0, 28)
        )
        xs_b, ys_b = simulate_gw1_rk4(lambda x, y: ode_y1_box(x, a=0.04, M=300.0), -2.5, -3.0, x_max=2.5)
        y_box = _uniform_curve(y_ax, xs_b, ys_b, -2.5, 2.5, (-3.0, 2.6), color=PURPLE, stroke_width=2.8)

        with self.cue("s06_09"):
            self.play(
                FadeTransform(k_cur, k3_info),
                Transform(dy_cur, dy_s2),
                Transform(y_cur, y_s2),
                run_time=1.0,
            )
            self.wait(0.8)
            self.play(
                FadeTransform(k3_info, k4_info),
                Transform(dy_cur, dy_box),
                Transform(y_cur, y_box),
                run_time=1.0,
            )

        self.clear_stage(run_time=0.6)

        # ------------------------------------------------------------------
        # Real Graphwar I screenshots for Gaussian & Lorentzian
        # ------------------------------------------------------------------
        g_shot = make_screenshot(
            "gw1_ode_y1_gaussian.png",
            caption="Graphwar I: Gaussian kernel",
            max_width=5.8,
            max_height=4.3,
        ).move_to([-3.25, 0.30, 0])

        l_shot = make_screenshot(
            "gw1_ode_y1_lorentzian.png",
            caption="Graphwar I: Lorentzian kernel",
            max_width=5.8,
            max_height=4.3,
        ).move_to([3.25, 0.30, 0])

        with self.cue("s06_10"):
            self.play(FadeIn(g_shot), FadeIn(l_shot), run_time=1.1)

        self.clear_stage(run_time=0.6)

        # ------------------------------------------------------------------
        # Second-Order y'' Mode: Dipoles & Launch-Angle Tilt
        # ------------------------------------------------------------------
        y2_top = mtex(
            r"y'' = \pi^2\cos(\pi x)\,\delta'(\sin\pi x) = \sum_{k\in\mathbb{Z}}\delta'(x - k)",
            font_size=34, color=PURPLE,
        ).move_to([0, 3.00, 0])

        d2_ax = make_axes((-2.2, 2.2, 1), (-180, 180, 90), x_length=5.5, y_length=2.2, include_numbers=False)
        d2_ax.move_to([-3.30, 0.55, 0])
        d2_grid = make_blue_grid(d2_ax)
        d2_lbl = serif(r"$y''(x)$ positive/negative dipoles", font_size=22, color=PURPLE).next_to(d2_ax, UP, buff=0.12)
        d2_curve = plot_continuous_curve(
            d2_ax, lambda x: ode_y2_gaussian(x, a=0.18), samples=1200, color=PURPLE, stroke_width=2.6, y_clamp=(-180, 180)
        )
        y2_gauss = mtex(
            r"y''_{\text{Gauss}} = -\frac{2\pi^2\cos(\pi x)\sin(\pi x)}{\sqrt{\pi}\,a^3}e^{-\left(\frac{\sin\pi x}{a}\right)^2}",
            font_size=24, color=GRAY_LIGHT,
        ).move_to([-3.30, -1.75, 0])

        with self.cue("s06_11"):
            self.play(Write(y2_top), run_time=1.2)
            self.play(FadeIn(d2_grid), Create(d2_ax), FadeIn(d2_lbl), Create(d2_curve), FadeIn(y2_gauss), run_time=1.4)

        t_ax = make_axes((-2.2, 2.2, 1), (-3.2, 3.2, 1), x_length=5.6, y_length=3.35, font_size=16)
        t_ax.move_to([3.30, -0.45, 0])
        t_grid = make_blue_grid(t_ax)
        t_exact = make_exact_floor_segments(t_ax, -2.2, 2.2, color=GOLD, dashed=True, stroke_width=1.8)

        slope_eq = mtex(
            r"y'(x) = \tan\theta + \sum_{k}\delta(x - k)",
            font_size=24, color=YELLOW,
        ).next_to(t_ax, UP, buff=0.52)

        def _rk42_uniform(theta_deg: float, col: str) -> VMobject:
            xs2, ys2, _ = simulate_gw1_rk42(
                lambda x, y, dy: ode_y2_gaussian(x, a=0.10),
                x0=-2.2, y0=-3.0, theta=np.deg2rad(theta_deg), x_max=2.2, step_size=0.004,
            )
            return _uniform_curve(t_ax, xs2, ys2, -2.2, 2.2, (-3.2, 3.2), color=col, stroke_width=2.9)

        t_cur = _rk42_uniform(0.0, GREEN)
        ang_lbl = serif(r"Launch angle $\theta = 0^\circ$ (flat staircase)", font_size=22, color=GREEN)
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
                new_l = serif(text_s, font_size=22, color=col).next_to(t_ax, UP, buff=0.10)
                self.play(Transform(t_cur, new_c), FadeTransform(ang_lbl, new_l), run_time=1.1)
                ang_lbl = new_l
                self.wait(0.75)

        self.clear_stage(run_time=0.7)
