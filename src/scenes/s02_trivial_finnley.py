"""Chapter 2: Trivial solutions (Fourier + Sigmoid sum) & Finnley's Discord answers.

Authentic 3Blue1Brown style:
- Pure #000000 black, zero rounded cards, zero corner pills, zero bullet sidebars.
- Single-VMobject continuous curve morphing (`plot_continuous_curve`) so Fourier N=1->60
  deforms smoothly strictly in-place with zero collapsing toward the bottom-left!
- Driven 1-to-1 by standalone subtitle cues in `subtitles/en.json`.
"""

from __future__ import annotations

import numpy as np
from manim import (
    Arrow,
    Brace,
    Create,
    DashedVMobject,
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
    linear,
)

from src.beats import CueScene
from src.components import (
    make_axes,
    make_blue_grid,
    make_exact_floor_segments,
    make_screenshot,
    plot_continuous_curve,
)
from src.math_utils import finnley_1, finnley_2, floor_fourier, floor_sigmoid_sum
from src.style import (
    BLUE,
    GOLD,
    GRAY_AXIS,
    GRAY_DIM,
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


class S02TrivialAndFinnley(CueScene):
    scene_id = "s02_trivial_finnley"

    def construct(self) -> None:
        # ------------------------------------------------------------------
        # Attempt 1: Fourier Series + True In-Place Morphing + Gibbs Zoom
        # ------------------------------------------------------------------
        with self.cue("s02_01"):
            heading = serif("Trivial Solutions", font_size=48, color=WHITE).move_to([0, 0.5, 0])
            ul = Line(LEFT * 2.5, RIGHT * 2.5, color=GRAY_AXIS, stroke_width=1.4).next_to(heading, DOWN, buff=0.2)
            self.play(Write(heading), Create(ul), run_time=1.1)

        self.play(FadeOut(VGroup(heading, ul)), run_time=0.5)

        fourier_eq = mtex(
            r"\lfloor x \rfloor \approx x - \frac{1}{2} + \frac{1}{\pi}\sum_{n=1}^{N}\frac{\sin(2n\pi x)}{n}",
            font_size=36,
            color=WHITE,
        ).move_to([0, 3.18, 0])

        ax = make_axes((-3.2, 3.2, 1), (-2.6, 2.6, 1), x_length=9.2, y_length=4.55, font_size=19)
        ax.move_to([0, 0.08, 0])
        grid = make_blue_grid(ax)
        exact = make_exact_floor_segments(ax, -3.2, 3.2, color=GOLD, dashed=True, stroke_width=2.2)

        with self.cue("s02_02"):
            self.play(Write(fourier_eq), run_time=1.4)
            self.play(FadeIn(grid), Create(ax), Create(exact), run_time=1.0)

        # Single-VMobject curve on fixed 1600-point grid -> smooth vertical in-place morph!
        curve = plot_continuous_curve(
            ax, lambda x: floor_fourier(x, 1), samples=1600, color=BLUE, stroke_width=3.0, y_clamp=(-2.6, 2.6)
        )
        n_lbl = mtex(r"N = 1", font_size=34, color=BLUE).move_to(ax.c2p(-2.25, 1.95))

        with self.cue("s02_03"):
            self.play(Create(curve), FadeIn(n_lbl), run_time=1.2)

        with self.cue("s02_04"):
            for N, kws, min_t, fb in [
                (3, ["three", "3"], 1.5, 2.5),
                (10, ["ten", "10"], 2.8, 3.9),
                (25, ["twenty", "25"], 3.8, 5.0),
                (60, ["sixty", "60"], 5.0, 6.4),
            ]:
                self.sync_to_word(kws, min_t=min_t, fallback=fb, lead=0.15)
                nxt_curve = plot_continuous_curve(
                    ax, lambda x, n=N: floor_fourier(x, n), samples=1600, color=BLUE, stroke_width=2.8, y_clamp=(-2.6, 2.6)
                )
                nxt_n = mtex(rf"N = {N}", font_size=34, color=BLUE).move_to(n_lbl)
                self.play(Transform(curve, nxt_curve), ReplacementTransform(n_lbl, nxt_n), run_time=0.85)
                n_lbl = nxt_n

        with self.cue("s02_05"):
            self.wait(0.4)

        # Point cleanly to ripple error with minimal 3B1B arrow + serif note
        err_arrow = Arrow(
            ax.c2p(2.35, 0.35),
            ax.c2p(1.08, 0.96),
            buff=0.06,
            color=RED,
            stroke_width=2.2,
            max_tip_length_to_length_ratio=0.14,
        )
        err_lbl = serif(r"error $\approx 0.02$\\away from $\mathbb{Z}$", font_size=24, color=RED)
        err_lbl.next_to(ax, RIGHT, buff=0.35).shift(UP * 0.25)

        with self.cue("s02_06"):
            self.play(Create(err_arrow), FadeIn(err_lbl), run_time=1.0)

        # Slide main graph left & open razor-sharp Gibbs zoom window on right
        main_grp = VGroup(grid, ax, exact, curve, n_lbl)
        self.play(FadeOut(VGroup(err_arrow, err_lbl)), run_time=0.4)

        z_ax = make_axes((0.45, 1.55, 0.25), (-0.25, 1.25, 0.5), x_length=4.5, y_length=3.8, include_numbers=False)
        z_ax.move_to([3.55, 0.05, 0])
        z_grid = make_blue_grid(z_ax, major_opacity=0.45, minor_opacity=0.20)
        z_frame = Rectangle(width=z_ax.x_length + 0.45, height=z_ax.y_length + 0.45, stroke_color=RED, stroke_width=1.4, fill_opacity=0.0).move_to(z_ax)
        z_title = serif(r"Near $x = 1$ (Gibbs phenomenon)", font_size=25, color=RED).next_to(z_frame, UP, buff=0.14)
        z_exact = make_exact_floor_segments(z_ax, 0.45, 1.55, color=GOLD, dashed=True, stroke_width=2.0)
        z_curve = plot_continuous_curve(
            z_ax, lambda x: floor_fourier(x, 60), samples=1200, color=BLUE, stroke_width=2.6, y_clamp=(-0.25, 1.25)
        )

        with self.cue("s02_07"):
            self.play(main_grp.animate.scale(0.76).move_to([-3.25, 0.05, 0]), run_time=0.9)
            zoom_rect = DashedVMobject(
                Rectangle(width=0.95, height=1.15, color=RED, stroke_width=1.6).move_to(ax.c2p(1.0, 0.5)),
                num_dashes=16,
            )
            self.play(
                Create(zoom_rect),
                Create(z_frame),
                FadeIn(z_title),
                FadeIn(z_grid),
                Create(z_ax),
                Create(z_exact),
                Create(z_curve),
                run_time=1.1,
            )

        # Morph zoom curve from N=60 to N=150 so viewer WATCHES overshoot refuse to die!
        z_curve_150 = plot_continuous_curve(
            z_ax, lambda x: floor_fourier(x, 150), samples=1600, color=BLUE, stroke_width=2.4, y_clamp=(-0.25, 1.25)
        )
        n150_note = mtex(r"N = 150", font_size=26, color=GRAY_LIGHT).next_to(z_frame.get_corner(UP + LEFT), DOWN + RIGHT, buff=0.18)
        ov_line = Line(z_ax.c2p(1.008, 1.0), z_ax.c2p(1.008, 1.09), color=RED, stroke_width=3.5)
        ov_arr = Arrow(
            z_ax.c2p(1.20, 1.18),
            z_ax.c2p(1.015, 1.08),
            buff=0.05,
            color=RED,
            stroke_width=2.0,
            max_tip_length_to_length_ratio=0.22,
        )
        ov_lbl = serif(r"$\approx 9\%$ overshoot", font_size=22, color=RED).next_to(ov_arr.get_start(), RIGHT, buff=0.06).shift(LEFT * 0.55 + UP * 0.16)

        with self.cue("s02_08"):
            self.play(Transform(z_curve, z_curve_150), FadeIn(n150_note), run_time=1.4)
            self.play(Create(ov_line), Create(ov_arr), FadeIn(ov_lbl), run_time=0.8)

        self.clear_stage(run_time=0.7)

        # ------------------------------------------------------------------
        # Attempt 2: Sum of Sigmoids — Start with 1 step, sharpen M, then stack!
        # ------------------------------------------------------------------
        s_ax = make_axes((-3.6, 3.6, 1), (-2.6, 2.6, 1), x_length=9.2, y_length=4.55, font_size=19)
        s_ax.move_to([0, 0.08, 0])
        s_grid = make_blue_grid(s_ax)

        sig_eq = mtex(r"s(x) = \frac{1}{1 + e^{-Mx}}", font_size=36, color=WHITE).move_to([0, 3.18, 0])
        sig_c = plot_continuous_curve(
            s_ax, lambda x: 1.0 / (1.0 + np.exp(-2.0 * x)), samples=1000, color=PURPLE, stroke_width=3.2
        )
        m_lbl = mtex(r"M = 2", font_size=32, color=PURPLE).move_to(s_ax.c2p(-2.3, 1.8))

        with self.cue("s02_09"):
            self.play(Write(sig_eq), FadeIn(s_grid), Create(s_ax), run_time=1.1)
            self.play(Create(sig_c), FadeIn(m_lbl), run_time=1.0)

        with self.cue("s02_10"):
            for M in (8, 45):
                nxt_s = plot_continuous_curve(
                    s_ax,
                    lambda x, mm=M: 1.0 / (1.0 + np.exp(-np.clip(mm * x, -400, 400))),
                    samples=1000, color=PURPLE, stroke_width=3.2,
                )
                nxt_m = mtex(rf"M = {M}", font_size=32, color=PURPLE).move_to(m_lbl)
                self.play(Transform(sig_c, nxt_s), ReplacementTransform(m_lbl, nxt_m), run_time=0.95)
                m_lbl = nxt_m

        sum_eq = mtex(r"\lfloor x \rfloor \approx -26 + \sum_{n=-25}^{25} s(x - n)", font_size=36, color=WHITE).move_to([0, 3.18, 0])
        s_exact = make_exact_floor_segments(s_ax, -3.6, 3.6, color=GOLD, dashed=True, stroke_width=2.0)
        sig_sum = plot_continuous_curve(
            s_ax, lambda x: floor_sigmoid_sum(x, M=45.0, n_min=-5, n_max=5), samples=1400, color=GREEN, stroke_width=3.2, y_clamp=(-2.6, 2.6)
        )

        with self.cue("s02_11"):
            self.play(ReplacementTransform(sig_eq, sum_eq), FadeOut(m_lbl), Create(s_exact), run_time=0.9)
            self.play(Transform(sig_c, sig_sum), run_time=1.3)

        with self.cue("s02_12"):
            self.wait(0.6)

        # Full 51-term Graphwar expression (~1,070 chars!) scrolling slow -> fast -> slow completely off screen
        terms = []
        for n in range(-25, 26):
            if n < 0:
                terms.append(f"1/(1+e^(-99(x+{abs(n)})))")
            elif n == 0:
                terms.append("1/(1+e^(-99x))")
            else:
                terms.append(f"1/(1+e^(-99(x-{n})))")
        full_expr = "-26+" + "+".join(terms)
        char_count = len(full_expr)

        # Chunk into small Text pieces to avoid Pango max-texture-width limits while staying seamless
        chunk_size = 6
        chunks = []
        for i in range(0, len(terms), chunk_size):
            prefix = "-26+" if i == 0 else "+"
            chunks.append(prefix + "+".join(terms[i : i + chunk_size]))
        scroll_ribbon = VGroup(*[code_text(ch, font_size=22, color=RED) for ch in chunks]).arrange(RIGHT, buff=0.02)
        scroll_ribbon.move_to([0, 0.0, 0])
        scroll_ribbon.align_to([7.4, 0, 0], LEFT)

        def _slow_fast_slow(t: float) -> float:
            k = 10.0
            s0 = 1.0 / (1.0 + np.exp(0.5 * k))
            s1 = 1.0 / (1.0 + np.exp(-0.5 * k))
            st = 1.0 / (1.0 + np.exp(-k * (t - 0.5)))
            s_norm = (st - s0) / (s1 - s0)
            return float(0.16 * t + 0.84 * s_norm)

        len_note = serif(rf"51 terms,\quad {char_count:,} characters", font_size=34, color=RED).move_to([0, -1.25, 0])

        with self.cue("s02_13"):
            self.play(
                s_grid.animate.set_stroke(opacity=0.12),
                s_ax.animate.set_opacity(0.18),
                s_exact.animate.set_stroke(opacity=0.15),
                sig_c.animate.set_stroke(opacity=0.18),
                FadeIn(len_note),
                run_time=0.6,
            )
            self.play(
                scroll_ribbon.animate.shift(LEFT * (scroll_ribbon.width + 15.0)),
                run_time=6.4,
                rate_func=_slow_fast_slow,
            )

        self.clear_stage(run_time=0.7)

        # ------------------------------------------------------------------
        # Asking Graphwar Discord -> Finnley's Two Answers
        # ------------------------------------------------------------------
        dc_shot = make_screenshot(
            "discord_finnley_answers.png",
            caption="Official Graphwar Discord, August 3, 2026",
            max_width=11.0,
            max_height=4.0,
        ).move_to([0, 0.70, 0])

        with self.cue("s02_14"):
            self.play(FadeIn(dc_shot), run_time=1.0)

        # Subtle yellow highlight rectangle around Finnley's two replies (strictly inside image)
        dc_img = dc_shot[0]
        hl = Rectangle(
            width=dc_img.width - 0.16,
            height=dc_img.height * 0.72,
            stroke_color=YELLOW,
            stroke_width=1.8,
            fill_opacity=0.0,
        )
        hl.align_to(dc_img, DOWN).shift(UP * 0.05)

        with self.cue("s02_15"):
            self.play(Create(hl), run_time=0.9)

        self.clear_stage(run_time=0.7)

        # ------------------------------------------------------------------
        # Plotting Finnley's 1st & 2nd Solutions (Clean in-place morph!)
        # ------------------------------------------------------------------
        f_ax = make_axes((-3.2, 3.2, 1), (-2.4, 2.4, 1), x_length=8.8, y_length=4.15, font_size=19)
        f_ax.move_to([0, -0.12, 0])
        f_grid = make_blue_grid(f_ax)
        f_exact = make_exact_floor_segments(f_ax, -3.2, 3.2, color=GOLD, dashed=True, stroke_width=2.0)

        f1_title = serif("Finnley's First Answer", font_size=28, color=YELLOW).move_to([0, 3.48, 0])
        f1_eq = mtex(
            r"\lfloor x \rfloor \approx x - \left(\frac{\sin^2(\frac{\pi x}{2})}{1+e^{-500\sin(\pi x)}}"
            r" + \frac{\sin^2(\frac{\pi(x-1)}{2})}{1+e^{500\sin(\pi x)}}"
            r" + 0.1\sin(2\pi x)\!\left(1+0.077\sin\frac{3\pi x}{\sin(\pi x)}\right)\right)",
            font_size=23,
            color=WHITE,
        ).move_to([0, 2.68, 0])
        f1_curve = plot_continuous_curve(f_ax, finnley_1, samples=1600, color=YELLOW, stroke_width=2.8, y_clamp=(-2.4, 2.4))

        with self.cue("s02_16"):
            self.play(FadeIn(f1_title), Write(f1_eq), run_time=1.5)
            self.play(FadeIn(f_grid), Create(f_ax), Create(f_exact), Create(f1_curve), run_time=1.4)

        f1_err = serif(r"max error $\approx 0.02$\\(dist $> 0.05$ from $\mathbb{Z}$)", font_size=23, color=YELLOW)
        f1_err.next_to(f_ax, LEFT, buff=0.38).shift(UP * 0.85)
        with self.cue("s02_17"):
            self.play(FadeIn(f1_err), run_time=0.7)

        f2_title = serif("Finnley's Second Answer", font_size=28, color=TEAL).move_to([0, 3.48, 0])
        f2_eq = mtex(
            r"\lfloor x \rfloor \approx x - \frac{1}{2}"
            r" + \frac{2 - \frac{4}{1+e^{-1.9\tan(\frac{\pi(x-1/2)}{2})}}}{3 + e^{-500\cos(\pi(x-1/2))}}"
            r" + \frac{2 - \frac{4}{1+e^{-1.9\tan(\frac{\pi(x-3/2)}{2})}}}{3 + e^{500\cos(\pi(x-1/2))}}",
            font_size=24,
            color=WHITE,
        ).move_to([0, 2.68, 0])
        f2_curve = plot_continuous_curve(f_ax, finnley_2, samples=1600, color=TEAL, stroke_width=2.8, y_clamp=(-2.4, 2.4))
        f2_err = serif(r"max error $\approx 0.0005$\\(dist $> 0.2$ from $\mathbb{Z}$)", font_size=23, color=TEAL)
        f2_err.next_to(f_ax, LEFT, buff=0.38).shift(UP * 0.85)

        with self.cue("s02_18"):
            self.play(
                ReplacementTransform(f1_title, f2_title),
                ReplacementTransform(f1_eq, f2_eq),
                Transform(f1_curve, f2_curve),
                run_time=1.5,
            )

        with self.cue("s02_19"):
            self.play(ReplacementTransform(f1_err, f2_err), run_time=0.7)

        with self.cue("s02_20"):
            self.wait(0.6)

        self.clear_stage(run_time=0.8)
