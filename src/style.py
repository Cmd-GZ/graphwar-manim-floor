"""Authentic 3Blue1Brown visual palette, LaTeX typography, and safe-zone geometry."""

from pathlib import Path
from manim import MathTex, Tex, TexTemplate, Text

ROOT_DIR = Path(__file__).resolve().parent.parent
ASSETS_CROPS_DIR = ROOT_DIR / "assets" / "crops"
SUBTITLES_EN_PATH = ROOT_DIR / "subtitles" / "en.json"
BEATS_BUILD_DIR = ROOT_DIR / "build" / "cues"

# Pure black 3B1B canvas & classic high-contrast Manim colors
BG_COLOR = "#000000"
WHITE = "#FFFFFF"
GRAY_LIGHT = "#CCCCCC"
GRAY_AXIS = "#888888"
GRAY_DIM = "#555555"

GRID_BLUE = "#1B4965"       # Iconic subtle deep-blue 3B1B grid on pure black
BLUE = "#58C4DD"            # Classic Manim BLUE (primary curves)
BLUE_B = "#9CDCEB"
BLUE_D = "#29ABCA"
TEAL = "#5CD0B3"
GREEN = "#83C167"
YELLOW = "#FFFF00"          # Classic Manim YELLOW (highlights, arrows, exact refs)
GOLD = "#F0AC5F"            # Warm gold for reference floor(x)
RED = "#FC6255"             # Classic Manim RED (errors, Gibbs, obstacles, cutoff)
MAROON = "#C55F73"
PURPLE = "#9A72AC"

MONO_FONT = "JetBrainsMono Nerd Font"

# Reserve bottom ~13.5% (y < -2.92) strictly clear for external EN / EN+ZH subtitles
SAFE_BOTTOM = -2.92
SAFE_TOP = 3.35

# Shared LaTeX template (Computer Modern serif + full AMS math)
TEX_TEMPLATE = TexTemplate()
TEX_TEMPLATE.add_to_preamble(r"\usepackage{amsmath}")
TEX_TEMPLATE.add_to_preamble(r"\usepackage{amssymb}")
TEX_TEMPLATE.add_to_preamble(r"\usepackage{mathtools}")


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
