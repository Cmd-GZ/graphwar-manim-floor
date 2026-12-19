"""Chapter 6 (DLC 1): ODE Mode — y' with Dirac delta(sin pi x) & y'' with delta' and launch angle tilt."""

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
    make_sampled_curve,
    make_top_badge,
    plot_function_clean,
)
from src.math_utils import (
    ode_y1_box,
    ode_y1_gaussian,
    ode_y1_lorentzian,
    ode_y1_sech2,
    ode_y2_gaussian,
    simulate_gw1_rk4,
    simulate_gw1_rk42,
)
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


class S06DlcOde(BeatScene):
    scene_id = "s06_dlc_ode"

    def construct(self) -> None:
        # ------------------------------------------------------------------
        # Beat 1: DLC 1 Opener
        # ------------------------------------------------------------------
        self.start_beat("s06_b01")
        opener = make_chapter_title_card(
            "Chapter 6  ·  DLC 1",
            "ODE Mode:  y'  and  y''",
            "Integrating Dirac delta pulse trains via Graphwar's 4th-order Runge-Kutta",
            accent=PINK_ACCENT,
        )
        self.play(FadeIn(opener, shift=UP * 0.2), run_time=0.8)
        self.end_beat(default_wait=1.5)
        self.play(FadeOut(opener), run_time=0.5)

        badge = make_top_badge("Chapter 6 · DLC 1", "ODE y' Mode")
        self.play(FadeIn(badge), run_time=0.35)

        # ------------------------------------------------------------------
        # Beat 2: Dirac Delta Composition -> Periodic Pulse Train -> Floor!
        # ------------------------------------------------------------------
        self.start_beat("s06_b02")
        eq_dirac = make_formula_box(
            r"\delta(\psi(x)) = \sum_{\psi(r)=0}\frac{\delta(x-r)}{|\psi'(r)|}"
            r"\;\xrightarrow{\;\psi(x)=\sin(\pi x)\;}\;"
            r"\pi\,\delta(\sin(\pi x)) = \sum_{k\in\mathbb{Z}}\delta(x-k)",
            font_size=21, border_color=PINK_ACCENT, max_width=12.0, buff_y=0.16,
            label="Dirac Delta Composition", label_color=PINK_ACCENT,
        ).move_to([0, 2.66, 0])

        # Left: IVP integration box
        ivp_box = make_formula_box(
            r"\begin{cases} y'(x) = \pi\,\delta(\sin(\pi x)) \\ y(x_0) = y_0 \end{cases}"
            r"\;\Longrightarrow\; y(x) = \lfloor x \rfloor + y_0 - \lfloor x_0 \rfloor",
            font_size=22, border_color=CYAN_MAIN, max_width=5.8,
            label="Integrating spikes gives steps!", label_color=CYAN_MAIN,
        ).move_to([-3.35, 0.55, 0])

        rk4_note = VGroup(
            ui_text("Graphwar ODE Engine", font_size=20, color=AMBER_ACCENT, weight="BOLD"),
            ui_text("• Integrates forward via RK4", font_size=18, color=TEXT_SECONDARY),
            ui_text("• Never terminates on steep slopes", font_size=18, color=EMERALD_GOOD),
            ui_text("• Any smooth δₐ(x) kernel works!", font_size=18, color=TEXT_PRIMARY),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.14)
        rk4_bg = RoundedRectangle(
            corner_radius=0.14, width=5.6, height=rk4_note.height + 0.42,
            fill_color=SURFACE_BG, fill_opacity=0.95, stroke_color=BORDER_SUBTLE, stroke_width=1.5,
        ).move_to([-3.35, -1.45, 0])
        rk4_note.move_to(rk4_bg)

        # Right: Dual synchronized plots — Top: y'(x) spikes; Bottom: RK4 y(x)
        dy_ax = make_axes((-2.5, 2.5, 1), (0, 28, 10), x_length=5.8, y_length=1.45, include_numbers=False)
        dy_ax.move_to([3.3, 0.78, 0])
        dy_grid = make_grid_lines(dy_ax)
        dy_lbl = mtex(r"y'(x) \approx \pi\,\delta_a(\sin\pi x)", font_size=19, color=PINK_ACCENT)
        dy_lbl.next_to(dy_ax, UP, buff=0.07)

        y_ax = make_axes((-2.5, 2.5, 1), (-3.0, 2.6, 1), x_length=5.8, y_length=1.95, font_size=14)
        y_ax.move_to([3.3, -1.52, 0])
        y_grid = make_grid_lines(y_ax)
        y_lbl = mtex(r"y(x) = \int y'(x)\,dx \approx \lfloor x \rfloor", font_size=19, color=CYAN_MAIN)
        y_lbl.next_to(y_ax, UP, buff=0.07)
        y_exact = make_exact_floor_segments(y_ax, -2.5, 2.5, color=GOLD_EXACT, dashed=True, stroke_width=1.8)

        dy_cur = plot_function_clean(
            dy_ax, lambda x: ode_y1_gaussian(x, a=0.08), samples=1200,
            color=PINK_ACCENT, stroke_width=2.5, y_bounds=(0, 28),
        )
        xs_g, ys_g = simulate_gw1_rk4(lambda x, y: ode_y1_gaussian(x, a=0.08), -2.5, -3.0, x_max=2.5)
        y_cur = make_sampled_curve(y_ax, xs_g, ys_g, color=CYAN_MAIN, stroke_width=2.8, y_bounds=(-3.0, 2.6))

        self.play(FadeIn(eq_dirac, shift=DOWN * 0.15), run_time=0.65)
        self.play(
            FadeIn(ivp_box, shift=RIGHT * 0.2), FadeIn(rk4_bg), FadeIn(rk4_note),
            FadeIn(dy_grid), Create(dy_ax), FadeIn(dy_lbl),
            FadeIn(y_grid), Create(y_ax), FadeIn(y_lbl), Create(y_exact),
            run_time=0.85,
        )
        self.play(Create(dy_cur), Create(y_cur), run_time=1.2)
        self.end_beat(default_wait=1.5)

        # ------------------------------------------------------------------
        # Beat 3: Morph through all 4 Dirac Kernels!
        # ------------------------------------------------------------------
        self.start_beat("s06_b03")
        self.play(FadeOut(VGroup(ivp_box, rk4_bg, rk4_note)), run_time=0.4)

        kernels = [
            (
                "Kernel 1: Gaussian",
                r"y' = \frac{\sqrt{\pi}}{a}\,e^{-\left(\frac{\sin\pi x}{a}\right)^2}",
                "sqrt(pi)/a*e^(-(sin(pix)/a)^2)",
                lambda x: ode_y1_gaussian(x, a=0.08),
                PINK_ACCENT,
            ),
            (
                "Kernel 2: Lorentzian (Ultra-short!)",
                r"y' = \frac{a}{\sin^2(\pi x) + a^2}",
                "a/(sin(pix)^2+a^2)   [only 18 chars!]",
                lambda x: ode_y1_lorentzian(x, a=0.06),
                EMERALD_GOOD,
            ),
            (
                "Kernel 3: Hyperbolic Secant Squared",
                r"y' = \frac{\pi}{2a}\operatorname{sech}^2\!\left(\frac{\sin\pi x}{a}\right)",
                "2*pi/a*e^(-2abs(sin(pix)/a))/(1+e^(...))^2",
                lambda x: ode_y1_sech2(x, a=0.08),
                AMBER_ACCENT,
            ),
            (
                "Kernel 4: Rectangular (Box)",
                r"y' = \frac{1}{2a}\cdot\frac{1}{1+e^{-M(\cos 2\pi x-\cos 2\pi a)}}",
                "1/(2*a)/(1+e^(-M*(cos(2pix)-cos(2*pi*a))))",
                lambda x: ode_y1_box(x, a=0.04, M=300.0),
                VIOLET_ALT,
            ),
        ]

        k_card = None
        k_code_grp = None
        for idx, (k_name, k_tex, k_code, k_fn, k_col) in enumerate(kernels):
            new_k_card = make_formula_box(
                k_tex, font_size=26, border_color=k_col, max_width=5.8,
                label=k_name, label_color=k_col,
            ).move_to([-3.35, 0.35, 0])
            c_txt = mono_text(k_code, font_size=15, color=k_col, weight="BOLD")
            if c_txt.width > 5.4:
                c_txt.scale_to_fit_width(5.4)
            c_bg = RoundedRectangle(
                corner_radius=0.10, width=5.8, height=0.54,
                fill_color=SURFACE_ELEVATED, fill_opacity=0.96, stroke_color=k_col, stroke_width=1.4,
            ).move_to([-3.35, -1.25, 0])
            c_txt.move_to(c_bg)
            new_k_code = VGroup(c_bg, c_txt)

            new_dy = plot_function_clean(dy_ax, k_fn, samples=1200, color=k_col, stroke_width=2.5, y_bounds=(0, 28))
            xs_k, ys_k = simulate_gw1_rk4(lambda x, y, fn=k_fn: float(fn(x)), -2.5, -3.0, x_max=2.5)
            new_y = make_sampled_curve(y_ax, xs_k, ys_k, color=k_col, stroke_width=2.8, y_bounds=(-3.0, 2.6))

            if k_card is None:
                self.play(FadeIn(new_k_card, shift=RIGHT * 0.2), FadeIn(new_k_code, shift=UP * 0.15), run_time=0.6)
                k_card, k_code_grp = new_k_card, new_k_code
            else:
                self.play(
                    FadeTransform(k_card, new_k_card),
                    FadeTransform(k_code_grp, new_k_code),
                    Transform(dy_cur, new_dy),
                    Transform(y_cur, new_y),
                    run_time=0.8,
                )
                k_card, k_code_grp = new_k_card, new_k_code
            self.wait(0.75)

        self.end_beat(default_wait=0.6)
        self.clear_stage(badge)

        # ------------------------------------------------------------------
        # Beat 4: Real Graphwar I y' Mode Verification
        # ------------------------------------------------------------------
        self.start_beat("s06_b04")
        g_card = make_media_card(
            "gw1_ode_y1_gaussian.png",
            "Gaussian kernel in Graphwar I y' mode",
            source_tag="Graphwar I · y' Gaussian",
            tag_color=PINK_ACCENT,
            max_width=5.8,
            max_height=4.3,
        ).move_to([-3.2, 0.25, 0])

        l_card = make_media_card(
            "gw1_ode_y1_lorentzian.png",
            "Lorentzian y' = 0.001/(sin(pix)^2 + 0.001^2)",
            source_tag="Graphwar I · y' Lorentzian",
            tag_color=EMERALD_GOOD,
            max_width=5.8,
            max_height=4.3,
        ).move_to([3.2, 0.25, 0])

        self.play(FadeIn(g_card, shift=RIGHT * 0.2), FadeIn(l_card, shift=LEFT * 0.2), run_time=0.8)
        self.end_beat(default_wait=1.8)
        self.clear_stage(badge)

        # ------------------------------------------------------------------
        # Beat 5: y'' Mode — Dipole Spikes & Launch Angle Tilt!
        # ------------------------------------------------------------------
        self.start_beat("s06_b05")
        badge2 = make_top_badge("Chapter 6 · DLC 1", "ODE y'' Mode")
        self.play(Transform(badge, badge2), run_time=0.4)

        y2_eq = make_formula_box(
            r"\frac{d^2 y}{dx^2} = \pi^2\cos(\pi x)\,\delta'(\sin\pi x) = \sum_{k\in\mathbb{Z}}\delta'(x-k)"
            r"\;\Longrightarrow\; y'(x) = \tan\theta + \sum_k\delta(x-k)",
            font_size=20, border_color=VIOLET_ALT, max_width=12.2, buff_y=0.16,
            label="y'' Mode: Differentiate the Delta Train", label_color=VIOLET_ALT,
        ).move_to([0, 2.68, 0])

        # Left: Dipole y'' plot + kernel summary
        d2_ax = make_axes((-2.2, 2.2, 1), (-180, 180, 90), x_length=5.5, y_length=1.85, include_numbers=False)
        d2_ax.move_to([-3.35, 0.42, 0])
        d2_grid = make_grid_lines(d2_ax)
        d2_lbl = mtex(r"y''(x) \text{ — positive/negative dipoles}", font_size=18, color=VIOLET_ALT)
        d2_lbl.next_to(d2_ax, UP, buff=0.08)
        d2_curve = plot_function_clean(
            d2_ax, lambda x: ode_y2_gaussian(x, a=0.18), samples=1200,
            color=VIOLET_ALT, stroke_width=2.5, y_bounds=(-180, 180),
        )

        # Kernel reference note below d2_ax
        y2_k_box = make_formula_box(
            r"y''_{\text{Gauss}} = -\frac{2\pi^2\cos(\pi x)\sin(\pi x)}{\sqrt{\pi}\,a^3}e^{-\left(\frac{\sin\pi x}{a}\right)^2}",
            font_size=19, border_color=BORDER_SUBTLE, max_width=5.6, buff_y=0.18,
            label="Gaussian y'' (Lorentzian & sech² analogously)", label_color=TEXT_SECONDARY,
        ).move_to([-3.35, -1.78, 0])

        # Right: RK42 integrated trajectory with animated launch angle theta!
        t_ax = make_axes((-2.2, 2.2, 1), (-3.2, 3.2, 1), x_length=5.8, y_length=3.35, font_size=15)
        t_ax.move_to([3.3, -0.52, 0])
        t_grid = make_grid_lines(t_ax)
        t_exact = make_exact_floor_segments(t_ax, -2.2, 2.2, color=GOLD_EXACT, dashed=True, stroke_width=1.8)

        angle_pill_bg = RoundedRectangle(
            corner_radius=0.10, width=4.8, height=0.44,
            fill_color=SURFACE_ELEVATED, fill_opacity=0.96, stroke_color=EMERALD_GOOD, stroke_width=1.4,
        ).move_to([3.3, 1.56, 0])

        def _rk42_curve(theta_deg: float, col: str):
            th = np.deg2rad(theta_deg)
            xs2, ys2, _ = simulate_gw1_rk42(
                lambda x, y, dy: ode_y2_gaussian(x, a=0.10),
                x0=-2.2, y0=-3.0, theta=th, x_max=2.2, step_size=0.004,
            )
            return make_sampled_curve(t_ax, xs2, ys2, color=col, stroke_width=2.9, y_bounds=(-3.2, 3.2))

        t_cur = _rk42_curve(0.0, EMERALD_GOOD)
        ang_txt = mono_text("Launch angle θ =  0°  (flat floor!)", font_size=16, color=EMERALD_GOOD, weight="BOLD").move_to(angle_pill_bg)

        self.play(FadeIn(y2_eq, shift=DOWN * 0.15), run_time=0.6)
        self.play(
            FadeIn(d2_grid), Create(d2_ax), FadeIn(d2_lbl), Create(d2_curve), FadeIn(y2_k_box),
            FadeIn(t_grid), Create(t_ax), Create(t_exact), FadeIn(angle_pill_bg), FadeIn(ang_txt),
            Create(t_cur),
            run_time=1.0,
        )
        self.wait(0.7)

        for deg, msg, col in [
            (18.0, "Launch angle θ = +18°  (tilted +tan θ)", AMBER_ACCENT),
            (-20.0, "Launch angle θ = -20°  (tilted -tan θ)", CORAL_BAD),
            (0.0, "Launch angle θ =  0°  (exact staircase!)", EMERALD_GOOD),
        ]:
            new_c = _rk42_curve(deg, col)
            new_t = mono_text(msg, font_size=16, color=col, weight="BOLD").move_to(angle_pill_bg)
            self.play(
                Transform(t_cur, new_c),
                angle_pill_bg.animate.set_stroke(col),
                FadeTransform(ang_txt, new_t),
                run_time=0.85,
            )
            ang_txt = new_t
            self.wait(0.55)

        self.end_beat(default_wait=1.4)
        self.clear_stage()
