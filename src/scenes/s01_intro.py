"""Chapter 1: Intro — What is Graphwar, allowed operators, and the two subquestions."""

from __future__ import annotations

import numpy as np
from manim import (
    AnimationGroup,
    Circle,
    Create,
    DOWN,
    Dot,
    FadeIn,
    FadeOut,
    Flash,
    GrowFromCenter,
    LaggedStart,
    LEFT,
    Line,
    ORIGIN,
    RIGHT,
    RoundedRectangle,
    Transform,
    UP,
    VGroup,
    Write,
    linear,
)

from src.beats import BeatScene
from src.components import (
    make_axes,
    make_exact_floor_segments,
    make_formula_box,
    make_graphwar_board,
    make_grid_lines,
    make_sampled_curve,
    make_top_badge,
)
from src.math_utils import simulate_gw1_normal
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
    mono_text,
    mtex,
    ui_text,
)


class S01Intro(BeatScene):
    scene_id = "s01_intro"

    def construct(self) -> None:
        # ------------------------------------------------------------------
        # Beat 1: Title card with subtle animated staircase backdrop
        # ------------------------------------------------------------------
        self.start_beat("s01_b01")
        bg_ax = make_axes((-6, 6, 1), (-4, 4, 1), x_length=13.4, y_length=6.6, include_numbers=False)
        bg_ax.move_to([0, 0.2, 0])
        bg_ax.set_opacity(0.14)
        bg_floor = make_exact_floor_segments(
            bg_ax, -5.5, 5.5, color=CYAN_MAIN, dashed=False, stroke_width=3.0
        )
        bg_floor.set_opacity(0.22)

        tag = ui_text("MATHEMATICAL ARTILLERY", font_size=21, color=AMBER_ACCENT, weight="BOLD")
        title_l1 = ui_text("Constructing", font_size=54, color=TEXT_PRIMARY, weight="BOLD")
        title_floor = mtex(r"\lfloor x \rfloor", font_size=68, color=CYAN_MAIN)
        title_l2 = ui_text("in Graphwar", font_size=54, color=TEXT_PRIMARY, weight="BOLD")
        title_row = VGroup(title_l1, title_floor, title_l2).arrange(RIGHT, buff=0.28)
        accent_bar = Line(LEFT * 3.0, RIGHT * 3.0, color=CYAN_MAIN, stroke_width=3.5)
        subtitle = ui_text(
            "From basic trig approximations to Dirac deltas & binary waves",
            font_size=24,
            color=TEXT_SECONDARY,
        )
        title_grp = VGroup(tag, title_row, accent_bar, subtitle).arrange(DOWN, buff=0.30)
        title_grp.move_to([0, 0.35, 0])

        self.play(FadeIn(bg_ax), Create(bg_floor), run_time=1.0)
        self.play(
            FadeIn(tag, shift=UP * 0.2),
            Write(title_row),
            Create(accent_bar),
            run_time=1.3,
        )
        self.play(FadeIn(subtitle, shift=UP * 0.15), run_time=0.6)
        self.end_beat(default_wait=1.8)

        self.play(FadeOut(VGroup(bg_ax, bg_floor, title_grp)), run_time=0.6)

        # ------------------------------------------------------------------
        # Beat 2: What is Graphwar? Animated board & firing demo
        # ------------------------------------------------------------------
        self.start_beat("s01_b02")
        badge = make_top_badge("Chapter 1", "The Challenge")
        self.play(FadeIn(badge, shift=DOWN * 0.15), run_time=0.4)

        obstacles = [
            (-9.5, 8.2, 3.6),
            (-2.0, -7.2, 4.0),
            (5.5, 8.6, 3.4),
            (11.0, -6.5, 3.8),
        ]
        shooter = (-19.0, -3.5)
        target = (16.5, 3.2)

        def demo_func(x: float) -> float:
            return 3.2 * np.sin(0.24 * (x + 19.0)) + 0.18 * (x + 19.0)

        # Find exact hit point y to position target right on trajectory
        hit_y = shooter[1] + (demo_func(16.5) - demo_func(shooter[0]))
        target = (16.5, float(hit_y))

        gw = make_graphwar_board(
            width=9.2,
            height=5.2,
            obstacles=obstacles,
            shooter=shooter,
            targets=[target],
            mode_label="y =",
            formula_text="3.2*sin(0.24*(x+19)) + 0.18*x",
        )
        gw["board"].move_to([-1.8, 0.25, 0])

        # Side callout card explaining Graphwar rules
        rule_lines = VGroup(
            ui_text("Graphwar Rules", font_size=24, color=AMBER_ACCENT, weight="BOLD"),
            ui_text("• Type a function y = f(x)", font_size=19, color=TEXT_PRIMARY),
            ui_text("• Auto-shifted through your", font_size=19, color=TEXT_SECONDARY),
            ui_text("  soldier (x₀, y₀), firing right", font_size=19, color=TEXT_SECONDARY),
            mtex(r"f_{\text{real}}(x) = f(x) + y_0 - f(x_0)", font_size=22, color=CYAN_MAIN),
            ui_text("• Dodge black obstacles", font_size=19, color=TEXT_SECONDARY),
            ui_text("• Hit enemies on the right", font_size=19, color=CORAL_BAD),
            ui_text("• Domain: x ∈ [-25, 25)", font_size=19, color=TEXT_MUTED),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.16)
        rule_card = RoundedRectangle(
            corner_radius=0.16,
            width=rule_lines.width + 0.50,
            height=rule_lines.height + 0.50,
            fill_color=SURFACE_BG,
            fill_opacity=0.95,
            stroke_color=BORDER_SUBTLE,
            stroke_width=1.6,
        )
        rule_lines.move_to(rule_card)
        rules_grp = VGroup(rule_card, rule_lines).next_to(gw["board"], RIGHT, buff=0.35)

        self.play(FadeIn(gw["board"], scale=0.96), FadeIn(rules_grp, shift=LEFT * 0.25), run_time=0.9)

        # Simulate bullet path using authentic Graphwar engine
        xs, ys, _ = simulate_gw1_normal(
            demo_func, shooter[0], shooter[1], x_max=target[0], obstacles=obstacles
        )
        traj = make_sampled_curve(gw["axes"], xs, ys, color=CYAN_MAIN, stroke_width=3.0)
        # Flash FIRE button then trace curve
        self.play(gw["fire_btn"].animate.scale(1.08), run_time=0.15)
        self.play(gw["fire_btn"].animate.scale(1 / 1.08), run_time=0.15)
        self.play(Create(traj), run_time=1.8, rate_func=linear)
        self.play(
            Flash(gw["targets"][0].get_center(), color=CORAL_BAD, line_length=0.25, num_lines=10),
            gw["targets"][0].animate.set_opacity(0.25),
            run_time=0.55,
        )
        self.end_beat(default_wait=1.4)

        self.clear_stage(badge)

        # ------------------------------------------------------------------
        # Beat 3: The 13 Allowed Operators vs Forbidden Functions
        # ------------------------------------------------------------------
        self.start_beat("s01_b03")
        sec_title = ui_text("Only 13 operators are allowed in Graphwar", font_size=30, color=TEXT_PRIMARY, weight="BOLD")
        sec_title.move_to([0, 2.75, 0])

        allowed_ops = [
            ("+", "a + b"),
            ("-", "a - b"),
            ("×", "a * b"),
            ("÷", "a / b"),
            ("a^b", "a ^ b"),
            ("√", "sqrt()"),
            ("ln", "ln()"),
            ("log₁₀", "log()"),
            ("|x|", "abs()"),
            ("sin", "sin()"),
            ("cos", "cos()"),
            ("tan", "tan()"),
            ("exp", "exp()"),
            ("π, e", "pi, e"),
        ]
        allowed_pills = VGroup()
        for sym, syn in allowed_ops:
            s_t = mono_text(syn, font_size=19, color=EMERALD_GOOD, weight="BOLD")
            bg = RoundedRectangle(
                corner_radius=0.10,
                width=1.68,
                height=0.52,
                fill_color=SURFACE_ELEVATED,
                fill_opacity=0.95,
                stroke_color=EMERALD_GOOD,
                stroke_width=1.2,
            )
            s_t.move_to(bg)
            allowed_pills.add(VGroup(bg, s_t))
        allowed_pills.arrange_in_grid(rows=5, cols=3, buff=0.18)

        allowed_hdr = ui_text("ALLOWED", font_size=21, color=EMERALD_GOOD, weight="BOLD")
        allowed_box_inner = VGroup(allowed_hdr, allowed_pills).arrange(DOWN, buff=0.24)
        allowed_card = RoundedRectangle(
            corner_radius=0.18,
            width=allowed_box_inner.width + 0.60,
            height=allowed_box_inner.height + 0.55,
            fill_color=SURFACE_BG,
            fill_opacity=0.95,
            stroke_color=BORDER_SUBTLE,
            stroke_width=1.6,
        )
        allowed_box_inner.move_to(allowed_card)
        allowed_panel = VGroup(allowed_card, allowed_box_inner)

        forbidden_ops = ["floor(x)", "mod(x, 1)", "arctan(x)", "arcsin(x)", "sgn(x)", "if / piecewise"]
        forb_pills = VGroup()
        for name in forbidden_ops:
            txt = mono_text(name, font_size=20, color=CORAL_BAD)
            bg = RoundedRectangle(
                corner_radius=0.10,
                width=2.95,
                height=0.50,
                fill_color="#231419",
                fill_opacity=0.95,
                stroke_color=CORAL_BAD,
                stroke_width=1.3,
            )
            txt.move_to(bg)
            slash = Line(
                bg.get_left() + RIGHT * 0.25,
                bg.get_right() + LEFT * 0.25,
                color=CORAL_BAD,
                stroke_width=2.2,
            ).set_opacity(0.65)
            forb_pills.add(VGroup(bg, txt, slash))
        forb_pills.arrange(DOWN, buff=0.16)

        forb_hdr = ui_text("NOT AVAILABLE", font_size=21, color=CORAL_BAD, weight="BOLD")
        forb_inner = VGroup(forb_hdr, forb_pills).arrange(DOWN, buff=0.24)
        forb_card = RoundedRectangle(
            corner_radius=0.18,
            width=forb_inner.width + 0.60,
            height=max(allowed_card.height, forb_inner.height + 0.55),
            fill_color=SURFACE_BG,
            fill_opacity=0.95,
            stroke_color=CORAL_BAD,
            stroke_width=1.4,
        )
        forb_inner.move_to(forb_card)
        forb_panel = VGroup(forb_card, forb_inner)

        panels = VGroup(allowed_panel, forb_panel).arrange(RIGHT, buff=0.65)
        panels.move_to([0, -0.1, 0])

        self.play(FadeIn(sec_title, shift=DOWN * 0.15), run_time=0.5)
        self.play(FadeIn(allowed_card), FadeIn(allowed_hdr), run_time=0.4)
        self.play(LaggedStart(*[FadeIn(p, scale=0.88) for p in allowed_pills], lag_ratio=0.05), run_time=1.0)
        self.play(FadeIn(forb_card), FadeIn(forb_hdr), run_time=0.4)
        self.play(LaggedStart(*[FadeIn(p, shift=LEFT * 0.15) for p in forb_pills], lag_ratio=0.09), run_time=0.9)
        self.end_beat(default_wait=1.8)

        self.clear_stage(badge)

        # ------------------------------------------------------------------
        # Beat 4: Exact floor(x), integer breakpoints, and the 2 Subquestions
        # ------------------------------------------------------------------
        self.start_beat("s01_b04")
        ax = make_axes((-3.2, 3.2, 1), (-3.2, 3.2, 1), x_length=5.6, y_length=4.55, font_size=18)
        ax.move_to([-3.2, 0.35, 0])
        grid = make_grid_lines(ax)
        exact_floor = make_exact_floor_segments(
            ax, -3.0, 3.0, color=GOLD_EXACT, dashed=False, stroke_width=3.2, show_endpoints=True
        )
        ax_lbl = mtex(r"y = \lfloor x \rfloor", font_size=30, color=GOLD_EXACT)
        ax_lbl.next_to(ax, UP, buff=0.14)

        jump_rings = VGroup()
        for k in range(-2, 3):
            ring = Circle(radius=0.18, color=CORAL_BAD, stroke_width=2.4).move_to(ax.c2p(k, k - 0.5))
            jump_rings.add(ring)
        jump_note = ui_text("Jump discontinuities at x ∈ ℤ", font_size=19, color=CORAL_BAD)
        jump_note.next_to(ax, DOWN, buff=0.18)

        self.play(FadeIn(grid), Create(ax), Write(ax_lbl), run_time=0.8)
        self.play(Create(exact_floor), run_time=1.0)
        self.play(LaggedStart(*[GrowFromCenter(r) for r in jump_rings], lag_ratio=0.1), FadeIn(jump_note), run_time=0.8)

        # Two subquestion cards on the right
        q_header = ui_text("Two Subquestions", font_size=28, color=TEXT_PRIMARY, weight="BOLD")

        def _make_q_card(num: str, title: str, desc: str, accent: str) -> VGroup:
            n_txt = ui_text(num, font_size=20, color=BG_COLOR, weight="BOLD")
            n_bg = RoundedRectangle(
                corner_radius=0.09, width=0.52, height=0.38,
                fill_color=accent, fill_opacity=1.0, stroke_width=0,
            )
            n_txt.move_to(n_bg)
            t_txt = ui_text(title, font_size=22, color=accent, weight="BOLD")
            top = VGroup(VGroup(n_bg, n_txt), t_txt).arrange(RIGHT, buff=0.16)
            d_txt = ui_text(desc, font_size=18, color=TEXT_SECONDARY, line_spacing=1.2)
            body = VGroup(top, d_txt).arrange(DOWN, aligned_edge=LEFT, buff=0.18)
            box = RoundedRectangle(
                corner_radius=0.16,
                width=5.5,
                height=body.height + 0.48,
                fill_color=SURFACE_BG,
                fill_opacity=0.96,
                stroke_color=accent,
                stroke_width=1.6,
            )
            body.move_to(box.get_left() + RIGHT * (body.width / 2 + 0.28))
            return VGroup(box, body)

        q1 = _make_q_card(
            "Q1",
            "Pure-Operator Approximation",
            "Construct an accurate floor(x)\napproximation using ONLY Graphwar's\n13 allowed operators.",
            CYAN_MAIN,
        )
        q2 = _make_q_card(
            "Q2",
            "Surviving the Game Engine",
            "Eliminate breakpoints & tame vertical\nslopes so Graphwar won't kill the\nbullet mid-flight at integers.",
            AMBER_ACCENT,
        )
        q_col = VGroup(q_header, q1, q2).arrange(DOWN, aligned_edge=LEFT, buff=0.32)
        q_col.move_to([3.3, 0.25, 0])

        self.play(FadeIn(q_header, shift=LEFT * 0.2), run_time=0.4)
        self.play(FadeIn(q1, shift=UP * 0.2), run_time=0.7)
        self.play(FadeIn(q2, shift=UP * 0.2), run_time=0.7)
        self.end_beat(default_wait=2.2)

        self.clear_stage()
