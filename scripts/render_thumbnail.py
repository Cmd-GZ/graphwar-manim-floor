#!/usr/bin/env python3
"""Render crisp 1920x1080 3Blue1Brown-style Scheme B thumbnails directly via Manim CE.

Produces three publication-ready 16:9 PNGs in `outputs/final_1080p60/thumbnails/`:
  - thumb_b1_pure_math.png   : Pure 3B1B math poster (zero title text, edge-to-edge 1:1 grid,
                               glowing golden floor(x) + smooth green wave + 4-x formula)
  - thumb_b2_youtube_en.png  : YouTube English edition (Computer Modern serif title +
                               glowing staircase & 4-x formula, bottom-right safe for 23:06 badge)
  - thumb_b3_bilibili_zh.png : Bilibili Chinese edition (Source Han Sans CN title + glowing math)
"""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

from manim import (
    Axes,
    Circle,
    Dot,
    DOWN,
    LEFT,
    Line,
    MathTex,
    Rectangle,
    RIGHT,
    Scene,
    Tex,
    TexTemplate,
    UP,
    VGroup,
)

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.components import make_blue_grid, plot_continuous_curve
from src.math_utils import floor_final_4x
from src.style import (
    BG_COLOR,
    BLUE,
    GOLD,
    GRAY_AXIS,
    GREEN,
    WHITE,
    YELLOW,
    mtex,
    serif,
)

OUT_DIR = ROOT / "outputs" / "final_1080p60" / "thumbnails"

ZH_TEMPLATE = TexTemplate(
    tex_compiler="xelatex",
    output_format=".xdv",
    preamble=r"""
\usepackage{amsmath}
\usepackage{amssymb}
\usepackage{fontspec}
\usepackage{xeCJK}
\setmainfont{Noto Sans}
\setCJKmainfont{Source Han Sans CN}
""",
)


def _build_full_bleed_stage(
    x_shift: float = 0.0,
    y_shift: float = 0.0,
    m_val: float = 28.0,
    grid_opacity: float = 0.44,
    unit: float = 1.48,
):
    """Edge-to-edge 1:1 3B1B grid + glowing golden floor(x) + smooth green 4-x curve."""
    x_half = 8
    y_half = 5
    ax = Axes(
        x_range=(-x_half, x_half, 1),
        y_range=(-y_half, y_half, 1),
        x_length=2 * x_half * unit,
        y_length=2 * y_half * unit,
        tips=False,
        axis_config={
            "color": GRAY_AXIS,
            "stroke_width": 2.0,
            "include_numbers": False,
            "include_ticks": True,
            "tick_size": 0.08,
        },
    ).move_to([x_shift, y_shift, 0])

    grid = make_blue_grid(ax, show_minor=True)
    for m in grid.family_members_with_points():
        m.set_stroke(opacity=m.get_stroke_opacity() * grid_opacity / 0.55)
    for m in ax.family_members_with_points():
        m.set_stroke(opacity=0.62)

    # Smooth 4-x champion curve (M=28: visibly rounded corners without mid-jump wobble)
    fn = lambda x: floor_final_4x(x, M=m_val)
    glow_outer = plot_continuous_curve(ax, fn, x_min=-6.5, x_max=6.5, samples=3600, color=GREEN, stroke_width=14.0)
    glow_outer.set_stroke(opacity=0.18)
    glow_mid = plot_continuous_curve(ax, fn, x_min=-6.5, x_max=6.5, samples=3600, color=GREEN, stroke_width=8.2)
    glow_mid.set_stroke(opacity=0.35)
    wave = plot_continuous_curve(ax, fn, x_min=-6.5, x_max=6.5, samples=3600, color=GREEN, stroke_width=4.4)

    # Ideal golden floor(x) with crisp open/closed endpoints
    floor_segs = VGroup()
    for k in range(-6, 6):
        p0 = ax.c2p(k, k)
        p1 = ax.c2p(k + 1, k)
        floor_segs.add(Line(p0, p1, color=GOLD, stroke_width=12.0, stroke_opacity=0.16))
        floor_segs.add(Line(p0, p1, color=GOLD, stroke_width=5.2, stroke_opacity=0.96))
        floor_segs.add(Dot(p0, radius=0.088, color=GOLD, fill_opacity=1.0))
        floor_segs.add(
            Circle(radius=0.088, color=GOLD, stroke_width=3.0, fill_color=BG_COLOR, fill_opacity=1.0).move_to(p1)
        )

    return VGroup(grid, ax, glow_outer, glow_mid, wave, floor_segs)


