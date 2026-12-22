"""Exact numerical implementations for the Graphwar floor video constructions.

The reusable Graphwar I adaptive normal / RK4 / RK42 engine lives in
`shared.graphwar_engine` and is re-exported here for convenience.
"""

from __future__ import annotations

from typing import Callable
import numpy as np

from shared.graphwar_engine import (
    GW_MAX_STEP_DIST_SQ,
    GW_MAX_STEPS,
    GW_MIN_X_STEP,
    GW_STEP_SIZE,
    safe_exp as _safe_exp,
    safe_sigmoid as _safe_sigmoid,
    simulate_gw1_normal,
    simulate_gw1_rk4,
    simulate_gw1_rk42,
)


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
    # Finnley's original sin(3t)/sin(t) = 1 + 2 cos(2t), extended at t = k pi.
    harmonic = 1 + 2 * np.cos(2.0 * np.pi * x_arr)
    corr = 0.1 * np.sin(2.0 * np.pi * x_arr) * (1.0 + 0.077 * harmonic)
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
    with np.errstate(divide="ignore"):
        return np.where(np.abs(t) < 1e-12, np.nan, 1.0 / t)


def floor_from_arctan(
    x: np.ndarray | float, atan_fn: Callable[[np.ndarray], np.ndarray]
) -> np.ndarray | float:
    x_arr = np.asarray(x, dtype=float)
    s = np.sin(np.pi * x_arr)
    c = np.cos(np.pi * x_arr)
    # Use atan_fn(c/s) safely away from integers
    with np.errstate(divide="ignore"):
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


def floor_single_sign(x: np.ndarray | float, M: float = 60.0) -> np.ndarray | float:
    """Six-x stage, before replacing the second sign with another tanh."""
    xs = np.asarray(x, dtype=float)
    triangle = phi_arcsin_cos(np.pi * xs) / np.pi
    values = xs - 0.5 + triangle * tanh_sgn(np.sin(np.pi * xs), M=M)
    return float(values) if np.ndim(x) == 0 else values


def floor_final_4x(x: np.ndarray | float, M: float = 500.0) -> np.ndarray | float:
    x_arr = np.asarray(x, dtype=float)
    s = np.sin(np.pi * x_arr)
    c = np.cos(np.pi * x_arr)
    th = np.tanh(0.5 * M * s)
    # Algebraically identical to: pi * th^2 / (tan(pi x) * (4 + sqrt(34 + (2pi/tan(pi x))^2)))
    # Written via sin/cos to avoid 0/0 NaN right at integer x in plotting!
    denom = 4.0 * np.abs(s) + np.sqrt(34.0 * s**2 + (2.0 * np.pi * c) ** 2)
    # |cos| sign(tan) = cos sign(sin). This plots the continuous extension
    # x - 1/2 at the integers. The literal GW1 string yields NaN at x = 0.
    sgn_s = np.where(s >= 0, 1.0, -1.0)
    res = x_arr - 0.5 + (np.pi * (th**2) * c * sgn_s) / np.maximum(denom, 1e-15)
    return float(res) if np.ndim(x) == 0 else res


# ---------------------------------------------------------------------------
# 5. DLC 1: ODE Mode Kernels (y' and y'')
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
