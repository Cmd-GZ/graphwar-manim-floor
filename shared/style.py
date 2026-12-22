"""Authentic 3Blue1Brown visual palette, LaTeX typography, and safe-zone geometry."""

from __future__ import annotations

from manim import MathTex, Tex, TexTemplate, Text

from .project import ROOT_DIR, SHARED_BGM_DIR

# Pure black 3B1B canvas & classic high-contrast Manim colors
BG_COLOR = "#000000"
WHITE = "#FFFFFF"
GRAY_LIGHT = "#CCCCCC"
GRAY_AXIS = "#A8A8A8"
GRAY_DIM = "#555555"

# Authentic 3Blue1Brown NumberPlane grid colors (major blue + faded minor sub-grid)
GRID_MAJOR = "#2486A8"      # Crisp 3B1B cyan-blue major gridlines
GRID_MINOR = "#14485E"      # Subtle half-unit minor sub-gridlines
GRID_BLUE = GRID_MAJOR      # Backwards-compatible alias

BLUE = "#58C4DD"            # Classic Manim BLUE (primary curves)
BLUE_B = "#9CDCEB"
BLUE_D = "#29ABCA"
TEAL = "#5CD0B3"
GREEN = "#83C167"
YELLOW = "#FFFF00"          # Classic Manim YELLOW (highlights, arrows, exact refs)
GOLD = "#F0AC5F"            # Warm gold for reference curves
RED = "#FC6255"             # Classic Manim RED (errors, Gibbs, obstacles, cutoff)
MAROON = "#C55F73"
PURPLE = "#9A72AC"

MONO_FONT = "JetBrainsMono Nerd Font"

# Reserve bottom ~19.5% (y < -2.42) strictly clear for Manim LaTeX subtitles (or external SRT/CC)
SAFE_BOTTOM = -2.42
SAFE_TOP = 3.40
SUBTITLE_Y = -3.30

# Shared LaTeX template (Computer Modern serif + full AMS math)
TEX_TEMPLATE = TexTemplate()
TEX_TEMPLATE.add_to_preamble(r"\usepackage{amsmath}")
TEX_TEMPLATE.add_to_preamble(r"\usepackage{amssymb}")
TEX_TEMPLATE.add_to_preamble(r"\usepackage{mathtools}")

# Shared XeLaTeX Chinese + Noto Sans template (for CJK titles, thumbnails, and overlays)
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


def serif(text: str, font_size: float = 38, color: str = WHITE, **kwargs) -> Tex:
    """Plain LaTeX Computer Modern serif text (matches 3B1B style)."""
    return Tex(text, tex_template=TEX_TEMPLATE, font_size=font_size, color=color, **kwargs)


def mtex(*tex_strings: str, font_size: float = 40, color: str = WHITE, **kwargs) -> MathTex:
    """LaTeX MathTex with shared AMS preamble."""
    return MathTex(
        *tex_strings,
        tex_template=TEX_TEMPLATE,
        font_size=font_size,
        color=color,
        **kwargs,
    )


def code_text(text: str, font_size: float = 20, color: str = WHITE, **kwargs) -> Text:
    """Monospace text strictly for literal Graphwar input strings & Java code."""
    return Text(text, font=MONO_FONT, font_size=font_size, color=color, **kwargs)
