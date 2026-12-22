#!/usr/bin/env python3
"""Crop curated screenshots from videos/floor/rawpics/ into videos/floor/assets/crops/."""

from pathlib import Path
from PIL import Image

VIDEO_DIR = Path(__file__).resolve().parent.parent
ROOT = VIDEO_DIR.parent.parent
RAW = VIDEO_DIR / "rawpics"
OUT = VIDEO_DIR / "assets" / "crops"

# (output_name, src_filename, (left, top, right, bottom) or None for full image)
CROP_SPECS = [
    # Ch 2: Discord question + Finnley's 2 replies
    ("discord_finnley_answers.png", "1.png", (0, 0, 1098, 330)),
    # Ch 3: Finnley's generalized arctan constants + TeXit render + "Awwwwwwsome"
    ("discord_finnley_atan2.png", "7.png", (0, 0, 1062, 340)),
    # Ch 3: Inigo Quilez discovery + TeXit render + "inigo quilez the goat" / "so true"
    ("discord_iq_arctan.png", "12.png", (0, 0, 1085, 586)),
    # Ch 4: Graphwar I real composition floor(2*sin(x)) + Discord retune exchange
    ("gw1_floor_2sinx.png", "14.png", None),
    ("discord_2sinx_retune.png", "15.png", (0, 0, 1077, 215)),
    # Ch 5: Graphwar I arcsin(sin(x)) triangle wave & Discord moments
    ("gw1_arcsin_sinx.png", "28.png", None),
    ("discord_finnley_arcsin_floor.png", "29.png", (0, 0, 1074, 334)),
    ("discord_finnley_5x.png", "42.png", (0, 540, 1104, 879)),
    ("discord_finnley_cot_sgn.png", "49.png", (0, 72, 1051, 432)),
    # Ch 5: Final 4-x formula running cleanly in Graphwar I & Graphwar II
    ("gw1_final_4x.png", "53.png", None),
    ("gw2_final_4x.png", "52.png", None),
    # Ch 6: ODE y' mode in Graphwar I (Gaussian & Lorentzian) + Discord Lorentzian reaction
    ("gw1_ode_y1_gaussian.png", "62.png", None),
    ("gw1_ode_y1_lorentzian.png", "83.png", None),
    ("discord_ode_lorentz_short.png", "80.png", (0, 195, 580, 700)),
    # Ch 7: Fixed-point Discord reveal + Finnley remark
    ("discord_fixed_point.png", "87.png", (0, 35, 1074, 608)),
    # Ch 8: Rademacher intro + spikes (without 2^k) vs clean staircase (with 2^k)
    ("discord_rademacher_intro.png", "88.png", (0, 222, 910, 505)),
    ("gw1_rademacher_spikes.png", "93.png", None),
    ("gw1_rademacher_clean.png", "96.png", None),
    ("gw2_rademacher_clean.png", "97.png", None),
]


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for out_name, src_name, box in CROP_SPECS:
        src_path = RAW / src_name
        im = Image.open(src_path).convert("RGBA")
        if box is not None:
            im = im.crop(box)
        out_path = OUT / out_name
        im.save(out_path)
        print(f"Saved {out_path.relative_to(ROOT)} ({im.size[0]}x{im.size[1]})")


if __name__ == "__main__":
    main()
