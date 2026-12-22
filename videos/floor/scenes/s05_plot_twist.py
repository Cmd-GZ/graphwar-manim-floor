"""Chapter 5: The arcsin plot twist & algebraic collapse to 4 occurrences of x.

Pure 3Blue1Brown style: #000000 black, Computer Modern LaTeX typography, zero boxes/pills,
single-VMobject in-place curve morphs, driven 1-to-1 by standalone subtitles.
"""

from __future__ import annotations

import numpy as np
from manim import (
    Create,
    Dot,
    DOWN,
    FadeIn,
    FadeOut,
    LEFT,
    Line,
    Rectangle,
    LaggedStart,
    UpdateFromAlphaFunc,
    ManimColor,
    interpolate_color,
    RIGHT,
    Transform,
    UP,
    VGroup,
    Write,
)

from shared.components import (
    make_axes,
    make_blue_grid,
    make_exact_floor_segments,
    make_screenshot,
    make_sampled_curve,
    mtex_with_marked_x,
    plot_continuous_curve,
)
from shared.style import (
    BLUE,
    GOLD,
    GRAY_AXIS,
    GRAY_LIGHT,
    GREEN,
    PURPLE,
    RED,
    TEAL,
    WHITE,
    YELLOW,
    code_text,
    mtex,
    serif,
)
from shared.transitions import local_match
from videos.floor.formulae import NORMAL_INPUT, asin_input, collapse, occurrences, product, replace_sign
from videos.floor.math_utils import (
    arcsin_sin_wave,
    floor_final_4x,
    floor_single_sign,
    phi_arcsin_cos,
    tanh_sgn,
)
from videos.floor.scenes import FloorScene


