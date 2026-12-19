"""Minimalist 3Blue1Brown-style plotting, Graphwar arena, and media helpers.

Design rules:
- Pure #000000 black background, zero rounded cards, zero corner pill badges.
- LaTeX Computer Modern serif (`Tex` / `MathTex`) for headings & labels.
- Single-VMobject continuous curve plotting so `Transform` always morphs vertices
  smoothly in place without ever shrinking or splitting submobjects.
- Exact 1:1 isotropic aspect ratio for Graphwar arenas so drawn obstacle circles
  match mathematical collision geometry pixel-for-pixel.
"""

from __future__ import annotations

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
    ORIGIN,
    Rectangle,
    RIGHT,
    UP,
    VGroup,
    VMobject,
)

from .style import (
    ASSETS_CROPS_DIR,
    BG_COLOR,
    BLUE,
    GOLD,
    GRAY_AXIS,
    GRAY_DIM,
    GRAY_LIGHT,
    GRID_BLUE,
    RED,
    WHITE,
    YELLOW,
    code_text,
    mtex,
    serif,
)


def mtex_with_marked_x(marked_tex: str, font_size: float = 32, color: str = WHITE) -> Tuple[VMobject, List[VMobject]]:
    """Build a MathTex where every `@x` occurrence is located cleanly even inside \\frac / \\sqrt.

    Returns (eq_mobject, list_of_x_glyph_mobjects).
    """
    full_tex = marked_tex.replace("@x", "x")
    ghost_tex = marked_tex.replace("@x", r"\phantom{x}")
    eq = mtex(full_tex, font_size=font_size, color=color)
    # Sentinel '|' aligns both compiled SVGs to exact glyph coordinates even if leading token is @x
    m_pad = mtex(r"| " + full_tex, font_size=font_size)
    g_pad = mtex(r"| " + ghost_tex, font_size=font_size)
    g_pad.shift(m_pad[0][0].get_center() - g_pad[0][0].get_center())
    g_pts = np.array([sub.get_center()[:2] for sub in g_pad[0][1:]])
    x_glyphs: List[VMobject] = []
    for idx, sub in enumerate(m_pad[0][1:]):
        c = sub.get_center()[:2]
        if len(g_pts) == 0 or np.linalg.norm(g_pts - c, axis=1).min() > 1e-2:
            if idx < len(eq[0]):
                x_glyphs.append(eq[0][idx])
    return eq, x_glyphs


def make_section_heading(title: str, y: float = 3.35, color: str = WHITE, line_width: float = 5.2) -> VGroup:
    """Clean 3B1B-style heading: plain serif text + one thin horizontal underline."""
    txt = serif(title, font_size=40, color=color)
    underline = Line(LEFT * (line_width / 2), RIGHT * (line_width / 2), color=GRAY_AXIS, stroke_width=1.4)
    grp = VGroup(txt, underline).arrange(DOWN, buff=0.14)
    grp.move_to([0, y, 0])
    return grp


def make_screenshot(
    crop_filename: str,
    caption: str = "",
    max_width: float = 8.5,
    max_height: float = 4.5,
) -> Group:
    """Minimal 3B1B image frame: razor-sharp thin white border, zero cards or pills."""
    img = ImageMobject(str(ASSETS_CROPS_DIR / crop_filename))
    scale = min(max_width / img.width, max_height / img.height)
    img.scale(scale)
    border = Rectangle(
        width=img.width + 0.04,
        height=img.height + 0.04,
        stroke_color=GRAY_LIGHT,
        stroke_width=1.5,
        fill_opacity=0.0,
    ).move_to(img)
    items = [img, border]
    if caption:
        cap = serif(caption, font_size=26, color=GRAY_LIGHT)
        cap.next_to(border, DOWN, buff=0.22)
        items.append(cap)
    return Group(*items)


def make_axes(
    x_range: Tuple[float, float, float],
    y_range: Tuple[float, float, float],
    x_length: float = 9.0,
    y_length: float = 4.8,
    include_numbers: bool = True,
    font_size: float = 22,
) -> Axes:
    """Clean 3B1B coordinate axes on pure black."""
    return Axes(
        x_range=list(x_range),
        y_range=list(y_range),
        x_length=x_length,
        y_length=y_length,
        tips=False,
        axis_config={
            "color": GRAY_LIGHT,
            "stroke_width": 1.8,
            "include_numbers": include_numbers,
            "font_size": font_size,
            "decimal_number_config": {"num_decimal_places": 0, "color": GRAY_AXIS},
            "tick_size": 0.06,
        },
    )


