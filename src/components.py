"""Reusable polished Manim UI and plotting components."""

from __future__ import annotations

from pathlib import Path
from typing import Callable, Iterable, List, Optional, Sequence, Tuple
import numpy as np

from manim import (
    Axes,
    Circle,
    DashedLine,
    Dot,
    DOWN,
    Group,
    ImageMobject,
    LEFT,
    Line,
    MathTex,
    ORIGIN,
    RIGHT,
    RoundedRectangle,
    UP,
    UL,
    UR,
    VGroup,
    VMobject,
)

from .style import (
    AMBER_ACCENT,
    ASSETS_CROPS_DIR,
    AXIS_COLOR,
    BG_COLOR,
    BORDER_SUBTLE,
    CORAL_BAD,
    CYAN_MAIN,
    EMERALD_GOOD,
    GOLD_EXACT,
    GRID_COLOR,
    SURFACE_BG,
    SURFACE_ELEVATED,
    TEXT_MUTED,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
    TOP_BAR_Y,
    mono_text,
    mtex,
    ui_text,
)


def make_top_badge(chapter_label: str, section_title: str) -> VGroup:
    """Subtle top-left chapter breadcrumb pill that stays clear of the subtitle zone."""
    pill_text = ui_text(f"{chapter_label}  |  {section_title}", font_size=19, color=TEXT_SECONDARY)
    bg = RoundedRectangle(
        corner_radius=0.14,
        width=pill_text.width + 0.42,
        height=pill_text.height + 0.22,
        fill_color=SURFACE_BG,
        fill_opacity=0.92,
        stroke_color=BORDER_SUBTLE,
        stroke_width=1.4,
    )
    pill_text.move_to(bg)
    badge = VGroup(bg, pill_text)
    badge.to_edge(LEFT, buff=0.45)
    badge.set_y(TOP_BAR_Y)
    return badge


def make_chapter_title_card(
    chapter_tag: str, title: str, subtitle: str = "", accent: str = CYAN_MAIN
) -> VGroup:
    """Clean centered chapter opener card (stays safely above the subtitle zone)."""
    tag = ui_text(chapter_tag.upper(), font_size=22, color=accent, weight="BOLD")
    main_t = ui_text(title, font_size=48, color=TEXT_PRIMARY, weight="BOLD")
    if main_t.width > 12.2:
        main_t.scale_to_fit_width(12.2)
    accent_line = Line(LEFT * 2.2, RIGHT * 2.2, color=accent, stroke_width=3.5)
    items = [tag, main_t, accent_line]
    if subtitle:
        sub = ui_text(subtitle, font_size=25, color=TEXT_SECONDARY)
        if sub.width > 11.8:
            sub.scale_to_fit_width(11.8)
        items.append(sub)
    grp = VGroup(*items).arrange(DOWN, buff=0.28)
    grp.move_to([0, 0.35, 0])
    return grp


def make_formula_box(
    tex_str: str,
    color: str = TEXT_PRIMARY,
    border_color: str = BORDER_SUBTLE,
    font_size: float = 34,
    max_width: float = 11.8,
    buff_x: float = 0.45,
    buff_y: float = 0.26,
    label: Optional[str] = None,
    label_color: str = AMBER_ACCENT,
) -> VGroup:
    """Dark rounded glass box around a LaTeX formula, auto-scaled to fit `max_width`."""
    eq = mtex(tex_str, font_size=font_size, color=color)
    if eq.width > max_width - 2 * buff_x:
        eq.scale_to_fit_width(max_width - 2 * buff_x)
    rect = RoundedRectangle(
        corner_radius=0.16,
        width=eq.width + 2 * buff_x,
        height=eq.height + 2 * buff_y,
        fill_color=SURFACE_BG,
        fill_opacity=0.95,
        stroke_color=border_color,
        stroke_width=1.8,
    )
    eq.move_to(rect)
    parts = [rect, eq]
    if label:
        lbl = ui_text(label, font_size=18, color=label_color, weight="BOLD")
        lbl_bg = RoundedRectangle(
            corner_radius=0.09,
            width=lbl.width + 0.24,
            height=lbl.height + 0.12,
            fill_color=SURFACE_ELEVATED,
            fill_opacity=1.0,
            stroke_color=label_color,
            stroke_width=1.2,
        )
        lbl.move_to(lbl_bg)
        tag = VGroup(lbl_bg, lbl)
        tag.next_to(rect.get_corner(UL), RIGHT, buff=0.22)
        tag.set_y(rect.get_top()[1])
        parts.append(tag)
    return VGroup(*parts)


