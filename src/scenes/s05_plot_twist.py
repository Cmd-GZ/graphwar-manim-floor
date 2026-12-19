"""Chapter 5: 'The End?' — The arcsin plot twist & algebraic collapse to 4 occurrences of x."""

from __future__ import annotations

import numpy as np
from manim import (
    Create,
    DOWN,
    FadeIn,
    FadeOut,
    FadeTransform,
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
    arcsin_sin_wave,
    floor_final_4x,
    phi_arcsin_cos,
    tanh_sgn,
)
from src.style import (
    AMBER_ACCENT,
    BG_COLOR,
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


class S05PlotTwist(BeatScene):
    scene_id = "s05_plot_twist"

    def construct(self) -> None:
        # ------------------------------------------------------------------
        # Beat 1: Chapter opener
        # ------------------------------------------------------------------
        self.start_beat("s05_b01")
        opener = make_chapter_title_card(
            "Chapter 5",
            "The End? — A Plot Twist",
            "How a triangle-wave toy led to the cleanest Graphwar I floor formula",
            accent=AMBER_ACCENT,
        )
        self.play(FadeIn(opener, shift=UP * 0.2), run_time=0.8)
        self.end_beat(default_wait=1.5)
        self.play(FadeOut(opener), run_time=0.5)

        badge = make_top_badge("Chapter 5", "The Fun Detour")
        self.play(FadeIn(badge), run_time=0.35)

        # ------------------------------------------------------------------
        # Beat 2: arcsin(x) = arctan(x/sqrt(1-x^2)) -> arcsin(sin(x)) triangle wave
        # ------------------------------------------------------------------
        self.start_beat("s05_b02")
        asin_eq = make_formula_box(
            r"\arcsin(x) = \arctan\!\left(\frac{x}{\sqrt{1-x^2}}\right)"
            r"\;\approx\; \frac{\pi^2 \frac{x}{\sqrt{1-x^2}}}{4 + \sqrt{34 + \left(2\pi \frac{x}{\sqrt{1-x^2}}\right)^2}}",
            font_size=20, border_color=CYAN_MAIN, max_width=11.6, buff_y=0.18,
            label="Just for fun: plug sin(x) into our arcsin approximation", label_color=CYAN_MAIN,
        ).move_to([0, 2.52, 0])

        tri_ax = make_axes((-6.5, 6.5, 2), (-2.0, 2.0, 1), x_length=5.6, y_length=3.15, font_size=16)
        tri_ax.move_to([-3.25, -0.78, 0])
        tri_grid = make_grid_lines(tri_ax)
        tri_title = mtex(r"\approx \arcsin(\sin(x))", font_size=22, color=CYAN_MAIN)
        tri_title.next_to(tri_ax, UP, buff=0.10)
        tri_curve = plot_function_clean(
            tri_ax, arcsin_sin_wave, samples=1000, color=CYAN_MAIN, stroke_width=2.8
        )

        gw_tri_card = make_media_card(
            "gw1_arcsin_sinx.png",
            "Firing arcsin(sin(x)) in Graphwar I",
            source_tag="Graphwar I",
            tag_color=CYAN_MAIN,
            max_width=5.4,
            max_height=3.25,
        ).move_to([3.3, -0.72, 0])

        self.play(FadeIn(asin_eq, shift=DOWN * 0.15), run_time=0.6)
        self.play(FadeIn(tri_grid), Create(tri_ax), Write(tri_title), Create(tri_curve), run_time=1.0)
        self.play(FadeIn(gw_tri_card, scale=0.95), run_time=0.7)
        self.end_beat(default_wait=1.8)

        self.clear_stage(badge)

        # ------------------------------------------------------------------
        # Beat 3: Finnley's Eureka — arcsin(cos(pi x)) * sgn(sin(pi x))
        # ------------------------------------------------------------------
        self.start_beat("s05_b03")
        badge2 = make_top_badge("Chapter 5", "Finnley's Breakthrough")
        self.play(Transform(badge, badge2), run_time=0.4)

        dc_card = make_media_card(
            "discord_finnley_arcsin_floor.png",
            "Finnley immediately spotted a brand-new floor construction",
            source_tag="Graphwar Discord · Aug 17, 2026",
            tag_color=AMBER_ACCENT,
            max_width=10.5,
            max_height=4.2,
        ).move_to([0, 0.25, 0])
        self.play(FadeIn(dc_card, scale=0.95), run_time=0.75)
        self.end_beat(default_wait=1.8)
        self.play(FadeOut(dc_card), run_time=0.45)

        # Visual intuition: triangle wave * square wave = sawtooth!
        self.start_beat("s05_b04")
        ax = make_axes((-2.2, 2.2, 1), (-2.2, 2.2, 1), x_length=6.4, y_length=4.5, font_size=17)
        ax.move_to([-2.9, -0.05, 0])
        grid = make_grid_lines(ax)

        phi_curve = plot_function_clean(
            ax, lambda x: phi_arcsin_cos(np.pi * x) / np.pi, samples=900,
            color=VIOLET_ALT, stroke_width=2.8,
        )
        sgn_curve = plot_function_clean(
            ax, lambda x: 0.85 * tanh_sgn(np.sin(np.pi * x), M=40.0), samples=900,
            color=AMBER_ACCENT, stroke_width=2.2,
        )
        prod_curve = plot_function_clean(
            ax, lambda x: (phi_arcsin_cos(np.pi * x) / np.pi) * tanh_sgn(np.sin(np.pi * x), M=60.0),
            samples=1100, color=CYAN_MAIN, stroke_width=3.0,
        )
        floor_curve = plot_function_clean(
            ax, lambda x: floor_final_4x(x, M=60.0), samples=1200,
            color=EMERALD_GOOD, stroke_width=3.2,
        )
        exact_ref = make_exact_floor_segments(ax, -2.2, 2.2, color=GOLD_EXACT, dashed=True, stroke_width=1.8)

        card_a = make_formula_box(
            r"\phi(\pi x) \approx \arcsin(\cos(\pi x))",
            font_size=24, border_color=VIOLET_ALT, max_width=5.5,
            label="1. Cosine triangle wave", label_color=VIOLET_ALT,
        ).move_to([3.55, 1.85, 0])
        card_b = make_formula_box(
            r"\operatorname{sgn}(\sin(\pi x)) \approx 1 - \frac{2}{1+e^{M\sin(\pi x)}}",
            font_size=23, border_color=AMBER_ACCENT, max_width=5.7,
            label="2. Smooth sign wave (tanh)", label_color=AMBER_ACCENT,
        ).move_to([3.55, 0.35, 0])
        card_c = make_formula_box(
            r"\lfloor x \rfloor \approx x - \frac{1}{2} + \frac{1}{\pi}\phi(\pi x)\tanh\!\left(\frac{M}{2}\sin(\pi x)\right)",
            font_size=21, border_color=EMERALD_GOOD, max_width=5.8,
            label="3. Zero ε tuning — rock solid in GW I!", label_color=EMERALD_GOOD,
        ).move_to([3.55, -1.25, 0])

        self.play(FadeIn(grid), Create(ax), run_time=0.6)
        self.play(Create(phi_curve), FadeIn(card_a, shift=LEFT * 0.2), run_time=0.8)
        self.play(Create(sgn_curve), FadeIn(card_b, shift=LEFT * 0.2), run_time=0.8)
        self.wait(0.45)
        self.play(FadeOut(sgn_curve), Transform(phi_curve, prod_curve), run_time=0.9)
        self.wait(0.55)
        self.play(Create(exact_ref), Transform(phi_curve, floor_curve), FadeIn(card_c, shift=LEFT * 0.2), run_time=0.9)
        self.end_beat(default_wait=1.6)

        self.clear_stage(badge)

        # ------------------------------------------------------------------
        # Beat 5: Algebraic Reduction (6 x's -> 5 x's -> 4 x's!)
        # ------------------------------------------------------------------
        self.start_beat("s05_b05")
        badge3 = make_top_badge("Chapter 5", "Algebraic Reduction")
        self.play(Transform(badge, badge3), run_time=0.4)

        dc_cot = make_media_card(
            "discord_finnley_cot_sgn.png",
            "The identity that collapsed the entire expression",
            source_tag="Graphwar Discord · Aug 18, 2026",
            tag_color=EMERALD_GOOD,
            max_width=9.8,
            max_height=4.0,
        ).move_to([0, 0.25, 0])
        self.play(FadeIn(dc_cot, scale=0.95), run_time=0.7)
        self.end_beat(default_wait=1.6)
        self.play(FadeOut(dc_cot), run_time=0.45)

        self.start_beat("s05_b06")
        x_pill_bg = RoundedRectangle(
            corner_radius=0.12, width=3.45, height=0.56,
            fill_color=SURFACE_ELEVATED, fill_opacity=0.96, stroke_color=CORAL_BAD, stroke_width=1.6,
        ).move_to([4.35, 2.75, 0])
        x_pill_txt = mono_text("Occurrences of x: 6", font_size=19, color=CORAL_BAD, weight="BOLD").move_to(x_pill_bg)

        eq_cur = make_formula_box(
            r"x - 0.5 + \frac{\frac{\pi\cos(\pi x)}{\sqrt{1-\cos^2(\pi x)}}\left(1-\frac{2}{1+e^{M\sin(\pi x)}}\right)}"
            r"{4 + \sqrt{34 + \left(\frac{2\pi\cos(\pi x)}{\sqrt{1-\cos^2(\pi x)}}\right)^2}}",
            font_size=25, border_color=CORAL_BAD, max_width=11.8,
            label="Starting form (stable, but verbose)", label_color=CORAL_BAD,
        ).move_to([0, 0.95, 0])

        self.play(FadeIn(eq_cur, shift=DOWN * 0.15), FadeIn(x_pill_bg), FadeIn(x_pill_txt), run_time=0.8)
        self.wait(0.8)

        # Step A: denominator square -> cot^2 = 1/tan^2
        id_cur = make_formula_box(
            r"\left(\frac{\cos(\pi x)}{\sqrt{1-\cos^2(\pi x)}}\right)^2 = \cot^2(\pi x) = \frac{1}{\tan^2(\pi x)}",
            font_size=24, border_color=AMBER_ACCENT, max_width=10.5,
            label="Step 1: Simplify the squared radical", label_color=AMBER_ACCENT,
        ).move_to([0, -1.45, 0])
        self.play(FadeIn(id_cur, shift=UP * 0.2), run_time=0.7)
        self.wait(0.7)

        eq_5x = make_formula_box(
            r"x - 0.5 + \frac{\frac{\pi\cos(\pi x)}{\sqrt{1-\cos^2(\pi x)}}\left(1-\frac{2}{1+e^{M\sin(\pi x)}}\right)}"
            r"{4 + \sqrt{34 + \left(\frac{2\pi}{\tan(\pi x)}\right)^2}}",
            font_size=26, border_color=AMBER_ACCENT, max_width=11.8,
            label="Down to 5 occurrences of x", label_color=AMBER_ACCENT,
        ).move_to([0, 0.95, 0])
        x5_txt = mono_text("Occurrences of x: 5", font_size=19, color=AMBER_ACCENT, weight="BOLD").move_to(x_pill_bg)
        self.play(
            FadeTransform(eq_cur, eq_5x),
            x_pill_bg.animate.set_stroke(AMBER_ACCENT),
            FadeTransform(x_pill_txt, x5_txt),
            run_time=0.85,
        )
        eq_cur, x_pill_txt = eq_5x, x5_txt
        self.wait(0.7)

        # Step B: numerator cos/sqrt(1-cos^2) = sgn(sin)/tan!
        id_b = make_formula_box(
            r"\sin(\pi x) = \operatorname{sgn}(\sin(\pi x))\sqrt{1-\cos^2(\pi x)}"
            r"\;\Longrightarrow\; \frac{\cos(\pi x)}{\sqrt{1-\cos^2(\pi x)}} = \frac{\operatorname{sgn}(\sin(\pi x))}{\tan(\pi x)}",
            font_size=22, border_color=EMERALD_GOOD, max_width=12.0,
            label="Step 2: Replace the remaining radical!", label_color=EMERALD_GOOD,
        ).move_to([0, -1.45, 0])
        self.play(FadeTransform(id_cur, id_b), run_time=0.75)
        id_cur = id_b
        self.wait(0.9)

        eq_4x = make_formula_box(
            r"\lfloor x \rfloor \approx x - 0.5 + \frac{\pi\left(1-\frac{2}{1+e^{M\sin(\pi x)}}\right)^2}"
            r"{\tan(\pi x)\left(4 + \sqrt{34 + \left(\frac{2\pi}{\tan(\pi x)}\right)^2}\right)}",
            font_size=28, border_color=EMERALD_GOOD, max_width=11.8,
            label="FINAL FORM — Shorter, Cleaner, Zero ε Tuning!", label_color=EMERALD_GOOD,
        ).move_to([0, 0.95, 0])
        x4_txt = mono_text("Occurrences of x: 4!", font_size=19, color=EMERALD_GOOD, weight="BOLD").move_to(x_pill_bg)
        self.play(
            FadeTransform(eq_cur, eq_4x),
            x_pill_bg.animate.set_stroke(EMERALD_GOOD),
            FadeTransform(x_pill_txt, x4_txt),
            run_time=0.95,
        )
        self.end_beat(default_wait=2.0)

        self.clear_stage(badge)

        # ------------------------------------------------------------------
        # Beat 7: Real In-Game Victory in Graphwar I & Graphwar II
        # ------------------------------------------------------------------
        self.start_beat("s05_b07")
        gw1_win = make_media_card(
            "gw1_final_4x.png",
            "Graphwar I — clean staircase direct hit!",
            source_tag="Graphwar I",
            tag_color=EMERALD_GOOD,
            max_width=5.8,
            max_height=4.0,
        ).move_to([-3.2, 0.45, 0])

        gw2_win = make_media_card(
            "gw2_final_4x.png",
            "Graphwar II — razor-sharp precision",
            source_tag="Graphwar II",
            tag_color=CYAN_MAIN,
            max_width=6.0,
            max_height=4.0,
        ).move_to([3.2, 0.45, 0])

        code_str = "x-0.5+(pi(1-2/(1+e^(500sin(pix))))^2)/(tan(pix)(4+sqrt(34+(2pi/tan(pix))^2)))"
        code_txt = mono_text(code_str, font_size=16, color=EMERALD_GOOD, weight="BOLD")
        if code_txt.width > 12.2:
            code_txt.scale_to_fit_width(12.2)
        code_bg = RoundedRectangle(
            corner_radius=0.10, width=code_txt.width + 0.42, height=0.56,
            fill_color=SURFACE_ELEVATED, fill_opacity=0.97, stroke_color=EMERALD_GOOD, stroke_width=1.5,
        ).move_to([0, -2.35, 0])
        code_txt.move_to(code_bg)

        self.play(FadeIn(gw1_win, shift=RIGHT * 0.2), FadeIn(gw2_win, shift=LEFT * 0.2), run_time=0.8)
        self.play(FadeIn(code_bg), FadeIn(code_txt), run_time=0.6)
        self.end_beat(default_wait=2.2)

        self.clear_stage()