def make_blue_grid(ax: Axes, color: str = GRID_BLUE, stroke_width: float = 0.9) -> VGroup:
    """Classic 3B1B subtle deep-blue coordinate gridlines."""
    lines = VGroup()
    xmin, xmax, xstep = ax.x_range
    ymin, ymax, ystep = ax.y_range
    for x in np.arange(xmin, xmax + 1e-9, xstep):
        if abs(x) < 1e-9:
            continue
        lines.add(Line(ax.c2p(x, ymin), ax.c2p(x, ymax), color=color, stroke_width=stroke_width))
    for y in np.arange(ymin, ymax + 1e-9, ystep):
        if abs(y) < 1e-9:
            continue
        lines.add(Line(ax.c2p(xmin, y), ax.c2p(xmax, y), color=color, stroke_width=stroke_width))
    return lines


def make_exact_floor_segments(
    ax: Axes,
    x_min: float,
    x_max: float,
    color: str = GOLD,
    dashed: bool = True,
    stroke_width: float = 2.4,
    show_endpoints: bool = False,
) -> VGroup:
    """Exact piecewise floor(x) segments without vertical connector glitches."""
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
            seg = DashedLine(p1, p2, color=color, stroke_width=stroke_width, dash_length=0.11)
        else:
            seg = Line(p1, p2, color=color, stroke_width=stroke_width)
        grp.add(seg)
        if show_endpoints:
            if a == float(k):
                grp.add(Dot(p1, radius=0.05, color=color))
            if b == float(k + 1):
                grp.add(
                    Circle(
                        radius=0.05, color=color, fill_color=BG_COLOR, fill_opacity=1.0, stroke_width=2.0
                    ).move_to(p2)
                )
    return grp


def plot_continuous_curve(
    ax: Axes,
    func: Callable[[np.ndarray], np.ndarray],
    x_min: Optional[float] = None,
    x_max: Optional[float] = None,
    samples: int = 1200,
    color: str = BLUE,
    stroke_width: float = 3.0,
    y_clamp: Optional[Tuple[float, float]] = None,
) -> VMobject:
    """ALWAYS returns ONE single VMobject on a fixed uniform x-grid.

    Use this whenever transforming curves (Fourier N, arctan tries, eps sweeps,
    fixed-point iterations, Rademacher, ODE) so `Transform(c1, c2)` interpolates
    every point strictly vertically in place with zero collapsing artifacts!
    """
    if x_min is None:
        x_min = float(ax.x_range[0])
    if x_max is None:
        x_max = float(ax.x_range[1])
    if y_clamp is None:
        y_clamp = (float(ax.y_range[0]), float(ax.y_range[1]))

    xs = np.linspace(x_min, x_max, samples)
    ys = np.asarray(func(xs), dtype=float)
    ys = np.nan_to_num(ys, nan=0.0, posinf=y_clamp[1], neginf=y_clamp[0])
    ys = np.clip(ys, y_clamp[0], y_clamp[1])

    pts = [ax.c2p(float(x), float(y)) for x, y in zip(xs, ys)]
    curve = VMobject(color=color, stroke_width=stroke_width)
    curve.set_points_as_corners(pts)
    return curve


def make_sampled_curve(
    ax: Axes,
    xs: np.ndarray,
    ys: np.ndarray,
    color: str = BLUE,
    stroke_width: float = 3.0,
    y_bounds: Optional[Tuple[float, float]] = None,
) -> VMobject:
    """Single-VMobject curve from pre-sampled (xs, ys) trajectory (e.g., Graphwar shot)."""
    if y_bounds is None:
        y_bounds = (float(ax.y_range[0]), float(ax.y_range[1]))
    mask = np.isfinite(xs) & np.isfinite(ys) & (ys >= y_bounds[0]) & (ys <= y_bounds[1])
    pts = [ax.c2p(float(x), float(y)) for x, y in zip(xs[mask], ys[mask])]
    m = VMobject(color=color, stroke_width=stroke_width)
    if len(pts) >= 2:
        m.set_points_as_corners(pts)
    return m


def plot_discontinuous_curve(
    ax: Axes,
    func: Callable[[np.ndarray], np.ndarray],
    discontinuities: Iterable[float],
    x_min: Optional[float] = None,
    x_max: Optional[float] = None,
    samples: int = 1200,
    disc_pad: float = 0.008,
    color: str = BLUE,
    stroke_width: float = 3.0,
    y_bounds: Optional[Tuple[float, float]] = None,
) -> VGroup:
    """Plot a function with explicit vertical asymptotes/jumps cleanly split."""
    if x_min is None:
        x_min = float(ax.x_range[0])
    if x_max is None:
        x_max = float(ax.x_range[1])
    if y_bounds is None:
        y_bounds = (float(ax.y_range[0]), float(ax.y_range[1]))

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
    span = max(x_max - x_min, 1e-6)
    for a, b in intervals:
        n_seg = max(50, int(samples * (b - a) / span))
        xs = np.linspace(a, b, n_seg)
        ys = np.asarray(func(xs), dtype=float)
        # Split sub-segments wherever out-of-bounds
        seg_pts: List[np.ndarray] = []
        for xv, yv in zip(xs, ys):
            if np.isfinite(yv) and y_bounds[0] <= yv <= y_bounds[1]:
                seg_pts.append(ax.c2p(float(xv), float(yv)))
            else:
                if len(seg_pts) >= 2:
                    m = VMobject(color=color, stroke_width=stroke_width)
                    m.set_points_as_corners(seg_pts)
                    grp.add(m)
                seg_pts = []
        if len(seg_pts) >= 2:
            m = VMobject(color=color, stroke_width=stroke_width)
            m.set_points_as_corners(seg_pts)
            grp.add(m)
    return grp