def make_media_card(
    crop_filename: str,
    caption: str,
    source_tag: str = "",
    tag_color: str = CYAN_MAIN,
    max_width: float = 6.2,
    max_height: float = 4.3,
) -> Group:
    """Framed documentary screenshot card from assets/crops/."""
    path = ASSETS_CROPS_DIR / crop_filename
    img = ImageMobject(str(path))
    scale = min(max_width / img.width, max_height / img.height)
    img.scale(scale)

    pad = 0.14
    cap_txt = ui_text(caption, font_size=19, color=TEXT_SECONDARY)
    if cap_txt.width > img.width + 0.2:
        cap_txt.scale_to_fit_width(img.width + 0.2)

    frame_w = img.width + 2 * pad
    frame_h = img.height + 2 * pad + cap_txt.height + 0.22

    frame = RoundedRectangle(
        corner_radius=0.16,
        width=frame_w,
        height=frame_h,
        fill_color=SURFACE_BG,
        fill_opacity=0.98,
        stroke_color=BORDER_SUBTLE,
        stroke_width=2.0,
    )
    img.move_to(frame.get_top() + DOWN * (pad + img.height / 2))
    cap_txt.next_to(img, DOWN, buff=0.14)

    items = [frame, img, cap_txt]
    if source_tag:
        t_lbl = ui_text(source_tag, font_size=16, color=BG_COLOR, weight="BOLD")
        t_bg = RoundedRectangle(
            corner_radius=0.08,
            width=t_lbl.width + 0.24,
            height=t_lbl.height + 0.12,
            fill_color=tag_color,
            fill_opacity=0.95,
            stroke_width=0,
        )
        t_lbl.move_to(t_bg)
        pill = VGroup(t_bg, t_lbl)
        pill.next_to(frame.get_corner(UR), LEFT, buff=0.18)
        pill.set_y(frame.get_top()[1])
        items.append(pill)

    return Group(*items)


def make_code_card(
    lines: Sequence[Tuple[str, str]],
    title: str = "",
    font_size: float = 17,
    max_width: float = 6.6,
    line_spacing: float = 0.26,
) -> Tuple[VGroup, List[VMobject]]:
    """Lightweight syntax-colored monospace code card with per-line highlight handles."""
    line_mobs = []
    for text_line, col in lines:
        # Preserve leading indentation cleanly
        lead = len(text_line) - len(text_line.lstrip(" "))
        content = text_line.lstrip(" ") or " "
        m = mono_text(content, font_size=font_size, color=col)
        m.shift(RIGHT * (lead * font_size * 0.0085))
        line_mobs.append(m)

    # Align all lines vertically on left edge + indent offset
    for idx, m in enumerate(line_mobs):
        lead = len(lines[idx][0]) - len(lines[idx][0].lstrip(" "))
        m.to_edge(LEFT, buff=0)
        m.shift(RIGHT * (lead * font_size * 0.0088))
        m.set_y(-idx * line_spacing)

    code_grp = VGroup(*line_mobs)
    if code_grp.width > max_width - 0.55:
        code_grp.scale_to_fit_width(max_width - 0.55)

    pad_x, pad_y = 0.28, 0.26
    header_h = 0.36 if title else 0.0
    bg = RoundedRectangle(
        corner_radius=0.14,
        width=code_grp.width + 2 * pad_x,
        height=code_grp.height + 2 * pad_y + header_h,
        fill_color="#111622",
        fill_opacity=0.97,
        stroke_color=BORDER_SUBTLE,
        stroke_width=1.6,
    )
    code_grp.move_to(bg.get_center() + DOWN * (header_h / 2))

    parts = [bg, code_grp]
    if title:
        t = mono_text(title, font_size=15, color=TEXT_MUTED)
        t.next_to(bg.get_corner(UL), RIGHT, buff=0.22)
        t.shift(DOWN * 0.22)
        sep = Line(
            bg.get_left() + UP * (bg.height / 2 - header_h),
            bg.get_right() + UP * (bg.height / 2 - header_h),
            color=BORDER_SUBTLE,
            stroke_width=1.0,
        )
        parts.extend([sep, t])

    return VGroup(*parts), line_mobs