def _formula_4x(font_size: float = 48) -> MathTex:
    """The iconic 4-x champion formula with gold floor(x) and 4 glowing yellow x's."""
    eq = mtex(
        r"\lfloor x \rfloor", r"\approx",
        r"{x} - \tfrac{1}{2} + \frac{\pi\left(1 - \frac{2}{1 + e^{M\sin(\pi {x})}}\right)^2}"
        r"{\tan(\pi {x})\left(4 + \sqrt{34 + \left(\frac{2\pi}{\tan(\pi {x})}\right)^2}\right)}",
        font_size=font_size,
        tex_to_color_map={"{x}": YELLOW},
    )
    eq[0].set_color(GOLD)
    return eq


def _horizontal_fade_scrim(x_solid_end: float, x_fade_end: float, max_opacity: float = 0.92, steps: int = 28) -> VGroup:
    """Seamless multi-strip left-to-right pure-black vignette (zero visible box edge)."""
    grp = VGroup()
    left_edge = -7.3
    solid_w = x_solid_end - left_edge
    if solid_w > 0:
        grp.add(
            Rectangle(
                width=solid_w,
                height=8.4,
                fill_color=BG_COLOR,
                fill_opacity=max_opacity,
                stroke_width=0,
            ).move_to([(left_edge + x_solid_end) / 2, 0, 0])
        )
    span = x_fade_end - x_solid_end
    strip_w = span / steps
    for i in range(steps):
        t = (i + 0.5) / steps
        # Smooth cubic ease-out fade to 0
        alpha = max_opacity * ((1.0 - t) ** 2.2)
        cx = x_solid_end + (i + 0.5) * strip_w
        grp.add(
            Rectangle(
                width=strip_w + 0.015,
                height=8.4,
                fill_color=BG_COLOR,
                fill_opacity=alpha,
                stroke_width=0,
            ).move_to([cx, 0, 0])
        )
    return grp


def _top_fade_scrim(y_solid_start: float, y_fade_end: float, max_opacity: float = 0.92, steps: int = 28) -> VGroup:
    """Seamless multi-strip top-to-bottom pure-black vignette (zero visible box edge)."""
    grp = VGroup()
    top_edge = 4.2
    solid_h = top_edge - y_solid_start
    if solid_h > 0:
        grp.add(
            Rectangle(
                width=14.6,
                height=solid_h,
                fill_color=BG_COLOR,
                fill_opacity=max_opacity,
                stroke_width=0,
            ).move_to([0, (top_edge + y_solid_start) / 2, 0])
        )
    span = y_solid_start - y_fade_end
    strip_h = span / steps
    for i in range(steps):
        t = (i + 0.5) / steps
        alpha = max_opacity * ((1.0 - t) ** 2.2)
        cy = y_solid_start - (i + 0.5) * strip_h
        grp.add(
            Rectangle(
                width=14.6,
                height=strip_h + 0.015,
                fill_color=BG_COLOR,
                fill_opacity=alpha,
                stroke_width=0,
            ).move_to([0, cy, 0])
        )
    return grp


class ThumbB1PureMath(Scene):
    """Pure 3B1B math poster: zero title text, edge-to-edge grid, unobstructed steps + 4-x formula."""

    def construct(self) -> None:
        self.camera.background_color = BG_COLOR
        # Place staircase cleanly in the lower-right / center diagonal so steps shine unobstructed
        stage = _build_full_bleed_stage(x_shift=1.45, y_shift=-1.35, m_val=30.0, grid_opacity=0.45, unit=1.42)
        self.add(stage)

        # Seamless top vignette fading cleanly before the central steps
        self.add(_top_fade_scrim(y_solid_start=1.35, y_fade_end=-0.65, max_opacity=0.88))

        eq = _formula_4x(font_size=50)
        eq.scale_to_fit_width(12.2)
        eq.move_to([0.0, 2.22, 0])
        self.add(eq)


