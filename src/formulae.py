"""Shared MathTex parts for successive states of the on-screen derivations.

Separate arguments and isolated {{...}} spans are stable TransformMatchingTex
keys. Keep the same tokens in the same order for repeated symbols.
"""
from __future__ import annotations

from manim import (
    FadeIn, FadeOut, LEFT, ORIGIN, TransformMatchingTex,
    smooth, squish_rate_func,
)

from src.style import BLUE, GOLD, GREEN, PURPLE, RED, TEAL, WHITE, YELLOW, mtex


# Numeric game inputs, deliberately separate from the symbolic templates.
NORMAL_INPUT = "x-0.5+(pi(1-2/(1+e^(500sin(pix))))^2)/(tan(pix)(4+sqrt(34+(2pi/tan(pix))^2)))"
ODE_INPUT = "0.01/(sin(pix)^2+0.01^2)"


def shots():
    # s01_07 and s01_10 — f(x) moves from the left to the right and back.
    f = r"f(x)"
    eq_top = mtex(f, r"= 0.25\,x", font_size=34, color=BLUE)
    shift_eq = mtex(r"f_{\text{real}}(x) =", f, r"+ y_0 - f(x_0)", font_size=32, color=YELLOW)
    eq_shot2 = mtex(f, r"= 0.20\,x - 6.2\sin(0.115(x + 19))", font_size=32, color=BLUE)
    return eq_top, shift_eq, eq_shot2


def value_label(symbol, value, size, color):
    # s02_04, s02_10, s07_05. Use this for the first label, too.
    return mtex(symbol + " =", str(value), font_size=size, color=color)


def sigmoid():
    # s02_11. Follow the translated copy of s.
    sig_eq = mtex("s(x", ")", r"= \frac{1}{1 + e^{-Mx}}", font_size=36)
    sum_eq = mtex(r"\lfloor x \rfloor \approx -26 + \sum_{n=-25}^{25}", "s(x", "- n", ")", font_size=36)
    return sig_eq, sum_eq


def atan_path():
    # s03_02–06. Keep arctan independently addressable for the red cross.
    cot, atan, unit = r"\cot(\pi x)", r"\arctan", r"\frac{1}{\pi}"
    core = (atan, "(", cot, ")")
    eq_top = mtex("y =", cot, r"= \frac{1}{\tan(\pi x)}", font_size=34, color=PURPLE)
    eq_atan = mtex("y =", *core, font_size=34, color=BLUE)
    eq_saw = mtex(unit, *core, r"= -x + \frac{1}{2} + k,\quad x\in(k,k+1)",
                  font_size=31, color=TEAL)
    eq_floor = mtex(r"\lfloor x \rfloor = x - \frac{1}{2} +", unit, *core,
                    r",\quad x\notin\mathbb{Z}", font_size=32, color=WHITE)
    eq_floor[0].set_color(GOLD)
    eq_floor.set_color_by_tex(unit, GOLD)
    return eq_top, eq_atan, eq_saw, eq_floor


def first_try():
    # s03_10–11. Add c to the denominator, then substitute its value.
    lead = r"\arctan(x) \approx f(x) = \frac{\pi}{2}\frac{x}{\sqrt{1 + x^2}"
    old = mtex(lead, "}", font_size=38, color=BLUE)
    plus_c = mtex(lead, "+", "c", "}", font_size=38, color=BLUE)
    solved = (lead, "+", r"\frac{\pi}{2} - 1", "}")
    d4 = mtex(*solved, font_size=38, color=BLUE)
    g1_eq = mtex(r"\text{1st try:}\quad", *solved, font_size=31, color=BLUE)
    return old, plus_c, d4, g1_eq


def fit():
    # s03_13–16. Use one form A x / (B + sqrt(C + D)) for the fitted family.
    def model(lhs, a, b, c, power="x^2", color=YELLOW):
        return mtex(*lhs, a, r"\frac{x}{", b, r"+\sqrt{\vphantom{(2\pi x)^2}", c, "+", power, "}}",
                    font_size=31, color=color)
    label = (r"\text{2nd try (Finnley):}\quad", "f(x) =")
    lhs = r"\arctan(x) \approx"
    a = r"\frac{\pi}{2}"
    guess = model(label, "a", "b", "c")
    set_a = model(label, a, "b", "c")
    rounded = (label[0], r"f(x)\simeq")
    set_b = model(rounded, a, "0.620", "c")
    set_c = model(rounded, a, "0.620", "0.903")
    iq = model((r"\text{3rd try (Inigo Quilez):}\quad", lhs),
               r"\pi^2", "4", "34", r"(2\pi x)^2", GREEN)
    return guess, set_a, set_b, set_c, iq


