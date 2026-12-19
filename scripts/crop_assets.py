#!/usr/bin/env python3
"""Crop curated screenshots from rawpics/ into assets/crops/ cleanly."""

from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "rawpics"
OUT = ROOT / "assets" / "crops"

# (output_name, src_filename, (left, top, right, bottom) or None for full image)
CROP_SPECS = [
    # Ch 2: Discord question + Finnley's 2 replies (excluding Aug 4 divider & chatter)
    ("discord_finnley_answers.png", "1.png", (0, 0, 1098, 330)),
    # Ch 3: Inigo Quilez discovery + TeXit render + "inigo quilez the goat" / "so true"
    ("discord_iq_arctan.png", "12.png", (0, 0, 1085, 586)),
    # Ch 4: Graphwar I real composition floor(2*sin(x))
    ("gw1_floor_2sinx.png", "14.png", None),
    # Ch 5: Graphwar I arcsin(sin(x)) triangle wave
    ("gw1_arcsin_sinx.png", "28.png", None),
    # Ch 5: Finnley noticing arcsin(cos(pi x)) sgn(sin(pi x))
    ("discord_finnley_arcsin_floor.png", "29.png", (0, 0, 1074, 334)),
    # Ch 5: Finnley's cos/sqrt(1-cos^2) = cot*sgn(sin) breakthrough + "Yeeeeah"
    ("discord_finnley_cot_sgn.png", "49.png", (0, 72, 1051, 432)),
    # Ch 5: Final 4-x formula running cleanly in Graphwar I & Graphwar II
    ("gw1_final_4x.png", "53.png", None),
    ("gw2_final_4x.png", "52.png", None),
    # Ch 6: ODE y' mode in Graphwar I (Gaussian & Lorentzian)
    ("gw1_ode_y1_gaussian.png", "62.png", None),
    ("gw1_ode_y1_lorentzian.png", "83.png", None),
    # Ch 8: Rademacher spikes (without 2^k) vs clean staircase (with 2^k) in GW I & II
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
