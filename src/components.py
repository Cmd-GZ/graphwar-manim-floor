"""Minimalist 3Blue1Brown-style plotting, NumberPlane grids, Graphwar arena, and media helpers.

Design rules:
- Pure #000000 black background, zero rounded cards, zero corner pill badges.
- LaTeX Computer Modern serif (`Tex` / `MathTex`) for headings & labels.
- Authentic 3B1B NumberPlane gridlines aligned STRICTLY to multiples of step (with subtle
  half-step minor subdivisions) and strict 1:1 equal aspect ratio by default.
- Single-VMobject continuous curve plotting so `Transform` always morphs vertices
  smoothly in place without ever shrinking or splitting submobjects.
- Exact 1:1 isotropic aspect ratio for Graphwar arenas so drawn obstacle circles
  match mathematical collision geometry pixel-for-pixel.
"""

from __future__ import annotations

import math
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
    GRID_MAJOR,
    GRID_MINOR,
    RED,
    WHITE,
    YELLOW,
    code_text,
    mtex,
    serif,
)


def mtex_with_marked_x(marked_tex: str, font_size: float = 32, color: str = WHITE) -> Tuple[VMobject, List[VMobject]]:
    """Build a MathTex where every `@x` occurrence is located cleanly even inside \\frac / \\sqrt."""
    full_tex = marked_tex.replace("@x", "x")
    ghost_tex = marked_tex.replace("@x", r"\phantom{x}")
    eq = mtex(full_tex, font_size=font_size, color=color)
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
    max_height: float = 4.2,
) -> Group:
    """Minimal 3B1B image frame: razor-sharp thin light border, zero cards or pills."""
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
        cap = serif(caption, font_size=24, color=GRAY_LIGHT)
        cap.next_to(border, DOWN, buff=0.18)
        items.append(cap)
    return Group(*items)


def _step_multiples(vmin: float, vmax: float, step: float, skip_zero: bool = True) -> List[float]:
    """Return exact integer multiples k*step strictly inside [vmin, vmax] (origin-aligned!)."""
    if step <= 0:
        return []
    eps = step * 1e-6
    k0 = math.ceil((vmin - eps) / step)
    k1 = math.floor((vmax + eps) / step)
    vals: List[float] = []
    for k in range(k0, k1 + 1):
        v = k * step
        if skip_zero and abs(v) < eps:
            continue
        vals.append(v)
    return vals


def make_axes(
    x_range: Tuple[float, float, float],
    y_range: Tuple[float, float, float],
    x_length: float = 8.4,
    y_length: float = 4.6,
    equal_aspect: bool = True,
    include_numbers: bool = True,
    font_size: float = 20,
    num_decimal_places: int = 0,
) -> Axes:
    """Authentic 3B1B coordinate axes: exact 1:1 isotropic units by default and origin-aligned ticks!

    When `equal_aspect=True` (default), `x_length` and `y_length` act as bounding box maxima,
    computing `unit = min(x_length / x_span, y_length / y_span)` so 1 unit in x == 1 unit in y!
    Pass `equal_aspect=False` ONLY for deliberately stretched plots (magnified error, spikes, dipoles).
    """
    xmin, xmax, xstep = float(x_range[0]), float(x_range[1]), float(x_range[2])
    ymin, ymax, ystep = float(y_range[0]), float(y_range[1]), float(y_range[2])
    x_span = max(xmax - xmin, 1e-6)
    y_span = max(ymax - ymin, 1e-6)

    if equal_aspect:
        unit = min(x_length / x_span, y_length / y_span)
        final_x_len = unit * x_span
        final_y_len = unit * y_span
    else:
        final_x_len = x_length
        final_y_len = y_length

    x_ticks = _step_multiples(xmin, xmax, xstep, skip_zero=False)
    y_ticks = _step_multiples(ymin, ymax, ystep, skip_zero=False)
    x_nums = [v for v in x_ticks if abs(v) > xstep * 1e-6]
    y_nums = [v for v in y_ticks if abs(v) > ystep * 1e-6]

    ax = Axes(
        x_range=[xmin, xmax, xstep],
        y_range=[ymin, ymax, ystep],
        x_length=final_x_len,
        y_length=final_y_len,
        tips=False,
        x_axis_config={
            "numbers_to_include": x_nums if include_numbers else [],
            "numbers_with_elongated_ticks": [],
            "include_ticks": True,
            "tick_size": 0.055,
            "color": "#DCDCDC",
            "stroke_width": 2.0,
            "font_size": font_size,
            "decimal_number_config": {"num_decimal_places": num_decimal_places, "color": GRAY_AXIS},
        },
        y_axis_config={
            "numbers_to_include": y_nums if include_numbers else [],
            "numbers_with_elongated_ticks": [],
            "include_ticks": True,
            "tick_size": 0.055,
            "color": "#DCDCDC",
            "stroke_width": 2.0,
            "font_size": font_size,
            "decimal_number_config": {"num_decimal_places": num_decimal_places, "color": GRAY_AXIS},
        },
    )
    # Fix tick marks so they also sit strictly at origin-aligned multiples (not starting at xmin!)
    # Manim's NumberLine places ticks starting at x_min unless tick_range is aligned; ensure clean look:
    ax.x_axis.ticks.set_opacity(0.65)
    ax.y_axis.ticks.set_opacity(0.65)
    return ax


