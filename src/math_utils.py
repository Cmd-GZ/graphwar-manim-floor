"""Exact numerical implementations for all floor constructions and Graphwar I engine."""

from __future__ import annotations

from typing import Callable, List, Sequence, Tuple
import numpy as np


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _safe_exp(z: np.ndarray | float) -> np.ndarray | float:
    return np.exp(np.clip(z, -500.0, 500.0))


def _safe_sigmoid(z: np.ndarray | float) -> np.ndarray | float:
    """Numerically stable 1 / (1 + exp(-z))."""
    z_arr = np.asarray(z, dtype=float)
    pos = z_arr >= 0
    out = np.empty_like(z_arr, dtype=float)
    out[pos] = 1.0 / (1.0 + np.exp(-np.clip(z_arr[pos], -500.0, 500.0)))
    ez = np.exp(np.clip(z_arr[~pos], -500.0, 500.0))
    out[~pos] = ez / (1.0 + ez)
    return float(out) if np.ndim(z) == 0 else out


# ---------------------------------------------------------------------------
# 1. Exact & Trivial Approximations
# ---------------------------------------------------------------------------

def floor_exact(x: np.ndarray | float) -> np.ndarray | float:
    return np.floor(x)


def floor_fourier(x: np.ndarray | float, n_terms: int) -> np.ndarray | float:
    x_arr = np.asarray(x, dtype=float)
    total = x_arr - 0.5
    for n in range(1, n_terms + 1):
        total = total + np.sin(2.0 * n * np.pi * x_arr) / (np.pi * n)
    return float(total) if np.ndim(x) == 0 else total


def floor_sigmoid_sum(
    x: np.ndarray | float, M: float = 40.0, n_min: int = -10, n_max: int = 10
) -> np.ndarray | float:
    x_arr = np.asarray(x, dtype=float)
    total = np.full_like(x_arr, float(n_min - 1), dtype=float)
    for n in range(n_min, n_max + 1):
        total = total + _safe_sigmoid(M * (x_arr - n))
    return float(total) if np.ndim(x) == 0 else total


# ---------------------------------------------------------------------------
# 2. Finnley's Discord Solutions
# ---------------------------------------------------------------------------

def finnley_1(x: np.ndarray | float) -> np.ndarray | float:
    x_arr = np.asarray(x, dtype=float)
    s_pi = np.sin(np.pi * x_arr)
    w1 = _safe_sigmoid(500.0 * s_pi)
    w2 = _safe_sigmoid(-500.0 * s_pi)
    t1 = (np.sin(0.5 * np.pi * x_arr) ** 2) * w1
    t2 = (np.sin(0.5 * np.pi * (x_arr - 1.0)) ** 2) * w2
    # Handle 0/0 cleanly at integer points for visualization
    safe_s = np.where(np.abs(s_pi) < 1e-12, 1e-12, s_pi)
    corr = 0.1 * np.sin(2.0 * np.pi * x_arr) * (1.0 + 0.077 * np.sin(3.0 * np.pi * x_arr / safe_s))
    res = x_arr - (t1 + t2 + corr)
    return float(res) if np.ndim(x) == 0 else res


def finnley_2(x: np.ndarray | float) -> np.ndarray | float:
    x_arr = np.asarray(x, dtype=float)
    c = np.cos(np.pi * (x_arr - 0.5))
    # tan(pi*(x - 0.5)/2) and tan(pi*(x - 1.5)/2)
    t_a = np.clip(np.tan(0.5 * np.pi * (x_arr - 0.5)), -200.0, 200.0)
    t_b = np.clip(np.tan(0.5 * np.pi * (x_arr - 1.5)), -200.0, 200.0)
    num_a = 2.0 - 4.0 * _safe_sigmoid(1.9 * t_a)
    num_b = 2.0 - 4.0 * _safe_sigmoid(1.9 * t_b)
    den_a = 3.0 + _safe_exp(-500.0 * c)
    den_b = 3.0 + _safe_exp(500.0 * c)
    res = x_arr - 0.5 + num_a / den_a + num_b / den_b
    return float(res) if np.ndim(x) == 0 else res


# ---------------------------------------------------------------------------
# 3. Arctangent Approximations & Arctan(cot(pi x)) Path
# ---------------------------------------------------------------------------

def arctan_try1(u: np.ndarray | float) -> np.ndarray | float:
    u_arr = np.asarray(u, dtype=float)
    c = 0.5 * np.pi - 1.0
    res = (0.5 * np.pi) * u_arr / (np.sqrt(1.0 + u_arr**2) + c)
    return float(res) if np.ndim(u) == 0 else res


def arctan_try2(u: np.ndarray | float) -> np.ndarray | float:
    """Finnley's analytical 3-constraint solution."""
    u_arr = np.asarray(u, dtype=float)
    b = (12.0 - np.pi**2) / (4.0 * (4.0 - np.pi))
    c = ((6.0 - np.pi) ** 2 * (2.0 - np.pi) ** 2) / (16.0 * (4.0 - np.pi) ** 2)
    res = (0.5 * np.pi) * u_arr / (np.sqrt(c + u_arr**2) + b)
    return float(res) if np.ndim(u) == 0 else res


