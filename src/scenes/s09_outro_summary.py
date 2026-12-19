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

from src.beats import CueScene
from src.components import make_axes, make_exact_floor_segments
from src.style import (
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


class S09OutroSummary(CueScene):
    scene_id = "s09_outro_summary"

    def construct(self) -> None:
        # ------------------------------------------------------------------
        # Minimalist typographic comparison table (hairline rules, zero boxes)
        # ------------------------------------------------------------------
        title = serif(r"Eight Paths to $\lfloor x \rfloor$", font_size=38, color=WHITE).move_to([0, 3.28, 0])

        col_xs = [-5.85, -2.50, -0.95, 1.55, 4.15]
        headers = ["Method", "Mode", "Precision", "Compactness", "Graphwar I"]
        hdr_y = 2.55
        hdr_mobs = VGroup()
        for cx, h in zip(col_xs, headers):
            t = serif(r"\textbf{" + h + "}", font_size=21, color=GOLD)
            t.move_to([cx, hdr_y, 0], aligned_edge=LEFT)
            hdr_mobs.add(t)
        hdr_rule = Line([-6.0, 2.24, 0], [6.0, 2.24, 0], color=GRAY_AXIS, stroke_width=1.4)

        rows_data = [
            ("Fourier Series", r"$y$", "Low (Gibbs)", r"Huge ($N=60+$)", "Stable", GRAY_LIGHT, False),
            ("Sigmoid Sum", r"$y$", "Arbitrary", "51 terms (1,000 ch)", "Stable", GRAY_LIGHT, False),
            (r"Finnley \#1 \& \#2", r"$y$", "0.02 / 0.0005", "Medium", "Stable", GRAY_LIGHT, False),
            (r"Continuous $\cot(\pi x)$", r"$y$", r"$\approx 0.0009$", r"5 $x$'s", r"Needs $\varepsilon$ tuning", BLUE, False),
            (r"Simplified $\tanh^2/\tan$", r"$y$", r"$\approx 0.000485$", r"4 $x$'s (best $y$)", "Rock-solid", GREEN, True),
            ("Dirac Delta ODE", r"$y', y''$", "Arbitrary", "18 ch (Lorentzian)", "Native RK4", MAROON, True),
            (r"Fixed-Point $u - \sin u$", r"$y$", r"Cubic / slow at $\mathbb{Z}$", r"$O(2^M)$ length", "Stable", GRAY_LIGHT, False),
            (r"Rademacher ($2^k$)", r"$y$", "Arbitrary", r"6 terms $[-32, 32)$", r"Clean with $2^k$", PURPLE, False),
        ]

        row_groups = VGroup()
        start_y = 1.88
        dy = 0.51
        for idx, (meth, mode, prec, comp, gw1, accent, bold) in enumerate(rows_data):
            ry = start_y - idx * dy
            vals = [meth, mode, prec, comp, gw1]
            row = VGroup()
            for j, (cx, val) in enumerate(zip(col_xs, vals)):
                col = accent if (j == 0 or bold) else GRAY_LIGHT
                txt = serif(val, font_size=21, color=col)
                txt.move_to([cx, ry, 0], aligned_edge=LEFT)
                row.add(txt)
            if idx < len(rows_data) - 1:
                sep = Line([-6.0, ry - dy / 2, 0], [6.0, ry - dy / 2, 0], color=GRAY_DIM, stroke_width=0.5)
                sep.set_stroke(opacity=0.45)
                row.add(sep)
            row_groups.add(row)

        with self.cue("s09_01"):
            self.play(Write(title), FadeIn(hdr_mobs), Create(hdr_rule), run_time=1.0)
            self.play(LaggedStart(*[FadeIn(r, shift=UP * 0.08) for r in row_groups], lag_ratio=0.10), run_time=2.2)

        self.clear_stage(run_time=0.6)

        # ------------------------------------------------------------------
        # Two Ready-to-Fire Champions on pure black
        # ------------------------------------------------------------------
        champ_hdr = serif("Ready-to-Fire Champions", font_size=38, color=WHITE).move_to([0, 3.22, 0])

        c1_lbl = serif(r"Normal Mode ($y$): 4 occurrences of $x$, zero $\varepsilon$ tuning", font_size=25, color=GREEN)
        c1_lbl.move_to([0, 2.22, 0])
        c1_eq = mtex(
            r"\lfloor x \rfloor \approx x - 0.5 + \frac{\pi\left(1 - \frac{2}{1 + e^{M\sin(\pi x)}}\right)^2}"
            r"{\tan(\pi x)\left(4 + \sqrt{34 + \left(\frac{2\pi}{\tan(\pi x)}\right)^2}\right)}",
            font_size=31, color=WHITE,
        ).move_to([0, 0.98, 0])

        mid_rule = Line([-5.2, -0.05, 0], [5.2, -0.05, 0], color=GRAY_DIM, stroke_width=1.2)

        c2_lbl = serif(r"ODE Mode ($y'$): just 18 characters", font_size=25, color=BLUE).move_to([0, -0.62, 0])
        c2_eq = mtex(r"y' = \frac{a}{\sin^2(\pi x) + a^2}", font_size=36, color=WHITE).move_to([-2.2, -1.62, 0])
        c2_code = code_text("a/(sin(pix)^2+a^2)", font_size=21, color=YELLOW).move_to([2.4, -1.62, 0])

        with self.cue("s09_02"):
            self.play(Write(champ_hdr), run_time=0.9)
            self.play(FadeIn(c1_lbl), Write(c1_eq), run_time=1.5)
            self.play(Create(mid_rule), FadeIn(c2_lbl), Write(c2_eq), FadeIn(c2_code), run_time=1.4)

        self.clear_stage(run_time=0.6)

        # ------------------------------------------------------------------
        # Clean 3B1B Closing Card & Credits
        # ------------------------------------------------------------------
        bg_ax = make_axes((-6, 6, 1), (-3.5, 3.5, 1), x_length=12.6, y_length=6.0, equal_aspect=True, include_numbers=False)
        bg_ax.move_to([0, 0.50, 0])
        for sub in bg_ax.family_members_with_points():
            sub.set_stroke(opacity=0.14)
        bg_floor = make_exact_floor_segments(bg_ax, -5.5, 5.5, color=GOLD, dashed=False, stroke_width=2.6)
        for seg in bg_floor:
            seg.set_stroke(opacity=0.22)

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

        self.clear_stage(run_time=1.0)
