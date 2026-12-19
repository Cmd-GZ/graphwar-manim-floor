#!/usr/bin/env python3
"""Build a frame-accurate standalone .srt subtitle file from rendered scene cue logs."""

from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CUES_DIR = ROOT / "build" / "cues"

SCENE_META = [
    ("s01", "s01_intro", "S01Intro"),
    ("s02", "s02_trivial_finnley", "S02TrivialAndFinnley"),
    ("s03", "s03_arctan_evolution", "S03ArctanEvolution"),
    ("s04", "s04_breakpoints_cot", "S04BreakpointsCot"),
    ("s05", "s05_plot_twist", "S05PlotTwist"),
    ("s06", "s06_dlc_ode", "S06DlcOde"),
    ("s07", "s07_dlc_fixed_points", "S07DlcFixedPoints"),
    ("s08", "s08_dlc_rademacher", "S08DlcRademacher"),
    ("s09", "s09_outro_summary", "S09OutroSummary"),
]

QUALITY_DIRS = {"l": "480p15", "m": "720p30", "h": "1080p60", "k": "2160p60"}


def fmt_srt_time(seconds: float) -> str:
    ms_total = max(0, int(round(seconds * 1000)))
    h, rem = divmod(ms_total, 3_600_000)
    m, rem = divmod(rem, 60_000)
    s, ms = divmod(rem, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def probe_duration(mp4: Path) -> float:
    out = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(mp4),
        ],
        text=True,
    ).strip()
    return float(out)


def wrap_caption(text: str, max_chars: int = 58) -> str:
    """Wrap long English subtitle lines cleanly into at most 2 balanced lines."""
    if len(text) <= max_chars:
        return text
    words = text.split()
    mid = len(text) // 2
    best_i = 1
    best_dist = 10**9
    cur = 0
    for i, w in enumerate(words[:-1], start=1):
        cur += len(w) + (1 if i > 1 else 0)
        if abs(cur - mid) < best_dist:
            best_dist = abs(cur - mid)
            best_i = i
    return " ".join(words[:best_i]) + "\n" + " ".join(words[best_i:])


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("targets", nargs="*", help="Scene IDs like s01 s02 (empty = all)")
    parser.add_argument("-q", "--quality", choices=["l", "m", "h", "k"], default="l")
    parser.add_argument("-o", "--out", type=Path, required=True, help="Output .srt path")
    parser.add_argument("--mux-mp4", type=Path, default=None, help="Optional: concat video and mux soft .srt into .mkv")
    args = parser.parse_args()

    selected = [m for m in SCENE_META if not args.targets or m[0] in args.targets]
    qdir = QUALITY_DIRS[args.quality]

    offset = 0.0
    srt_entries = []
    mp4s = []
    idx = 1

    for sid, stem, cls_name in selected:
        mp4 = ROOT / "media" / "videos" / stem / qdir / f"{cls_name}.mp4"
        cue_file = CUES_DIR / f"{stem}.json"
        if not mp4.exists() or not cue_file.exists():
            raise FileNotFoundError(f"Missing {mp4} or {cue_file}")
        mp4s.append(mp4)
        cues = json.loads(cue_file.read_text(encoding="utf-8"))
        for c in cues:
            t0 = offset + float(c["start"])
            t1 = offset + float(c["end"])
            txt = wrap_caption(c["text"])
            srt_entries.append(f"{idx}\n{fmt_srt_time(t0)} --> {fmt_srt_time(t1)}\n{txt}\n")
            idx += 1
        offset += probe_duration(mp4)

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text("\n".join(srt_entries), encoding="utf-8")
    print(f"Wrote {idx - 1} subtitle cues to {args.out} (total duration={offset:.1f}s)")

    if args.mux_mp4 is not None:
        args.mux_mp4.parent.mkdir(parents=True, exist_ok=True)
        list_file = args.mux_mp4.with_suffix(".concat.txt")
        list_file.write_text("\n".join(f"file '{p.resolve()}'" for p in mp4s) + "\n", encoding="utf-8")
        subprocess.run(
            [
                "ffmpeg", "-y", "-v", "warning",
                "-f", "concat", "-safe", "0", "-i", str(list_file),
                "-c", "copy", str(args.mux_mp4),
            ],
            check=True,
        )
        list_file.unlink(missing_ok=True)
        # Also create soft-subtitled .mkv so players auto-display independent SRT!
        mkv_path = args.mux_mp4.with_suffix(".mkv")
        subprocess.run(
            [
                "ffmpeg", "-y", "-v", "warning",
                "-i", str(args.mux_mp4),
                "-i", str(args.out),
                "-c", "copy",
                "-c:s", "srt",
                "-metadata:s:s:0", "language=eng",
                "-disposition:s:0", "default",
                str(mkv_path),
            ],
            check=True,
        )
        print(f"Created clean video {args.mux_mp4} + soft-subtitled {mkv_path}")


if __name__ == "__main__":
    main()