def make_axes(
    x_range: Tuple[float, float, float],
    y_range: Tuple[float, float, float],
    x_length: float = 8.4,
    y_length: float = 4.6,
    include_numbers: bool = True,
    font_size: float = 20,
) -> Axes:
    """Consistent dark-slate coordinate axes."""
    ax = Axes(
        x_range=list(x_range),
        y_range=list(y_range),
        x_length=x_length,
        y_length=y_length,
        tips=False,
        axis_config={
            "color": AXIS_COLOR,
            "stroke_width": 1.8,
            "include_numbers": include_numbers,
            "font_size": font_size,
            "decimal_number_config": {"num_decimal_places": 0, "color": TEXT_MUTED},
            "tick_size": 0.06,
        },
    )
    return ax


def make_grid_lines(ax: Axes, color: str = GRID_COLOR, stroke_width: float = 0.8) -> VGroup:
    """Subtle background grid aligned with axis ticks."""
    lines = VGroup()
    xmin, xmax, xstep = ax.x_range
    ymin, ymax, ystep = ax.y_range
    xs = np.arange(xmin, xmax + 1e-9, xstep)
    ys = np.arange(ymin, ymax + 1e-9, ystep)
    for x in xs:
        if abs(x) < 1e-9:
            continue
        lines.add(Line(ax.c2p(x, ymin), ax.c2p(x, ymax), color=color, stroke_width=stroke_width))
    for y in ys:
        if abs(y) < 1e-9:
            continue
        lines.add(Line(ax.c2p(xmin, y), ax.c2p(xmax, y), color=color, stroke_width=stroke_width))
    return lines


def make_exact_floor_segments(
    ax: Axes,
    x_min: float,
    x_max: float,
    color: str = GOLD_EXACT,
    dashed: bool = True,
    stroke_width: float = 2.2,
    show_endpoints: bool = False,
) -> VGroup:
    """Draw exact piecewise floor(x) segments without bogus vertical connectors."""
    grp = VGroup()
    k_start = int(np.floor(x_min))
    k_end = int(np.ceil(x_max))
    ymin, ymax = ax.y_range[0], ax.y_range[1]
    for k in range(k_start, k_end):
        a = max(float(k), x_min)
        b = min(float(k + 1), x_max)
        if b <= a or k < ymin or k > ymax:
            continue
        p1, p2 = ax.c2p(a, k), ax.c2p(b, k)
        if dashed:
            seg = DashedLine(p1, p2, color=color, stroke_width=stroke_width, dash_length=0.1)
        else:
            seg = Line(p1, p2, color=color, stroke_width=stroke_width)
        grp.add(seg)
        if show_endpoints:
            if a == float(k):
                grp.add(Dot(p1, radius=0.045, color=color))
            if b == float(k + 1):
                grp.add(Circle(radius=0.045, color=color, fill_color=BG_COLOR, fill_opacity=1.0, stroke_width=1.8).move_to(p2))
    return grp


