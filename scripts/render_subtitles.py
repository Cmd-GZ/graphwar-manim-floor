#!/usr/bin/env python3
"""Independent Manim LaTeX subtitle renderer & ffmpeg compositor.

Renders every subtitle cue from `subtitles/en.json` (with full LaTeX formulas!)
as a crisp transparent RGBA PNG using Manim's own `Tex` + `Camera` in a single
fast Python pass, then composites the subtitle layer onto any clean base video
using exact frame-accurate cue timestamps from `build/cues/*.json`.

Why this architecture:
- Clean base video stays 100% subtitle-free (ideal for YouTube CC or future EN+ZH).
- Real LaTeX math (floor(x), arctan(cot(pi x)), fractions, derivatives) inside subtitles.
- Exact pixel-locked bottom band (`y = -3.30`, strictly below `SAFE_BOTTOM = -2.42`).
- Switching between EN, ZH, or bilingual EN+ZH only re-runs this script (~15s),
  never requiring any of the 9 math scenes to be re-rendered!
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from scripts.build_srt import QUALITY_DIRS, SCENE_META, probe_duration

RES_MAP = {
    "l": (854, 480, 15),
    "m": (1280, 720, 30),
    "h": (1920, 1080, 60),
    "k": (3840, 2160, 60),
}


def render_cue_pngs(
    cues_by_id: dict[str, dict],
    ordered_ids: list[str],
    out_dir: Path,
    width: int,
    height: int,
    lang_key: str = "tex",
    bilingual_key: str | None = None,
) -> dict[str, Path]:
    """Use Manim's Camera + Tex (transparent RGBA) to render every cue PNG once."""
    from manim import Camera, DOWN, Rectangle, Tex, TexTemplate, VGroup, config
    from src.style import SUBTITLE_Y

    # Clean sans-serif prose (Latin Modern Sans / Helvetica) while keeping all $...$ math in crisp Computer Modern!
    sub_tex_template = TexTemplate()
    sub_tex_template.add_to_preamble(r"\usepackage[T1]{fontenc}")
    sub_tex_template.add_to_preamble(r"\usepackage{lmodern}")
    sub_tex_template.add_to_preamble(r"\usepackage{amsmath}")
    sub_tex_template.add_to_preamble(r"\usepackage{amssymb}")
    sub_tex_template.add_to_preamble(r"\usepackage{mathtools}")
    sub_tex_template.add_to_preamble(r"\renewcommand{\familydefault}{\sfdefault}")

    config.pixel_width = width
    config.pixel_height = height
    config.frame_width = 14.222222222222221
    config.frame_height = 8.0
    config.background_opacity = 0.0

    out_dir.mkdir(parents=True, exist_ok=True)

    # Blank transparent frame for pauses between cues
    blank_path = out_dir / "_blank.png"
    if not blank_path.exists():
        Image.new("RGBA", (width, height), (0, 0, 0, 0)).save(blank_path)

    manifest_path = out_dir / "_manifest.json"
    manifest: dict[str, str] = (
        json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}
    )
    rendered: dict[str, Path] = {"_blank": blank_path}

    for idx, cid in enumerate(ordered_ids, start=1):
        entry = cues_by_id[cid]
        tex_str = entry.get(lang_key) or entry["text"]
        bilingual_str = entry.get(bilingual_key, "") if bilingual_key else ""
        cache_key = f"sf|{width}x{height}|{tex_str}|{bilingual_str}"
        out_png = out_dir / f"{cid}.png"

        if out_png.exists() and manifest.get(cid) == cache_key:
            rendered[cid] = out_png
            continue

        # Wrap inside a centered LaTeX parbox so sans-serif prose + inline $...$ formulas balance cleanly!
        wrapped = r"\parbox{11.4cm}{\centering " + tex_str + "}"
        mob = Tex(wrapped, tex_template=sub_tex_template, font_size=28, color="#F5F5F5")
        if mob.width > 12.8:
            mob.scale_to_fit_width(12.8)
        if mob.height > 1.05:
            mob.scale_to_fit_height(1.05)

        if bilingual_str:
            second = Tex(
                r"\parbox{11.4cm}{\centering " + bilingual_str + "}",
                tex_template=sub_tex_template,
                font_size=24,
                color="#DCDCDC",
            )
            if second.width > 12.8:
                second.scale_to_fit_width(12.8)
            sub_group = VGroup(mob, second).arrange(DOWN, buff=0.10)
            if sub_group.height > 1.18:
                sub_group.scale_to_fit_height(1.18)
        else:
            sub_group = VGroup(mob)

        sub_group.move_to([0.0, SUBTITLE_Y, 0.0])

        # Subtle dark transparent scrim strictly inside the bottom subtitle band for contrast
        scrim = Rectangle(
            width=sub_group.width + 0.50,
            height=sub_group.height + 0.24,
            fill_color="#000000",
            fill_opacity=0.72,
            stroke_width=0.0,
        ).move_to(sub_group)

        cam = Camera(
            pixel_width=width,
            pixel_height=height,
            background_opacity=0.0,
        )
        cam.capture_mobjects([scrim, sub_group])
        cam.get_image().save(out_png)
        manifest[cid] = cache_key
        rendered[cid] = out_png

        if idx % 20 == 0 or idx == len(ordered_ids):
            print(f"Rendered subtitle PNGs: {idx}/{len(ordered_ids)}")

    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    return rendered