class ThumbB2YouTubeEn(Scene):
    """YouTube English Scheme B: Computer Modern serif title + glowing staircase + 4-x formula."""

    def construct(self) -> None:
        self.camera.background_color = BG_COLOR
        # Shift staircase comfortably right so every step and endpoint sits completely clear of the left text
        stage = _build_full_bleed_stage(x_shift=3.10, y_shift=-0.30, m_val=30.0, grid_opacity=0.44, unit=1.46)
        self.add(stage)
        self.add(_horizontal_fade_scrim(x_solid_end=-0.35, x_fade_end=2.55, max_opacity=0.90))

        t_main = serif(r"Building $\lfloor x \rfloor$", font_size=94, color=WHITE)
        t_sub = serif(r"from smooth waves", font_size=52, color=GOLD)
        rule = Line(LEFT * 2.5, RIGHT * 2.5, color=GRAY_AXIS, stroke_width=2.0)
        t_game = serif(r"\textit{Graphwar}", font_size=40, color=BLUE)

        header = VGroup(t_main, t_sub, rule, t_game).arrange(DOWN, aligned_edge=LEFT, buff=0.28)
        eq = _formula_4x(font_size=34)
        eq.scale_to_fit_width(6.7)
        eq.next_to(header, DOWN, aligned_edge=LEFT, buff=0.72)

        content = VGroup(header, eq)
        content.move_to([-3.25, 0.12, 0])
        self.add(content)


class ThumbB3BilibiliZh(Scene):
    """Bilibili Chinese Scheme B: crisp Source Han Sans CN title + glowing staircase & 4-x formula."""

    def construct(self) -> None:
        self.camera.background_color = BG_COLOR
        stage = _build_full_bleed_stage(x_shift=3.10, y_shift=-0.30, m_val=30.0, grid_opacity=0.44, unit=1.46)
        self.add(stage)
        self.add(_horizontal_fade_scrim(x_solid_end=-0.35, x_fade_end=2.55, max_opacity=0.90))

        t_main = Tex(r"\textbf{如何构造}\,$\lfloor x \rfloor$\textbf{？}", tex_template=ZH_TEMPLATE, font_size=84, color=WHITE)
        t_sub = Tex(r"用光滑函数拼出阶梯", tex_template=ZH_TEMPLATE, font_size=48, color=GOLD)
        rule = Line(LEFT * 2.5, RIGHT * 2.5, color=GRAY_AXIS, stroke_width=2.0)
        t_game = serif(r"\textit{Graphwar}", font_size=40, color=BLUE)

        header = VGroup(t_main, t_sub, rule, t_game).arrange(DOWN, aligned_edge=LEFT, buff=0.30)
        eq = _formula_4x(font_size=34)
        eq.scale_to_fit_width(6.7)
        eq.next_to(header, DOWN, aligned_edge=LEFT, buff=0.72)

        content = VGroup(header, eq)
        content.move_to([-3.25, 0.12, 0])
        self.add(content)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    targets = [
        ("ThumbB1PureMath", "thumb_b1_pure_math.png"),
        ("ThumbB2YouTubeEn", "thumb_b2_youtube_en.png"),
        ("ThumbB3BilibiliZh", "thumb_b3_bilibili_zh.png"),
    ]
    script_path = Path(__file__).resolve()
    for cls_name, out_name in targets:
        subprocess.run(
            [
                sys.executable, "-m", "manim",
                "-s", "-q", "h",
                "--format", "png",
                "-o", out_name,
                "--media_dir", "/tmp/manim_thumbs",
                str(script_path), cls_name,
            ],
            check=True,
        )
        src_png = Path("/tmp/manim_thumbs/images/render_thumbnail") / out_name
        dst_png = OUT_DIR / out_name
        shutil.copyfile(src_png, dst_png)
        print(f"Saved {dst_png}")


if __name__ == "__main__":
    main()
