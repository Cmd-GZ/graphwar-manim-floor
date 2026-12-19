"""Chapter 7 (DLC 2): Fixed-Point Iteration — f(u) = u - sin(u)."""

from __future__ import annotations

import numpy as np
from manim import (
    Circle,
    Create,
    DOWN,
    Dot,
    FadeIn,
    FadeOut,
    FadeTransform,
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
    make_top_badge,
    plot_function_clean,
)
from src.math_utils import fixed_point_iter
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


class S07DlcFixedPoints(BeatScene):
    scene_id = "s07_dlc_fixed_points"

    def construct(self) -> None:
        # ------------------------------------------------------------------
        # Beat 1: Chapter opener
        # ------------------------------------------------------------------
        self.start_beat("s07_b01")
        opener = make_chapter_title_card(
            "Chapter 7  ·  DLC 2",
            "Fixed-Point Iteration",
            "No divisions, no exponentials — just iterating  f(u) = u − sin(u)",
            accent=CYAN_MAIN,
        )
        self.play(FadeIn(opener, shift=UP * 0.2), run_time=0.8)
        self.end_beat(default_wait=1.5)
        self.play(FadeOut(opener), run_time=0.5)

        badge = make_top_badge("Chapter 7 · DLC 2", "Fixed-Point Dynamics")
        self.play(FadeIn(badge), run_time=0.35)

        # ------------------------------------------------------------------
        # Beat 2: Cobweb Dynamics of f(u) = u - sin(u)
        # ------------------------------------------------------------------
        self.start_beat("s07_b02")
        c_ax = make_axes((-0.4, 2.2 * np.pi, np.pi / 2), (-0.4, 2.2 * np.pi, np.pi / 2), x_length=5.6, y_length=4.5, include_numbers=False)
        c_ax.move_to([-3.2, 0.05, 0])
        c_grid = make_grid_lines(c_ax)

        # Custom pi labels
        pi_lbls = VGroup(
            mtex(r"\pi", font_size=20, color=TEXT_MUTED).next_to(c_ax.c2p(np.pi, 0), DOWN, buff=0.10),
            mtex(r"2\pi", font_size=20, color=TEXT_MUTED).next_to(c_ax.c2p(2 * np.pi, 0), DOWN, buff=0.10),
            mtex(r"\pi", font_size=20, color=TEXT_MUTED).next_to(c_ax.c2p(0, np.pi), LEFT, buff=0.10),
            mtex(r"2\pi", font_size=20, color=TEXT_MUTED).next_to(c_ax.c2p(0, 2 * np.pi), LEFT, buff=0.10),
        )

        diag = plot_function_clean(c_ax, lambda u: u, x_min=-0.2, x_max=2.15 * np.pi, color=TEXT_MUTED, stroke_width=1.6).set_opacity(0.6)
        fu_curve = plot_function_clean(c_ax, lambda u: u - np.sin(u), x_min=-0.2, x_max=2.15 * np.pi, color=CYAN_MAIN, stroke_width=3.0)

        # Attracting (0, 2pi) vs Repelling (pi) fixed points
        att_0 = Dot(c_ax.c2p(0, 0), radius=0.085, color=EMERALD_GOOD)
        att_2pi = Dot(c_ax.c2p(2 * np.pi, 2 * np.pi), radius=0.085, color=EMERALD_GOOD)
        rep_pi = Circle(radius=0.095, color=CORAL_BAD, fill_color=BG_COLOR, fill_opacity=1.0, stroke_width=2.6).move_to(c_ax.c2p(np.pi, np.pi))

        # Cobweb path starting slightly right of pi (u0 = pi + 0.35 -> converges rapidly to 2pi)
        u_vals = [np.pi + 0.32]
        for _ in range(5):
            u_vals.append(u_vals[-1] - np.sin(u_vals[-1]))
        cob_lines = VGroup()
        for i in range(len(u_vals) - 1):
            u_a, u_b = u_vals[i], u_vals[i + 1]
            cob_lines.add(Line(c_ax.c2p(u_a, u_a), c_ax.c2p(u_a, u_b), color=AMBER_ACCENT, stroke_width=2.2))
            cob_lines.add(Line(c_ax.c2p(u_a, u_b), c_ax.c2p(u_b, u_b), color=AMBER_ACCENT, stroke_width=2.2))

        # Right panel: fixed-point explanation
        fp_eq = make_formula_box(
            r"f(u) = u - \sin u \qquad f'(u) = 1 - \cos u",
            font_size=24, border_color=CYAN_MAIN, max_width=5.8,
            label="Iterated Map", label_color=CYAN_MAIN,
        ).move_to([3.3, 1.85, 0])

        fp_notes = VGroup(
            ui_text("● Even multiples 2kπ: Superattracting", font_size=19, color=EMERALD_GOOD, weight="BOLD"),
            mtex(r"f'(2k\pi) = 0 \;\implies\; d_{k+1} \approx \frac{d_k^3}{6}\;\text{(cubic!)}", font_size=22, color=TEXT_PRIMARY),
            ui_text("○ Odd multiples (2k−1)π: Repelling", font_size=19, color=CORAL_BAD, weight="BOLD"),
            mtex(r"f'((2k-1)\pi) = 2 \;\implies\; \text{points flee to } 2k\pi", font_size=21, color=TEXT_SECONDARY),
            ui_text("Start anywhere in ((2k−1)π, (2k+1)π):", font_size=18, color=AMBER_ACCENT),
            ui_text("iteration snaps straight onto 2kπ!", font_size=18, color=AMBER_ACCENT),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.18)
        fp_card = RoundedRectangle(
            corner_radius=0.16, width=5.8, height=fp_notes.height + 0.48,
            fill_color=SURFACE_BG, fill_opacity=0.95, stroke_color=BORDER_SUBTLE, stroke_width=1.5,
        ).move_to([3.3, -0.65, 0])
        fp_notes.move_to(fp_card)

        self.play(FadeIn(c_grid), Create(c_ax), FadeIn(pi_lbls), Create(diag), Create(fu_curve), run_time=0.9)
        self.play(FadeIn(att_0), FadeIn(att_2pi), FadeIn(rep_pi), FadeIn(fp_eq, shift=LEFT * 0.2), run_time=0.7)
        self.play(Create(cob_lines), FadeIn(fp_card), FadeIn(fp_notes), run_time=1.3)
        self.end_beat(default_wait=1.8)

        self.clear_stage(badge)

        # ------------------------------------------------------------------
        # Beat 3: Iterating g_M(x) for M = 0 -> 1 -> 2 -> 3 -> 4 -> 5 -> 6
        # ------------------------------------------------------------------
        self.start_beat("s07_b03")
        gm_eq = make_formula_box(
            r"g_M(x) = \frac{1}{2\pi}\,f^{M}\!\left(2\pi\!\left(x - \frac{1}{2}\right)\right)",
            font_size=27, border_color=CYAN_MAIN, max_width=7.4,
            label="Rescaled to Unit Steps", label_color=CYAN_MAIN,
        ).move_to([-1.9, 2.52, 0])

        lim_box = make_formula_box(
            r"\lim_{M\to\infty} g_M(x) = \begin{cases}\lfloor x\rfloor, & x\notin\mathbb{Z}\\ \lfloor x\rfloor - \frac{1}{2}, & x\in\mathbb{Z}\end{cases}",
            font_size=21, border_color=GOLD_EXACT, max_width=4.6,
            label="Pointwise Limit", label_color=GOLD_EXACT,
        ).move_to([4.1, 2.52, 0])

        g_ax = make_axes((-2.4, 2.4, 1), (-2.8, 2.4, 1), x_length=7.0, y_length=4.15, font_size=17)
        g_ax.move_to([-2.4, -0.52, 0])
        g_grid = make_grid_lines(g_ax)
        g_exact = make_exact_floor_segments(g_ax, -2.4, 2.4, color=GOLD_EXACT, dashed=True, stroke_width=2.0)

        # Half-integer repelling dots pinned at integers!
        half_dots = VGroup(
            *[
                Circle(radius=0.07, color=CORAL_BAD, fill_color=BG_COLOR, fill_opacity=1.0, stroke_width=2.2).move_to(
                    g_ax.c2p(k, k - 0.5)
                )
                for k in range(-2, 3)
            ]
        )

        # Right side: Live iteration & expression-length meter
        m_card_bg = RoundedRectangle(
            corner_radius=0.16, width=4.6, height=4.15,
            fill_color=SURFACE_BG, fill_opacity=0.95, stroke_color=BORDER_SUBTLE, stroke_width=1.5,
        ).move_to([3.95, -0.52, 0])

        def _make_m_panel(m_val: int, chars: int, col: str) -> VGroup:
            return VGroup(
                mono_text(f"Iterations:  M = {m_val}", font_size=22, color=col, weight="BOLD"),
                mono_text(f"Expr length: ~{chars:,} chars", font_size=18, color=CORAL_BAD if chars > 150 else TEXT_SECONDARY),
                ui_text("Away from ℤ: cubic (d³/6)", font_size=17, color=EMERALD_GOOD),
                ui_text("Near ℤ: O(log₂(1/δ)) steps", font_size=17, color=AMBER_ACCENT),
                ui_text("Doubles in length every", font_size=17, color=CORAL_BAD),
                ui_text("iteration → too long for GW!", font_size=17, color=CORAL_BAD),
            ).arrange(DOWN, aligned_edge=LEFT, buff=0.20).move_to(m_card_bg)

        g_cur = plot_function_clean(g_ax, lambda x: fixed_point_iter(x, 0), samples=900, color=CYAN_MAIN, stroke_width=2.8)
        m_panel = _make_m_panel(0, 12, CYAN_MAIN)

        self.play(FadeIn(gm_eq, shift=DOWN * 0.15), FadeIn(lim_box, shift=DOWN * 0.15), run_time=0.65)
        self.play(
            FadeIn(g_grid), Create(g_ax), Create(g_exact), Create(g_cur),
            FadeIn(half_dots), FadeIn(m_card_bg), FadeIn(m_panel),
            run_time=0.9,
        )

        # Exact char counts follow ~ 42 * 2^(M-1)
        for M, ch, col in [
            (1, 42, CYAN_MAIN),
            (2, 85, CYAN_MAIN),
            (3, 171, AMBER_ACCENT),
            (4, 343, AMBER_ACCENT),
            (5, 687, CORAL_BAD),
            (6, 1375, CORAL_BAD),
        ]:
            new_g = plot_function_clean(
                g_ax, lambda x, m=M: fixed_point_iter(x, m), samples=1100, color=col, stroke_width=2.8
            )
            new_p = _make_m_panel(M, ch, col)
            self.play(Transform(g_cur, new_g), FadeTransform(m_panel, new_p), run_time=0.7)
            m_panel = new_p
            self.wait(0.35)

        self.end_beat(default_wait=1.8)
        self.clear_stage()