def composite_subtitles(
    base_mp4: Path,
    timeline: list[tuple[str, float, float]],
    total_duration: float,
    png_map: dict[str, Path],
    out_mp4: Path,
    fps: int,
) -> None:
    """Composite transparent Manim subtitle PNGs onto base_mp4 via ffmpeg concat overlay."""
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    concat_file = out_mp4.with_suffix(".sub_concat.txt")
    blank = png_map["_blank"].resolve()

    lines: list[str] = []
    cursor = 0.0
    for cid, t0, t1 in timeline:
        t0 = max(cursor, t0)
        t1 = max(t0 + 0.05, t1)
        if t0 > cursor + 0.005:
            lines.append(f"file '{blank}'")
            lines.append(f"duration {t0 - cursor:.4f}")
        p = png_map[cid].resolve()
        lines.append(f"file '{p}'")
        lines.append(f"duration {t1 - t0:.4f}")
        cursor = t1

    if total_duration > cursor + 0.005:
        lines.append(f"file '{blank}'")
        lines.append(f"duration {total_duration - cursor:.4f}")
    # ffmpeg concat demuxer requires repeating the final image entry without duration
    lines.append(f"file '{blank}'")

    concat_file.write_text("\n".join(lines) + "\n", encoding="utf-8")

    cmd = [
        "ffmpeg", "-y", "-v", "warning",
        "-i", str(base_mp4),
        "-f", "concat", "-safe", "0", "-i", str(concat_file),
        "-filter_complex", f"[1:v]fps={fps},format=rgba[sub];[0:v][sub]overlay=0:0:shortest=1[out]",
        "-map", "[out]",
        "-map", "0:a?",
        "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p",
        "-c:a", "copy",
        str(out_mp4),
    ]
    subprocess.run(cmd, check=True)
    concat_file.unlink(missing_ok=True)
    print(f"Composited Manim LaTeX subtitles onto: {out_mp4}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Render independent Manim LaTeX subtitles & composite onto video.")
    parser.add_argument("targets", nargs="*", help="Optional scene IDs like s01 s02 (empty = all 9)")
    parser.add_argument("-q", "--quality", choices=["l", "m", "h", "k"], default="l")
    parser.add_argument("--subtitles-json", type=Path, default=ROOT / "subtitles" / "en.json")
    parser.add_argument("--base-mp4", type=Path, required=True, help="Clean subtitle-free base MP4")
    parser.add_argument("-o", "--out", type=Path, required=True, help="Output composited MP4 with Manim LaTeX subtitles")
    parser.add_argument("--bilingual-key", type=str, default=None, help="Optional secondary key (e.g. 'zh') for bilingual stack")
    args = parser.parse_args()

    width, height, fps = RES_MAP[args.quality]
    qdir = QUALITY_DIRS[args.quality]
    selected = [m for m in SCENE_META if not args.targets or m[0] in args.targets]

    # Load master subtitle JSON (with `tex` formulas)
    sub_data = json.loads(args.subtitles_json.read_text(encoding="utf-8"))
    cues_by_id: dict[str, dict] = {}
    for _, items in sub_data.items():
        for item in items:
            cues_by_id[item["id"]] = item

    # Build exact global timeline from rendered scene cue logs + ffprobe durations
    timeline: list[tuple[str, float, float]] = []
    ordered_ids: list[str] = []
    offset = 0.0
    for sid, stem, cls_name in selected:
        mp4 = ROOT / "media" / "videos" / stem / qdir / f"{cls_name}.mp4"
        cue_file = ROOT / "build" / "cues" / f"{stem}.json"
        if not mp4.exists() or not cue_file.exists():
            raise FileNotFoundError(f"Missing {mp4} or {cue_file}")
        for c in json.loads(cue_file.read_text(encoding="utf-8")):
            cid = c["id"]
            timeline.append((cid, offset + float(c["start"]), offset + float(c["end"])))
            ordered_ids.append(cid)
        offset += probe_duration(mp4)

    png_dir = ROOT / "build" / f"subtitle_pngs_{width}x{height}"
    png_map = render_cue_pngs(
        cues_by_id, ordered_ids, png_dir, width, height, bilingual_key=args.bilingual_key
    )
    composite_subtitles(args.base_mp4, timeline, offset, png_map, args.out, fps)


if __name__ == "__main__":
    main()
