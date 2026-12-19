"""Visual theme, typography, LaTeX template, and subtitle safe-zone constants."""

from pathlib import Path
from manim import TexTemplate, Text, MathTex, config

ROOT_DIR = Path(__file__).resolve().parent.parent
ASSETS_CROPS_DIR = ROOT_DIR / "assets" / "crops"

# Color palette — 3B1B dark slate with high-contrast accents
BG_COLOR = "#0E1117"
SURFACE_BG = "#161B24"
SURFACE_ELEVATED = "#1D2432"
BORDER_SUBTLE = "#2E384B"
GRID_COLOR = "#222A38"
AXIS_COLOR = "#8B97AD"

TEXT_PRIMARY = "#F1F5F9"
TEXT_SECONDARY = "#CBD5E1"
TEXT_MUTED = "#7C8AA0"

GOLD_EXACT = "#F5E6A8"     # Exact floor(x) / reference curves
CYAN_MAIN = "#38BDF8"      # Primary approximation curve
EMERALD_GOOD = "#34D399"   # Stable / final / passing results
CORAL_BAD = "#F87171"      # Errors, Gibbs overshoot, cutoff, spikes
AMBER_ACCENT = "#FBBF24"   # Finnley breakthroughs, key highlights
VIOLET_ALT = "#A78BFA"     # Secondary functions / ODE / Rademacher bits
BLUE_ACCENT = "#60A5FA"
PINK_ACCENT = "#F472B6"

# Typography
SANS_FONT = "Cantarell"
MONO_FONT = "JetBrainsMono Nerd Font"

# Frame layout & Subtitle Safe Zone
# Manim default frame: x in [-7.11, 7.11], y in [-4.0, 4.0]
FRAME_W = config.frame_width
FRAME_H = config.frame_height
TOP_BAR_Y = 3.55
SAFE_TOP = 3.05
SAFE_BOTTOM = -2.85        # Bottom ~14.4% reserved exclusively for EN / bilingual subtitles
CONTENT_CENTER_Y = 0.15
SAFE_WIDTH = 13.0

# Shared LaTeX template with amsmath, amssymb, mathtools
TEX_TEMPLATE = TexTemplate()
TEX_TEMPLATE.add_to_preamble(r"\usepackage{amsmath}")
TEX_TEMPLATE.add_to_preamble(r"\usepackage{amssymb}")
TEX_TEMPLATE.add_to_preamble(r"\usepackage{mathtools}")


def ui_text(
    text: str,
    font_size: float = 28,
    color: str = TEXT_PRIMARY,
    weight: str = "NORMAL",
    font: str = SANS_FONT,
    **kwargs,
) -> Text:
    return Text(text, font=font, font_size=font_size, color=color, weight=weight, **kwargs)


def mono_text(
    text: str,
    font_size: float = 22,
    color: str = TEXT_PRIMARY,
    weight: str = "NORMAL",
    **kwargs,
) -> Text:
    return Text(text, font=MONO_FONT, font_size=font_size, color=color, weight=weight, **kwargs)


def mtex(*tex_strings: str, font_size: float = 36, color: str = TEXT_PRIMARY, **kwargs) -> MathTex:
    return MathTex(
        *tex_strings,
        tex_template=TEX_TEMPLATE,
        font_size=font_size,
        color=color,
        **kwargs,
    )
