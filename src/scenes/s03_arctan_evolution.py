"""Chapter 3: The arctan(cot(pi x)) exact identity & 3 generations of arctan approximation."""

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
from src.math_utils import (
    arctan_iq,
    arctan_numerical_best,
    arctan_try1,
    arctan_try2,
    cot_exact,
    floor_from_arctan,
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


class S03ArctanEvolution(BeatScene):
    scene_id = "s03_arctan_evolution"

    def construct(self) -> None:
        # ------------------------------------------------------------------
        # Beat 1: Chapter opener
        # ------------------------------------------------------------------
        self.start_beat("s03_b01")
        opener = make_chapter_title_card(
            "Chapter 3",
            "The Arctangent Path",
            "An exact sawtooth identity — and three generations of arctan(x)",
            accent=VIOLET_ALT,
        )
        self.play(FadeIn(opener, shift=UP * 0.2), run_time=0.8)
        self.end_beat(default_wait=1.5)
        self.play(FadeOut(opener), run_time=0.5)

        badge = make_top_badge("Chapter 3", "The Exact Identity")
        self.play(FadeIn(badge), run_time=0.35)

        # ------------------------------------------------------------------
        # Beat 2: Build floor(x) = x - 1/2 + (1/pi)*arctan(cot(pi x))
        # ------------------------------------------------------------------
        self.start_beat("s03_b02")
        ax = make_axes((-2.4, 2.4, 1), (-2.6, 2.6, 1), x_length=6.4, y_length=4.8, font_size=18)
        ax.move_to([-2.9, 0.2, 0])
        grid = make_grid_lines(ax)
        ints = [-2, -1, 0, 1, 2]

        # Step 1: cot(pi x)
        cot_curve = plot_function_clean(
            ax, lambda x: cot_exact(np.pi * x), samples=1200,
            color=VIOLET_ALT, stroke_width=2.5, discontinuities=ints, disc_pad=0.015,
            y_bounds=(-2.6, 2.6),
        )
        step1_box = make_formula_box(
            r"y = \cot(\pi x) = \frac{1}{\tan(\pi x)}",
            font_size=26, border_color=VIOLET_ALT, max_width=5.4,
            label="Step 1: Periodic cotangent", label_color=VIOLET_ALT,
        ).move_to([3.55, 1.95, 0])

        self.play(FadeIn(grid), Create(ax), run_time=0.6)
        self.play(Create(cot_curve), FadeIn(step1_box, shift=LEFT * 0.2), run_time=0.9)
        self.wait(0.7)

        # Step 2: (1/pi) * arctan(cot(pi x)) -> crisp sawtooth!
        saw_curve = plot_function_clean(
            ax, lambda x: np.arctan(cot_exact(np.pi * x)) / np.pi, samples=1200,
            color=CYAN_MAIN, stroke_width=2.8, discontinuities=ints, disc_pad=0.008,
            y_bounds=(-2.6, 2.6),
        )
        step2_box = make_formula_box(
            r"\frac{1}{\pi}\arctan(\cot(\pi x)) = -x + \frac{1}{2} + k",
            font_size=24, border_color=CYAN_MAIN, max_width=5.6,
            label="Step 2: Fold into a sawtooth", label_color=CYAN_MAIN,
        ).move_to([3.55, 0.45, 0])

        self.play(Transform(cot_curve, saw_curve), FadeIn(step2_box, shift=LEFT * 0.2), run_time=1.0)
        self.wait(0.8)

        # Step 3: Add x - 1/2 -> exact floor(x)!
        diag_line = plot_function_clean(
            ax, lambda x: x - 0.5, samples=200, color=TEXT_MUTED, stroke_width=1.6
        ).set_opacity(0.55)
        exact_from_atan = plot_function_clean(
            ax, lambda x: floor_from_arctan(x, np.arctan), samples=1200,
            color=GOLD_EXACT, stroke_width=3.2, discontinuities=ints, disc_pad=0.008,
            y_bounds=(-2.6, 2.6),
        )
        step3_box = make_formula_box(
            r"\lfloor x \rfloor = x - \frac{1}{2} + \frac{1}{\pi}\arctan(\cot(\pi x)),\; x\notin\mathbb{Z}",
            font_size=23, border_color=GOLD_EXACT, max_width=5.8,
            label="Step 3: Exact Floor!", label_color=GOLD_EXACT,
        ).move_to([3.55, -1.05, 0])

        self.play(Create(diag_line), run_time=0.5)
        self.play(Transform(cot_curve, exact_from_atan), FadeIn(step3_box, shift=LEFT * 0.2), run_time=1.0)

        warn_txt = ui_text("Catch: arctan() is NOT available in Graphwar!", font_size=19, color=CORAL_BAD, weight="BOLD")
        warn_bg = RoundedRectangle(
            corner_radius=0.10, width=warn_txt.width + 0.4, height=0.48,
            fill_color="#231419", fill_opacity=0.96, stroke_color=CORAL_BAD, stroke_width=1.4,
        )
        warn_txt.move_to(warn_bg)
        warn_pill = VGroup(warn_bg, warn_txt).move_to([3.55, -2.25, 0])
        self.play(FadeIn(warn_pill, shift=UP * 0.15), run_time=0.5)
        self.end_beat(default_wait=1.8)

        self.clear_stage(badge)

        # ------------------------------------------------------------------
        # Beat 3-5: 3-Generation arctan(x) Approximation Race
        # ------------------------------------------------------------------
        self.start_beat("s03_b03")
        badge2 = make_top_badge("Chapter 3", "Approximating arctan(x)")
        self.play(Transform(badge, badge2), run_time=0.4)

        # Left: arctan(u) plot; Right: Magnified error f(u) - arctan(u)
        u_ax = make_axes((-6, 6, 2), (-1.8, 1.8, 1), x_length=5.8, y_length=3.6, font_size=17)
        u_ax.move_to([-3.2, -0.55, 0])
        u_grid = make_grid_lines(u_ax)
        u_title = ui_text("arctan(u)  vs  Approximation", font_size=19, color=TEXT_SECONDARY)
        u_title.next_to(u_ax, UP, buff=0.14)
        true_atan = plot_function_clean(u_ax, np.arctan, samples=800, color=GOLD_EXACT, stroke_width=2.4)

        e_ax = make_axes((-6, 6, 2), (-0.016, 0.016, 0.008), x_length=5.8, y_length=3.6, include_numbers=False)
        e_ax.move_to([3.2, -0.55, 0])
        e_grid = make_grid_lines(e_ax)
        e_title = ui_text("Magnified Error:  f(u) − arctan(u)", font_size=19, color=CORAL_BAD)
        e_title.next_to(e_ax, UP, buff=0.14)
        e_zero = Line(e_ax.c2p(-6, 0), e_ax.c2p(6, 0), color=AXIS_COLOR if False else TEXT_MUTED, stroke_width=1.0)
        e_top_lbl = mono_text("+0.016", font_size=14, color=TEXT_MUTED).next_to(e_ax.c2p(0, 0.016), RIGHT, buff=0.08)
        e_bot_lbl = mono_text("-0.016", font_size=14, color=TEXT_MUTED).next_to(e_ax.c2p(0, -0.016), RIGHT, buff=0.08)

        # Generation 1: Self-derived
        gen1_box = make_formula_box(
            r"\arctan(x) \approx \frac{\pi}{2}\frac{x}{\sqrt{1+x^2} + \frac{\pi}{2} - 1}",
            font_size=28, border_color=CYAN_MAIN, max_width=7.8,
            label="1st Try: arcsin identity + f'(0)=1", label_color=CYAN_MAIN,
        ).move_to([-1.6, 2.52, 0])
        stat_box_bg = RoundedRectangle(
            corner_radius=0.14, width=3.9, height=1.22,
            fill_color=SURFACE_ELEVATED, fill_opacity=0.96, stroke_color=CYAN_MAIN, stroke_width=1.6,
        ).move_to([4.35, 2.52, 0])
        stat_txt = VGroup(
            mono_text("arctan err: 0.0133", font_size=18, color=CORAL_BAD, weight="BOLD"),
            mono_text("floor  err: ~0.004", font_size=18, color=TEXT_SECONDARY),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.12).move_to(stat_box_bg)

        approx_curve = plot_function_clean(u_ax, arctan_try1, samples=800, color=CYAN_MAIN, stroke_width=2.8)
        err_curve = plot_function_clean(
            e_ax, lambda u: arctan_try1(u) - np.arctan(u), samples=900, color=CORAL_BAD, stroke_width=2.6
        )

        self.play(
            FadeIn(u_grid), Create(u_ax), FadeIn(u_title), Create(true_atan),
            FadeIn(e_grid), Create(e_ax), FadeIn(e_title), FadeIn(e_top_lbl), FadeIn(e_bot_lbl),
            run_time=0.8,
        )
        self.play(FadeIn(gen1_box, shift=DOWN * 0.15), FadeIn(stat_box_bg), FadeIn(stat_txt), run_time=0.6)
        self.play(Create(approx_curve), Create(err_curve), run_time=1.0)
        self.end_beat(default_wait=1.5)

        # Beat 4: Generation 2 — Finnley's analytical 3-constraint solve
        self.start_beat("s03_b04")
        gen2_box = make_formula_box(
            r"\arctan(x) \approx \frac{\pi}{2}\frac{x}{\sqrt{0.903 + x^2} + 0.620}",
            font_size=28, border_color=AMBER_ACCENT, max_width=7.8,
            label="2nd Try (Finnley): 3-constraint solve", label_color=AMBER_ACCENT,
        ).move_to([-1.6, 2.52, 0])
        stat2_txt = VGroup(
            mono_text("arctan err: 0.0021", font_size=18, color=AMBER_ACCENT, weight="BOLD"),
            mono_text("floor  err: ~0.0007", font_size=18, color=TEXT_SECONDARY),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.12).move_to(stat_box_bg)

        approx2 = plot_function_clean(u_ax, arctan_try2, samples=800, color=AMBER_ACCENT, stroke_width=2.8)
        err2 = plot_function_clean(
            e_ax, lambda u: arctan_try2(u) - np.arctan(u), samples=900, color=AMBER_ACCENT, stroke_width=2.6
        )

        self.play(
            Transform(gen1_box, gen2_box),
            stat_box_bg.animate.set_stroke(AMBER_ACCENT),
            Transform(stat_txt, stat2_txt),
            Transform(approx_curve, approx2),
            Transform(err_curve, err2),
            run_time=1.1,
        )
        self.end_beat(default_wait=1.6)

        # Beat 5: Generation 3 — Inigo Quilez
        self.start_beat("s03_b05")
        gen3_box = make_formula_box(
            r"\arctan(x) \approx \frac{\pi^2 x}{4 + \sqrt{34 + (2\pi x)^2}}",
            font_size=29, border_color=EMERALD_GOOD, max_width=7.8,
            label="3rd Try: Inigo Quilez (4 & 34)", label_color=EMERALD_GOOD,
        ).move_to([-1.6, 2.52, 0])
        stat3_txt = VGroup(
            mono_text("arctan err: 0.001525", font_size=18, color=EMERALD_GOOD, weight="BOLD"),
            mono_text("floor  err: ~0.000485", font_size=18, color=TEXT_SECONDARY),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.12).move_to(stat_box_bg)

        approx3 = plot_function_clean(u_ax, arctan_iq, samples=800, color=EMERALD_GOOD, stroke_width=2.8)
        err3 = plot_function_clean(
            e_ax, lambda u: arctan_iq(u) - np.arctan(u), samples=900, color=EMERALD_GOOD, stroke_width=2.6
        )

        self.play(
            Transform(gen1_box, gen3_box),
            stat_box_bg.animate.set_stroke(EMERALD_GOOD),
            Transform(stat_txt, stat3_txt),
            Transform(approx_curve, approx3),
            Transform(err_curve, err3),
            run_time=1.1,
        )
        self.end_beat(default_wait=1.4)

        # Beat 6: Easter egg — Numerical search (from arctrig.md) + Discord reaction + Final IQ Floor
        self.start_beat("s03_b06")
        err_num = plot_function_clean(
            e_ax, lambda u: arctan_numerical_best(u) - np.arctan(u), samples=900, color=PINK_ACCENT, stroke_width=2.4
        )
        bonus_tag = RoundedRectangle(
            corner_radius=0.10, width=5.6, height=0.58,
            fill_color=SURFACE_ELEVATED, fill_opacity=0.96, stroke_color=PINK_ACCENT, stroke_width=1.4,
        ).move_to([3.2, -2.55, 0])
        bonus_txt = ui_text(
            "Easter egg: numerical minimax hits 0.000431!",
            font_size=15, color=PINK_ACCENT, weight="BOLD",
        ).move_to(bonus_tag)
        self.play(Create(err_num), FadeIn(bonus_tag), FadeIn(bonus_txt), run_time=0.8)
        self.end_beat(default_wait=1.4)

        self.clear_stage(badge)

        # Beat 7: Discord IQ discovery card + Resulting IQ floor expression
        self.start_beat("s03_b07")
        iq_card = make_media_card(
            "discord_iq_arctan.png",
            "Discovering Inigo Quilez's formula on Discord",
            source_tag="Graphwar Discord · Aug 11, 2026",
            tag_color=EMERALD_GOOD,
            max_width=6.2,
            max_height=4.5,
        ).move_to([-3.2, 0.2, 0])

        final_iq_floor = make_formula_box(
            r"\lfloor x \rfloor \approx x - \frac{1}{2} + \frac{\pi\cot(\pi x)}{4 + \sqrt{34 + (2\pi\cot(\pi x))^2}}",
            font_size=26, border_color=EMERALD_GOOD, max_width=6.0,
            label="Subquestion 1 Solved!", label_color=EMERALD_GOOD,
        ).move_to([3.25, 0.95, 0])

        check_list = VGroup(
            ui_text("✓ Only allowed operators (cot = 1/tan)", font_size=19, color=EMERALD_GOOD),
            ui_text("✓ Max error ~0.000485 away from ℤ", font_size=19, color=EMERALD_GOOD),
            ui_text("✓ Clean memorable constants (4, 34)", font_size=19, color=TEXT_SECONDARY),
            ui_text("✗ Still blows up in Graphwar I!", font_size=19, color=CORAL_BAD, weight="BOLD"),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.18).move_to([3.25, -0.95, 0])

        self.play(FadeIn(iq_card, scale=0.95), run_time=0.7)
        self.play(FadeIn(final_iq_floor, shift=LEFT * 0.2), run_time=0.7)
        self.play(FadeIn(check_list, shift=UP * 0.15), run_time=0.7)
        self.end_beat(default_wait=2.0)

        self.clear_stage()
