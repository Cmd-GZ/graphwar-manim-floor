"""Chapter 4: Eliminating breakpoints — Graphwar I's step-halving cutoff & continuous cotangent."""

from __future__ import annotations

import numpy as np
from manim import (
    Arrow,
    Create,
    Cross,
    DOWN,
    Dot,
    FadeIn,
    FadeOut,
    Flash,
    LEFT,
    Line,
    RIGHT,
    RoundedRectangle,
    SurroundingRectangle,
    Transform,
    UP,
    VGroup,
    Write,
    linear,
)

from src.beats import BeatScene
from src.components import (
    make_axes,
    make_chapter_title_card,
    make_code_card,
    make_exact_floor_segments,
    make_formula_box,
    make_graphwar_board,
    make_grid_lines,
    make_media_card,
    make_sampled_curve,
    make_top_badge,
    plot_function_clean,
)
from src.math_utils import cot_continuous, floor_cot_continuous, simulate_gw1_normal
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


class S04BreakpointsCot(BeatScene):
    scene_id = "s04_breakpoints_cot"

    def construct(self) -> None:
        # ------------------------------------------------------------------
        # Beat 1: Chapter opener
        # ------------------------------------------------------------------
        self.start_beat("s04_b01")
        opener = make_chapter_title_card(
            "Chapter 4",
            "Eliminating Breakpoints",
            "Why Graphwar I kills steep shots — and how continuous cot(πx) fixes it",
            accent=CORAL_BAD,
        )
        self.play(FadeIn(opener, shift=UP * 0.2), run_time=0.8)
        self.end_beat(default_wait=1.5)
        self.play(FadeOut(opener), run_time=0.5)

        badge = make_top_badge("Chapter 4", "The Engine Cutoff")
        self.play(FadeIn(badge), run_time=0.35)

        # ------------------------------------------------------------------
        # Beat 2: Live demo — IQ cot(pi x) dies at the very first integer!
        # ------------------------------------------------------------------
        self.start_beat("s04_b02")
        gw = make_graphwar_board(
            width=8.6,
            height=4.8,
            x_range=(-6, 6, 1),
            y_range=(-5, 5, 1),
            obstacles=[],
            shooter=(-4.5, -4.0),
            targets=[(3.5, 3.0)],
            mode_label="y =",
            formula_text="x-0.5+(pi/tan(pix))/(4+sqrt(34+(2pi/tan(pix))^2))",
        )
        gw["board"].move_to([-1.8, 0.25, 0])

        xs_die, ys_die, reason = simulate_gw1_normal(
            lambda x: floor_cot_continuous(x, eps=1e-7),
            x0=-4.5, y0=-4.0, x_max=5.5, y_bounds=(-5.0, 5.0),
        )
        traj_die = make_sampled_curve(gw["axes"], xs_die, ys_die, color=CORAL_BAD, stroke_width=3.2)
        stop_pt = gw["axes"].c2p(float(xs_die[-1]), float(ys_die[-1]))
        stop_cross = Cross(scale_factor=0.22, stroke_color=CORAL_BAD, stroke_width=4.0).move_to(stop_pt)

        diag_note = VGroup(
            ui_text("Terminated at x = -4!", font_size=23, color=CORAL_BAD, weight="BOLD"),
            ui_text(
                "At every integer x ∈ ℤ,\ncot(πx) jumps ±∞ and the\nvertical cliff triggers\nGraphwar I's cutoff.",
                font_size=18, color=TEXT_SECONDARY, line_spacing=1.25,
            ),
            mono_text("endFunc = true;", font_size=20, color=CORAL_BAD, weight="BOLD"),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.24)
        note_bg = RoundedRectangle(
            corner_radius=0.16, width=4.0, height=diag_note.height + 0.5,
            fill_color=SURFACE_BG, fill_opacity=0.95, stroke_color=CORAL_BAD, stroke_width=1.6,
        )
        diag_note.move_to(note_bg)
        note_grp = VGroup(note_bg, diag_note).next_to(gw["board"], RIGHT, buff=0.32)

        self.play(FadeIn(gw["board"], scale=0.96), run_time=0.7)
        self.play(Create(traj_die), run_time=0.8, rate_func=linear)
        self.play(
            Flash(stop_pt, color=CORAL_BAD, line_length=0.22),
            Create(stop_cross),
            FadeIn(note_grp, shift=LEFT * 0.2),
            run_time=0.7,
        )
        self.end_beat(default_wait=1.8)

        self.clear_stage(badge)

        # ------------------------------------------------------------------
        # Beat 3: Inside Function.java — Adaptive Step-Halving Mechanism
        # ------------------------------------------------------------------
        self.start_beat("s04_b03")
        java_lines = [
            ("while (dx*dx + dy*dy > 0.001) {", AMBER_ACCENT),
            ("  if (dx > 0.00001) {", CYAN_MAIN),
            ("    tempStepSize = tempStepSize / 2;", TEXT_PRIMARY),
            ("    recompute(x + tempStepSize);", TEXT_SECONDARY),
            ("  } else {", CORAL_BAD),
            ("    endFunc = true;      // KILL SHOT!", CORAL_BAD),
            ("    break;", CORAL_BAD),
            ("  }", CORAL_BAD),
            ("}", AMBER_ACCENT),
        ]
        code_card, code_mobs = make_code_card(
            java_lines, title="Graphwar/Function.java  +  Constants.java", font_size=16, max_width=6.3
        )
        code_card.move_to([-3.2, 0.95, 0])

        # Exact geometric slope ceiling box below code
        ceiling_box = make_formula_box(
            r"|f'(x)|_{\max} \approx \frac{\sqrt{0.001}}{10^{-5}} \approx 3162",
            font_size=26, border_color=AMBER_ACCENT, max_width=6.2,
            label="Graphwar I Hard Slope Ceiling", label_color=AMBER_ACCENT,
        ).move_to([-3.2, -1.65, 0])

        # Right side: visual step-halving animation on a steep cliff!
        s_ax = make_axes((-0.25, 0.25, 0.1), (-0.6, 0.6, 0.3), x_length=5.4, y_length=4.4, include_numbers=False)
        s_ax.move_to([3.3, 0.2, 0])
        s_bg = RoundedRectangle(
            corner_radius=0.16, width=5.9, height=5.1,
            fill_color=SURFACE_BG, fill_opacity=0.95, stroke_color=BORDER_SUBTLE, stroke_width=1.6,
        ).move_to([3.3, 0.25, 0])
        s_hdr = ui_text("Step-Halving on a Steep Cliff", font_size=19, color=TEXT_PRIMARY, weight="BOLD")
        s_hdr.next_to(s_bg.get_top(), DOWN, buff=0.14)
        s_ax.next_to(s_hdr, DOWN, buff=0.10)

        steep_curve = plot_function_clean(
            s_ax, lambda u: 0.5 * np.tanh(35.0 * u), samples=500, color=CYAN_MAIN, stroke_width=2.8
        )

        self.play(FadeIn(code_card, shift=RIGHT * 0.2), FadeIn(s_bg), FadeIn(s_hdr), Create(s_ax), Create(steep_curve), run_time=0.9)

        # Animate 3 halving steps at u = -0.02
        u0 = -0.02
        y0 = float(0.5 * np.tanh(35.0 * u0))
        p0 = s_ax.c2p(u0, y0)
        start_dot = Dot(p0, radius=0.06, color=AMBER_ACCENT)
        self.play(FadeIn(start_dot), run_time=0.25)

        step_arrow = None
        step_lbl = None
        halves = [
            (0.14, "Δx = h  →  too long!", CORAL_BAD),
            (0.07, "Δx = h/2  →  still too long!", CORAL_BAD),
            (0.035, "Δx = h/4  →  hits 10⁻⁵ → KILL!", CORAL_BAD),
        ]
        for du, txt_s, col in halves:
            u1 = u0 + du
            y1 = float(0.5 * np.tanh(35.0 * u1))
            arr = Arrow(p0, s_ax.c2p(u1, y1), buff=0.0, color=col, stroke_width=3.2, max_tip_length_to_length_ratio=0.15)
            lbl = mono_text(txt_s, font_size=16, color=col, weight="BOLD")
            lbl.next_to(s_bg.get_bottom(), UP, buff=0.16)
            if step_arrow is None:
                self.play(Create(arr), FadeIn(lbl), run_time=0.55)
                step_arrow, step_lbl = arr, lbl
            else:
                self.play(Transform(step_arrow, arr), Transform(step_lbl, lbl), run_time=0.55)
            self.wait(0.3)

        hl_kill = SurroundingRectangle(code_mobs[5], color=CORAL_BAD, buff=0.06, stroke_width=2.0)
        self.play(Create(hl_kill), FadeIn(ceiling_box, shift=UP * 0.2), run_time=0.8)
        self.end_beat(default_wait=2.0)

        self.clear_stage(badge)

        # ------------------------------------------------------------------
        # Beat 4: Continuous Cotangent + Live Epsilon Sweep
        # ------------------------------------------------------------------
        self.start_beat("s04_b04")
        badge2 = make_top_badge("Chapter 4", "Continuous Cotangent")
        self.play(Transform(badge, badge2), run_time=0.4)

        cot_eq = make_formula_box(
            r"\cot(x) = \frac{\sin(2x)}{1 - \cos(2x)} \;\longrightarrow\; \frac{\sin(2x)}{1 - \cos(2x) + \varepsilon}",
            font_size=29, border_color=CYAN_MAIN, max_width=11.6,
            label="Regularizing the Poles", label_color=CYAN_MAIN,
        ).move_to([0, 2.55, 0])

        c_ax = make_axes((-1.5, 1.5, 0.5), (-6, 6, 3), x_length=5.6, y_length=3.25, font_size=16)
        c_ax.move_to([-3.25, -0.25, 0])
        c_grid = make_grid_lines(c_ax)
        c_title = ui_text("Continuous cot(πx)", font_size=19, color=VIOLET_ALT)
        c_title.next_to(c_ax, UP, buff=0.12)

        fl_ax = make_axes((-1.5, 1.5, 0.5), (-2.2, 1.8, 1), x_length=5.6, y_length=3.25, font_size=16)
        fl_ax.move_to([3.25, -0.25, 0])
        fl_grid = make_grid_lines(fl_ax)
        fl_title = ui_text("Resulting floor(x) Approximation", font_size=19, color=CYAN_MAIN)
        fl_title.next_to(fl_ax, UP, buff=0.12)
        fl_exact = make_exact_floor_segments(fl_ax, -1.5, 1.5, color=GOLD_EXACT, dashed=True, stroke_width=2.0)

        eps_states = [
            (0.25, "ε = 0.25", "max slope ≈ 8  (rounded corners)", AMBER_ACCENT),
            (0.02, "ε = 0.02", "max slope ≈ 100  (smoother steps)", CYAN_MAIN),
            (0.0007, "ε = 0.0007", "max slope ≈ 2868 < 3162  ✓ GW I OK!", EMERALD_GOOD),
            (0.0001, "ε = 0.0001", "max slope ≈ 20080 > 3162  ✗ KILLED in GW I!", CORAL_BAD),
            (0.0007, "ε = 0.0007", "Optimal GW I sweet spot  (GW II: down to 10⁻¹¹)", EMERALD_GOOD),
        ]

        e0, lbl0, status0, col0 = eps_states[0]
        cot_cur = plot_function_clean(
            c_ax, lambda x: cot_continuous(np.pi * x, e0), samples=900,
            color=VIOLET_ALT, stroke_width=2.6, y_bounds=(-6, 6),
        )
        fl_cur = plot_function_clean(
            fl_ax, lambda x: floor_cot_continuous(x, e0), samples=900,
            color=col0, stroke_width=2.8, y_bounds=(-2.2, 1.8),
        )
        status_bg = RoundedRectangle(
            corner_radius=0.10, width=10.2, height=0.52,
            fill_color=SURFACE_ELEVATED, fill_opacity=0.96, stroke_color=col0, stroke_width=1.5,
        ).move_to([0, -2.55, 0])
        status_txt = mono_text(f"{lbl0}   |   {status0}", font_size=18, color=col0, weight="BOLD").move_to(status_bg)

        self.play(FadeIn(cot_eq, shift=DOWN * 0.15), run_time=0.6)
        self.play(
            FadeIn(c_grid), Create(c_ax), FadeIn(c_title), Create(cot_cur),
            FadeIn(fl_grid), Create(fl_ax), FadeIn(fl_title), Create(fl_exact), Create(fl_cur),
            FadeIn(status_bg), FadeIn(status_txt),
            run_time=0.9,
        )

        for eps_val, e_lbl, s_msg, col in eps_states[1:]:
            new_cot = plot_function_clean(
                c_ax, lambda x, ep=eps_val: cot_continuous(np.pi * x, ep), samples=1100,
                color=VIOLET_ALT, stroke_width=2.6, y_bounds=(-6, 6),
            )
            new_fl = plot_function_clean(
                fl_ax, lambda x, ep=eps_val: floor_cot_continuous(x, ep), samples=1100,
                color=col, stroke_width=2.8, y_bounds=(-2.2, 1.8),
            )
            new_st = mono_text(f"{e_lbl}   |   {s_msg}", font_size=18, color=col, weight="BOLD").move_to(status_bg)
            self.play(
                Transform(cot_cur, new_cot),
                Transform(fl_cur, new_fl),
                status_bg.animate.set_stroke(col),
                Transform(status_txt, new_st),
                run_time=0.85,
            )
            self.wait(0.55)

        self.end_beat(default_wait=1.2)
        self.clear_stage(badge)

        # ------------------------------------------------------------------
        # Beat 5: Real Graphwar I verification — floor(2*sin(x))
        # ------------------------------------------------------------------
        self.start_beat("s04_b05")
        gw1_card = make_media_card(
            "gw1_floor_2sinx.png",
            "Composing floor(2*sin(x)) live inside Graphwar I",
            source_tag="Graphwar I · In-Game Test",
            tag_color=EMERALD_GOOD,
            max_width=6.4,
            max_height=4.5,
        ).move_to([-3.1, 0.25, 0])

        final_eq = make_formula_box(
            r"\lfloor x \rfloor \approx x - \frac{1}{2}"
            r" + \frac{\pi\frac{\sin(2\pi x)}{1-\cos(2\pi x)+\varepsilon}}"
            r"{4 + \sqrt{34 + \left(2\pi\frac{\sin(2\pi x)}{1-\cos(2\pi x)+\varepsilon}\right)^2}}",
            font_size=22, border_color=CYAN_MAIN, max_width=6.0,
            label="Continuous Cotangent Floor", label_color=CYAN_MAIN,
        ).move_to([3.3, 1.15, 0])

        caveats = VGroup(
            ui_text("Works in Graphwar I & II!", font_size=21, color=EMERALD_GOOD, weight="BOLD"),
            ui_text("• GW II: ε as small as 10⁻¹¹", font_size=18, color=TEXT_SECONDARY),
            ui_text("• GW I: ε ≈ 0.0007 (standalone)", font_size=18, color=TEXT_SECONDARY),
            ui_text("• Composing floor(g(x)) forces", font_size=18, color=AMBER_ACCENT),
            ui_text("  retuning ε & replacing x 5 times!", font_size=18, color=AMBER_ACCENT),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.14).move_to([3.3, -1.05, 0])

        self.play(FadeIn(gw1_card, scale=0.95), FadeIn(final_eq, shift=LEFT * 0.2), run_time=0.8)
        self.play(FadeIn(caveats, shift=UP * 0.15), run_time=0.6)
        self.end_beat(default_wait=2.0)

        self.clear_stage()