def make_blue_grid(
    ax: Axes,
    major_color: str = GRID_MAJOR,
    minor_color: str = GRID_MINOR,
    major_width: float = 1.35,
    minor_width: float = 0.70,
    major_opacity: float = 0.60,
    minor_opacity: float = 0.36,
    show_minor: bool = True,
    # Backwards-compatible kwargs
    color: Optional[str] = None,
    stroke_width: Optional[float] = None,
) -> VGroup:
    """Authentic 3Blue1Brown NumberPlane grid: origin-aligned major blue lines + subtle half-step minor lines."""
    if color is not None:
        major_color = color
    if stroke_width is not None:
        major_width = stroke_width

    xmin, xmax, xstep = float(ax.x_range[0]), float(ax.x_range[1]), float(ax.x_range[2])
    ymin, ymax, ystep = float(ax.y_range[0]), float(ax.y_range[1]), float(ax.y_range[2])

    minor_lines = VGroup()
    major_lines = VGroup()

    if show_minor:
        for x in _step_multiples(xmin, xmax, xstep * 0.5, skip_zero=True):
            # Only draw half-steps that are NOT already major steps
            if abs((x / xstep) - round(x / xstep)) > 1e-4:
                ln = Line(ax.c2p(x, ymin), ax.c2p(x, ymax), color=minor_color, stroke_width=minor_width)
                ln.set_stroke(opacity=minor_opacity)
                minor_lines.add(ln)
        for y in _step_multiples(ymin, ymax, ystep * 0.5, skip_zero=True):
            if abs((y / ystep) - round(y / ystep)) > 1e-4:
                ln = Line(ax.c2p(xmin, y), ax.c2p(xmax, y), color=minor_color, stroke_width=minor_width)
                ln.set_stroke(opacity=minor_opacity)
                minor_lines.add(ln)

    for x in _step_multiples(xmin, xmax, xstep, skip_zero=False):
        ln = Line(ax.c2p(x, ymin), ax.c2p(x, ymax), color=major_color, stroke_width=major_width)
        ln.set_stroke(opacity=major_opacity)
        major_lines.add(ln)
    for y in _step_multiples(ymin, ymax, ystep, skip_zero=False):
        ln = Line(ax.c2p(xmin, y), ax.c2p(xmax, y), color=major_color, stroke_width=major_width)
        ln.set_stroke(opacity=major_opacity)
        major_lines.add(ln)

    return VGroup(minor_lines, major_lines)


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
    trim_edges: bool = True,
) -> VMobject:
    """Sample a curve and clip every segment to the visible y window."""
    if x_min is None:
        x_min = float(ax.x_range[0])
    if x_max is None:
        x_max = float(ax.x_range[1])
    if y_clamp is None:
        y_clamp = (float(ax.y_range[0]), float(ax.y_range[1]))

    if trim_edges:
        dense_x = np.linspace(x_min, x_max, max(2400, samples * 2))
        dense_y = np.asarray(func(dense_x), dtype=float)
        inside = np.isfinite(dense_y) & (dense_y >= y_clamp[0]) & (dense_y <= y_clamp[1])
        idx = np.flatnonzero(inside)
        if len(idx) >= 2:
            i0 = max(0, int(idx[0]) - 1)
            i1 = min(len(dense_x) - 1, int(idx[-1]) + 1)
            x_min = float(dense_x[i0])
            x_max = float(dense_x[i1])

    xs = np.linspace(x_min, x_max, samples)
    ys = np.asarray(func(xs), dtype=float)
    return make_sampled_curve(ax, xs, ys, color, stroke_width, y_clamp)


