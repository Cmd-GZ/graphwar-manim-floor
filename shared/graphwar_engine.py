"""Authentic Graphwar I simulation engine (ported from Constants.java & Function.java)
plus numerically stable elementary helpers shared across all Graphwar Manim videos.
"""

from __future__ import annotations

from typing import Callable, List, Sequence, Tuple
import numpy as np

# Graphwar I Function.java / Constants.java numerical parameters
GW_STEP_SIZE = 0.01
GW_MAX_STEP_DIST_SQ = 0.001
GW_MIN_X_STEP = 1e-5
GW_MAX_STEPS = 20000


def safe_exp(z: np.ndarray | float) -> np.ndarray | float:
    return np.exp(np.clip(z, -500.0, 500.0))


def safe_sigmoid(z: np.ndarray | float) -> np.ndarray | float:
    """Numerically stable 1 / (1 + exp(-z))."""
    z_arr = np.asarray(z, dtype=float)
    pos = z_arr >= 0
    out = np.empty_like(z_arr, dtype=float)
    out[pos] = 1.0 / (1.0 + np.exp(-np.clip(z_arr[pos], -500.0, 500.0)))
    ez = np.exp(np.clip(z_arr[~pos], -500.0, 500.0))
    out[~pos] = ez / (1.0 + ez)
    return float(out) if np.ndim(z) == 0 else out


def simulate_gw1_normal(
    func: Callable[[float], float],
    x0: float,
    y0: float,
    x_max: float = 25.0,
    y_bounds: Tuple[float, float] = (-15.0, 15.0),
    obstacles: Sequence[Tuple[float, float, float]] = (),
    step_size: float = GW_STEP_SIZE,
    max_step_dist_sq: float = GW_MAX_STEP_DIST_SQ,
    min_x_step: float = GW_MIN_X_STEP,
    max_steps: int = GW_MAX_STEPS,
) -> Tuple[np.ndarray, np.ndarray, str]:
    """Exact port of Graphwar I Function.processFunctionRange().

    Returns (xs, ys, stop_reason) where stop_reason is one of:
    'boundary', 'obstacle', 'steepness', 'nan', 'max_steps'.
    """
    f0 = float(func(x0))
    if not np.isfinite(f0):
        return np.array([x0]), np.array([y0]), "nan"
    offset = y0 - f0

    xs: List[float] = [x0]
    ys: List[float] = [y0]
    stop_reason = "max_steps"

    for _ in range(1, max_steps):
        prev_x = xs[-1]
        prev_y = ys[-1]
        temp_step = step_size
        nx = prev_x + temp_step
        ny = float(func(nx)) + offset

        end_func = False
        while (not np.isfinite(ny)) or ((nx - prev_x) ** 2 + (ny - prev_y) ** 2 > max_step_dist_sq):
            if nx - prev_x > min_x_step:
                temp_step *= 0.5
                nx = prev_x + temp_step
                ny = float(func(nx)) + offset
            else:
                end_func = True
                break

        if end_func:
            stop_reason = "steepness"
            break
        if not np.isfinite(ny):
            stop_reason = "nan"
            break

        xs.append(nx)
        ys.append(ny)

        if nx >= x_max or ny < y_bounds[0] or ny > y_bounds[1]:
            stop_reason = "boundary"
            break

        hit_obs = False
        for ox, oy, r in obstacles:
            if (nx - ox) ** 2 + (ny - oy) ** 2 <= r**2:
                hit_obs = True
                break
        if hit_obs:
            stop_reason = "obstacle"
            break

    return np.asarray(xs), np.asarray(ys), stop_reason


def simulate_gw1_rk4(
    rhs: Callable[[float, float], float],
    x0: float,
    y0: float,
    x_max: float = 6.0,
    step_size: float = 0.01,
    max_step_dist_sq: float = GW_MAX_STEP_DIST_SQ,
    min_x_step: float = GW_MIN_X_STEP,
) -> Tuple[np.ndarray, np.ndarray]:
    """Authentic Graphwar I adaptive RK4 for y' = rhs(x, y)."""
    xs = [x0]
    ys = [y0]
    while xs[-1] < x_max and len(xs) < 40000:
        px, py = xs[-1], ys[-1]
        h = step_size

        def _rk4_step(dh: float) -> Tuple[float, float]:
            k1 = rhs(px, py)
            k2 = rhs(px + 0.5 * dh, py + 0.5 * dh * k1)
            k3 = rhs(px + 0.5 * dh, py + 0.5 * dh * k2)
            k4 = rhs(px + dh, py + dh * k3)
            return px + dh, py + (dh / 6.0) * (k1 + 2 * k2 + 2 * k3 + k4)

        nx, ny = _rk4_step(h)
        while ((nx - px) ** 2 + (ny - py) ** 2 > max_step_dist_sq) and (nx - px > min_x_step):
            h *= 0.5
            nx, ny = _rk4_step(h)
        xs.append(nx)
        ys.append(ny)
    return np.asarray(xs), np.asarray(ys)


def simulate_gw1_rk42(
    rhs: Callable[[float, float, float], float],
    x0: float,
    y0: float,
    theta: float = 0.0,
    x_max: float = 6.0,
    step_size: float = 0.005,
    max_step_dist_sq: float = GW_MAX_STEP_DIST_SQ,
    min_x_step: float = GW_MIN_X_STEP,
) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Authentic Graphwar I adaptive RK4 for y'' = rhs(x, y, y'), y'(x0) = tan(theta)."""
    xs = [x0]
    ys = [y0]
    dys = [float(np.tan(theta))]
    while xs[-1] < x_max and len(xs) < 60000:
        px, py, pdy = xs[-1], ys[-1], dys[-1]
        h = step_size

        def _rk42_step(dh: float) -> Tuple[float, float, float]:
            k11 = pdy
            k12 = rhs(px, py, pdy)
            k21 = pdy + 0.5 * dh * k12
            k22 = rhs(px + 0.5 * dh, py + 0.5 * dh * k11, k21)
            k31 = pdy + 0.5 * dh * k22
            k32 = rhs(px + 0.5 * dh, py + 0.5 * dh * k21, k31)
            k41 = pdy + dh * k32
            k42 = rhs(px + dh, py + dh * k31, k41)
            return (
                px + dh,
                py + (dh / 6.0) * (k11 + 2 * k21 + 2 * k31 + k41),
                pdy + (dh / 6.0) * (k12 + 2 * k22 + 2 * k32 + k42),
            )

        nx, ny, ndy = _rk42_step(h)
        while ((nx - px) ** 2 + (ny - py) ** 2 > max_step_dist_sq) and (nx - px > min_x_step):
            h *= 0.5
            nx, ny, ndy = _rk42_step(h)
        xs.append(nx)
        ys.append(ny)
        dys.append(ndy)
    return np.asarray(xs), np.asarray(ys), np.asarray(dys)
