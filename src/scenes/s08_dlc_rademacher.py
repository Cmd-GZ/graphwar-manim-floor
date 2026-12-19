"""Chapter 8 (DLC 3): Rademacher Binary Series & the 2^k Spike-Cancellation Mechanism."""

from __future__ import annotations

import numpy as np
from manim import (
    Create,
    DOWN,
    FadeIn,
    FadeOut,
    FadeTransform,
    LEFT,
    RIGHT,
    RoundedRectangle,
    Transform,
    UP,
    VGroup,
)

from src.beats import BeatScene
from src.components import (
    make_axes,
    make_chapter_title_card,
    make_exact_floor_segments,
    make_formula_box,
    make_grid_lines,
    make_media_card,
    make_top_badge,
    plot_function_clean,
)
from src.math_utils import rademacher_floor, rademacher_term
from src.style import (
    AMBER_ACCENT,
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


class S08DlcRademacher(BeatScene):
    scene_id = "s08_dlc_rademacher"

    def construct(self) -> None:
        # ------------------------------------------------------------------
        # Beat 1: Chapter opener
        # ------------------------------------------------------------------
        self.start_beat("s08_b01")
        opener = make_chapter_title_card(
            "Chapter 8  ·  DLC 3",
            "Rademacher Binary Series",
            "Constructing floor(x) bit by bit — and canceling giant spikes with 2ᵏ",
            accent=VIOLET_ALT,
        )
        self.play(FadeIn(opener, shift=UP * 0.2), run_time=0.8)
        self.end_beat(default_wait=1.5)
        self.play(FadeOut(opener), run_time=0.5)

        badge = make_top_badge("Chapter 8 · DLC 3", "Binary Bit Waves")
        self.play(FadeIn(badge), run_time=0.35)

        # ------------------------------------------------------------------
        # Beat 2: Building floor(x) on [0, 8) by stacking t_0 + t_1 + t_2!
        # ------------------------------------------------------------------
        self.start_beat("s08_b02")
        rad_eq = make_formula_box(
            r"t_k(x) = \frac{2^k}{1 + e^{M\cdot 2^k \sin(\pi x / 2^k)}},"
            r"\qquad \lfloor x \rfloor \approx -32 + \sum_{k=0}^{5} t_k(x+32),\; x\in[-32,32)",
            font_size=22, border_color=VIOLET_ALT, max_width=12.0, buff_y=0.18,
            label="Smooth Binary Bits (Only 6 Terms Cover All of Graphwar!)", label_color=VIOLET_ALT,
        ).move_to([0, 2.66, 0])

        # Left: 3 stacked bit tracks t_0 (bit 1), t_1 (bit 2), t_2 (bit 4)
        track_specs = [
            (0, 1.35, CYAN_MAIN, "t₀(x)  [bit 2⁰ = 1]"),
            (1, 2.5, VIOLET_ALT, "t₁(x)  [bit 2¹ = 2]"),
            (2, 4.8, AMBER_ACCENT, "t₂(x)  [bit 2² = 4]"),
        ]
        track_groups = VGroup()
        track_curves = []
        y_centers = [0.78, -0.64, -2.06]
        for (k, ymax, col, lbl), yc in zip(track_specs, y_centers):
            ax_k = make_axes((0, 7.9, 1), (0, ymax, ymax), x_length=5.2, y_length=0.98, include_numbers=False)
            ax_k.move_to([-3.4, yc, 0])
            t_lbl = mono_text(lbl, font_size=15, color=col, weight="BOLD").next_to(ax_k, UP, buff=0.05)
            c_k = plot_function_clean(
                ax_k, lambda x, kk=k: rademacher_term(x, k=kk, M=45.0, scaled=True),
                x_min=0.0, x_max=7.9, samples=900, color=col, stroke_width=2.4,
            )
            track_groups.add(VGroup(ax_k, t_lbl))
            track_curves.append(c_k)

        # Right: Cumulative sum on [0, 8)
        sum_ax = make_axes((0, 7.9, 1), (-0.5, 7.8, 2), x_length=5.8, y_length=3.55, font_size=16)
        sum_ax.move_to([3.3, -0.68, 0])
        sum_grid = make_grid_lines(sum_ax)
        sum_exact = make_exact_floor_segments(sum_ax, 0.0, 7.9, color=GOLD_EXACT, dashed=True, stroke_width=2.0)
        sum_lbl = mono_text("Sum = t₀(x)", font_size=19, color=CYAN_MAIN, weight="BOLD")
        sum_lbl.next_to(sum_ax, UP, buff=0.10)

        self.play(FadeIn(rad_eq, shift=DOWN * 0.15), run_time=0.6)
        self.play(FadeIn(track_groups), FadeIn(sum_grid), Create(sum_ax), Create(sum_exact), run_time=0.8)

        # Reveal bits one by one and watch cumulative staircase snap into place!
        c_sum = plot_function_clean(
            sum_ax, lambda x: rademacher_term(x, 0, M=45.0, scaled=True),
            x_min=0.0, x_max=7.9, samples=1000, color=CYAN_MAIN, stroke_width=2.8,
        )
        self.play(Create(track_curves[0]), Create(c_sum), FadeIn(sum_lbl), run_time=0.8)
        self.wait(0.45)

        c_sum_01 = plot_function_clean(
            sum_ax,
            lambda x: rademacher_term(x, 0, M=45.0, scaled=True) + rademacher_term(x, 1, M=45.0, scaled=True),
            x_min=0.0, x_max=7.9, samples=1000, color=VIOLET_ALT, stroke_width=2.8,
        )
        lbl_01 = mono_text("Sum = t₀(x) + t₁(x)", font_size=19, color=VIOLET_ALT, weight="BOLD").next_to(sum_ax, UP, buff=0.10)
        self.play(Create(track_curves[1]), Transform(c_sum, c_sum_01), FadeTransform(sum_lbl, lbl_01), run_time=0.85)
        sum_lbl = lbl_01
        self.wait(0.45)

        c_sum_012 = plot_function_clean(
            sum_ax,
            lambda x: (
                rademacher_term(x, 0, M=45.0, scaled=True)
                + rademacher_term(x, 1, M=45.0, scaled=True)
                + rademacher_term(x, 2, M=45.0, scaled=True)
            ),
            x_min=0.0, x_max=7.9, samples=1100, color=EMERALD_GOOD, stroke_width=3.0,
        )
        lbl_012 = mono_text("Sum = t₀ + t₁ + t₂  ≈  ⌊x⌋ !", font_size=19, color=EMERALD_GOOD, weight="BOLD").next_to(sum_ax, UP, buff=0.10)
        self.play(Create(track_curves[2]), Transform(c_sum, c_sum_012), FadeTransform(sum_lbl, lbl_012), run_time=0.9)
        self.end_beat(default_wait=1.8)

        self.clear_stage(badge)

        # ------------------------------------------------------------------
        # Beat 3: The Climax Detail — Constant M (Spikes!) vs Scaled M*2^k!
        # ------------------------------------------------------------------
        self.start_beat("s08_b03")
        badge2 = make_top_badge("Chapter 8 · DLC 3", "Why the 2ᵏ Factor Matters")
        self.play(Transform(badge, badge2), run_time=0.4)

        # Left: Naive unscaled exponent (M) -> giant needle spike at x = 0!
        sp_ax = make_axes((-4.5, 4.5, 2), (-7.5, 6.5, 2), x_length=5.6, y_length=3.15, font_size=15)
        sp_ax.move_to([-3.25, -0.35, 0])
        sp_grid = make_grid_lines(sp_ax)
        sp_exact = make_exact_floor_segments(sp_ax, -4.5, 4.5, color=GOLD_EXACT, dashed=True, stroke_width=1.7)
        sp_curve = plot_function_clean(
            sp_ax, lambda x: rademacher_floor(x, n=5, M=60.0, scaled=False, shift=32.0),
            samples=2200, color=CORAL_BAD, stroke_width=2.6, y_bounds=(-7.5, 6.5),
        )
        sp_box = make_formula_box(
            r"t_k(x) = \frac{2^k}{1 + e^{M\sin(\pi x / 2^k)}}",
            font_size=23, border_color=CORAL_BAD, max_width=5.7, buff_y=0.18,
            label="Without 2ᵏ: Giant Spikes at 2ᵏℤ!", label_color=CORAL_BAD,
        ).move_to([-3.25, 2.42, 0])

        # Right: Scaled exponent (M * 2^k) -> invariant transition width -> ZERO spikes!
        cl_ax = make_axes((-4.5, 4.5, 2), (-7.5, 6.5, 2), x_length=5.6, y_length=3.15, font_size=15)
        cl_ax.move_to([3.25, -0.35, 0])
        cl_grid = make_grid_lines(cl_ax)
        cl_exact = make_exact_floor_segments(cl_ax, -4.5, 4.5, color=GOLD_EXACT, dashed=True, stroke_width=1.7)
        cl_curve = plot_function_clean(
            cl_ax, lambda x: rademacher_floor(x, n=5, M=60.0, scaled=True, shift=32.0),
            samples=2200, color=EMERALD_GOOD, stroke_width=2.8, y_bounds=(-7.5, 6.5),
        )
        cl_box = make_formula_box(
            r"t_k(x) = \frac{2^k}{1 + e^{M\cdot 2^k \sin(\pi x / 2^k)}}",
            font_size=23, border_color=EMERALD_GOOD, max_width=5.7, buff_y=0.18,
            label="With 2ᵏ: Matching Widths Cancel Cleanly!", label_color=EMERALD_GOOD,
        ).move_to([3.25, 2.42, 0])

        ratio_bg = RoundedRectangle(
            corner_radius=0.10, width=10.6, height=0.58,
            fill_color=SURFACE_ELEVATED, fill_opacity=0.96, stroke_color=EMERALD_GOOD, stroke_width=1.5,
        ).move_to([0, -2.55, 0])
        ratio_tex = mtex(
            r"t_k'(m) = \frac{2^k \pi M}{4} \;\Longrightarrow\; \text{width} = L\cdot\frac{\text{height}}{\text{speed}} = L\cdot\frac{2^k}{2^k} = L",
            font_size=22, color=EMERALD_GOOD,
        ).move_to(ratio_bg)

        self.play(FadeIn(sp_box, shift=DOWN * 0.15), FadeIn(sp_grid), Create(sp_ax), Create(sp_exact), run_time=0.7)
        self.play(Create(sp_curve), run_time=1.0)
        self.wait(0.6)
        self.play(FadeIn(cl_box, shift=DOWN * 0.15), FadeIn(cl_grid), Create(cl_ax), Create(cl_exact), run_time=0.7)
        self.play(Create(cl_curve), FadeIn(ratio_bg), FadeIn(ratio_tex), run_time=1.0)
        self.end_beat(default_wait=2.0)

        self.clear_stage(badge)

        # ------------------------------------------------------------------
        # Beat 4: Real Graphwar I & II Proof — Spikes vs Clean!
        # ------------------------------------------------------------------
        self.start_beat("s08_b04")
        c_spike = make_media_card(
            "gw1_rademacher_spikes.png",
            "Before 2ᵏ: unignorable spikes!",
            source_tag="GW I · Unscaled",
            tag_color=CORAL_BAD,
            max_width=4.05,
            max_height=3.6,
        ).move_to([-4.35, 0.25, 0])

        c_gw1 = make_media_card(
            "gw1_rademacher_clean.png",
            "With 2ᵏ: clean in Graphwar I",
            source_tag="GW I · Scaled",
            tag_color=EMERALD_GOOD,
            max_width=4.05,
            max_height=3.6,
        ).move_to([0.0, 0.25, 0])

        c_gw2 = make_media_card(
            "gw2_rademacher_clean.png",
            "With 2ᵏ: clean in Graphwar II",
            source_tag="GW II · Scaled",
            tag_color=CYAN_MAIN,
            max_width=4.15,
            max_height=3.6,
        ).move_to([4.35, 0.25, 0])

        self.play(FadeIn(c_spike, shift=UP * 0.2), run_time=0.6)
        self.play(FadeIn(c_gw1, shift=UP * 0.2), FadeIn(c_gw2, shift=UP * 0.2), run_time=0.75)
        self.end_beat(default_wait=2.2)

        self.clear_stage()