def arctan_iq(u: np.ndarray | float) -> np.ndarray | float:
    """Inigo Quilez's formula (max error 0.001525)."""
    u_arr = np.asarray(u, dtype=float)
    res = (np.pi**2 * u_arr) / (4.0 + np.sqrt(34.0 + (2.0 * np.pi * u_arr) ** 2))
    return float(res) if np.ndim(u) == 0 else res


def arctan_numerical_best(u: np.ndarray | float) -> np.ndarray | float:
    """Numerical minimax search from graphwar-guide/arctrig.md (max err 4.311e-4)."""
    u_arr = np.asarray(u, dtype=float)
    res = (1.671702 * u_arr) / (0.668493 + np.sqrt(1.0 + 1.133225 * u_arr**2))
    return float(res) if np.ndim(u) == 0 else res


def cot_exact(theta: np.ndarray | float) -> np.ndarray | float:
    t = np.tan(theta)
    return np.where(np.abs(t) < 1e-12, np.nan, 1.0 / t)


def floor_from_arctan(
    x: np.ndarray | float, atan_fn: Callable[[np.ndarray], np.ndarray]
) -> np.ndarray | float:
    x_arr = np.asarray(x, dtype=float)
    s = np.sin(np.pi * x_arr)
    c = np.cos(np.pi * x_arr)
    # Use atan_fn(c/s) safely away from integers
    cot_v = np.where(np.abs(s) < 1e-10, np.nan, c / s)
    res = x_arr - 0.5 + atan_fn(cot_v) / np.pi
    return float(res) if np.ndim(x) == 0 else res


def cot_continuous(theta: np.ndarray | float, eps: float) -> np.ndarray | float:
    return np.sin(2.0 * theta) / (1.0 - np.cos(2.0 * theta) + eps)


def floor_cot_continuous(x: np.ndarray | float, eps: float = 0.0007) -> np.ndarray | float:
    x_arr = np.asarray(x, dtype=float)
    u = cot_continuous(np.pi * x_arr, eps)
    res = x_arr - 0.5 + (np.pi * u) / (4.0 + np.sqrt(34.0 + (2.0 * np.pi * u) ** 2))
    return float(res) if np.ndim(x) == 0 else res


# ---------------------------------------------------------------------------
# 4. The End? — Arcsin Plot Twist & Final 4-x Form
# ---------------------------------------------------------------------------

def arcsin_iq(x: np.ndarray | float) -> np.ndarray | float:
    x_arr = np.asarray(x, dtype=float)
    denom = np.sqrt(np.maximum(1.0 - x_arr**2, 1e-14))
    u = x_arr / denom
    return arctan_iq(u)


def arcsin_sin_wave(x: np.ndarray | float) -> np.ndarray | float:
    return arcsin_iq(np.sin(x))


def phi_arcsin_cos(x: np.ndarray | float) -> np.ndarray | float:
    return arcsin_iq(np.cos(x))


def tanh_sgn(z: np.ndarray | float, M: float = 500.0) -> np.ndarray | float:
    """1 - 2 / (1 + e^(M*z)) == tanh(M*z / 2)."""
    return np.tanh(0.5 * M * np.asarray(z, dtype=float))


def floor_final_4x(x: np.ndarray | float, M: float = 500.0) -> np.ndarray | float:
    x_arr = np.asarray(x, dtype=float)
    s = np.sin(np.pi * x_arr)
    c = np.cos(np.pi * x_arr)
    th = np.tanh(0.5 * M * s)
    # Algebraically identical to: pi * th^2 / (tan(pi x) * (4 + sqrt(34 + (2pi/tan(pi x))^2)))
    # Written via sin/cos to avoid 0/0 NaN right at integer x in plotting!
    denom = 4.0 * np.abs(s) + np.sqrt(34.0 * s**2 + (2.0 * np.pi * c) ** 2)
    sgn_tan = np.where(s * c >= 0, 1.0, -1.0)
    # Wait: exact algebra:
    # tan(pi x) * (4 + sqrt(34 + (2pi/tan)^2)) = sign(tan) * (4|tan| + sqrt(34 tan^2 + 4pi^2))
    # Multiply num & den by |cos(pi x)|:
    # = sign(sin*cos) / |cos| * (4|sin| + sqrt(34 sin^2 + 4pi^2 cos^2))
    # So pi * th^2 / (...) = pi * th^2 * |cos| * sign(sin*cos) / (4|sin| + sqrt(34 sin^2 + 4pi^2 cos^2))
    # Wait: |cos| * sign(sin*cos) = cos * sign(sin)!
    # Let's double-check: if s>0, c<0 -> tan<0 -> |c|*(-1) = c = c*sgn(s). If s<0, c<0 -> tan>0 -> |c|*(+1) = -c = c*sgn(s).
    # Exact everywhere and completely NaN-free at s=0 and c=0!
    sgn_s = np.where(s >= 0, 1.0, -1.0)
    res = x_arr - 0.5 + (np.pi * (th**2) * c * sgn_s) / np.maximum(denom, 1e-15)
    return float(res) if np.ndim(x) == 0 else res


