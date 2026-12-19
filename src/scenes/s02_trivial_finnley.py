"""Chapter 2: Trivial solutions (Fourier + Sigmoid sum) & Finnley's Discord answers."""

from __future__ import annotations

import numpy as np
from manim import (
    Create,
    DashedVMobject,
    DOWN,
    FadeIn,
    FadeOut,
    Group,
    LaggedStart,
    LEFT,
    Line,
    Rectangle,
    RIGHT,
    RoundedRectangle,
    Transform,
    UP,
    VGroup,
    Write,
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
from src.math_utils import finnley_1, finnley_2, floor_fourier, floor_sigmoid_sum
from src.style import (
    AMBER_ACCENT,
    BORDER_SUBTLE,
    CORAL_BAD,
    CYAN_MAIN,
    EMERALD_GOOD,
    GOLD_EXACT,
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


class S02TrivialAndFinnley(BeatScene):
    scene_id = "s02_trivial_finnley"

    def construct(self) -> None:
        # ------------------------------------------------------------------
        # Beat 1: Chapter opener
        # ------------------------------------------------------------------
        self.start_beat("s02_b01")
        opener = make_chapter_title_card(
            "Chapter 2",
            "Trivial Solutions & Community Rescue",
            "Fourier series, sigmoid sums, and Finnley's Discord breakthroughs",
            accent=CYAN_MAIN,
        )
        self.play(FadeIn(opener, shift=UP * 0.2), run_time=0.8)
        self.end_beat(default_wait=1.5)
        self.play(FadeOut(opener), run_time=0.5)

        badge = make_top_badge("Chapter 2", "Trivial Solutions")
        self.play(FadeIn(badge), run_time=0.35)

        # ------------------------------------------------------------------
        # Beat 2: Fourier Series Approximation + Gibbs Phenomenon
        # ------------------------------------------------------------------
        self.start_beat("s02_b02")
        fourier_box = make_formula_box(
            r"\lfloor x \rfloor \approx x - \frac{1}{2} + \frac{1}{\pi}\sum_{n=1}^{N}\frac{\sin(2n\pi x)}{n}",
            font_size=30,
            border_color=CYAN_MAIN,
            label="Attempt 1: Fourier Series",
            label_color=CYAN_MAIN,
        )
        fourier_box.move_to([0, 2.66, 0])

        ax = make_axes((-2.5, 2.5, 1), (-3.0, 2.8, 1), x_length=6.3, y_length=4.15, font_size=18)
        ax.move_to([-3.0, -0.42, 0])
        grid = make_grid_lines(ax)
        exact = make_exact_floor_segments(ax, -2.5, 2.5, color=GOLD_EXACT, dashed=True, stroke_width=2.0)

        # Zoomed Gibbs inset on the right around x=1
        z_ax = make_axes((0.6, 1.4, 0.2), (-0.35, 1.35, 0.5), x_length=4.7, y_length=3.05, include_numbers=False)
        z_bg = RoundedRectangle(
            corner_radius=0.14,
            width=5.35,
            height=3.85,
            fill_color=SURFACE_BG,
            fill_opacity=0.95,
            stroke_color=CORAL_BAD,
            stroke_width=1.5,
        ).move_to([3.65, -0.35, 0])
        z_title = ui_text("Zoom near x = 1  (Gibbs Overshoot)", font_size=18, color=CORAL_BAD, weight="BOLD")
        z_title.next_to(z_bg.get_top(), DOWN, buff=0.14)
        z_ax.next_to(z_title, DOWN, buff=0.12)
        z_exact = make_exact_floor_segments(z_ax, 0.6, 1.4, color=GOLD_EXACT, dashed=True, stroke_width=2.0)

        zoom_box = DashedVMobject(Rectangle(width=1.05, height=1.35, color=CORAL_BAD, stroke_width=1.8), num_dashes=16)
        zoom_box.move_to(ax.c2p(1.0, 0.5))

        n_badge_bg = RoundedRectangle(
            corner_radius=0.10, width=1.65, height=0.46,
            fill_color=SURFACE_ELEVATED, fill_opacity=0.95, stroke_color=CYAN_MAIN, stroke_width=1.4,
        ).move_to(ax.c2p(-1.6, 2.1))
        n_txt = mono_text("N = 1", font_size=21, color=CYAN_MAIN, weight="BOLD").move_to(n_badge_bg)

        curve_main = plot_function_clean(ax, lambda x: floor_fourier(x, 1), samples=900, color=CYAN_MAIN, stroke_width=2.6)
        curve_zoom = plot_function_clean(z_ax, lambda x: floor_fourier(x, 1), samples=600, color=CYAN_MAIN, stroke_width=2.6)

        self.play(FadeIn(fourier_box, shift=DOWN * 0.15), run_time=0.6)
        self.play(FadeIn(grid), Create(ax), Create(exact), FadeIn(n_badge_bg), FadeIn(n_txt), run_time=0.7)
        self.play(Create(curve_main), run_time=0.7)
        self.play(Create(zoom_box), FadeIn(z_bg), FadeIn(z_title), Create(z_ax), Create(z_exact), Create(curve_zoom), run_time=0.7)

        for N in (3, 10, 25, 60):
            new_main = plot_function_clean(ax, lambda x, n=N: floor_fourier(x, n), samples=1200, color=CYAN_MAIN, stroke_width=2.5)
            new_zoom = plot_function_clean(z_ax, lambda x, n=N: floor_fourier(x, n), samples=800, color=CYAN_MAIN, stroke_width=2.5)
            new_n_txt = mono_text(f"N = {N}", font_size=21, color=CYAN_MAIN, weight="BOLD").move_to(n_badge_bg)
            self.play(
                Transform(curve_main, new_main),
                Transform(curve_zoom, new_zoom),
                Transform(n_txt, new_n_txt),
                run_time=0.75,
            )
            self.wait(0.25)

        self.end_beat(default_wait=0.6)

        # Beat 3: Call out Gibbs overshoot & slow convergence
        self.start_beat("s02_b03")
        gibbs_note = ui_text(
            "Even at N = 60: ~0.02 error & permanent ~9% overshoot",
            font_size=17,
            color=CORAL_BAD,
        )
        gibbs_note.next_to(z_bg, DOWN, buff=0.12)
        overshoot_line = Line(z_ax.c2p(1.0, 1.0), z_ax.c2p(1.0, 1.09), color=CORAL_BAD, stroke_width=4.0)
        self.play(Create(overshoot_line), FadeIn(gibbs_note, shift=UP * 0.1), run_time=0.6)
        self.end_beat(default_wait=1.6)

        self.clear_stage(badge)

        # ------------------------------------------------------------------
        # Beat 4: Attempt 2 — Sum of Sigmoid Steps
        # ------------------------------------------------------------------
        self.start_beat("s02_b04")
        sig_box = make_formula_box(
            r"\lfloor x \rfloor \approx -26 + \sum_{n=-25}^{25} \frac{1}{1 + e^{-M(x-n)}}",
            font_size=30,
            border_color=VIOLET_ALT,
            label="Attempt 2: Sigmoid Staircase Sum",
            label_color=VIOLET_ALT,
        )
        sig_box.move_to([0, 2.55, 0])

        s_ax = make_axes((-3.2, 3.2, 1), (-3.2, 3.2, 1), x_length=7.0, y_length=4.0, font_size=18)
        s_ax.move_to([-2.4, 0.0, 0])
        s_grid = make_grid_lines(s_ax)
        s_exact = make_exact_floor_segments(s_ax, -3.0, 3.0, color=GOLD_EXACT, dashed=True, stroke_width=2.0)

        # Show individual steps faintly then their crisp sum
        indiv_steps = VGroup()
        for k in range(-2, 3):
            step_k = plot_function_clean(
                s_ax,
                lambda x, kk=k: 1.0 / (1.0 + np.exp(-np.clip(35.0 * (x - kk), -400, 400))) + (kk - 1),
                x_min=k - 0.6,
                x_max=k + 0.6,
                samples=150,
                color=VIOLET_ALT,
                stroke_width=1.6,
            ).set_opacity(0.45)
            indiv_steps.add(step_k)

        sig_sum_curve = plot_function_clean(
            s_ax, lambda x: floor_sigmoid_sum(x, M=45.0, n_min=-4, n_max=4), samples=1200, color=EMERALD_GOOD, stroke_width=3.0
        )

        # Pros/Cons card on the right
        verdict = VGroup(
            ui_text("Sigmoid Sum Verdict", font_size=22, color=TEXT_PRIMARY, weight="BOLD"),
            ui_text("✓ High precision (large M)", font_size=19, color=EMERALD_GOOD),
            ui_text("✓ Smooth — survives Graphwar", font_size=19, color=EMERALD_GOOD),
            ui_text("✗ Needs 51 terms for [-25, 25)", font_size=19, color=CORAL_BAD),
            ui_text("✗ Over 1,000 characters long!", font_size=19, color=CORAL_BAD),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.18)
        v_card = RoundedRectangle(
            corner_radius=0.16, width=4.6, height=verdict.height + 0.48,
            fill_color=SURFACE_BG, fill_opacity=0.95, stroke_color=BORDER_SUBTLE, stroke_width=1.6,
        )
        verdict.move_to(v_card)
        v_grp = VGroup(v_card, verdict).move_to([3.8, 0.25, 0])

        # Visual "absurdly long expression" ribbon
        long_str = "-26 + 1/(1+e^(-99(x+25))) + 1/(1+e^(-99(x+24))) + 1/(1+e^(-99(x+23))) + ... + 1/(1+e^(-99(x-25)))"
        ribbon_txt = mono_text(long_str, font_size=15, color=CORAL_BAD)
        if ribbon_txt.width > 12.2:
            ribbon_txt.scale_to_fit_width(12.2)
        ribbon_bg = RoundedRectangle(
            corner_radius=0.10, width=ribbon_txt.width + 0.4, height=0.52,
            fill_color="#231419", fill_opacity=0.95, stroke_color=CORAL_BAD, stroke_width=1.3,
        )
        ribbon_txt.move_to(ribbon_bg)
        ribbon = VGroup(ribbon_bg, ribbon_txt).move_to([0, -2.42, 0])

        self.play(FadeIn(sig_box, shift=DOWN * 0.15), run_time=0.5)
        self.play(FadeIn(s_grid), Create(s_ax), Create(s_exact), run_time=0.6)
        self.play(LaggedStart(*[Create(st) for st in indiv_steps], lag_ratio=0.12), run_time=0.8)
        self.play(Create(sig_sum_curve), FadeIn(v_grp, shift=LEFT * 0.2), run_time=0.9)
        self.play(FadeIn(ribbon, shift=UP * 0.15), run_time=0.6)
        self.end_beat(default_wait=1.8)

        self.clear_stage(badge)

        # ------------------------------------------------------------------
        # Beat 5: Asking Graphwar Discord -> Finnley's 2 Answers
        # ------------------------------------------------------------------
        self.start_beat("s02_b05")
        badge2 = make_top_badge("Chapter 2", "Finnley's Answers")
        self.play(Transform(badge, badge2), run_time=0.4)

        discord_card = make_media_card(
            "discord_finnley_answers.png",
            "Asking the official Graphwar Discord — Finnley replied within hours",
            source_tag="Graphwar Discord · Aug 3, 2026",
            tag_color=AMBER_ACCENT,
            max_width=10.8,
            max_height=4.4,
        )
        discord_card.move_to([0, 0.25, 0])
        self.play(FadeIn(discord_card, scale=0.95), run_time=0.8)
        self.end_beat(default_wait=2.0)

        self.play(FadeOut(discord_card), run_time=0.5)

        # ------------------------------------------------------------------
        # Beat 6: Plotting Finnley's 1st & 2nd Answers
        # ------------------------------------------------------------------
        self.start_beat("s02_b06")
        f1_box = make_formula_box(
            r"\lfloor x \rfloor \approx x - \left(\frac{\sin^2(\frac{\pi x}{2})}{1+e^{-500\sin(\pi x)}}"
            r" + \frac{\sin^2(\frac{\pi(x-1)}{2})}{1+e^{500\sin(\pi x)}}"
            r" + 0.1\sin(2\pi x)\!\left(1+0.077\sin\frac{3\pi x}{\sin(\pi x)}\right)\right)",
            font_size=22,
            max_width=12.4,
            border_color=AMBER_ACCENT,
            label="Finnley #1  (err ~ 0.02, dist > 0.05)",
            label_color=AMBER_ACCENT,
        )
        f1_box.move_to([0, 2.48, 0])

        f_ax = make_axes((-2.5, 2.5, 1), (-3.0, 2.8, 1), x_length=8.8, y_length=4.1, font_size=18)
        f_ax.move_to([0, -0.45, 0])
        f_grid = make_grid_lines(f_ax)
        f_exact = make_exact_floor_segments(f_ax, -2.5, 2.5, color=GOLD_EXACT, dashed=True, stroke_width=2.0)
        f1_curve = plot_function_clean(f_ax, finnley_1, samples=1400, color=AMBER_ACCENT, stroke_width=2.8)

        self.play(FadeIn(f1_box, shift=DOWN * 0.15), FadeIn(f_grid), Create(f_ax), Create(f_exact), run_time=0.8)
        self.play(Create(f1_curve), run_time=1.0)
        self.end_beat(default_wait=1.2)

        # Morph to Finnley #2
        self.start_beat("s02_b07")
        f2_box = make_formula_box(
            r"\lfloor x \rfloor \approx x - \frac{1}{2}"
            r" + \frac{2 - \frac{4}{1+e^{-1.9\tan(\frac{\pi(x-1/2)}{2})}}}{3 + e^{-500\cos(\pi(x-1/2))}}"
            r" + \frac{2 - \frac{4}{1+e^{-1.9\tan(\frac{\pi(x-3/2)}{2})}}}{3 + e^{500\cos(\pi(x-1/2))}}",
            font_size=23,
            max_width=12.4,
            border_color=EMERALD_GOOD,
            label="Finnley #2  (err ~ 0.0005, dist > 0.2)",
            label_color=EMERALD_GOOD,
        )
        f2_box.move_to([0, 2.48, 0])
        f2_curve = plot_function_clean(
            f_ax, finnley_2, samples=1400, color=EMERALD_GOOD, stroke_width=2.8,
            discontinuities=[-1.5, -0.5, 0.5, 1.5], disc_pad=0.002,
        )

        self.play(Transform(f1_box, f2_box), Transform(f1_curve, f2_curve), run_time=1.0)
        self.end_beat(default_wait=1.8)

        self.clear_stage()