def make_graphwar_plane(
    x_length: float = 9.5,
    x_range: Tuple[float, float, float] = (-25, 25, 5),
    y_range: Tuple[float, float, float] = (-15, 15, 5),
    obstacles: Sequence[Tuple[float, float, float]] = (),
    shooter: Tuple[float, float] = (-19.0, -4.0),
    targets: Sequence[Tuple[float, float]] = ((16.0, 4.0),),
    center: Tuple[float, float, float] = (0.0, 0.45, 0.0),
) -> dict:
    """Minimalist, mathematically exact 1:1 isotropic Graphwar battlefield on pure black.

    Enforces `unit_x == unit_y` so circular obstacles of data radius `r` are true
    geometric circles matching `simulate_gw1_normal` collision detection 100%!
    """
    x_span = float(x_range[1] - x_range[0])
    y_span = float(y_range[1] - y_range[0])
    y_length = x_length * (y_span / x_span)  # Exact 1:1 isotropic scaling!
    unit = x_length / x_span

    ax = Axes(
        x_range=list(x_range),
        y_range=list(y_range),
        x_length=x_length,
        y_length=y_length,
        tips=False,
        axis_config={
            "color": GRAY_AXIS,
            "stroke_width": 1.6,
            "include_numbers": False,
            "tick_size": 0.05,
        },
    ).move_to(list(center))

    grid = make_blue_grid(ax, color="#143242", stroke_width=0.75)
    frame = Rectangle(
        width=x_length,
        height=y_length,
        stroke_color=GRAY_DIM,
        stroke_width=1.4,
        fill_opacity=0.0,
    ).move_to(ax)

    # Minimal corner axis labels (-25, 25, 15, -15)
    edge_lbls = VGroup(
        serif(f"{int(x_range[0])}", font_size=20, color=GRAY_AXIS).next_to(ax.c2p(x_range[0], 0), LEFT, buff=0.12),
        serif(f"{int(x_range[1])}", font_size=20, color=GRAY_AXIS).next_to(ax.c2p(x_range[1], 0), RIGHT, buff=0.12),
        serif(f"{int(y_range[1])}", font_size=20, color=GRAY_AXIS).next_to(ax.c2p(0, y_range[1]), UP, buff=0.10),
        serif(f"{int(y_range[0])}", font_size=20, color=GRAY_AXIS).next_to(ax.c2p(0, y_range[0]), DOWN, buff=0.10),
    )

    # Solid circular obstacles — dark charcoal fill + crisp light rim so they read unmistakably on #000000
    obs_group = VGroup()
    for ox, oy, r in obstacles:
        c = Circle(
            radius=r * unit,
            fill_color="#1C1F26",
            fill_opacity=1.0,
            stroke_color=GRAY_LIGHT,
            stroke_width=1.6,
        ).move_to(ax.c2p(ox, oy))
        obs_group.add(c)

    # Shooter (left, gold/yellow) & enemy targets (right, red)
    shooter_mob = VGroup(
        Circle(radius=0.15, color=YELLOW, fill_opacity=0.18, stroke_width=2.0),
        Dot(ORIGIN, radius=0.075, color=YELLOW),
    ).move_to(ax.c2p(*shooter))

    target_mobs = VGroup()
    for tx, ty in targets:
        tm = VGroup(
            Circle(radius=0.15, color=RED, fill_opacity=0.18, stroke_width=2.0),
            Dot(ORIGIN, radius=0.075, color=RED),
        ).move_to(ax.c2p(tx, ty))
        target_mobs.add(tm)

    plane = VGroup(grid, ax, frame, edge_lbls, obs_group, shooter_mob, target_mobs)
    return {
        "plane": plane,
        "axes": ax,
        "grid": grid,
        "frame": frame,
        "edge_lbls": edge_lbls,
        "obstacles": obs_group,
        "shooter": shooter_mob,
        "targets": target_mobs,
        "unit": unit,
    }