def error_readout(a, b, color):
    # s03_12, s03_15, s03_17.
    return mtex(r"\max|\mathrm{err}|\approx", a, r"\quad(\text{floor err}\approx", b, ")",
                font_size=23, color=color)


def halving():
    # s04_04–06. ell denotes the chord length. Insert a pause before the last state.
    fail = r"\ell^2 > 0.001"
    def state(h, color):
        return mtex(r"\Delta x", "=", h, r"\quad", fail, font_size=21, color=color)
    skipped = mtex(r"\Delta x", "=", r"\cdots", r"\quad", fail, font_size=21, color=YELLOW)
    stopped = mtex(r"\Delta x", r"\le 10^{-5}\,\land", r"\quad", fail,
                   r"\ \Rightarrow\ \texttt{endFunc=true}", font_size=21, color=RED)
    return state("0.01", RED), state("0.005", YELLOW), state("0.0025", YELLOW), skipped, stopped


def regularized_cot():
    # s04_09–10.
    cot_frac = r"\frac{\sin(2x)}{1 - \cos(2x)"
    cot_id = mtex(r"\cot(x) {{=}}", cot_frac, "}", font_size=44)
    cot_reg = mtex(r"\cot(x) {{\approx}}", cot_frac, "+", r"\varepsilon", "}", font_size=44)
    cot_reg.set_color_by_tex(r"\varepsilon", YELLOW)
    cot_reg.move_to(cot_id).align_to(cot_id, LEFT)
    return cot_id, cot_reg


def slope_readout(eps, slope, color):
    # s04_13–15. Report the derivative at an integer, not a global maximum.
    return mtex(r"\varepsilon =", eps, r"\qquad F'_\varepsilon(0)\approx", slope,
                font_size=24, color=color)


def asin_input():
    # s05_02–03. The two copies of the fraction must stay in the same order.
    def model(trig, size):
        z = (r"\sin", "x") if trig else ("x",)
        z2 = (r"(\sin", "x", ")", "^2") if trig else ("x", "^2")
        t = (r"\frac{", *z, r"}{\sqrt{\vphantom{(\sin x)^2}1 -", *z2, "}}")
        return mtex(r"\arcsin(", *z, r") \approx \frac{\pi^2", *t,
                    r"}{4 + \sqrt{34 + \left(2\pi", *t, r"\right)^2}}",
                    font_size=size, color=BLUE)
    return model(False, 36), model(True, 26)


def product():
    # s05_08–10. Keep the same tanh in all three expressions.
    h = r"\tanh\!\left(\frac{M}{2}\sin(\pi x)\right)"
    tri = r"\frac{1}{\pi}\phi(\pi x)"
    sgn_eq = mtex(r"\operatorname{sgn}(\sin(\pi x)) \approx", h,
                  r"= 1 - \frac{2}{1 + e^{M\sin(\pi x)}}", font_size=28, color=YELLOW)
    prod_eq = mtex(tri, h, font_size=30, color=BLUE)
    floor_eq = mtex(r"\lfloor x \rfloor \approx x - \frac{1}{2} +",
                    tri, h, font_size=30, color=GREEN)
    return sgn_eq, prod_eq, floor_eq


def collapse():
    # s05_13–15. Share the main fraction bar and isolate the changing square.
    base = r"{x} - 0.5 +"
    head = r"\frac{"
    radical = r"\frac{\pi\cos(\pi {x})}{\sqrt{1 - \cos^2(\pi {x})}}"
    sign = r"\left(1 - \frac{2}{1 + e^{M\sin(\pi {x})}}\right)"
    den = r"4 + \sqrt{34 +"
    q = r"\left(\vphantom{\frac{2\pi}{\sqrt{1-\cos^2(\pi x)}}}\frac{2\pi"
    end = r"}\right)^2"
    q6 = (q, r"\cos(\pi {x})", "}{", r"\sqrt{1 - \cos^2(\pi {x})}", end)
    q5 = (q, "}{", r"\tan(\pi {x})", end)
    def rhs(*parts):
        return mtex(*parts, font_size=31, tex_to_color_map={"{x}": YELLOW})
    six = rhs(base, head, radical, sign, "}{", den, *q6, "}}")
    five = rhs(base, head, radical, sign, "}{", den, *q5, "}}")
    # Follow this particular tangent across the main fraction bar. A
    # distinct TeX key keeps it separate from the one under the radical.
    lhs = r"\lfloor x \rfloor \approx"
    tangent = r"\tan\big(\pi {x}\big)"
    # A space gives the short, disappearing fraction bar its own key.
    squared = rhs(lhs, base, head, r"\dfrac{", r"\pi", "} {", tangent, "}",
                  sign, "^2", "}{", den, *q5, "}}")
    four = rhs(lhs, base, head, r"\pi", sign, "^2", "}{",
               tangent, r"\left(", den, *q5, r"}\right)}")
    for eq in (six, five, squared, four):
        eq.shift([0, -eq.get_part_by_tex(base).get_y(), 0])
    return six, five, squared, four