# ---------------------------------------------------------------------------
# 5. Authentic Graphwar I Simulation Engine (from Constants.java & Function.java)
# ---------------------------------------------------------------------------

GW_STEP_SIZE = 0.01
GW_MAX_STEP_DIST_SQ = 0.001
GW_MIN_X_STEP = 1e-5
GW_MAX_STEPS = 20000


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


# ---------------------------------------------------------------------------
# 6. DLC 1: ODE Mode Kernels (y' and y'')
# ---------------------------------------------------------------------------

def ode_y1_gaussian(x: np.ndarray | float, a: float = 0.08) -> np.ndarray | float:
    u = np.sin(np.pi * np.asarray(x, dtype=float)) / a
    res = (np.sqrt(np.pi) / a) * np.exp(-np.clip(u**2, 0.0, 500.0))
    return float(res) if np.ndim(x) == 0 else res


def ode_y1_lorentzian(x: np.ndarray | float, a: float = 0.06) -> np.ndarray | float:
    s = np.sin(np.pi * np.asarray(x, dtype=float))
    res = a / (s**2 + a**2)
    return float(res) if np.ndim(x) == 0 else res


def ode_y1_sech2(x: np.ndarray | float, a: float = 0.06) -> np.ndarray | float:
    u = np.abs(np.sin(np.pi * np.asarray(x, dtype=float)) / a)
    e = np.exp(-np.clip(2.0 * u, 0.0, 500.0))
    res = (2.0 * np.pi / a) * e / ((1.0 + e) ** 2)
    return float(res) if np.ndim(x) == 0 else res


def ode_y1_box(x: np.ndarray | float, a: float = 0.06, M: float = 400.0) -> np.ndarray | float:
    z = M * (np.cos(2.0 * np.pi * np.asarray(x, dtype=float)) - np.cos(2.0 * np.pi * a))
    res = (0.5 / a) * _safe_sigmoid(z)
    return float(res) if np.ndim(x) == 0 else res


def ode_y2_gaussian(x: np.ndarray | float, a: float = 0.12) -> np.ndarray | float:
    x_arr = np.asarray(x, dtype=float)
    s = np.sin(np.pi * x_arr)
    c = np.cos(np.pi * x_arr)
    u = s / a
    res = -(2.0 * np.pi**2 * c * s) / (np.sqrt(np.pi) * a**3) * np.exp(-np.clip(u**2, 0.0, 500.0))
    return float(res) if np.ndim(x) == 0 else res


def ode_y2_lorentzian(x: np.ndarray | float, a: float = 0.12) -> np.ndarray | float:
    x_arr = np.asarray(x, dtype=float)
    s = np.sin(np.pi * x_arr)
    c = np.cos(np.pi * x_arr)
    res = -(2.0 * np.pi * c * s) / (a**3 * (1.0 + (s / a) ** 2) ** 2)
    return float(res) if np.ndim(x) == 0 else res


def ode_y2_sech2(x: np.ndarray | float, a: float = 0.12) -> np.ndarray | float:
    x_arr = np.asarray(x, dtype=float)
    u = np.sin(np.pi * x_arr) / a
    c = np.cos(np.pi * x_arr)
    e = np.exp(-np.clip(2.0 * np.abs(u), 0.0, 500.0))
    sech2 = 4.0 * e / ((1.0 + e) ** 2)
    res = -(np.pi**2 * c / a**2) * sech2 * np.tanh(u)
    return float(res) if np.ndim(x) == 0 else res


# ---------------------------------------------------------------------------
# 7. DLC 2: Fixed-Point Iteration
# ---------------------------------------------------------------------------

def fixed_point_iter(x: np.ndarray | float, M: int) -> np.ndarray | float:
    u = 2.0 * np.pi * (np.asarray(x, dtype=float) - 0.5)
    for _ in range(M):
        u = u - np.sin(u)
    res = u / (2.0 * np.pi)
    return float(res) if np.ndim(x) == 0 else res


# ---------------------------------------------------------------------------
# 8. DLC 3: Rademacher Binary Series
# ---------------------------------------------------------------------------

def rademacher_term(
    x: np.ndarray | float, k: int, M: float = 40.0, scaled: bool = True
) -> np.ndarray | float:
    x_arr = np.asarray(x, dtype=float)
    two_k = float(2**k)
    coeff = M * two_k if scaled else M
    z = -coeff * np.sin(np.pi * x_arr / two_k)
    res = two_k * _safe_sigmoid(z)
    return float(res) if np.ndim(x) == 0 else res


def rademacher_floor(
    x: np.ndarray | float,
    n: int = 5,
    M: float = 40.0,
    scaled: bool = True,
    shift: float = 32.0,
) -> np.ndarray | float:
    x_arr = np.asarray(x, dtype=float)
    total = np.full_like(x_arr, -shift, dtype=float)
    for k in range(n + 1):
        total = total + rademacher_term(x_arr + shift, k=k, M=M, scaled=scaled)
    return float(total) if np.ndim(x) == 0 else total
