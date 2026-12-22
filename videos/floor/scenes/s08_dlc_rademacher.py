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
    Dot,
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
from shared.transitions import local_match
from videos.floor.formulae import bits, exponent, term_focus
from videos.floor.math_utils import rademacher_floor, rademacher_term
from videos.floor.scenes import FloorScene


class S08DlcRademacher(FloorScene):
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
        sum_lbl, lbl_01, lbl_012 = bits()
        VGroup(sum_lbl, lbl_01, lbl_012).next_to(sum_ax, UP, buff=0.14)

        c_sum_01 = plot_continuous_curve(
            sum_ax,
            lambda x: rademacher_term(x, 0, M=45.0, scaled=True) + rademacher_term(x, 1, M=45.0, scaled=True),
            x_min=0.0, x_max=7.9, samples=1200, color=PURPLE, stroke_width=2.8,
        )
        c_sum_012 = plot_continuous_curve(
            sum_ax,
            lambda x: (
                rademacher_term(x, 0, M=45.0, scaled=True)
                + rademacher_term(x, 1, M=45.0, scaled=True)
                + rademacher_term(x, 2, M=45.0, scaled=True)
            ),
            x_min=0.0, x_max=7.9, samples=1200, color=GREEN, stroke_width=3.0,
        )
        conclusion = lbl_012[-1]
        # 'lbl_012' is built with its final width so earlier sums don't recenter.
        lbl_012.remove(conclusion)
        with self.cue("s08_03"):
            self.sync_to_word(["one", "1", "1bit", "onebit"], fallback=0.70, lead=0.22)
            self.play(Create(track_curves[0]), Create(c_sum), FadeIn(sum_lbl), run_time=1.0)
            self.sync_to_word(["two", "2", "2bit", "twobit"], min_t=1.8, fallback=3.72, lead=0.25)
            self.play(Create(track_curves[1]), Transform(c_sum, c_sum_01),
                      local_match(sum_lbl, lbl_01), run_time=1.0)
            self.sync_to_word(["four", "4", "4bit", "fourbit"], min_t=5.0, fallback=6.50, lead=0.25)
            self.play(Create(track_curves[2]), Transform(c_sum, c_sum_012),
                      local_match(lbl_01, lbl_012), run_time=1.1)
            self.sync_to_word(["snaps", "sum"], min_t=12.0, fallback=12.81, lead=0.27)
            self.play(FadeIn(conclusion), run_time=0.54)

        self.clear_stage(run_time=0.6)

        # ------------------------------------------------------------------
        # 6 terms cover [-32, 32) + Discord discovery pop-in -> 2^k spotlight
        # ------------------------------------------------------------------
        full_sum, exp_spot = term_focus()
        full_sum.move_to([0, 2.35, 0])
        exp_spot.move_to([0, 0.85, 0])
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

        factor = exp_spot.get_part_by_tex(r"\cdot 2^k")
        exp_arrow = Arrow(factor.get_bottom() + DOWN * 1.4, factor.get_bottom() + DOWN * 0.05,
                          buff=0.04, color=YELLOW, stroke_width=2.8, max_tip_length_to_length_ratio=0.18)
        exp_q = serif(r"Why multiply the exponent by $2^k$?", font_size=30, color=YELLOW).next_to(exp_arrow, DOWN, buff=0.18)

        with self.cue("s08_05"):
            self.play(FadeOut(Group(domain_note, dc_rad)), local_match(full_sum, exp_spot), run_time=1.1)
            self.sync_to_word(["why"], fallback=2.58)
            self.play(Create(exp_arrow), FadeIn(exp_q), run_time=1.0)

        self.clear_stage(run_time=0.5)

        # ------------------------------------------------------------------
        # Side-by-side (1:1 equal aspect!): Unscaled M (spikes) vs Scaled M*2^k (clean)
        # ------------------------------------------------------------------
        divider = Line([0, 3.00, 0], [0, -1.65, 0], color=GRAY_DIM, stroke_width=1.2)

        sp_hdr = serif(r"Without $2^k$ (constant $M$)", font_size=25, color=RED).move_to([-3.35, 3.20, 0])
        sp_eq, cl_eq = exponent()
        sp_eq.move_to([-3.35, 2.42, 0])
        cl_eq.move_to([3.35, 2.42, 0])
        source_eq = sp_eq.copy().move_to(cl_eq)
        sp_ax = make_axes((-7.1, 7.1, 2), (-8.3, 7.3, 2), x_length=5.4, y_length=3.35, equal_aspect=True, font_size=15)
        sp_ax.move_to([-3.35, 0.18, 0])
        sp_grid = make_blue_grid(sp_ax)
        sp_exact = make_exact_floor_segments(sp_ax, -7.1, 7.1, color=GOLD, dashed=True, stroke_width=1.6)
        sp_curve = plot_continuous_curve(
            sp_ax, lambda x: rademacher_floor(x, n=5, M=60.0, scaled=False, shift=32.0),
            samples=5681, color=RED, stroke_width=2.6, y_clamp=(-8.3, 7.3),
        )

        at_zero = mtex(r"x=0\qquad x+32=32", font_size=28).move_to([3.35, 1.65, 0])
        up_bit = mtex(r"t_5:\quad 0\longrightarrow32", font_size=30, color=GOLD).move_to([3.35, 0.68, 0])
        low_bits = mtex(r"t_0+\cdots+t_4:\quad31\longrightarrow0",
                        font_size=29, color=PURPLE).move_to([3.35, -0.25, 0])
        with self.cue("s08_06"):
            self.play(FadeIn(sp_hdr), Write(sp_eq), FadeIn(sp_grid), Create(sp_ax), Create(sp_exact), run_time=1.0)
            self.sync_to_word(["zero"], fallback=2.50)
            self.play(FadeIn(at_zero), run_time=0.5)
            self.sync_to_word(["32", "thirty"], fallback=3.52)
            self.play(Write(up_bit), run_time=0.85)
            self.sync_to_word(["five", "5"], fallback=5.44)
            self.play(Write(low_bits), run_time=0.85)
            self.sync_to_word(["producing"], fallback=7.46, lead=0.35)
            self.play(Create(sp_curve), run_time=1.65)

        spike_xs = np.linspace(0, 0.5, 2001)
        spike_ys = rademacher_floor(spike_xs, M=60.0, scaled=False)
        trough = np.argmin(spike_ys)
        tip = sp_ax.c2p(spike_xs[trough], spike_ys[trough])
        spike_arrow = Arrow(sp_ax.c2p(4.5, -4.35), tip, buff=0.04, color=YELLOW,
                            stroke_width=2.4, max_tip_length_to_length_ratio=0.20)
        spike_lbl = serif("unequal widths", font_size=19, color=YELLOW).next_to(spike_arrow.get_start(), RIGHT, buff=0.06)
        slow_note = mtex(r"W_k\approx\frac{4\cdot 2^k}{\pi M}", font_size=27, color=RED)
        slow_note.move_to([3.35, -1.37, 0])
        with self.cue("s08_07"):
            self.sync_to_word(["higher"], fallback=3.54)
            self.play(Write(slow_note), run_time=0.9)
            self.sync_to_word(["fails"], fallback=9.38)
            self.play(Create(spike_arrow), FadeIn(spike_lbl), run_time=0.9)

        cl_hdr = serif(r"With $2^k$ (scaled $M\cdot 2^k$)", font_size=25, color=GREEN).move_to([3.35, 3.20, 0])
        cl_ax = make_axes((-7.1, 7.1, 2), (-8.3, 7.3, 2), x_length=5.4, y_length=3.35, equal_aspect=True, font_size=15)
        cl_ax.move_to([3.35, 0.18, 0])
        cl_grid = make_blue_grid(cl_ax)
        cl_exact = make_exact_floor_segments(cl_ax, -7.1, 7.1, color=GOLD, dashed=True, stroke_width=1.6)
        cl_curve = plot_continuous_curve(
            cl_ax, lambda x: rademacher_floor(x, n=5, M=60.0, scaled=True, shift=32.0),
            samples=5681, color=GREEN, stroke_width=2.8, y_clamp=(-8.3, 7.3),
        )

        ratio_eq = mtex(
            r"m=j\,2^k,\quad \Delta h=2^k", r"\qquad |t_k'(m)|=\frac{2^k\pi M}{4}",
            r"\qquad W_{\rm local}=\frac{\Delta h}{|t_k'(m)|}=\frac{4}{\pi M}",
            font_size=24, color=GREEN,
        ).move_to([0, -2.05, 0])

        with self.cue("s08_08"):
            self.play(FadeOut(VGroup(at_zero, up_bit, low_bits, slow_note)), Create(divider), run_time=0.6)
            self.play(FadeIn(source_eq), FadeIn(cl_grid), Create(cl_ax), Create(cl_exact), run_time=0.75)
            self.sync_to_word(["two", "2"], fallback=2.68, lead=0.37)
            self.play(FadeIn(cl_hdr), local_match(source_eq, cl_eq), run_time=0.94)
            self.play(Create(cl_curve), run_time=1.3)
            self.sync_to_word(["height"], fallback=4.86, lead=0.24)
            self.play(Write(ratio_eq[0]), run_time=0.8)
            self.sync_to_word(["magnitude"], fallback=6.37, lead=0.22)
            self.play(Write(ratio_eq[1]), run_time=0.9)
            self.sync_to_word(["giving", "so"], min_t=8.0, fallback=9.21, lead=0.20)
            self.play(Write(ratio_eq[2]), run_time=1.15)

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

        # Inspect one ordinary carry. At the bit boundary each sigmoid is
        # halfway through its jump; the signed changes add up to +1.
        carry = mtex(r"3=(011)_2", r"\quad\longrightarrow\quad", r"4=(100)_2",
                     font_size=40, color=WHITE).move_to([0, 3.06, 0])
        changes = mtex("-1", "-2", "+4", "=+1", font_size=40).move_to([3.15, 1.09, 0])
        tracks = []
        for k, col, yc in ((0, BLUE, 1.72), (1, PURPLE, 0.25), (2, GOLD, -1.22)):
            height = 2**k
            axis = make_axes((3.84, 4.16, 0.08), (-0.12*height, 1.12*height, height),
                             x_length=4.7, y_length=1.12,
                             include_numbers=False, equal_aspect=False).move_to([-2.83, yc, 0])
            delta = plot_continuous_curve(axis, lambda x, bit=k: rademacher_term(x, bit, M=40),
                                          samples=401, color=col, stroke_width=3.2)
            label = mtex(f"t_{k}", font_size=27, color=col).next_to(axis, LEFT, buff=0.48)
            tick = mtex(str(height), font_size=21, color=col).next_to(axis.c2p(3.84, height), LEFT, buff=0.12)
            tracks.append(VGroup(axis, VGroup(label, tick), delta))
            changes[k].set_color(col)
        changes[3].set_color(GREEN)
        sum_axis = make_axes((3.84, 4.16, 0.08), (2.75, 4.25, 0.5), x_length=4.6, y_length=1.9,
                             include_numbers=False, equal_aspect=False).move_to([3.15, -0.65, 0])
        sum_curve = plot_continuous_curve(
            sum_axis, lambda x: rademacher_floor(x, n=2, M=40, shift=0),
            samples=501, color=GREEN, stroke_width=3.2,
        )
        levels = VGroup(*[mtex(str(v), font_size=22, color=GREEN).next_to(
            sum_axis.c2p(3.84, v), LEFT, buff=0.12) for v in (3, 4)])
        sum_mid = Dot(sum_axis.c2p(4, 3.5), color=WHITE, radius=0.048)
        center_label = mtex("x=4", font_size=21, color=GRAY_LIGHT).next_to(sum_axis, DOWN, buff=0.08)

        with self.cue("s08_09"):
            self.play(Write(carry), run_time=1.6)
            # Center each lower bit on its number. The words are just 0.65 s apart.
            for i, (words, lo, t) in enumerate([(["one", "1"], 3.0, 4.31), (["two", "2"], 4.4, 4.96)]):
                self.sync_to_word(words, min_t=lo, fallback=t, lead=0.28)
                self.play(FadeIn(tracks[i][:2]), Create(tracks[i][2]), FadeIn(changes[i]), run_time=0.56)
            self.sync_to_word(["rises", "gain"], min_t=5.8, fallback=6.59, lead=0.25)
            self.play(FadeIn(tracks[2][:2]), Create(tracks[2][2]), run_time=0.62)
            self.sync_to_word(["four", "4"], min_t=6.0, fallback=7.26, lead=0.23)
            self.play(FadeIn(changes[2]), run_time=0.46)
            self.sync_to_word(["first"], min_t=7.5, fallback=9.06, lead=0.26)
            self.play(Create(sum_axis), Create(sum_curve), FadeIn(center_label), FadeIn(levels), run_time=1.04)
            self.sync_to_word(["single"], min_t=8.5, fallback=10.25, lead=0.24)
            self.play(FadeIn(changes[3]), FadeIn(sum_mid), run_time=0.48)
            self.sync_to_word(["firing", "here"], min_t=10.0, fallback=12.13, lead=0.55)
            self.clear_stage(run_time=0.46)
            self.play(FadeIn(s_spike), FadeIn(s_gw1), FadeIn(s_gw2), run_time=0.85)
            self.wait(3.9)

        self.clear_stage(run_time=0.7)
