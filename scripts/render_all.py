#!/usr/bin/env python3
"""Render individual or all Manim scenes, extract QA contact sheets, or stitch full video."""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
# Prefer the active Python environment. Retain the original local checkout
# for calls from the system Python, then fall back to the user's PATH.
MANIM_BIN = next(
    (path for path in (
        Path(sys.executable).with_name("manim"),
        Path.home() / "manim" / ".venv" / "bin" / "manim",
    ) if path.is_file()),
    "manim",
)

SCENES = [
    ("s01", "src/scenes/s01_intro.py", "S01Intro"),
    ("s02", "src/scenes/s02_trivial_finnley.py", "S02TrivialAndFinnley"),
    ("s03", "src/scenes/s03_arctan_evolution.py", "S03ArctanEvolution"),
    ("s04", "src/scenes/s04_breakpoints_cot.py", "S04BreakpointsCot"),
    ("s05", "src/scenes/s05_plot_twist.py", "S05PlotTwist"),
    ("s06", "src/scenes/s06_dlc_ode.py", "S06DlcOde"),
    ("s07", "src/scenes/s07_dlc_fixed_points.py", "S07DlcFixedPoints"),
    ("s08", "src/scenes/s08_dlc_rademacher.py", "S08DlcRademacher"),
    ("s09", "src/scenes/s09_outro_summary.py", "S09OutroSummary"),
]

QUALITY_DIRS = {
    "l": "480p15",
    "m": "720p30",
    "h": "1080p60",
    "k": "2160p60",
}


def video_path(file_rel: str, cls_name: str, quality: str) -> Path:
    stem = Path(file_rel).stem
    qdir = QUALITY_DIRS[quality]
    return ROOT / "media" / "videos" / stem / qdir / f"{cls_name}.mp4"


def render_scene(file_rel: str, cls_name: str, quality: str, dump_beats: Path | None) -> Path:
    env = os.environ.copy()
    env["PYTHONPATH"] = str(ROOT) + (os.pathsep + env["PYTHONPATH"] if env.get("PYTHONPATH") else "")
    if dump_beats is not None:
        env["DUMP_CUES_DIR"] = str(dump_beats.resolve())
    cmd = [str(MANIM_BIN), f"-q{quality}", str(ROOT / file_rel), cls_name]
    print("Running:", " ".join(cmd))
    subprocess.run(cmd, cwd=ROOT, env=env, check=True)
    return video_path(file_rel, cls_name, quality)


def make_qa_sheet(mp4_path: Path, out_png: Path, num_frames: int = 12) -> None:
    """Extract evenly spaced frames from an MP4 and tile them into a QA contact sheet."""
    probe = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(mp4_path),
        ],
        text=True,
    ).strip()
    duration = max(float(probe), 0.5)
    cols = 4
    rows = (num_frames + cols - 1) // cols
    fw, fh = 480, 270
    canvas = Image.new("RGB", (cols * fw, rows * fh), (12, 15, 22))
    draw = ImageDraw.Draw(canvas)

    tmp_dir = out_png.parent / f"_tmp_{mp4_path.stem}"
    tmp_dir.mkdir(parents=True, exist_ok=True)
    for i in range(num_frames):
        t = duration * (i + 0.5) / num_frames
        frame_file = tmp_dir / f"f_{i:02d}.png"
        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-v",
                "error",
                "-ss",
                f"{t:.3f}",
                "-i",
                str(mp4_path),
                "-frames:v",
                "1",
                str(frame_file),
            ],
            check=True,
        )
        if frame_file.exists():
            im = Image.open(frame_file).convert("RGB").resize((fw, fh), Image.Resampling.LANCZOS)
            r, c = divmod(i, cols)
            canvas.paste(im, (c * fw, r * fh))
            # Draw subtle subtitle safe-zone dashed reference at bottom 14.4%
            safe_y = int(fh * (1.0 - 0.144))
            draw.line([(c * fw, r * fh + safe_y), ((c + 1) * fw, r * fh + safe_y)], fill=(240, 180, 60), width=1)
            draw.rectangle([c * fw, r * fh, (c + 1) * fw - 1, (r + 1) * fh - 1], outline=(60, 70, 90))
            draw.rectangle([(c + 1) * fw - 92, r * fh + 4, (c + 1) * fw - 4, r * fh + 22], fill=(10, 12, 18))
            draw.text(((c + 1) * fw - 88, r * fh + 6), f"t={t:5.1f}s", fill=(245, 230, 168))
            frame_file.unlink()
    try:
        tmp_dir.rmdir()
    except OSError:
        pass
    out_png.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out_png)
    print(f"Saved QA sheet: {out_png} (duration={duration:.1f}s)")


def concat_videos(mp4s: list[Path], out_mp4: Path) -> None:
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    list_file = out_mp4.with_suffix(".concat.txt")
    with open(list_file, "w", encoding="utf-8") as f:
        for p in mp4s:
            f.write(f"file '{p.resolve()}'\n")
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-v",
            "warning",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            str(list_file),
            "-c",
            "copy",
            str(out_mp4),
        ],
        check=True,
    )
    list_file.unlink(missing_ok=True)
    print(f"Stitched full video: {out_mp4}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("targets", nargs="*", help="Scene IDs like s01 s02 (empty = all)")
    parser.add_argument("-q", "--quality", choices=["l", "m", "h", "k"], default="l")
    parser.add_argument("--qa-dir", type=Path, default=None, help="Directory for QA contact sheets")
    parser.add_argument("--qa-only", action="store_true", help="Skip rendering; only build QA sheets / concat from existing MP4s")
    parser.add_argument("--frames", type=int, default=12)
    parser.add_argument("--concat", type=Path, default=None, help="Output MP4 path to stitch rendered scenes")
    parser.add_argument("--dump-beats", type=Path, default=None, help="Dump beat JSON timelines here")
    args = parser.parse_args()

    selected = [s for s in SCENES if not args.targets or s[0] in args.targets]
    rendered = []
    for sid, file_rel, cls_name in selected:
        if args.qa_only:
            mp4 = video_path(file_rel, cls_name, args.quality)
        else:
            mp4 = render_scene(file_rel, cls_name, args.quality, args.dump_beats)
        rendered.append(mp4)
        if args.qa_dir is not None and mp4.exists():
            make_qa_sheet(mp4, args.qa_dir / f"qa_{sid}.png", num_frames=args.frames)

    if args.concat is not None and rendered:
        concat_videos(rendered, args.concat)


if __name__ == "__main__":
    main()
