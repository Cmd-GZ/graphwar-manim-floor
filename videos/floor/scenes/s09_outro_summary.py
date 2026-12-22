"""Chapter 9: Minimalist 3B1B Comparison, Two Champions, and Closing Credits.

Pure 3Blue1Brown style: #000000 black, Computer Modern LaTeX typography, zero boxes/pills,
zero em-dashes, driven 1-to-1 by standalone subtitles.
"""

from __future__ import annotations

from manim import (
    Create,
    DOWN,
    FadeIn,
    FadeOut,
    LaggedStart,
    LEFT,
    Line,
    RIGHT,
    UP,
    VGroup,
    Write,
)

from shared.components import make_axes, make_exact_floor_segments
from shared.style import (
    BLUE,
    GOLD,
    GRAY_AXIS,
    GRAY_DIM,
    GRAY_LIGHT,
    GREEN,
    MAROON,
    PURPLE,
    WHITE,
    YELLOW,
    code_text,
    mtex,
    serif,
)
from shared.transitions import local_match
from videos.floor.formulae import NORMAL_INPUT, ODE_INPUT, numeric_ode
from videos.floor.scenes import FloorScene


class S09OutroSummary(FloorScene):
    scene_id = "s09_outro_summary"

    def construct(self) -> None:
        # ------------------------------------------------------------------
        # Minimalist typographic comparison table (hairline rules, zero boxes)
        # ------------------------------------------------------------------
        title = serif(r"Eight Paths to $\lfloor x \rfloor$", font_size=38, color=WHITE).move_to([0, 3.28, 0])

        col_xs = [-6.12, -2.94, -1.80, 0.82, 4.06]
        headers = ["Method", "Mode", "Parameters", "Max. abs. error", "Input"]
        hdr_y = 2.52
        hdr_mobs = VGroup()
        for cx, h in zip(col_xs, headers):
            t = serif(r"\textbf{" + h + "}", font_size=22, color=GOLD)
            t.move_to([cx, hdr_y, 0], aligned_edge=LEFT)
            hdr_mobs.add(t)
        hdr_rule = Line([-6.25, 2.24, 0], [6.25, 2.24, 0], color=GRAY_AXIS, stroke_width=1.4)

        # See the sampling test: 10,001 equally spaced points per interval.
        # The ODE trajectory depends on the launch and the integration scheme.
        rows_data = [
            ("Fourier series", r"$y$", r"$N=60$", "0.016656", "60 terms", GRAY_LIGHT, False),
            ("Sigmoid sum", r"$y$", r"$M=100$", "0.006693", "1,051 chars", GRAY_LIGHT, False),
            (r"Finnley \#1 \& \#2", r"$y$", r"$M=500$", "0.006233 / 0.003101", r"8 / 5 copies of $x$", GRAY_LIGHT, False),
            (r"Continuous $\cot$", r"$y$", r"$\varepsilon=0.0007$", "0.000895", r"5 copies of $x$", BLUE, False),
            (r"$\tanh^2/\tan$", r"$y$", r"$M=500$", "0.000485", r"4 copies of $x$", GREEN, True),
            ("Lorentzian ODE", r"$y'$", r"$a=0.01$", "Launch-dependent", f"{len(ODE_INPUT)} chars", MAROON, True),
            ("Fixed point", r"$y$", r"$M=6$", r"$7.8\times 10^{-12}$", "1,281 chars", GRAY_LIGHT, False),
            ("Rademacher", r"$y$", r"$M=60,\;x+32$", "0.000084", "6 terms", PURPLE, False),
        ]
        sample_note = serif(
            r"Sampled on $[-25,25]$ at least $0.05$ away from every integer.",
            font_size=22, color=GRAY_LIGHT,
        ).move_to([0, -2.08, 0])

        row_groups = VGroup()
        start_y = 1.88
        dy = 0.48
        for idx, (meth, mode, params, error, size, accent, bold) in enumerate(rows_data):
            ry = start_y - idx * dy
            vals = [meth, mode, params, error, size]
            row = VGroup()
            for j, (cx, val) in enumerate(zip(col_xs, vals)):
                col = accent if (j == 0 or bold) else GRAY_LIGHT
                txt = serif(val, font_size=21, color=col)
                width = (col_xs + [6.48])[j+1] - cx - 0.15
                if txt.width > width:
                    txt.scale_to_fit_width(width)
                txt.move_to([cx, ry, 0], aligned_edge=LEFT)
                row.add(txt)
            if idx < len(rows_data) - 1:
                sep = Line([-6.25, ry - dy / 2, 0], [6.25, ry - dy / 2, 0], color=GRAY_DIM, stroke_width=0.5)
                sep.set_stroke(opacity=0.45)
                row.add(sep)
            row_groups.add(row)

        with self.cue("s09_01"):
            self.play(Write(title), FadeIn(hdr_mobs), Create(hdr_rule), run_time=1.0)
            self.sync_to_word(["eight", "8"], fallback=2.7, lead=0.42)
            self.play(LaggedStart(*[FadeIn(r, shift=UP * 0.08) for r in row_groups], lag_ratio=0.16),
                      FadeIn(sample_note), run_time=2.8)

        self.clear_stage(run_time=0.6)

        # ------------------------------------------------------------------
        # Both strings can be pasted directly into their respective modes.
        # ------------------------------------------------------------------
        champ_hdr = serif("Ready-to-Fire Champions", font_size=38).move_to([0, 3.22, 0])
        c1_lbl = serif(r"Normal mode ($y$) $\qquad M=500$", font_size=25, color=GREEN)
        c1_lbl.move_to([0, 2.49, 0])
        c1_eq = mtex(
            r"\lfloor x \rfloor \approx x - 0.5 + \frac{\pi\left(1 - \frac{2}{1 + e^{M\sin(\pi x)}}\right)^2}"
            r"{\tan(\pi x)\left(4 + \sqrt{34 + \left(\frac{2\pi}{\tan(\pi x)}\right)^2}\right)}",
            font_size=30,
        ).move_to([0, 1.49, 0])
        c1_code = code_text(NORMAL_INPUT, font_size=19, color=GREEN)
        if c1_code.width > 12.6:
            c1_code.scale_to_fit_width(12.6)
        c1_code.move_to([0, 0.46, 0])
        mid_rule = Line([-5.8, -0.02, 0], [5.8, -0.02, 0], color=GRAY_DIM, stroke_width=1.2)
        c2_lbl = serif(r"First-order mode ($y'$)", font_size=25, color=BLUE).move_to([0, -0.52, 0])
        symbolic, numeric = numeric_ode()
        for eq in (symbolic, numeric):
            eq.move_to([-2.54, -1.55, 0])
        c2_code = code_text(ODE_INPUT, font_size=21, color=BLUE).move_to([2.54, -1.55, 0])

        with self.cue("s09_02"):
            self.sync_to_word(["fire"], fallback=1.74, lead=0.66)
            self.play(Write(champ_hdr), run_time=1.2)
            self.sync_to_word(["normal"], fallback=7.40, lead=0.42)
            self.play(FadeIn(c1_lbl), Write(c1_eq), run_time=1.18)
            self.sync_to_word(["four", "4", "4x"], fallback=8.58, lead=0.37)
            self.play(FadeIn(c1_code), run_time=0.74)
            self.sync_to_word(["first"], fallback=10.66, lead=0.35)
            self.play(Create(mid_rule), FadeIn(c2_lbl), run_time=0.70)
            self.sync_to_word(["lorentzian", "laurentian"], min_t=10.5, fallback=11.97, lead=0.32)
            self.play(Write(symbolic), run_time=1.08)
            self.sync_to_word(["zero", "0"], min_t=13.0, fallback=13.69, lead=0.38)
            self.play(local_match(symbolic, numeric), run_time=1.05)
            self.play(FadeIn(c2_code), run_time=0.68)

        self.wait(2.5)
        self.clear_stage(run_time=0.6)

        # ------------------------------------------------------------------
        # Clean 3B1B Closing Card & Credits
        # ------------------------------------------------------------------
        bg_ax = make_axes((-6, 6, 1), (-3.5, 3.5, 1), x_length=12.6, y_length=6.0, equal_aspect=True, include_numbers=False)
        bg_ax.move_to([0, 0.73, 0])
        for sub in bg_ax.family_members_with_points():
            sub.set_stroke(opacity=0.09)
        bg_floor = make_exact_floor_segments(bg_ax, -5.5, 5.5, color=GOLD, dashed=False, stroke_width=2.6)
        for seg in bg_floor:
            seg.set_stroke(opacity=0.13)

        thanks = serif("Thanks for Watching", font_size=50, color=WHITE)
        bar = Line(LEFT * 2.6, RIGHT * 2.6, color=GOLD, stroke_width=2.0)
        credits = VGroup(
            serif(r"Exploration, Derivation \& Guide: Cmd-GZ", font_size=25, color=BLUE),
            serif(r"Key Floor Breakthroughs: Finnley (Graphwar Discord)", font_size=25, color=GOLD),
            serif(r"Arctangent Approximation: Inigo Quilez", font_size=25, color=GREEN),
            serif(r"Animated with Manim Community", font_size=21, color=GRAY_LIGHT),
        ).arrange(DOWN, buff=0.22)

        closing = VGroup(thanks, bar, credits).arrange(DOWN, buff=0.36).move_to([0, 0.60, 0])

        with self.cue("s09_03"):
            self.play(FadeIn(bg_ax), Create(bg_floor), run_time=1.0)
            self.play(Write(thanks), Create(bar), run_time=1.1)
            self.play(LaggedStart(*[FadeIn(c, shift=UP * 0.10) for c in credits], lag_ratio=0.16), run_time=1.2)

        # The project and the soundtrack have different licenses. Give both
        # full names and links their own reading time after the last subtitle.
        project = VGroup(
            serif(r"Video by Cmd-GZ $\;\cdot\;$ CC BY-NC-SA 4.0", font_size=32, color=BLUE),
            serif(r"Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International",
                  font_size=24),
            serif(r"\texttt{creativecommons.org/licenses/by-nc-sa/4.0/}",
                  font_size=21, color=GRAY_LIGHT),
            serif(r"Third-party material retains its own terms.", font_size=20, color=GRAY_LIGHT),
        ).arrange(DOWN, buff=0.19)
        music = VGroup(
            serif(r"Music by Scott Buckley $\;\cdot\;$ CC BY 4.0", font_size=32, color=GOLD),
            serif(r"Creative Commons Attribution 4.0 International", font_size=24),
            serif(r"\texttt{creativecommons.org/licenses/by/4.0/}",
                  font_size=21, color=GRAY_LIGHT),
            serif(r"\textit{Solstice} $\;\cdot\;$ \textit{Static} $\;\cdot\;$ \textit{Luminance}",
                  font_size=22),
            serif(r"\textit{Adrift Among Infinite Stars} $\;\cdot\;$ \textit{Snowfall}"
                  r" $\;\cdot\;$ \textit{A Kind of Hope}", font_size=22),
            serif(r"\texttt{www.scottbuckley.com.au}", font_size=21, color=GRAY_LIGHT),
        ).arrange(DOWN, buff=0.16)
        rule = Line(LEFT * 3.2, RIGHT * 3.2, color=GRAY_AXIS, stroke_width=1.4)
        license_card = VGroup(project, rule, music).arrange(DOWN, buff=0.39)
        # No captions on this card. Use the full frame.
        license_card.scale_to_fit_width(10.4).move_to([0, 0, 0])
        self.play(FadeOut(closing), FadeOut(bg_ax), FadeOut(bg_floor), run_time=0.70)
        self.play(FadeIn(project), Create(rule), FadeIn(music), run_time=0.85)
        self.wait(9.0)
        self.clear_stage(run_time=1.25)