def make_sampled_curve(
    ax: Axes,
    xs: np.ndarray,
    ys: np.ndarray,
    color: str = CYAN_MAIN,
    stroke_width: float = 2.8,
    y_bounds: Optional[Tuple[float, float]] = None,
    jump_threshold: Optional[float] = None,
) -> VGroup:
    """Plot pre-sampled (xs, ys), automatically splitting on NaN, out-of-bounds, or jumps."""
    if y_bounds is None:
        y_bounds = (ax.y_range[0], ax.y_range[1])
    lo, hi = y_bounds

    curves = VGroup()
    seg_pts: List[np.ndarray] = []

    def _flush() -> None:
        if len(seg_pts) >= 2:
            m = VMobject(color=color, stroke_width=stroke_width)
            m.set_points_as_corners(seg_pts)
            curves.add(m)
        seg_pts.clear()

    prev_y: Optional[float] = None
    for xv, yv in zip(xs, ys):
        valid = np.isfinite(xv) and np.isfinite(yv) and (lo <= yv <= hi)
        if valid and jump_threshold is not None and prev_y is not None:
            if abs(yv - prev_y) > jump_threshold:
                _flush()
        if valid:
            seg_pts.append(ax.c2p(float(xv), float(yv)))
            prev_y = float(yv)
        else:
            _flush()
            prev_y = None
    _flush()
    return curves


def plot_function_clean(
    ax: Axes,
    func: Callable[[np.ndarray], np.ndarray],
    x_min: Optional[float] = None,
    x_max: Optional[float] = None,
    samples: int = 1200,
    color: str = CYAN_MAIN,
    stroke_width: float = 2.8,
    discontinuities: Optional[Iterable[float]] = None,
    disc_pad: float = 0.004,
    y_bounds: Optional[Tuple[float, float]] = None,
    jump_threshold: Optional[float] = None,
) -> VGroup:
    """Plot y = func(x) cleanly, avoiding vertical glitch lines across discontinuities."""
    if x_min is None:
        x_min = float(ax.x_range[0])
    if x_max is None:
        x_max = float(ax.x_range[1])

    if not discontinuities:
        xs = np.linspace(x_min, x_max, samples)
        ys = np.asarray(func(xs), dtype=float)
        return make_sampled_curve(
            ax, xs, ys, color=color, stroke_width=stroke_width,
            y_bounds=y_bounds, jump_threshold=jump_threshold
        )

    cuts = sorted(d for d in discontinuities if x_min < d < x_max)
    intervals = []
    cur = x_min
    for d in cuts:
        if d - disc_pad > cur:
            intervals.append((cur, d - disc_pad))
        cur = d + disc_pad
    if x_max > cur:
        intervals.append((cur, x_max))

    grp = VGroup()
    total_span = max(x_max - x_min, 1e-6)
    for a, b in intervals:
        n_seg = max(40, int(samples * (b - a) / total_span))
        xs = np.linspace(a, b, n_seg)
        ys = np.asarray(func(xs), dtype=float)
        grp.add(
            make_sampled_curve(
                ax, xs, ys, color=color, stroke_width=stroke_width,
                y_bounds=y_bounds, jump_threshold=jump_threshold
            )
        )
    return grp