class S05PlotTwist(FloorScene):
    scene_id = "s05_plot_twist"

    def construct(self) -> None:
        # ------------------------------------------------------------------
        # Opener & playful arcsin(sin(x)) detour
        # ------------------------------------------------------------------
        with self.cue("s05_01"):
            heading = serif("The End?", font_size=50, color=WHITE).move_to([0, 0.75, 0])
            ul = Line(LEFT * 2.2, RIGHT * 2.2, color=GRAY_AXIS, stroke_width=1.4).next_to(heading, DOWN, buff=0.22)
            sub = serif("A playful detour", font_size=30, color=GOLD).next_to(ul, DOWN, buff=0.35)
            self.play(Write(heading), Create(ul), FadeIn(sub), run_time=1.3)

        self.clear_stage(run_time=0.5)

        asin_id = mtex(
            r"\arcsin(x) = \arctan\!\left(\frac{x}{\sqrt{1 - x^2}}\right),\quad |x|<1",
            font_size=40, color=WHITE,
        ).move_to([0, 1.35, 0])
        asin_iq, asin_top = asin_input()
        asin_iq.move_to([0, -0.55, 0])
        asin_top.move_to([0, 3.05, 0])
        with self.cue("s05_02"):
            self.play(Write(asin_id), run_time=1.3)
            self.sync_to_word(["our"], fallback=7.86)
            self.play(Write(asin_iq), run_time=1.6)

        tri_ax = make_axes((-5.6, 5.6, 2), (-2.2, 2.2, 1), x_length=5.6, y_length=3.1, equal_aspect=True, font_size=18)
        tri_ax.move_to([-3.25, 0.05, 0])
        tri_grid = make_blue_grid(tri_ax)
        tri_lbl = mtex(r"y \approx \arcsin(\sin(x))", font_size=23, color=BLUE).next_to(tri_ax, UP, buff=0.14)
        tri_curve = plot_continuous_curve(tri_ax, arcsin_sin_wave, samples=1000, color=BLUE, stroke_width=2.8)

        gw_tri = make_screenshot(
            "gw1_arcsin_sinx.png",
            caption="Firing inside Graphwar I",
            max_width=5.3,
            max_height=3.4,
        ).move_to([3.3, 0.25, 0])

        with self.cue("s05_03"):
            self.play(FadeOut(asin_id), run_time=0.5)
            self.sync_to_word(["plugged"], fallback=1.62)
            self.play(local_match(asin_iq, asin_top), run_time=1.1)
            self.play(FadeIn(tri_grid), Create(tri_ax), FadeIn(tri_lbl), Create(tri_curve), run_time=1.2)
            self.sync_to_word(["fired"], fallback=5.42)
            self.play(FadeIn(gw_tri), run_time=0.9)

        self.clear_stage(run_time=0.6)

        # ------------------------------------------------------------------
        # Finnley's breakthrough screenshot
        # ------------------------------------------------------------------
        dc_break = make_screenshot(
            "discord_finnley_arcsin_floor.png",
            caption="Graphwar Discord, August 17, 2026",
            max_width=10.0,
            max_height=4.0,
        ).move_to([0, 0.65, 0])

        with self.cue("s05_04"):
            self.play(FadeIn(dc_break), run_time=1.0)

        self.clear_stage(run_time=0.6)

        # ------------------------------------------------------------------
        # Geometric intuition: 1:1 triangle wave * smooth sign wave = sawtooth
        # ------------------------------------------------------------------
        ax = make_axes((-3.2, 3.2, 1), (-2.2, 2.2, 1), x_length=9.2, y_length=4.55, equal_aspect=True, font_size=19)
        ax.move_to([0, 0.05, 0])
        grid = make_blue_grid(ax)

        phi = r"\phi(\pi x)"
        exact = r"\arcsin(\cos(\pi x))"
        unit = r"\frac{1}{\pi}"
        raw_eq = mtex(phi, r"\approx", exact, font_size=32, color=PURPLE)
        top_eq = mtex(unit, phi, r"\approx", unit, exact, font_size=32, color=PURPLE)
        for eq in (raw_eq, top_eq):
            eq.move_to([0, 3.15, 0])
        xs = np.linspace(-3.2, 3.2, 3201)
        phi_y = phi_arcsin_cos(np.pi * xs)
        phi_curve = make_sampled_curve(ax, xs, phi_y, PURPLE, 3.0)
        with self.cue("s05_05"):
            self.play(FadeIn(grid), Create(ax), run_time=1.0)
            self.sync_to_word(["swap"], fallback=2.75, lead=0.10)
            self.play(Write(raw_eq), run_time=1.2)
            self.sync_to_word(["phi"], min_t=3, fallback=5.55, lead=0.18)
            self.play(Create(phi_curve), run_time=1.5)
            self.sync_to_word(["divide"], fallback=11.84, lead=0.24)
            self.play(local_match(raw_eq, top_eq),
                      Transform(phi_curve, make_sampled_curve(ax, xs, phi_y / np.pi, PURPLE, 3.0)),
                      run_time=1.2)

        def _make_band(x0: float, x1: float, color: str) -> Rectangle:
            p_bl = ax.c2p(x0, -2.2)
            p_tr = ax.c2p(x1, 2.2)
            return Rectangle(
                width=p_tr[0] - p_bl[0],
                height=p_tr[1] - p_bl[1],
                fill_color=color,
                fill_opacity=0.11,
                stroke_width=0.0,
            ).move_to([(p_bl[0] + p_tr[0]) / 2, (p_bl[1] + p_tr[1]) / 2, 0])

        pos_bands = VGroup(_make_band(-2.0, -1.0, GREEN), _make_band(0.0, 1.0, GREEN), _make_band(2.0, 3.0, GREEN))
        pos_lbl = serif(r"$\sin(\pi x)>0$ \quad slope $\approx -1$", font_size=23, color=GREEN)
        pos_lbl.move_to(ax.c2p(1.75, 1.65))

        with self.cue("s05_06"):
            self.play(FadeIn(pos_bands), FadeIn(pos_lbl), run_time=1.0)

        neg_bands = VGroup(_make_band(-3.0, -2.0, RED), _make_band(-1.0, 0.0, RED), _make_band(1.0, 2.0, RED))
        neg_lbl = serif(r"$\sin(\pi x)<0$ \quad slope $\approx +1$", font_size=23, color=RED)
        neg_lbl.move_to(ax.c2p(-1.75, -1.65))

        with self.cue("s05_07"):
            self.play(FadeIn(neg_bands), FadeIn(neg_lbl), run_time=1.0)

        sgn_eq, prod_eq, floor_eq = product()
        for eq in (sgn_eq, prod_eq, floor_eq):
            eq.move_to([0, 3.15, 0])
        sign_y = tanh_sgn(np.sin(np.pi * xs), M=60)
        sgn_curve = make_sampled_curve(ax, xs, sign_y, YELLOW, 2.4)
        m_label = mtex("M=60", font_size=23, color=GRAY_LIGHT).move_to(ax.c2p(-2.15, 1.7))
        with self.cue("s05_08"):
            self.play(FadeOut(pos_lbl), FadeOut(neg_lbl), FadeOut(top_eq), run_time=0.55)
            self.play(FadeIn(sgn_eq[:2]), FadeIn(m_label), run_time=0.85)
            self.sync_to_word(["hyperbolic"], fallback=3.26)
            self.play(Create(sgn_curve), run_time=1.25)
            self.sync_to_word(["equal"], min_t=7.5, fallback=8.02)
            self.play(FadeIn(sgn_eq[2]), run_time=0.65)

        prod_y = phi_y / np.pi * sign_y
        prod_curve = make_sampled_curve(ax, xs, prod_y, BLUE, 3.0)
        zero_dots = VGroup(*(Dot(ax.c2p(k, 0), radius=0.055, color=YELLOW) for k in range(-3, 4)))
        with self.cue("s05_09"):
            self.sync_to_word(["every"], fallback=1.68, lead=0.50)
            self.play(FadeOut(sgn_curve), local_match(sgn_eq, prod_eq), run_time=1.05)
            self.sync_to_word(["flips"], fallback=3.12, lead=0.40)
            self.play(FadeOut(pos_bands), Transform(phi_curve, prod_curve), run_time=1.05)
            self.play(FadeOut(neg_bands), run_time=0.42)
            self.sync_to_word(["zero"], min_t=5.5, fallback=8.52, lead=0.20)
            self.play(FadeIn(zero_dots), run_time=0.45)

        exact_ref = make_exact_floor_segments(ax, -3.2, 3.2, color=GOLD, dashed=True, stroke_width=2.0)

        def add_diagonal(curve, alpha):
            # Same x samples on each frame. The second sign approximation
            # (tanh squared) enters much later, in s05_15.
            y = prod_y + alpha * (xs - 0.5)
            color = interpolate_color(ManimColor(BLUE), ManimColor(GREEN), alpha)
            curve.set_points(make_sampled_curve(ax, xs, y).points).set_color(color)

        example = mtex(r"F_{500}(2\sin x)\approx\lfloor 2\sin x\rfloor", font_size=32, color=GREEN)
        example.move_to(floor_eq)
        # At x = -pi/2 the inner function just touches -2, so the
        # continuous extension reaches -2.5. Keep the whole dip in frame.
        comp_ax = make_axes((-3.2, 3.2, 1), (-2.75, 2.2, 1), x_length=9.2, y_length=4.55,
                            equal_aspect=True, font_size=19).move_to(ax)
        comp_grid = make_blue_grid(comp_ax)
        comp_x = np.linspace(-3.2, 3.2, 12801)
        composed = make_sampled_curve(
            comp_ax, comp_x, floor_single_sign(2 * np.sin(comp_x), M=500), GREEN, 3.0,
        )
        with self.cue("s05_10"):
            self.play(FadeOut(zero_dots), local_match(prod_eq, floor_eq),
                      UpdateFromAlphaFunc(phi_curve, add_diagonal), run_time=1.9)
            self.sync_to_word(["staircase", "snaps"], fallback=2.63, lead=0.02)
            self.play(Create(exact_ref), run_time=0.85)
            self.sync_to_word(["floor"], min_t=4.0, fallback=6.44, lead=0.65)
            self.play(FadeOut(exact_ref), FadeOut(floor_eq), FadeOut(m_label), FadeOut(phi_curve), run_time=0.52)
            self.play(FadeIn(example), Transform(ax, comp_ax), Transform(grid, comp_grid), run_time=0.55)
            self.play(Create(composed), run_time=1.2)

        self.clear_stage(run_time=0.6)

        # ------------------------------------------------------------------
        # Algebraic Collapse: 6 x's -> 5 x's -> 4 x's on pure black
        # ------------------------------------------------------------------
        tex_6x = (
            r"@x - 0.5 + \frac{\frac{\pi\cos(\pi @x)}{\sqrt{1 - \cos^2(\pi @x)}}\left(1 - \frac{2}{1 + e^{M\sin(\pi @x)}}\right)}"
            r"{4 + \sqrt{34 + \left(\frac{2\pi\cos(\pi @x)}{\sqrt{1 - \cos^2(\pi @x)}}\right)^2}}"
        )
        eq_6x, xs_6 = mtex_with_marked_x(tex_6x, font_size=32, color=WHITE)
        eq_6x.move_to([0, 0.70, 0])
        if eq_6x.width > 12.2:
            eq_6x.scale_to_fit_width(12.2)

        count_6 = serif(r"$x$ appears \textbf{6 times}", font_size=30, color=RED).move_to([0, -1.65, 0])

        with self.cue("s05_11"):
            self.play(Write(eq_6x), run_time=1.5)
            self.sync_to_word(["contained"], fallback=5.62)
            self.play(LaggedStart(*[g.animate.set_color(YELLOW) for g in xs_6], lag_ratio=0.28), run_time=1.0)
            self.sync_to_word(["six", "6"], fallback=6.88, lead=0.2)
            self.play(FadeIn(count_6), run_time=0.5)

        self.clear_stage(run_time=0.5)

        dc_cot = make_screenshot(
            "discord_finnley_cot_sgn.png",
            caption="Graphwar Discord, August 18, 2026",
            max_width=9.6,
            max_height=4.0,
        ).move_to([0, 0.65, 0])

        with self.cue("s05_12"):
            self.play(FadeIn(dc_cot), run_time=0.9)

        self.clear_stage(run_time=0.5)

        # Keep every shared numerator, fraction bar, sign and radical on a
        # common baseline. The highlighted x's count only the input string.
        six, five, squared, four = collapse()
        VGroup(six, five, squared, four).scale(1.10, about_point=np.zeros(3)).shift(1.37 * UP)
        n6, n5, pending, n4 = (
            occurrences(6, RED), occurrences(5, GOLD), occurrences("?", GRAY_LIGHT), occurrences(4, GREEN)
        )
        for counter in (n6, n5, pending, n4):
            counter.move_to([0, 3.12, 0]).align_to(n6, LEFT)

        dc_5x = make_screenshot("discord_finnley_5x.png", max_width=7.4, max_height=2.2)
        dc_5x.move_to([0, -1.04, 0])
        id_1 = mtex(r"\left(\frac{\cos(\pi x)}{\sqrt{1 - \cos^2(\pi x)}}\right)^2",
                    r"= \cot^2(\pi x)", r"= \frac{1}{\tan^2(\pi x)}",
                    font_size=30, color=GOLD).move_to([0, -1.1, 0])
        id_1[2].set_color(TEAL)
        with self.cue("s05_13"):
            self.play(FadeIn(six), FadeIn(n6), FadeIn(dc_5x, shift=UP * 0.15), run_time=0.95)
            self.sync_to_word(["cosine"], min_t=2.0, fallback=2.76, lead=0.5)
            self.play(FadeOut(dc_5x), FadeIn(id_1[0]), run_time=0.7)
            self.sync_to_word(["cotangent"], fallback=6.82)
            self.play(Write(id_1[1]), run_time=0.7)
            self.sync_to_word(["equal"], min_t=8.5, fallback=9.10)
            self.play(Write(id_1[2]), run_time=1.0)
            self.sync_to_word(["drops"], fallback=12.94, lead=0.3)
            self.play(local_match(six, five), run_time=1.25)
            self.sync_to_word(["five", "5"], min_t=13.5, fallback=15.03, lead=0.27)
            self.play(local_match(n6, n5), run_time=0.48)

        id_2a = mtex(r"\sin(\pi x) = \operatorname{sgn}(\sin(\pi x))\sqrt{1 - \cos^2(\pi x)}",
                     font_size=29, color=BLUE).move_to([0, -0.62, 0])
        id_2b, id_2c = replace_sign()
        id_2b.move_to([0, -1.73, 0])
        id_2c.move_to([0, -1.20, 0])
        with self.cue("s05_14"):
            self.play(FadeOut(id_1), run_time=0.4)
            self.play(Write(id_2a), run_time=1.45)
            self.sync_to_word(["remaining"], fallback=10.35, lead=0.3)
            self.play(Write(id_2b), run_time=1.6)

        with self.cue("s05_15"):
            self.sync_to_word(["same"], fallback=4.50, lead=0.16)
            self.play(FadeOut(id_2a), local_match(id_2b, id_2c, key_map={"=": r"\approx"}), run_time=1.15)
            self.sync_to_word(["squares"], fallback=7.72, lead=0.30)
            tan_key = r"\tan\big(\pi {x}\big)"
            squared.get_part_by_tex(tan_key).set_color(TEAL)
            four.get_part_by_tex(tan_key).set_color(TEAL)
            self.play(local_match(five, squared), local_match(n5, pending), run_time=1.30)
            self.sync_to_word(["pulls", "moves"], min_t=8.5, fallback=9.37, lead=0.13)
            self.play(local_match(squared, four), run_time=1.90)
            self.sync_to_word(["denominator"], fallback=11.93, lead=0.05)
            self.play(four.get_part_by_tex(tan_key).animate.set_color(WHITE), run_time=0.45)
            four.set_color_by_tex("{x}", YELLOW)

        # Open and closed endpoints echo the opening. The green dot at x=0 is
        # the continuous extension of the plotted formula, not Java's 0/0.
        zoom = make_axes((-0.023, 0.023, 0.01), (-1.15, 0.15, 0.5), x_length=4.3, y_length=1.88,
                         equal_aspect=False, include_numbers=False).move_to([-2.73, -1.13, 0])
        zoom_grid = make_blue_grid(zoom, show_minor=False)
        true_steps = make_exact_floor_segments(zoom, -0.023, 0.023, dashed=False, show_endpoints=True)
        zone = Rectangle(width=0.02 * zoom.x_axis.get_unit_size(), height=zoom.y_length,
                         stroke_width=0, fill_color=GRAY_AXIS, fill_opacity=0.17).move_to(zoom.c2p(0, -0.5))
        approx = plot_continuous_curve(zoom, floor_final_4x, samples=1201, color=GREEN, stroke_width=2.6)
        midpoint = Dot(zoom.c2p(0, -0.5), radius=0.05, color=GREEN)
        midpoint_label = mtex(r"-\tfrac12", font_size=20, color=GREEN).next_to(midpoint, RIGHT, buff=0.10)
        domain = mtex(r"M=500", r"\quad d(x,\mathbb{Z})\ge 0.01",
                      font_size=25, color=GRAY_LIGHT).move_to([2.75, -0.48, 0])
        err = serif(r"Sampled max error $\approx 0.000485$", font_size=24, color=GREEN)
        err.move_to([2.75, -1.18, 0])
        caveat = serif(r"At $0$, the plot uses the limiting value.", font_size=20,
                       color=GRAY_LIGHT).move_to([2.75, -1.88, 0])
        with self.cue("s05_16"):
            self.sync_to_word(["four", "4"], fallback=0.72, lead=0.24)
            self.play(local_match(pending, n4), FadeOut(id_2c), run_time=0.50)
            self.sync_to_word(["set"], fallback=5.48, lead=0.28)
            self.play(FadeIn(domain[0]), FadeIn(zoom_grid), Create(zoom), Create(true_steps),
                      Create(approx), run_time=1.05)
            self.sync_to_word(["stay"], fallback=7.47, lead=0.24)
            self.play(FadeIn(domain[1]), FadeIn(zone), run_time=0.65)
            self.play(FadeIn(midpoint), FadeIn(midpoint_label), FadeIn(caveat), run_time=0.65)
            self.sync_to_word(["error", "largest"], fallback=11.19, lead=0.32)
            self.play(FadeIn(err), run_time=0.65)

        self.clear_stage(run_time=0.6)

        # ------------------------------------------------------------------
        # In-game victory: Graphwar I & Graphwar II side by side
        # ------------------------------------------------------------------
        gw1_win = make_screenshot(
            "gw1_final_4x.png",
            caption="Graphwar I",
            max_width=5.6,
            max_height=3.6,
        ).move_to([-3.25, 0.90, 0])

        gw2_win = make_screenshot(
            "gw2_final_4x.png",
            caption="Graphwar II",
            max_width=5.6,
            max_height=3.6,
        ).move_to([3.25, 0.90, 0])

        code_mob = code_text(NORMAL_INPUT, font_size=16, color=GREEN).move_to([0, -1.95, 0])
        if code_mob.width > 12.6:
            code_mob.scale_to_fit_width(12.6)

        with self.cue("s05_17"):
            self.sync_to_word(["here"], fallback=0.39, lead=0.39)
            self.play(FadeIn(gw1_win), FadeIn(gw2_win), run_time=0.78)
            self.sync_to_word(["both"], fallback=2.69, lead=0.42)
            self.play(FadeIn(code_mob), run_time=0.84)

        self.clear_stage(run_time=0.7)
