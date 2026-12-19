"""Chapter 9: Grand Comparison Matrix, Best Picks, and Closing Credits."""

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
    RoundedRectangle,
    UP,
    VGroup,
    Write,
)

from src.beats import BeatScene
from src.components import (
    make_axes,
    make_exact_floor_segments,
    make_formula_box,
    make_top_badge,
)
from src.style import (
    AMBER_ACCENT,
    BG_COLOR,
    BORDER_SUBTLE,
    CORAL_BAD,
    CYAN_MAIN,
    EMERALD_GOOD,
    GOLD_EXACT,
    PINK_ACCENT,
    SURFACE_BG,
    SURFACE_ELEVATED,
    TEXT_MUTED,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
    VIOLET_ALT,
    mono_text,
    mtex,
    ui_text,
)


class S09OutroSummary(BeatScene):
    scene_id = "s09_outro_summary"

    def construct(self) -> None:
        # ------------------------------------------------------------------
        # Beat 1: Grand Comparison Table
        # ------------------------------------------------------------------
        self.start_beat("s09_b01")
        badge = make_top_badge("Chapter 9", "Grand Comparison")
        title = ui_text("Every Graphwar floor(x) Construction — Compared", font_size=30, color=TEXT_PRIMARY, weight="BOLD")
        title.move_to([0, 2.75, 0])

        col_xs = [-5.85, -2.55, -1.05, 1.55, 4.45]
        headers = ["Method", "Mode", "Precision", "Compactness", "Graphwar I"]

        header_bg = RoundedRectangle(
            corner_radius=0.08, width=12.4, height=0.46,
            fill_color=SURFACE_ELEVATED, fill_opacity=0.98, stroke_color=BORDER_SUBTLE, stroke_width=1.2,
        ).move_to([0, 2.02, 0])
        header_mobs = VGroup()
        for cx, h in zip(col_xs, headers):
            t = ui_text(h, font_size=17, color=AMBER_ACCENT, weight="BOLD")
            t.move_to([cx, 2.02, 0], aligned_edge=LEFT)
            header_mobs.add(t)

        rows_data = [
            ("Fourier Series", "y", "Low (Gibbs)", "Huge (N=60+)", "Stable", False, TEXT_MUTED),
            ("Sigmoid Sum", "y", "Arbitrary", "51 terms (~1k ch)", "Stable", False, TEXT_MUTED),
            ("Finnley #1 & #2", "y", "0.02 / 0.0005", "Medium", "Stable", False, TEXT_SECONDARY),
            ("Continuous cot(πx)", "y", "~0.0009 (ε=7e-4)", "5 x's", "Needs ε tuning", False, CYAN_MAIN),
            ("★ Simplified tanh²/tan", "y", "~0.000485", "4 x's (Best y)", "Rock-solid!", True, EMERALD_GOOD),
            ("Dirac Delta ODE", "y' / y''", "Arbitrary", "18 ch (Lorentz)", "Native RK4!", True, PINK_ACCENT),
            ("Fixed-Point u−sin u", "y", "Cubic / slow @ ℤ", "O(2^M) length", "Stable", False, TEXT_MUTED),
            ("Rademacher (2ᵏ)", "y", "Arbitrary", "6 terms [-32,32)", "Clean w/ 2ᵏ", False, VIOLET_ALT),
        ]

        row_groups = VGroup()
        start_y = 1.44
        dy = 0.56
        for idx, (meth, mode, prec, comp, gw1, highlight, accent) in enumerate(rows_data):
            ry = start_y - idx * dy
            bg = RoundedRectangle(
                corner_radius=0.07,
                width=12.4,
                height=0.48,
                fill_color="#14231F" if (highlight and accent == EMERALD_GOOD) else (
                    "#231624" if highlight else (SURFACE_BG if idx % 2 == 0 else "#131822")
                ),
                fill_opacity=0.96,
                stroke_color=accent if highlight else BORDER_SUBTLE,
                stroke_width=1.8 if highlight else 0.7,
            ).move_to([0, ry, 0])
            vals = [meth, mode, prec, comp, gw1]
            cells = VGroup(bg)
            for j, (cx, val) in enumerate(zip(col_xs, vals)):
                col = accent if (j == 0 or highlight) else TEXT_SECONDARY
                wt = "BOLD" if (highlight or j == 0) else "NORMAL"
                txt = ui_text(val, font_size=16, color=col, weight=wt)
                txt.move_to([cx, ry, 0], aligned_edge=LEFT)
                cells.add(txt)
            row_groups.add(cells)

        self.play(FadeIn(badge), FadeIn(title, shift=DOWN * 0.15), run_time=0.5)
        self.play(FadeIn(header_bg), FadeIn(header_mobs), run_time=0.4)
        self.play(LaggedStart(*[FadeIn(r, shift=UP * 0.12) for r in row_groups], lag_ratio=0.10), run_time=1.8)
        self.end_beat(default_wait=2.4)

        self.clear_stage(badge)

        # ------------------------------------------------------------------
        # Beat 2: Two Ultimate Winners (Normal Mode & ODE Mode)
        # ------------------------------------------------------------------
        self.start_beat("s09_b02")
        win_hdr = ui_text("Ready-to-Fire Champions", font_size=34, color=TEXT_PRIMARY, weight="BOLD")
        win_hdr.move_to([0, 2.55, 0])

        w1_box = make_formula_box(
            r"\lfloor x \rfloor \approx x - 0.5 + \frac{\pi\left(1-\frac{2}{1+e^{M\sin(\pi x)}}\right)^2}"
            r"{\tan(\pi x)\left(4 + \sqrt{34 + \left(\frac{2\pi}{\tan(\pi x)}\right)^2}\right)}",
            font_size=24, border_color=EMERALD_GOOD, max_width=11.6,
            label="Normal Mode (y) Champion — 4 x's, Zero ε Tuning", label_color=EMERALD_GOOD,
        ).move_to([0, 0.92, 0])

        w2_box = make_formula_box(
            r"y' = \frac{a}{\sin^2(\pi x) + a^2} \qquad \text{(Graphwar: }\texttt{a/(sin(pix)\^{}2+a\^{}2)}\text{)}",
            font_size=25, border_color=PINK_ACCENT, max_width=11.6,
            label="ODE Mode (y') Champion — Just 18 Characters!", label_color=PINK_ACCENT,
        ).move_to([0, -1.35, 0])

        self.play(FadeIn(win_hdr, shift=DOWN * 0.15), run_time=0.5)
        self.play(FadeIn(w1_box, shift=UP * 0.2), run_time=0.8)
        self.play(FadeIn(w2_box, shift=UP * 0.2), run_time=0.8)
        self.end_beat(default_wait=2.2)

        self.clear_stage()

        # ------------------------------------------------------------------
        # Beat 3: Closing Card & Credits
        # ------------------------------------------------------------------
        self.start_beat("s09_b03")
        bg_ax = make_axes((-6, 6, 1), (-4, 4, 1), x_length=13.4, y_length=6.6, include_numbers=False)
        bg_ax.move_to([0, 0.2, 0]).set_opacity(0.12)
        bg_floor = make_exact_floor_segments(
            bg_ax, -5.5, 5.5, color=GOLD_EXACT, dashed=False, stroke_width=2.8
        ).set_opacity(0.22)

        thanks = ui_text("Thanks for Watching!", font_size=50, color=TEXT_PRIMARY, weight="BOLD")
        bar = Line(LEFT * 2.6, RIGHT * 2.6, color=GOLD_EXACT, stroke_width=3.2)
        credits = VGroup(
            ui_text("Exploration, Derivation & Guide  —  Cmd-GZ", font_size=22, color=CYAN_MAIN),
            ui_text("Key Floor Breakthroughs  —  Finnley (Graphwar Discord)", font_size=22, color=AMBER_ACCENT),
            ui_text("Arctangent Approximation  —  Inigo Quilez", font_size=22, color=EMERALD_GOOD),
            ui_text("Animated with Manim Community", font_size=19, color=TEXT_MUTED),
        ).arrange(DOWN, buff=0.22)

        closing = VGroup(thanks, bar, credits).arrange(DOWN, buff=0.35).move_to([0, 0.3, 0])

        self.play(FadeIn(bg_ax), Create(bg_floor), run_time=0.8)
        self.play(Write(thanks), Create(bar), run_time=0.9)
        self.play(LaggedStart(*[FadeIn(c, shift=UP * 0.12) for c in credits], lag_ratio=0.15), run_time=1.0)
        self.end_beat(default_wait=2.5)
        self.play(FadeOut(VGroup(bg_ax, bg_floor, closing)), run_time=0.8)