def make_graphwar_board(
    width: float = 9.0,
    height: float = 5.1,
    x_range: Tuple[float, float, float] = (-25, 25, 5),
    y_range: Tuple[float, float, float] = (-15, 15, 5),
    obstacles: Sequence[Tuple[float, float, float]] = (),
    shooter: Tuple[float, float] = (-18.0, -4.0),
    targets: Sequence[Tuple[float, float]] = ((14.0, 5.0),),
    mode_label: str = "y =",
    formula_text: str = "",
) -> dict:
    """Stylized dark-mode Graphwar arena with authentic proportions & soldier/obstacle markers."""
    outer = RoundedRectangle(
        corner_radius=0.18,
        width=width,
        height=height,
        fill_color="#121822",
        fill_opacity=0.98,
        stroke_color=BORDER_SUBTLE,
        stroke_width=2.0,
    )
    bar_h = 0.54
    arena_h = height - bar_h - 0.16
    arena_w = width - 0.24

    ax = Axes(
        x_range=list(x_range),
        y_range=list(y_range),
        x_length=arena_w,
        y_length=arena_h,
        tips=False,
        axis_config={
            "color": "#55647B",
            "stroke_width": 1.4,
            "include_numbers": False,
            "tick_size": 0.04,
        },
    )
    ax.move_to(outer.get_top() + DOWN * (0.08 + arena_h / 2))
    grid = make_grid_lines(ax, color="#1B2330", stroke_width=0.7)

    # Coordinate range markers (-25, 25, -15, 15)
    bounds_lbls = VGroup(
        mono_text(f"{int(x_range[0])}", font_size=13, color=TEXT_MUTED).next_to(ax.c2p(x_range[0], 0), RIGHT, buff=0.06).shift(UP * 0.14),
        mono_text(f"{int(x_range[1])}", font_size=13, color=TEXT_MUTED).next_to(ax.c2p(x_range[1], 0), LEFT, buff=0.06).shift(UP * 0.14),
        mono_text(f"{int(y_range[1])}", font_size=13, color=TEXT_MUTED).next_to(ax.c2p(0, y_range[1]), DOWN, buff=0.05).shift(RIGHT * 0.18),
        mono_text(f"{int(y_range[0])}", font_size=13, color=TEXT_MUTED).next_to(ax.c2p(0, y_range[0]), UP, buff=0.05).shift(RIGHT * 0.22),
    )

    # Obstacles (dark slate circles with subtle rim so they pop on dark board)
    obs_group = VGroup()
    unit_x = ax.x_length / (x_range[1] - x_range[0])
    for ox, oy, r in obstacles:
        c = Circle(
            radius=r * unit_x,
            fill_color="#06080D",
            fill_opacity=0.96,
            stroke_color="#3B475C",
            stroke_width=1.6,
        ).move_to(ax.c2p(ox, oy))
        obs_group.add(c)

    # Shooter soldier (left, glowing cyan/amber ring)
    s_pos = ax.c2p(*shooter)
    shooter_mob = VGroup(
        Circle(radius=0.16, color=AMBER_ACCENT, fill_opacity=0.2, stroke_width=2.2),
        Dot(ORIGIN, radius=0.09, color=AMBER_ACCENT),
    ).move_to(s_pos)

    # Enemy target soldiers (right, coral)
    target_mobs = VGroup()
    for tx, ty in targets:
        t_mob = VGroup(
            Circle(radius=0.15, color=CORAL_BAD, fill_opacity=0.18, stroke_width=2.0),
            Dot(ORIGIN, radius=0.085, color=CORAL_BAD),
        ).move_to(ax.c2p(tx, ty))
        target_mobs.add(t_mob)

    # Bottom Graphwar input bar
    bar_bg = RoundedRectangle(
        corner_radius=0.08,
        width=width - 0.3,
        height=bar_h - 0.08,
        fill_color="#0B0F16",
        fill_opacity=1.0,
        stroke_color="#2A3548",
        stroke_width=1.3,
    )
    bar_bg.move_to(outer.get_bottom() + UP * (bar_h / 2 + 0.04))
    mode_txt = mono_text(mode_label, font_size=18, color=AMBER_ACCENT, weight="BOLD")
    mode_txt.next_to(bar_bg.get_left(), RIGHT, buff=0.18)
    expr_txt = mono_text(formula_text or " ", font_size=16, color=TEXT_PRIMARY)
    max_expr_w = bar_bg.width - mode_txt.width - 1.55
    if expr_txt.width > max_expr_w:
        expr_txt.scale_to_fit_width(max_expr_w)
    expr_txt.next_to(mode_txt, RIGHT, buff=0.14)

    fire_lbl = ui_text("FIRE", font_size=15, color=BG_COLOR, weight="BOLD")
    fire_btn = RoundedRectangle(
        corner_radius=0.08,
        width=0.92,
        height=bar_h - 0.18,
        fill_color=EMERALD_GOOD,
        fill_opacity=0.95,
        stroke_width=0,
    )
    fire_btn.next_to(bar_bg.get_right(), LEFT, buff=0.08)
    fire_lbl.move_to(fire_btn)
    fire_grp = VGroup(fire_btn, fire_lbl)

    board = VGroup(
        outer, grid, ax, bounds_lbls, obs_group, shooter_mob, target_mobs,
        bar_bg, mode_txt, expr_txt, fire_grp
    )
    return {
        "board": board,
        "axes": ax,
        "shooter": shooter_mob,
        "targets": target_mobs,
        "obstacles": obs_group,
        "expr": expr_txt,
        "mode_txt": mode_txt,
        "bar_bg": bar_bg,
        "fire_btn": fire_grp,
    }