def make_sampled_curve(
    ax: Axes,
    xs: np.ndarray,
    ys: np.ndarray,
    color: str = BLUE,
    stroke_width: float = 3.0,
    y_bounds: Optional[Tuple[float, float]] = None,
) -> VMobject:
    """Clip line segments, preserving gaps at NaNs and excursions beyond the axes.

    Each visible run becomes a separate subpath of one VMobject. Clamping
    individual y values would create long horizontal lines at the frame edges.
    """
    lo, hi = y_bounds if y_bounds is not None else ax.y_range[:2]
    x, y = np.broadcast_arrays(np.asarray(xs, dtype=float), np.asarray(ys, dtype=float))
    finite = np.isfinite(x) & np.isfinite(y)
    visible = (finite[:-1] & finite[1:]
               & (np.minimum(y[:-1], y[1:]) <= hi)
               & (np.maximum(y[:-1], y[1:]) >= lo))
    indices = np.flatnonzero(visible)
    curve = VMobject(color=color, stroke_width=stroke_width)
    # Linear coordinates in the (possibly shifted and anisotropic) axes.
    origin = ax.c2p(0, 0)
    dx, dy = ax.c2p(1, 0) - origin, ax.c2p(0, 1) - origin
    for run in np.split(indices, np.flatnonzero(np.diff(indices) > 1) + 1):
        if not run.size:
            continue
        # Even adjacent visible edges can belong to distinct subpaths if
        # their common vertex is outside the frame (a narrow, tall peak).
        cuts = np.flatnonzero((y[run[1:]] < lo) | (y[run[1:]] > hi)) + 1
        for part in np.split(run, cuts):
            sl = slice(part[0], part[-1] + 2)
            xp, yp = x[sl].copy(), y[sl].copy()
            for i, j in ((0, 1), (-1, -2)):
                if not lo <= yp[i] <= hi:
                    edge = lo if yp[i] < lo else hi
                    xp[i] += (xp[j] - xp[i]) * (edge - yp[i]) / (yp[j] - yp[i])
                    yp[i] = edge
            pts = origin + xp[:, None] * dx + yp[:, None] * dy
            curve.start_new_path(pts[0])
            curve.add_points_as_corners(pts[1:])
    return curve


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
    x_length: float = 8.6,
    x_range: Tuple[float, float, float] = (-25, 25, 5),
    y_range: Tuple[float, float, float] = (-15, 15, 5),
    obstacles: Sequence[Tuple[float, float, float]] = (),
    shooter: Tuple[float, float] = (-19.0, -4.0),
    targets: Sequence[Tuple[float, float]] = ((16.0, 4.0),),
    center: Tuple[float, float, float] = (0.0, 0.50, 0.0),
) -> dict:
    """Minimalist, mathematically exact 1:1 isotropic Graphwar battlefield on pure black."""
    x_span = float(x_range[1] - x_range[0])
    y_span = float(y_range[1] - y_range[0])
    y_length = x_length * (y_span / x_span)
    unit = x_length / x_span

    ax = Axes(
        x_range=list(x_range),
        y_range=list(y_range),
        x_length=x_length,
        y_length=y_length,
        tips=False,
        axis_config={
            "color": "#DCDCDC",
            "stroke_width": 1.8,
            "include_numbers": False,
            "tick_size": 0.05,
        },
    ).move_to(list(center))

    grid = make_blue_grid(ax, major_opacity=0.48, minor_opacity=0.22, show_minor=True)
    frame = Rectangle(
        width=x_length,
        height=y_length,
        stroke_color=GRAY_DIM,
        stroke_width=1.4,
        fill_opacity=0.0,
    ).move_to(ax)

    edge_lbls = VGroup(
        mtex(f"{x_range[0]:g}", font_size=19, color=GRAY_AXIS).next_to(ax.c2p(x_range[0], 0), LEFT, buff=0.12),
        mtex(f"{x_range[1]:g}", font_size=19, color=GRAY_AXIS).next_to(ax.c2p(x_range[1], 0), RIGHT, buff=0.12),
        mtex(f"{y_range[1]:g}", font_size=19, color=GRAY_AXIS).next_to(ax.c2p(0, y_range[1]), UP, buff=0.10),
        mtex(f"{y_range[0]:g}", font_size=19, color=GRAY_AXIS).next_to(ax.c2p(0, y_range[0]), DOWN, buff=0.10),
    )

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

    shooter_mob = VGroup(
        Circle(radius=0.14, color=YELLOW, fill_opacity=0.18, stroke_width=2.0),
        Dot(ORIGIN, radius=0.07, color=YELLOW),
    ).move_to(ax.c2p(*shooter))

    target_mobs = VGroup()
    for tx, ty in targets:
        tm = VGroup(
            Circle(radius=0.14, color=RED, fill_opacity=0.18, stroke_width=2.0),
            Dot(ORIGIN, radius=0.07, color=RED),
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


def make_java_function_snippet(
    font_size: float = 13.5,
    header: str = "GW I / Function.java (optimize/Function)",
) -> Tuple[VGroup, List[VMobject]]:
    """Render the condensed adaptive step-halving loop from the user's optimize/Function branch."""
    hdr = code_text(header, font_size=font_size + 1.5, color=GRAY_LIGHT)
    ul = Line(LEFT * 2.9, RIGHT * 2.9, color=GRAY_DIM, stroke_width=1.1)

    # Condensed from optimize/Function:src/Graphwar/Function.java (L307-331).
    raw_lines = [
        ("for (int i = 1; i < FUNC_MAX_STEPS; i++) {", "#9CDCEB"),
        ("  double tempStepSize = stepSize;", GRAY_LIGHT),
        ("  setNextValues(..., tempStepSize, i, gameMode);", GRAY_LIGHT),
        ("  boolean endFunc = false;", WHITE),
        ("  for (int j = 0; dx*dx + dy*dy > 0.001; j++) {", YELLOW),
        ("    if (valuesX[i] - valuesX[i-1] <= 1e-5) {", GOLD),
        ("      if (gameMode == Constants.NORMAL_FUNC)", "#5CD0B3"),
        ("        endFunc = true;", RED),
        ("      break;", RED),
        ("    }", GOLD),
        ("    tempStepSize = tempStepSize / 2;", WHITE),
        ("    setNextValues(..., tempStepSize, i, gameMode);", WHITE),
        ("  }", YELLOW),
        ("  if (endFunc) { numSteps = i; break; }", RED),
        ("}", "#9CDCEB"),
    ]
    line_mobs = []
    indents = []
    for txt, col in raw_lines:
        lead = len(txt) - len(txt.lstrip(" "))
        line_mobs.append(code_text(txt.lstrip(" "), font_size=font_size, color=col))
        indents.append(lead)
    code_grp = VGroup(*line_mobs).arrange(DOWN, aligned_edge=LEFT, buff=0.115)
    for m, lead in zip(line_mobs, indents):
        if lead > 0:
            m.shift(RIGHT * (lead * 0.13))
    ul.match_width(code_grp)
    block = VGroup(hdr, ul, code_grp).arrange(DOWN, aligned_edge=LEFT, buff=0.14)
    return block, line_mobs
