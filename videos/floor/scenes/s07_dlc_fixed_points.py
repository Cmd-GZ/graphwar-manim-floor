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
    LaggedStart,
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
    plot_continuous_curve,
)
from shared.style import (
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
from shared.transitions import local_match, value_label
from videos.floor.math_utils import fixed_point_iter
from videos.floor.scenes import FloorScene


class S07DlcFixedPoints(FloorScene):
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
            self.play(FadeIn(att_0), FadeIn(att_2pi), run_time=0.75)
            self.sync_to_word(["slope"], fallback=3.24)
            self.play(Create(tan_0), Create(tan_2pi), run_time=0.66)
            self.sync_to_word(["super", "attracting"], fallback=5.32)
            self.play(FadeIn(att_info[0]), run_time=0.66)
            self.sync_to_word(["cubic"], fallback=7.66)
            self.play(Write(att_info[1]), run_time=1.1)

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

        tangent = Line(c_ax.c2p(np.pi - 0.53, np.pi - 1.06), c_ax.c2p(np.pi + 0.53, np.pi + 1.06),
                       color=RED, stroke_width=2.55)
        with self.cue("s07_04"):
            self.play(FadeIn(rep_pi), run_time=0.65)
            self.sync_to_word(["slope"], fallback=4.44)
            self.play(Create(tangent), run_time=0.66)
            self.sync_to_word(["repelling"], fallback=6.44)
            self.play(FadeIn(rep_info[0]), run_time=0.6)
            self.sync_to_word(["push"], fallback=8.39, lead=0.24)
            self.play(FadeOut(tangent), FadeIn(rep_info[1]), Create(cob_right), Create(cob_left), run_time=2.15)

        self.clear_stage(run_time=0.6)

        # ------------------------------------------------------------------
        # Rescaled iteration g_M(x) (strict 1:1!) for M = 0 -> 6
        # ------------------------------------------------------------------
        gm_top = mtex(
            r"g_M(x) = \frac{1}{2\pi}\,f^{\circ M}\!\left(2\pi\!\left(x - \frac{1}{2}\right)\right)",
            font_size=34, color=BLUE,
        ).move_to([0, 3.15, 0])

        g_ax = make_axes((-2.5, 2.5, 1), (-2.5, 2.5, 1), x_length=4.5, y_length=4.5, equal_aspect=True, font_size=18)
        g_ax.move_to([-2.45, 0.05, 0])
        g_grid = make_blue_grid(g_ax)
        g_exact = make_exact_floor_segments(g_ax, -2.5, 2.5, color=GOLD, dashed=True, stroke_width=2.0)

        g_cur = plot_continuous_curve(g_ax, lambda x: fixed_point_iter(x, 0), samples=1200, color=BLUE, stroke_width=2.8)
        m_lbl = value_label("M", 0, 40, BLUE).move_to([3.45, 1.45, 0])

        with self.cue("s07_05"):
            self.play(
                Write(gm_top),
                FadeIn(g_grid), Create(g_ax), Create(g_exact),
                Create(g_cur), FadeIn(m_lbl),
                run_time=1.2,
            )
            self.sync_to_word(["watch"], fallback=11.43, lead=0.30)
            for M, col in [(1, BLUE), (2, BLUE), (3, TEAL), (4, GREEN), (5, GREEN), (6, GREEN)]:
                new_g = plot_continuous_curve(
                    g_ax, lambda x, m=M: fixed_point_iter(x, m), samples=1200, color=col, stroke_width=2.9
                )
                new_m = value_label("M", M, 40, col).move_to(m_lbl, aligned_edge=LEFT)
                self.play(Transform(g_cur, new_g), local_match(m_lbl, new_m, key_map={str(M - 1): str(M)}),
                          run_time=0.65)
                m_lbl = new_m
                self.wait(0.17)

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
            self.sync_to_word(["integer"], fallback=1.10)
            self.play(FadeIn(half_dots), run_time=0.60)
            self.sync_to_word(["repelling"], fallback=3.28)
            self.play(Write(lim_eq), run_time=1.05)
            self.sync_to_word(["staying"], min_t=5.5, fallback=6.43)
            self.play(FadeIn(pin_note), run_time=0.55)

        dc_fp = make_screenshot(
            "discord_fixed_point.png",
            max_width=5.4,
            max_height=3.4,
        ).move_to([3.45, 0.25, 0])

        # Count exactly the explicit products and parentheses shown in draft.md.
        expr = "2*pi*(x-0.5)"
        lengths = []
        for _ in range(6):
            expr = f"({expr}-sin({expr}))"
            lengths.append(len(f"({expr}/(2*pi))"))
        len_title = serif("Expanded input length", font_size=26, color=GOLD).move_to([3.45, 1.76, 0])
        len_rows = VGroup(*[
            code_text(f"M = {m}     {count:5,} chars", font_size=18, color=col)
            for m, (count, col) in enumerate(zip(lengths, [GRAY_LIGHT, GRAY_LIGHT, GOLD, GOLD, RED, RED]), 1)
        ]).arrange(DOWN, aligned_edge=LEFT, buff=0.16).next_to(len_title, DOWN, buff=0.25)
        with self.cue("s07_07"):
            self.play(FadeOut(VGroup(m_lbl, lim_eq, pin_note)), run_time=0.30)
            self.play(FadeIn(dc_fp, scale=0.95), run_time=0.50)
            self.sync_to_word(["nesting", "nest"], fallback=2.63, lead=0.40)
            self.play(FadeOut(dc_fp), run_time=0.4)
            self.play(FadeIn(len_title), FadeIn(len_rows[0]), run_time=0.55)
            self.sync_to_word(["doubles", "double"], fallback=4.83, lead=0.34)
            self.play(LaggedStart(*[FadeIn(row) for row in len_rows[1:-1]], lag_ratio=0.66), run_time=2.35)
            self.sync_to_word(["six", "6"], min_t=8.0, fallback=9.92, lead=0.36)
            self.play(FadeIn(len_rows[-1]), run_time=0.75)

        self.clear_stage(run_time=0.7)
