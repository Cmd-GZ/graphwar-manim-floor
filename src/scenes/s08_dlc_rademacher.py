"""Chapter 8 (DLC 3): Rademacher Binary Series & the 2^k Spike-Cancellation Mechanism.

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
    Group,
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
from src.math_utils import rademacher_floor, rademacher_term
from src.style import (
    BLUE,
    GOLD,
    GRAY_AXIS,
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


class S08DlcRademacher(CueScene):
    scene_id = "s08_dlc_rademacher"

    def construct(self) -> None:
        # ------------------------------------------------------------------
        # Opener
        # ------------------------------------------------------------------
        with self.cue("s08_01"):
            heading = serif("DLC 3: Rademacher Binary Series", font_size=46, color=WHITE).move_to([0, 0.75, 0])
            ul = Line(LEFT * 3.6, RIGHT * 3.6, color=GRAY_AXIS, stroke_width=1.4).next_to(heading, DOWN, buff=0.22)
            sub = serif(r"Building $\lfloor x \rfloor$ bit by bit", font_size=28, color=PURPLE).next_to(ul, DOWN, buff=0.35)
            self.play(Write(heading), Create(ul), FadeIn(sub), run_time=1.4)

        self.clear_stage(run_time=0.5)

        # ------------------------------------------------------------------
        # Bit waves t_0, t_1, t_2 snapping together into 1:1 floor(x) on [0, 8)
        # ------------------------------------------------------------------
        top_eq = mtex(
            r"t_k(x) = \frac{2^k}{1 + e^{M\cdot 2^k \sin(\pi x / 2^k)}}",
            font_size=34, color=WHITE,
        ).move_to([0, 3.15, 0])

        track_specs = [
            (0, 1.35, BLUE, r"t_0(x)\;\;(\text{bit } 2^0 = 1)"),
            (1, 2.5, PURPLE, r"t_1(x)\;\;(\text{bit } 2^1 = 2)"),
            (2, 4.8, GOLD, r"t_2(x)\;\;(\text{bit } 2^2 = 4)"),
        ]
        y_centers = [1.40, 0.05, -1.30]
        track_axes = VGroup()
        track_curves = []
        for (k, ymax, col, lbl_str), yc in zip(track_specs, y_centers):
            ax_k = make_axes((0, 7.9, 1), (0, ymax, ymax), x_length=5.1, y_length=0.88, equal_aspect=False, include_numbers=False)
            ax_k.move_to([-3.35, yc, 0])
            lbl_k = mtex(lbl_str, font_size=19, color=col).next_to(ax_k, UP, buff=0.05)
            c_k = plot_continuous_curve(
                ax_k, lambda x, kk=k: rademacher_term(x, k=kk, M=45.0, scaled=True),
                x_min=0.0, x_max=7.9, samples=1000, color=col, stroke_width=2.4,
            )
            track_axes.add(VGroup(ax_k, lbl_k))
            track_curves.append(c_k)

        sum_ax = make_axes((0, 7.9, 1), (-0.5, 7.6, 1), x_length=4.2, y_length=4.15, equal_aspect=True, font_size=16)
        sum_ax.move_to([3.20, -0.05, 0])
        sum_grid = make_blue_grid(sum_ax)
        sum_exact = make_exact_floor_segments(sum_ax, 0.0, 7.9, color=GOLD, dashed=True, stroke_width=2.0)

        with self.cue("s08_02"):
            self.play(Write(top_eq), FadeIn(track_axes), FadeIn(sum_grid), Create(sum_ax), Create(sum_exact), run_time=1.3)

        c_sum = plot_continuous_curve(
            sum_ax, lambda x: rademacher_term(x, 0, M=45.0, scaled=True),
            x_min=0.0, x_max=7.9, samples=1200, color=BLUE, stroke_width=2.8,
        )
        sum_lbl = mtex(r"t_0(x)", font_size=26, color=BLUE).next_to(sum_ax, UP, buff=0.14)

        c_sum_01 = plot_continuous_curve(
            sum_ax,
            lambda x: rademacher_term(x, 0, M=45.0, scaled=True) + rademacher_term(x, 1, M=45.0, scaled=True),
            x_min=0.0, x_max=7.9, samples=1200, color=PURPLE, stroke_width=2.8,
        )
        lbl_01 = mtex(r"t_0(x) + t_1(x)", font_size=26, color=PURPLE).next_to(sum_ax, UP, buff=0.14)

        c_sum_012 = plot_continuous_curve(
            sum_ax,
            lambda x: (
                rademacher_term(x, 0, M=45.0, scaled=True)
                + rademacher_term(x, 1, M=45.0, scaled=True)
                + rademacher_term(x, 2, M=45.0, scaled=True)
            ),
            x_min=0.0, x_max=7.9, samples=1200, color=GREEN, stroke_width=3.0,
        )
        lbl_012 = mtex(r"t_0(x) + t_1(x) + t_2(x) \approx \lfloor x \rfloor", font_size=26, color=GREEN).next_to(sum_ax, UP, buff=0.14)

        with self.cue("s08_03"):
            self.sync_to_word(["one", "1", "1bit", "onebit"], min_t=0.0, fallback=0.4)
            self.play(Create(track_curves[0]), Create(c_sum), FadeIn(sum_lbl), run_time=1.0)
            self.sync_to_word(["two", "2", "2bit", "twobit"], min_t=1.8, fallback=3.0)
            self.play(Create(track_curves[1]), Transform(c_sum, c_sum_01), ReplacementTransform(sum_lbl, lbl_01), run_time=1.0)
            sum_lbl = lbl_01
            self.sync_to_word(["four", "4", "4bit", "fourbit"], min_t=3.6, fallback=5.5)
            self.play(Create(track_curves[2]), Transform(c_sum, c_sum_012), ReplacementTransform(sum_lbl, lbl_012), run_time=1.1)

        self.clear_stage(run_time=0.6)

        # ------------------------------------------------------------------
        # 6 terms cover [-32, 32) + Discord discovery pop-in -> 2^k spotlight
        # ------------------------------------------------------------------
        full_sum = mtex(
            r"\lfloor x \rfloor \approx -32 + \sum_{k=0}^{5} t_k(x + 32), \qquad x \in [-32, 32)",
            font_size=36, color=BLUE,
        ).move_to([0, 2.35, 0])
        domain_note = serif(
            r"Just 6 terms cover the entire Graphwar battlefield $[-25, 25)$",
            font_size=26, color=GRAY_LIGHT,
        ).next_to(full_sum, DOWN, buff=0.25)
        dc_rad = make_screenshot(
            "discord_rademacher_intro.png",
            max_width=8.6,
            max_height=2.85,
        ).move_to([0, -0.65, 0])

        with self.cue("s08_04"):
            self.play(Write(full_sum), FadeIn(domain_note), FadeIn(dc_rad, shift=UP * 0.15), run_time=1.4)

        exp_spot = mtex(
            r"t_k(x) = \frac{2^k}{1 + e^{M\cdot 2^k \sin(\pi x / 2^k)}}",
            font_size=48, color=WHITE,
        ).move_to([0, 0.85, 0])
        exp_arrow = Arrow(
            [0.35, -1.15, 0], [0.35, 0.15, 0],
            buff=0.08, color=YELLOW, stroke_width=2.8, max_tip_length_to_length_ratio=0.18,
        )
        exp_q = serif(r"Why multiply the exponent by $2^k$?", font_size=30, color=YELLOW).next_to(exp_arrow, DOWN, buff=0.18)

        with self.cue("s08_05"):
            self.play(FadeOut(Group(domain_note, dc_rad)), ReplacementTransform(full_sum, exp_spot), run_time=1.1)
            self.play(Create(exp_arrow), FadeIn(exp_q), run_time=1.0)

        self.clear_stage(run_time=0.5)

        # ------------------------------------------------------------------
        # Side-by-side (1:1 equal aspect!): Unscaled M (spikes) vs Scaled M*2^k (clean)
        # ------------------------------------------------------------------
        divider = Line([0, 3.00, 0], [0, -1.65, 0], color=GRAY_DIM, stroke_width=1.2)

        sp_hdr = serif(r"Without $2^k$ (constant $M$)", font_size=25, color=RED).move_to([-3.35, 3.20, 0])
        sp_eq = mtex(r"t_k(x) = \frac{2^k}{1 + e^{M\sin(\pi x / 2^k)}}", font_size=23, color=RED).move_to([-3.35, 2.42, 0])
        sp_ax = make_axes((-5.2, 5.2, 2), (-6.2, 6.2, 2), x_length=5.4, y_length=3.35, equal_aspect=True, font_size=15)
        sp_ax.move_to([-3.35, 0.18, 0])
        sp_grid = make_blue_grid(sp_ax)
        sp_exact = make_exact_floor_segments(sp_ax, -5.2, 5.2, color=GOLD, dashed=True, stroke_width=1.6)
        sp_curve = plot_continuous_curve(
            sp_ax, lambda x: rademacher_floor(x, n=5, M=60.0, scaled=False, shift=32.0),
            samples=2200, color=RED, stroke_width=2.6, y_clamp=(-6.2, 6.2),
        )

        with self.cue("s08_06"):
            self.play(
                FadeIn(sp_hdr), Write(sp_eq),
                FadeIn(sp_grid), Create(sp_ax), Create(sp_exact),
                run_time=1.0,
            )
            self.play(Create(sp_curve), run_time=1.5)

        spike_arrow = Arrow(
            sp_ax.c2p(2.6, -4.6), sp_ax.c2p(0.18, -5.4),
            buff=0.06, color=YELLOW, stroke_width=2.4, max_tip_length_to_length_ratio=0.20,
        )
        spike_lbl = serif(r"mismatched widths", font_size=19, color=YELLOW).next_to(spike_arrow.get_start(), RIGHT, buff=0.06)
        slow_note = serif(r"Higher bit rises $2^k\times$ slower", font_size=21, color=RED).next_to(sp_ax, DOWN, buff=0.14)

        with self.cue("s08_07"):
            self.play(Create(spike_arrow), FadeIn(spike_lbl), FadeIn(slow_note), run_time=1.2)

        cl_hdr = serif(r"With $2^k$ (scaled $M\cdot 2^k$)", font_size=25, color=GREEN).move_to([3.35, 3.20, 0])
        cl_eq = mtex(r"t_k(x) = \frac{2^k}{1 + e^{M\cdot 2^k\sin(\pi x / 2^k)}}", font_size=23, color=GREEN).move_to([3.35, 2.42, 0])
        cl_ax = make_axes((-5.2, 5.2, 2), (-6.2, 6.2, 2), x_length=5.4, y_length=3.35, equal_aspect=True, font_size=15)
        cl_ax.move_to([3.35, 0.18, 0])
        cl_grid = make_blue_grid(cl_ax)
        cl_exact = make_exact_floor_segments(cl_ax, -5.2, 5.2, color=GOLD, dashed=True, stroke_width=1.6)
        cl_curve = plot_continuous_curve(
            cl_ax, lambda x: rademacher_floor(x, n=5, M=60.0, scaled=True, shift=32.0),
            samples=2200, color=GREEN, stroke_width=2.8, y_clamp=(-6.2, 6.2),
        )

        ratio_eq = mtex(
            r"t_k'(m) = \frac{2^k\pi M}{4} \;\Longrightarrow\; \text{width} = L\cdot\frac{\text{height}}{\text{speed}} = L\cdot\frac{2^k}{2^k} = L",
            font_size=25, color=GREEN,
        ).move_to([0, -2.05, 0])

        with self.cue("s08_08"):
            self.play(
                FadeOut(slow_note),
                Create(divider), FadeIn(cl_hdr), Write(cl_eq),
                FadeIn(cl_grid), Create(cl_ax), Create(cl_exact),
                run_time=1.0,
            )
            self.play(Create(cl_curve), Write(ratio_eq), run_time=1.4)

        self.clear_stage(run_time=0.6)

        # ------------------------------------------------------------------
        # Real Graphwar I & II proof: Spikes vs Clean
        # ------------------------------------------------------------------
        s_spike = make_screenshot(
            "gw1_rademacher_spikes.png",
            caption=r"Without $2^k$: spikes",
            max_width=4.05,
            max_height=3.5,
        ).move_to([-4.35, 0.70, 0])

        s_gw1 = make_screenshot(
            "gw1_rademacher_clean.png",
            caption=r"With $2^k$: Graphwar I",
            max_width=4.05,
            max_height=3.5,
        ).move_to([0.0, 0.70, 0])

        s_gw2 = make_screenshot(
            "gw2_rademacher_clean.png",
            caption=r"With $2^k$: Graphwar II",
            max_width=4.05,
            max_height=3.5,
        ).move_to([4.35, 0.70, 0])

        with self.cue("s08_09"):
            self.play(FadeIn(s_spike), run_time=0.9)
            self.play(FadeIn(s_gw1), FadeIn(s_gw2), run_time=1.1)

        self.clear_stage(run_time=0.7)
