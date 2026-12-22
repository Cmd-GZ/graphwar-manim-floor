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
    Dot,
    Integer,
    Succession,
    Wait,
    UpdateFromAlphaFunc,
    Create,
    DashedVMobject,
    DOWN,
    FadeIn,
    FadeOut,
    LEFT,
    Line,
    Rectangle,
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
from shared.transitions import local_match, value_label
from videos.floor.formulae import sigmoid
from videos.floor.math_utils import finnley_1, finnley_2, floor_fourier, floor_sigmoid_sum
from videos.floor.scenes import FloorScene


class S02TrivialAndFinnley(FloorScene):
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
        n_lbl = value_label("N", 1, 34, BLUE).move_to(ax.c2p(-2.25, 1.95))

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
                nxt_n = value_label("N", N, 34, BLUE).move_to(n_lbl, aligned_edge=LEFT)
                self.play(Transform(curve, nxt_curve), local_match(n_lbl, nxt_n), run_time=0.85)
                n_lbl = nxt_n

        with self.cue("s02_05"):
            self.wait(0.4)

        # Point cleanly to ripple error with minimal 3B1B arrow + serif note
        err_arrow = Arrow(
            ax.c2p(2.35, 0.35),
            ax.c2p(1.05, floor_fourier(1.05, 60)),
            buff=0.06,
            color=RED,
            stroke_width=2.2,
            max_tip_length_to_length_ratio=0.14,
        )
        err_lbl = serif(r"peak error $\approx 0.017$\\$d(x,\mathbb{Z}) \geq 0.05$", font_size=24, color=RED)
        err_lbl.next_to(ax, RIGHT, buff=0.35).shift(UP * 0.25)

        with self.cue("s02_06"):
            self.sync_to_word(["error"], fallback=5.48)
            self.play(Create(err_arrow), FadeIn(err_lbl), run_time=1.0)

        # Slide main graph left & open razor-sharp Gibbs zoom window on right
        main_grp = VGroup(grid, ax, exact, curve, n_lbl)
        self.play(FadeOut(VGroup(err_arrow, err_lbl)), run_time=0.4)

        # A horizontal zoom makes the first peak resolvable even at N = 150.
        z_ax = make_axes((0.97, 1.03, 0.01), (-0.28, 1.38, 0.5), x_length=5.25,
                         y_length=3.45, equal_aspect=False, include_numbers=False)
        z_ax.move_to([3.24, 0.15, 0])
        z_grid = make_blue_grid(z_ax, major_opacity=0.45, minor_opacity=0.20)
        z_frame = Rectangle(width=5.29, height=3.49, color=RED, stroke_width=1.3).move_to(z_ax)
        z_title = serif(r"Gibbs phenomenon $\cdot$ horizontal zoom", font_size=23,
                        color=RED).next_to(z_frame, UP, buff=0.15)
        ticks = VGroup(*(mtex(f"{x:g}", font_size=19, color=GRAY_LIGHT).next_to(
            z_ax.c2p(x, -0.28), DOWN, buff=0.10) for x in (0.97, 1., 1.03)))
        z_exact = make_exact_floor_segments(z_ax, 0.97, 1.03, color=GOLD, dashed=True, stroke_width=2.0)
        xs = np.linspace(0.97, 1.03, 1201)
        harmonics = np.pi * np.arange(1, 151)[:, None]
        partials = xs - 0.5 + np.cumsum(np.sin(2 * harmonics * xs) / harmonics, axis=0)

        def zoom_state(n):
            x_peak = 1 + 1 / (2 * n + 1)
            y_peak = floor_fourier(x_peak, n)
            tip = z_ax.c2p(x_peak, y_peak)
            return VGroup(
                make_sampled_curve(z_ax, xs, partials[n-1], color=BLUE, stroke_width=2.6),
                Line(z_ax.c2p(x_peak, 1), tip, color=RED, stroke_width=3.5),
                Dot(tip, color=RED, radius=0.045),
                Arrow(z_ax.c2p(1.018, 1.24), tip, buff=0.055, color=RED,
                      stroke_width=2.2, max_tip_length_to_length_ratio=0.18),
            )

        zoom = zoom_state(60)
        n_prefix = mtex("N =", font_size=25, color=BLUE).move_to(z_ax.c2p(0.976, 1.20))
        n_value = Integer(60, font_size=25, color=BLUE, edge_to_fix=LEFT).next_to(n_prefix, RIGHT, buff=0.08)
        overshoot = mtex(r"\approx 9\%", font_size=23, color=RED).move_to(z_ax.c2p(1.023, 1.25))
        peak_x_label = mtex(r"x_{\rm peak}=1+\frac{1}{2N+1}", font_size=21,
                            color=GRAY_LIGHT).move_to(z_ax.c2p(0.984, 0.65))
        with self.cue("s02_07"):
            self.play(main_grp.animate.scale(0.76).move_to([-3.25, 0.05, 0]), run_time=0.9)
            zoom_rect = DashedVMobject(
                Rectangle(width=0.20, height=1.15, color=RED, stroke_width=1.6).move_to(ax.c2p(1.0, 0.5)),
                num_dashes=12,
            )
            self.play(Create(zoom_rect), Create(z_frame), FadeIn(z_title), FadeIn(z_grid),
                      Create(z_ax), FadeIn(ticks), Create(z_exact), Create(zoom[0]), FadeIn(n_prefix), FadeIn(n_value),
                      run_time=1.4)

        with self.cue("s02_08"):
            self.sync_to_word(["overshoots"], fallback=3.60, lead=0.30)
            self.play(Create(zoom[1]), FadeIn(zoom[2]), Create(zoom[3]),
                      FadeIn(overshoot), FadeIn(peak_x_label), run_time=0.75)
            self.sync_to_word(["never"], fallback=6.50)
            # Re-evaluate every intermediate partial sum so the marker stays on its peak.
            self.play(UpdateFromAlphaFunc(zoom, lambda m, a: m.become(zoom_state(round(60 + 90 * a)))),
                      UpdateFromAlphaFunc(n_value, lambda m, a: m.set_value(round(60 + 90 * a))),
                      run_time=2.05)

        self.clear_stage(run_time=0.7)

        # ------------------------------------------------------------------
        # Attempt 2: Sum of Sigmoids — Start with 1 step, sharpen M, then stack!
        # ------------------------------------------------------------------
        s_ax = make_axes((-3.6, 3.6, 1), (-2.6, 2.6, 1), x_length=9.2, y_length=4.55, font_size=19)
        s_ax.move_to([0, 0.08, 0])
        s_grid = make_blue_grid(s_ax)

        sig_eq, sum_eq = sigmoid()
        for eq in (sig_eq, sum_eq):
            eq.move_to([0, 3.18, 0])
        sig_c = plot_continuous_curve(
            s_ax, lambda x: 1.0 / (1.0 + np.exp(-2.0 * x)), samples=1000, color=PURPLE, stroke_width=3.2
        )
        m_lbl = value_label("M", 2, 32, PURPLE).move_to(s_ax.c2p(-2.3, 1.8))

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
                nxt_m = value_label("M", M, 32, PURPLE).move_to(m_lbl, aligned_edge=LEFT)
                self.play(Transform(sig_c, nxt_s), local_match(m_lbl, nxt_m), run_time=0.95)
                m_lbl = nxt_m

        s_exact = make_exact_floor_segments(s_ax, -3.6, 3.6, color=GOLD, dashed=True, stroke_width=2.0)
        sig_sum = plot_continuous_curve(
            s_ax, lambda x: floor_sigmoid_sum(x, M=45.0, n_min=-25, n_max=25), samples=1400, color=GREEN, stroke_width=3.2, y_clamp=(-2.6, 2.6)
        )

        with self.cue("s02_11"):
            self.sync_to_word(["shift"], fallback=5.28)
            self.play(local_match(sig_eq, sum_eq), FadeOut(m_lbl), Create(s_exact), run_time=0.9)
            self.play(Transform(sig_c, sig_sum), run_time=1.3)

        with self.cue("s02_12"):
            self.sync_to_word(["turning"], fallback=1.43, lead=0.06)
            sharper = plot_continuous_curve(
                s_ax, lambda x: floor_sigmoid_sum(x, M=100, n_min=-25, n_max=25),
                samples=1400, color=GREEN, stroke_width=3.2,
            )
            self.play(Transform(sig_c, sharper), run_time=1.22)

        # Full 51-term Graphwar expression (1,051 chars) scrolling slow -> fast -> slow completely off screen
        terms = []
        for n in range(-25, 26):
            if n < 0:
                terms.append(f"1/(1+e^(-100(x+{abs(n)})))")
            elif n == 0:
                terms.append("1/(1+e^(-100x))")
            else:
                terms.append(f"1/(1+e^(-100(x-{n})))")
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
                run_time=0.6,
            )
            self.sync_to_word(["typing"], fallback=2.70, lead=0.16)
            count_at = self.word_offset("s02_13", ["thousand"], fallback=6.88)
            delay = max(0.1, count_at - (self.renderer.time - self._active_cue_start) - 0.14)
            self.play(
                scroll_ribbon.animate(run_time=delay + 1.4, rate_func=_slow_fast_slow)
                .shift(LEFT * (scroll_ribbon.width + 15.0)),
                Succession(Wait(delay), FadeIn(len_note, run_time=0.5)),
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
            r" + 0.1\sin(2\pi x)\!\left(1+0.077\frac{\sin(3\pi x)}{\sin(\pi x)}\right)\right)",
            font_size=23,
            color=WHITE,
        ).move_to([0, 2.68, 0])
        f1_curve = plot_continuous_curve(f_ax, finnley_1, samples=6401, color=YELLOW, stroke_width=2.8, y_clamp=(-2.4, 2.4))

        with self.cue("s02_16"):
            self.play(FadeIn(f1_title), Write(f1_eq), run_time=1.5)
            self.play(FadeIn(f_grid), Create(f_ax), Create(f_exact), Create(f1_curve), run_time=1.4)

        mask = VGroup(*(Rectangle(width=0.10 * f_ax.x_axis.get_unit_size(),
                                  height=f_ax.y_length, stroke_width=0, fill_color=GRAY_AXIS,
                                  fill_opacity=0.20).move_to(f_ax.c2p(k, 0))
                        for k in range(-3, 4)))
        range_note = mtex(r"d(x,\mathbb Z)\ge 0.05", font_size=24, color=GRAY_LIGHT)
        range_note.next_to(f_ax, LEFT, buff=0.45).shift(UP * 0.85)
        f1_err = serif(r"Sampled max error\\$\approx 0.00623$", font_size=23, color=YELLOW)
        f1_err.next_to(range_note, DOWN, buff=0.25)
        with self.cue("s02_17"):
            self.sync_to_word(["distance"], fallback=1.19, lead=0.28)
            self.play(FadeIn(mask), FadeIn(range_note), run_time=0.65)
            self.sync_to_word(["peaks"], fallback=6.38, lead=0.30)
            self.play(FadeIn(f1_err), run_time=0.6)

        f2_title = serif("Finnley's Second Answer", font_size=28, color=TEAL).move_to([0, 3.48, 0])
        f2_eq = mtex(
            r"\lfloor x \rfloor \approx x - \frac{1}{2}"
            r" + \frac{2 - \frac{4}{1+e^{-1.9\tan(\frac{\pi(x-1/2)}{2})}}}{3 + e^{-500\cos(\pi(x-1/2))}}"
            r" + \frac{2 - \frac{4}{1+e^{-1.9\tan(\frac{\pi(x-3/2)}{2})}}}{3 + e^{500\cos(\pi(x-1/2))}}",
            font_size=24,
            color=WHITE,
        ).move_to([0, 2.68, 0])
        f2_curve = plot_continuous_curve(f_ax, finnley_2, samples=6401, color=TEAL, stroke_width=2.8, y_clamp=(-2.4, 2.4))
        f2_err = serif(r"Sampled max error\\$\approx 0.00310$", font_size=23, color=TEAL)
        f2_err.next_to(range_note, DOWN, buff=0.25)
        with self.cue("s02_18"):
            self.play(FadeOut(f1_title), FadeOut(f1_eq), FadeOut(f1_err), run_time=0.45)
            self.play(FadeIn(f2_title), FadeIn(f2_eq), Transform(f1_curve, f2_curve), run_time=1.1)

        with self.cue("s02_19"):
            self.sync_to_word(["half"], fallback=1.62, lead=0.30)
            self.play(FadeIn(f2_err), run_time=0.6)

        with self.cue("s02_20"):
            self.wait(0.6)

        self.clear_stage(run_time=0.8)