def replace_sign():
    # s05_15, lower line. Isolate the numerator you replace.
    lhs = r"\frac{\cos(\pi x)}{\sqrt{1 - \cos^2(\pi x)}}"
    tail = r"}{\tan(\pi x)}"
    exact = r"\operatorname{sgn}(\sin(\pi x))"
    smooth = r"1 - \frac{2}{1 + e^{M\sin(\pi x)}}"
    id_2b = mtex(r"\Longrightarrow\quad", lhs, "=", r"\frac{", exact, tail, font_size=29, color=TEAL)
    id_2c = mtex(lhs, r"\approx", r"\frac{", smooth, tail, font_size=29, color=GREEN)
    return id_2b, id_2c


def occurrences(n, color):
    # s05_13 and s05_16. The first and last counters need the same label.
    return mtex(r"\text{Occurrences of } x:", r"\mathbf{" + str(n) + "}",
                font_size=28, color=color)


def launch(deg, color):
    # s06_13, Graphwar I. The angle is already signed.
    return mtex(r"\theta =", deg + r"^\circ", r"\qquad\text{slope}=\tan\theta",
                font_size=21, color=color)


def bits():
    # s08_03. Lay out the longest sum first and reuse its left edge.
    t0, t1, t2 = r"t_0(x)", r"+ t_1(x)", r"+ t_2(x)"
    def row(*terms):
        return mtex(*terms, font_size=26,
                    tex_to_color_map={t0: BLUE, t1: PURPLE, t2: GOLD})
    sum_lbl = row(t0)
    lbl_01 = row(t0, t1)
    lbl_012 = row(t0, t1, t2, r"\approx \lfloor x \rfloor")
    for eq in (sum_lbl, lbl_01):
        eq.move_to(lbl_012).align_to(lbl_012, LEFT)
    return sum_lbl, lbl_01, lbl_012


def term_focus():
    # s08_04–05. Only the name is shared. The argument changes.
    full_sum = mtex(r"\lfloor x \rfloor \approx -32 + \sum_{k=0}^{5}",
                    r"t_k", r"(x + 32),\qquad x \in [-32,32)", font_size=36, color=BLUE)
    spot = mtex(r"t_k", r"(x) = \frac{2^k}{1 + e^{M", r"\cdot 2^k",
                r"\sin(\pi x / 2^k)}}", font_size=48)
    spot.set_color_by_tex(r"\cdot 2^k", YELLOW)
    return full_sum, spot


def exponent():
    # s08_06 and s08_08. Animate a copy on the right, keep the left example.
    pre = r"t_k(x) = \frac{2^k}{1 + e^{M"
    post = r"\sin(\pi x / 2^k)}}"
    factor = r"\cdot 2^k"
    sp_eq = mtex(pre, post, font_size=23, color=RED)
    cl_eq = mtex(pre, factor, post, font_size=23, color=GREEN)
    cl_eq.set_color_by_tex(factor, YELLOW)
    return sp_eq, cl_eq


def numeric_ode():
    # s09_02, optional demonstration. Substitute a in both places.
    def formula(a):
        return mtex(r"y' = \frac{", a, r"}{\sin^2(\pi x) +", a, "^2}", font_size=36)
    return formula("a"), formula("0.01")


def local_match(a, b, key_map=None):
    """Manim CE 0.22.1: keep replacements from drifting through shared terms."""
    move = TransformMatchingTex(a, b, key_map=key_map)
    for anim in move.animations:
        if isinstance(anim, FadeOut):
            anim.shift_vector = ORIGIN.copy()
            anim.rate_func = squish_rate_func(smooth, 0.00, 0.55)
        elif isinstance(anim, FadeIn):
            anim.rate_func = squish_rate_func(smooth, 0.45, 1.00)
    return move
