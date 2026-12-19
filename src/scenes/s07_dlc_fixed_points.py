"""Chapter 7 (DLC 2): Fixed-Point Iteration f(u) = u - sin(u).

Pure 3Blue1Brown style: #000000 black, Computer Modern LaTeX typography, zero boxes/pills,
single-VMobject in-place curve morphs, driven 1-to-1 by standalone subtitles.
"""

from __future__ import annotations

import numpy as np
from manim import (
    Circle,
    Create,
    DOWN,
    Dot,
    FadeIn,
    FadeOut,
    LEFT,
    Line,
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
    plot_continuous_curve,
)
from src.math_utils import fixed_point_iter
from src.style import (
    BG_COLOR,
    BLUE,
    GOLD,
    GRAY_AXIS,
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


class S07DlcFixedPoints(CueScene):
    scene_id = "s07_dlc_fixed_points"

    def construct(self) -> None:
        # ------------------------------------------------------------------
        # Opener + brief Discord pop-in
        # ------------------------------------------------------------------
        with self.cue("s07_01"):
            heading = serif("DLC 2: Fixed-Point Iteration", font_size=46, color=WHITE).move_to([0, 0.90, 0])
            ul = Line(LEFT * 3.4, RIGHT * 3.4, color=GRAY_AXIS, stroke_width=1.4).next_to(heading, DOWN, buff=0.22)
            sub = serif("Using nothing but a single sine function", font_size=28, color=BLUE).next_to(ul, DOWN, buff=0.35)
            self.play(Write(heading), Create(ul), FadeIn(sub), run_time=1.3)

        self.clear_stage(run_time=0.5)

        # ------------------------------------------------------------------
        # Cobweb dynamics of f(u) = u - sin(u) (strict 1:1 square plane!)
        # ------------------------------------------------------------------
        c_ax = make_axes(
            (-0.4, 2.2 * np.pi, np.pi / 2), (-0.4, 2.2 * np.pi, np.pi / 2),
            x_length=4.5, y_length=4.5, equal_aspect=True, include_numbers=False,
        ).move_to([-3.25, 0.45, 0])
        c_grid = make_blue_grid(c_ax)

        pi_lbls = VGroup(
            mtex(r"\pi", font_size=22, color=GRAY_AXIS).next_to(c_ax.c2p(np.pi, 0), DOWN, buff=0.12),
            mtex(r"2\pi", font_size=22, color=GRAY_AXIS).next_to(c_ax.c2p(2 * np.pi, 0), DOWN, buff=0.12),
            mtex(r"\pi", font_size=22, color=GRAY_AXIS).next_to(c_ax.c2p(0, np.pi), LEFT, buff=0.12),
            mtex(r"2\pi", font_size=22, color=GRAY_AXIS).next_to(c_ax.c2p(0, 2 * np.pi), LEFT, buff=0.12),
        )

        diag = plot_continuous_curve(
            c_ax, lambda u: u, x_min=-0.25, x_max=2.15 * np.pi, samples=400, color=GRAY_AXIS, stroke_width=1.6
        ).set_stroke(opacity=0.65)
        fu_curve = plot_continuous_curve(
            c_ax, lambda u: u - np.sin(u), x_min=-0.25, x_max=2.15 * np.pi, samples=700, color=BLUE, stroke_width=3.0
        )

        fp_eq = mtex(r"f(u) = u - \sin u", font_size=38, color=BLUE).move_to([3.25, 2.35, 0])
        fp_der = mtex(r"f'(u) = 1 - \cos u", font_size=34, color=GRAY_LIGHT).next_to(fp_eq, DOWN, buff=0.25)

        with self.cue("s07_02"):
            self.play(
                FadeIn(c_grid), Create(c_ax), FadeIn(pi_lbls),
                Create(diag), Create(fu_curve),
                Write(fp_eq), Write(fp_der),
                run_time=1.5,
            )

        att_0 = Dot(c_ax.c2p(0, 0), radius=0.09, color=GREEN)
        att_2pi = Dot(c_ax.c2p(2 * np.pi, 2 * np.pi), radius=0.09, color=GREEN)
        tan_0 = Line(c_ax.c2p(-0.35, 0), c_ax.c2p(0.55, 0), color=GREEN, stroke_width=2.2)
        tan_2pi = Line(c_ax.c2p(2 * np.pi - 0.55, 2 * np.pi), c_ax.c2p(2 * np.pi + 0.35, 2 * np.pi), color=GREEN, stroke_width=2.2)

        att_info = VGroup(
            serif(r"Even multiples $2k\pi$: superattracting", font_size=26, color=GREEN),
            mtex(r"f'(2k\pi) = 0 \implies d_{k+1} \approx \frac{d_k^3}{6}", font_size=28, color=WHITE),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.16).move_to([3.25, 0.50, 0])

        with self.cue("s07_03"):
            self.play(
                FadeIn(att_0), FadeIn(att_2pi), Create(tan_0), Create(tan_2pi),
                FadeIn(att_info),
                run_time=1.3,
            )

        rep_pi = Circle(
            radius=0.10, color=RED, fill_color=BG_COLOR, fill_opacity=1.0, stroke_width=2.8
        ).move_to(c_ax.c2p(np.pi, np.pi))

        def _cobweb(u0: float, color: str, steps: int = 5) -> VGroup:
            us = [u0]
            for _ in range(steps):
                us.append(us[-1] - np.sin(us[-1]))
            grp = VGroup()
            for i in range(len(us) - 1):
                ua, ub = us[i], us[i + 1]
                grp.add(Line(c_ax.c2p(ua, ua), c_ax.c2p(ua, ub), color=color, stroke_width=2.2))
                grp.add(Line(c_ax.c2p(ua, ub), c_ax.c2p(ub, ub), color=color, stroke_width=2.2))
            return grp

        cob_right = _cobweb(np.pi + 0.30, GOLD, steps=5)
        cob_left = _cobweb(np.pi - 0.30, TEAL, steps=5)

        rep_info = VGroup(
            serif(r"Odd multiples $(2k-1)\pi$: repelling", font_size=26, color=RED),
            mtex(r"f'((2k-1)\pi) = 2 \implies \text{flee to nearest } 2k\pi", font_size=25, color=GRAY_LIGHT),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.16).move_to([3.25, -1.15, 0])

        with self.cue("s07_04"):
            self.play(FadeIn(rep_pi), FadeIn(rep_info), run_time=1.0)
            self.play(Create(cob_right), Create(cob_left), run_time=1.6)

        self.clear_stage(run_time=0.6)

        # ------------------------------------------------------------------
        # Rescaled iteration g_M(x) (strict 1:1!) for M = 0 -> 6
        # ------------------------------------------------------------------
        gm_top = mtex(
            r"g_M(x) = \frac{1}{2\pi}\,f^{M}\!\left(2\pi\!\left(x - \frac{1}{2}\right)\right)",
            font_size=34, color=BLUE,
        ).move_to([0, 3.15, 0])

        g_ax = make_axes((-2.5, 2.5, 1), (-2.5, 2.5, 1), x_length=4.5, y_length=4.5, equal_aspect=True, font_size=18)
        g_ax.move_to([-2.45, 0.05, 0])
        g_grid = make_blue_grid(g_ax)
        g_exact = make_exact_floor_segments(g_ax, -2.5, 2.5, color=GOLD, dashed=True, stroke_width=2.0)

        g_cur = plot_continuous_curve(g_ax, lambda x: fixed_point_iter(x, 0), samples=1200, color=BLUE, stroke_width=2.8)
        m_lbl = mtex(r"M = 0", font_size=40, color=BLUE).move_to([3.45, 1.45, 0])

        with self.cue("s07_05"):
            self.play(
                Write(gm_top),
                FadeIn(g_grid), Create(g_ax), Create(g_exact),
                Create(g_cur), FadeIn(m_lbl),
                run_time=1.2,
            )
            for M, col in [(1, BLUE), (2, BLUE), (3, TEAL), (4, GREEN), (5, GREEN), (6, GREEN)]:
                new_g = plot_continuous_curve(
                    g_ax, lambda x, m=M: fixed_point_iter(x, m), samples=1200, color=col, stroke_width=2.9
                )
                new_m = mtex(f"M = {M}", font_size=40, color=col).move_to([3.45, 1.45, 0])
                self.play(Transform(g_cur, new_g), ReplacementTransform(m_lbl, new_m), run_time=0.65)
                m_lbl = new_m
                self.wait(0.18)

        half_dots = VGroup(*[
            Circle(radius=0.075, color=RED, fill_color=BG_COLOR, fill_opacity=1.0, stroke_width=2.4).move_to(
                g_ax.c2p(k, k - 0.5)
            )
            for k in range(-2, 3)
        ])
        lim_eq = mtex(
            r"\lim_{M\to\infty} g_M(x) = \begin{cases} \lfloor x \rfloor, & x \notin \mathbb{Z} \\ \lfloor x \rfloor - \frac{1}{2}, & x \in \mathbb{Z} \end{cases}",
            font_size=26, color=WHITE,
        ).move_to([3.45, -0.15, 0])
        pin_note = serif(r"Pinned at repelling half-integers", font_size=22, color=RED).next_to(lim_eq, DOWN, buff=0.26)

        with self.cue("s07_06"):
            self.play(FadeIn(half_dots), Write(lim_eq), FadeIn(pin_note), run_time=1.4)

        dc_fp = make_screenshot(
            "discord_fixed_point.png",
            max_width=5.4,
            max_height=3.4,
        ).move_to([3.45, 0.25, 0])

        len_title = serif(r"Formula length doubles each step:", font_size=24, color=GOLD).move_to([3.45, 1.50, 0])
        len_rows = VGroup(
            code_text("M = 1 :    42 chars", font_size=18, color=GRAY_LIGHT),
            code_text("M = 2 :    85 chars", font_size=18, color=GRAY_LIGHT),
            code_text("M = 3 :   171 chars", font_size=18, color=GOLD),
            code_text("M = 4 :   343 chars", font_size=18, color=GOLD),
            code_text("M = 5 :   687 chars", font_size=18, color=RED),
            code_text("M = 6 : 1,375 chars", font_size=18, color=RED),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.17).next_to(len_title, DOWN, buff=0.30)

        with self.cue("s07_07"):
            self.play(FadeOut(VGroup(m_lbl, lim_eq, pin_note)), FadeIn(dc_fp, scale=0.95), run_time=0.8)
            self.wait(1.6)
            self.play(FadeOut(dc_fp, scale=0.90), FadeIn(VGroup(len_title, len_rows), scale=0.95), run_time=1.0)

        self.clear_stage(run_time=0.7)
