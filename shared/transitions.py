"""Reusable formula-morph transitions and parameter readouts."""

from __future__ import annotations

from manim import (
    FadeIn,
    FadeOut,
    ORIGIN,
    TransformMatchingTex,
    smooth,
    squish_rate_func,
)

from .style import mtex


def value_label(symbol: str, value, size: float, color: str):
    """Consistent two-part `symbol = value` MathTex so only the value morphs."""
    return mtex(symbol + " =", str(value), font_size=size, color=color)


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
