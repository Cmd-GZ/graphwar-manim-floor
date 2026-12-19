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
    ReplacementTransform,
    RIGHT,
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
    mtex_with_marked_x,
    plot_continuous_curve,
)
from src.math_utils import (
    arcsin_sin_wave,
    floor_final_4x,
    phi_arcsin_cos,
    tanh_sgn,
)
from src.style import (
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


class S05PlotTwist(CueScene):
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
            r"\arcsin(x) = \arctan\!\left(\frac{x}{\sqrt{1 - x^2}}\right)",
            font_size=40, color=WHITE,
        ).move_to([0, 1.35, 0])
        asin_iq = mtex(
            r"\arcsin(x) \approx \frac{\pi^2 \frac{x}{\sqrt{1 - x^2}}}{4 + \sqrt{34 + \left(2\pi \frac{x}{\sqrt{1 - x^2}}\right)^2}}",
            font_size=36, color=BLUE,
        ).move_to([0, -0.55, 0])

        with self.cue("s05_02"):
            self.play(Write(asin_id), run_time=1.3)
            self.play(Write(asin_iq), run_time=1.4)

        asin_top = mtex(
            r"\arcsin(\sin(x)) \approx \frac{\pi^2 \frac{\sin x}{\sqrt{1 - \sin^2 x}}}{4 + \sqrt{34 + \left(2\pi \frac{\sin x}{\sqrt{1 - \sin^2 x}}\right)^2}}",
            font_size=26, color=BLUE,
        ).move_to([0, 3.05, 0])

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
            self.play(FadeOut(asin_id), ReplacementTransform(asin_iq, asin_top), run_time=0.8)
            self.play(FadeIn(tri_grid), Create(tri_ax), FadeIn(tri_lbl), Create(tri_curve), run_time=1.2)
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

        top_eq = mtex(r"\frac{1}{\pi}\phi(\pi x) \approx \frac{1}{\pi}\arcsin(\cos(\pi x))", font_size=32, color=PURPLE)
        top_eq.move_to([0, 3.15, 0])

        phi_curve = plot_continuous_curve(
            ax, lambda x: phi_arcsin_cos(np.pi * x) / np.pi, samples=1200, color=PURPLE, stroke_width=3.0
        )

        with self.cue("s05_05"):
            self.play(Write(top_eq), FadeIn(grid), Create(ax), run_time=1.0)
            self.play(Create(phi_curve), run_time=1.4)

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
        pos_lbl = serif(r"$\sin(\pi x) > 0$: slope $-1$", font_size=23, color=GREEN)
        pos_lbl.move_to(ax.c2p(1.75, 1.65))

        with self.cue("s05_06"):
            self.play(FadeIn(pos_bands), FadeIn(pos_lbl), run_time=1.0)

        neg_bands = VGroup(_make_band(-3.0, -2.0, RED), _make_band(-1.0, 0.0, RED), _make_band(1.0, 2.0, RED))
        neg_lbl = serif(r"$\sin(\pi x) < 0$: slope $+1$", font_size=23, color=RED)
        neg_lbl.move_to(ax.c2p(-1.75, -1.65))

        with self.cue("s05_07"):
            self.play(FadeIn(neg_bands), FadeIn(neg_lbl), run_time=1.0)

        sgn_eq = mtex(
            r"\operatorname{sgn}(\sin(\pi x)) \approx \tanh\!\left(\frac{M}{2}\sin(\pi x)\right) = 1 - \frac{2}{1 + e^{M\sin(\pi x)}}",
            font_size=28, color=YELLOW,
        ).move_to([0, 3.15, 0])
        sgn_curve = plot_continuous_curve(
            ax, lambda x: tanh_sgn(np.sin(np.pi * x), M=35.0), samples=1200, color=YELLOW, stroke_width=2.4
        )

        with self.cue("s05_08"):
            self.play(
                FadeOut(VGroup(pos_bands, pos_lbl, neg_bands, neg_lbl)),
                ReplacementTransform(top_eq, sgn_eq),
                run_time=0.9,
            )
            top_eq = sgn_eq
            self.play(Create(sgn_curve), run_time=1.2)

        prod_eq = mtex(
            r"\frac{1}{\pi}\phi(\pi x)\tanh\!\left(\frac{M}{2}\sin(\pi x)\right)",
            font_size=32, color=BLUE,
        ).move_to([0, 3.15, 0])
        prod_curve = plot_continuous_curve(
            ax,
            lambda x: (phi_arcsin_cos(np.pi * x) / np.pi) * tanh_sgn(np.sin(np.pi * x), M=60.0),
            samples=1200, color=BLUE, stroke_width=3.0,
        )
        zero_dots = VGroup(*[Dot(ax.c2p(k, 0), radius=0.06, color=YELLOW) for k in [-3, -2, -1, 0, 1, 2, 3]])

        with self.cue("s05_09"):
            self.play(
                FadeOut(sgn_curve),
                ReplacementTransform(top_eq, prod_eq),
                Transform(phi_curve, prod_curve),
                run_time=1.5,
            )
            top_eq = prod_eq
            self.play(FadeIn(zero_dots), run_time=0.6)

        floor_eq = mtex(
            r"\lfloor x \rfloor \approx x - \frac{1}{2} + \frac{1}{\pi}\phi(\pi x)\tanh\!\left(\frac{M}{2}\sin(\pi x)\right)",
            font_size=30, color=GREEN,
        ).move_to([0, 3.15, 0])
        exact_ref = make_exact_floor_segments(ax, -3.2, 3.2, color=GOLD, dashed=True, stroke_width=2.0)
        floor_curve = plot_continuous_curve(
            ax, lambda x: floor_final_4x(x, M=60.0), samples=1200, color=GREEN, stroke_width=3.2
        )

        with self.cue("s05_10"):
            self.play(
                FadeOut(zero_dots),
                Create(exact_ref),
                ReplacementTransform(top_eq, floor_eq),
                Transform(phi_curve, floor_curve),
                run_time=1.5,
            )
            top_eq = floor_eq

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
            self.play(*[g.animate.set_color(YELLOW) for g in xs_6], FadeIn(count_6), run_time=1.0)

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

        # Stage 1: Pop in Finnley's 5-x Discord rewrite, then transform into 5-x LaTeX!
        eq_cur, xs_cur = mtex_with_marked_x(tex_6x, font_size=30, color=WHITE)
        eq_cur.move_to([0, 1.35, 0])
        if eq_cur.width > 12.0:
            eq_cur.scale_to_fit_width(12.0)
        for g in xs_cur:
            g.set_color(YELLOW)

        x_counter = serif(r"Occurrences of $x$: \textbf{6}", font_size=28, color=RED).move_to([0, 3.05, 0])

        dc_5x = make_screenshot(
            "discord_finnley_5x.png",
            max_width=7.4,
            max_height=2.3,
        ).move_to([0, -1.10, 0])

        id_1 = mtex(
            r"\left(\frac{\cos(\pi x)}{\sqrt{1 - \cos^2(\pi x)}}\right)^2 = \cot^2(\pi x) = \frac{1}{\tan^2(\pi x)}",
            font_size=30, color=GOLD,
        ).move_to([0, -1.25, 0])

        tex_5x = (
            r"@x - 0.5 + \frac{\frac{\pi\cos(\pi @x)}{\sqrt{1 - \cos^2(\pi @x)}}\left(1 - \frac{2}{1 + e^{M\sin(\pi @x)}}\right)}"
            r"{4 + \sqrt{34 + \left(\frac{2\pi}{\tan(\pi @x)}\right)^2}}"
        )
        eq_5x, xs_5 = mtex_with_marked_x(tex_5x, font_size=31, color=WHITE)
        eq_5x.move_to([0, 1.35, 0])
        if eq_5x.width > 12.0:
            eq_5x.scale_to_fit_width(12.0)
        for g in xs_5:
            g.set_color(YELLOW)

        x_counter_5 = serif(r"Occurrences of $x$: \textbf{5}", font_size=28, color=GOLD).move_to([0, 3.05, 0])

        with self.cue("s05_13"):
            self.play(FadeIn(eq_cur), FadeIn(x_counter), FadeIn(dc_5x, shift=UP * 0.15), run_time=1.0)
            self.wait(1.2)
            self.play(
                FadeOut(dc_5x, scale=0.90),
                FadeIn(id_1, scale=0.95),
                ReplacementTransform(eq_cur, eq_5x),
                ReplacementTransform(x_counter, x_counter_5),
                run_time=1.1,
            )
            eq_cur, x_counter = eq_5x, x_counter_5

        # Stage 2: sgn(sin) identity
        id_2a = mtex(
            r"\sin(\pi x) = \operatorname{sgn}(\sin(\pi x))\sqrt{1 - \cos^2(\pi x)}",
            font_size=29, color=BLUE,
        ).move_to([0, -0.85, 0])
        id_2b = mtex(
            r"\Longrightarrow\quad \frac{\cos(\pi x)}{\sqrt{1 - \cos^2(\pi x)}} = \frac{\operatorname{sgn}(\sin(\pi x))}{\tan(\pi x)}",
            font_size=29, color=TEAL,
        ).move_to([0, -1.85, 0])

        with self.cue("s05_14"):
            self.play(ReplacementTransform(id_1, id_2a), run_time=1.2)
            self.play(Write(id_2b), run_time=1.3)

        id_2c = mtex(
            r"\frac{\cos(\pi x)}{\sqrt{1 - \cos^2(\pi x)}} \approx \frac{1 - \frac{2}{1 + e^{M\sin(\pi x)}}}{\tan(\pi x)}",
            font_size=29, color=GREEN,
        ).move_to([0, -1.35, 0])

        tex_4x = (
            r"\lfloor x \rfloor \approx @x - 0.5 + \frac{\pi\left(1 - \frac{2}{1 + e^{M\sin(\pi @x)}}\right)^2}"
            r"{\tan(\pi @x)\left(4 + \sqrt{34 + \left(\frac{2\pi}{\tan(\pi @x)}\right)^2}\right)}"
        )
        eq_4x, xs_4 = mtex_with_marked_x(tex_4x, font_size=33, color=WHITE)
        eq_4x.move_to([0, 1.35, 0])
        if eq_4x.width > 12.2:
            eq_4x.scale_to_fit_width(12.2)
        for g in xs_4:
            g.set_color(YELLOW)

        x_counter_4 = serif(r"Only \textbf{4} occurrences of $x$", font_size=30, color=GREEN).move_to([0, 3.05, 0])

        with self.cue("s05_15"):
            self.play(FadeOut(id_2a), ReplacementTransform(id_2b, id_2c), run_time=1.0)
            self.wait(0.8)
            self.play(ReplacementTransform(eq_cur, eq_4x), ReplacementTransform(x_counter, x_counter_4), run_time=1.3)
            eq_cur, x_counter = eq_4x, x_counter_4

        summary_line = serif(
            r"Max error $0.000485$\qquad Zero $\varepsilon$ tuning\qquad Works in Graphwar I \& II",
            font_size=25, color=GRAY_LIGHT,
        ).move_to([0, -1.20, 0])

        with self.cue("s05_16"):
            self.play(
                FadeOut(id_2c),
                eq_cur.animate.move_to([0, 0.70, 0]),
                FadeIn(summary_line),
                run_time=1.1,
            )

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

        code_str = "x-0.5+(pi(1-2/(1+e^(500sin(pix))))^2)/(tan(pix)(4+sqrt(34+(2pi/tan(pix))^2)))"
        code_mob = code_text(code_str, font_size=16, color=GREEN).move_to([0, -1.95, 0])
        if code_mob.width > 12.6:
            code_mob.scale_to_fit_width(12.6)

        with self.cue("s05_17"):
            self.play(FadeIn(gw1_win), FadeIn(gw2_win), run_time=1.1)
            self.play(FadeIn(code_mob), run_time=0.9)

        self.clear_stage(run_time=0.7)
