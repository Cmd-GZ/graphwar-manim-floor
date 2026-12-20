#!/usr/bin/env python3
"""Build a frame-accurate standalone .srt subtitle file from rendered scene cue logs."""

from __future__ import annotations

import argparse
import json
import subprocess
from fractions import Fraction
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
FRAME_RATES = {"l": 15, "m": 30, "h": 60, "k": 60}


def fmt_srt_time(seconds: float) -> str:
    ms_total = max(0, int(round(seconds * 1000)))
    h, rem = divmod(ms_total, 3_600_000)
    m, rem = divmod(rem, 60_000)
    s, ms = divmod(rem, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def probe_duration(mp4: Path) -> float:
    """Measure Manim's constant-rate scenes by frame count.

    A chapter may end a few stream ticks early after concatenating animation
    fragments. Use the same frame grid as the final MP4 for every offset.
    """
    info = json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-select_streams", "v:0",
        "-show_entries", "stream=r_frame_rate,nb_frames:format=duration",
        "-of", "json", str(mp4),
    ], text=True))
    video = info["streams"][0]
    if "nb_frames" in video and video.get("r_frame_rate") not in (None, "0/0"):
        return float(int(video["nb_frames"]) / Fraction(video["r_frame_rate"]))
    return float(info["format"]["duration"])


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


def caption_pages(
    entry: dict, start: float, end: float, speech_duration: float | None,
) -> list[tuple[str, dict, float, float]]:
    """One set of absolute cut points for plain captions and both burnt-in tracks.

    Ratios refer to the untrimmed recording. A delayed first caption or the
    extra pause at the end of a beat must not displace the intermediate cuts.
    """
    cid = entry["id"]
    pages = entry.get("segments")
    if not pages:
        return [(cid, entry, start, end)]
    span = end - start
    if speech_duration and speech_duration > 0.2:
        span = min(span, speech_duration)
    weights = [float(p.get("weight", max(1, len(p.get("tex") or p.get("text", ""))))) for p in pages]
    total = sum(weights) or 1.0
    cuts = [start]
    for i in range(1, len(pages)):
        ratio = pages[i].get("start_ratio", pages[i-1].get("end_ratio", sum(weights[:i]) / total))
        cuts.append(start + float(ratio) * span)
    cuts.append(end)
    if any(left >= right for left, right in zip(cuts, cuts[1:])):
        raise ValueError(f"Invalid caption order for {cid}")
    return [(f"{cid}_p{i+1}", page, cuts[i], cuts[i+1]) for i, page in enumerate(pages)]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("targets", nargs="*", help="Scene IDs like s01 s02 (empty = all)")
    parser.add_argument("-q", "--quality", choices=["l", "m", "h", "k"], default="l")
    parser.add_argument("-o", "--out", type=Path, required=True, help="Output .srt path")
    parser.add_argument("--subtitles-json", type=Path, default=ROOT / "subtitles" / "en.json")
    parser.add_argument("--mux-mp4", type=Path, default=None, help="Optional: concat video and mux soft .srt into .mkv")
    args = parser.parse_args()

    selected = [m for m in SCENE_META if not args.targets or m[0] in args.targets]
    qdir = QUALITY_DIRS[args.quality]

    book = json.loads(args.subtitles_json.read_text(encoding="utf-8"))
    by_id = {cue["id"]: cue for chapter in book.values() for cue in chapter}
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
            start = offset + float(c["start"])
            first = offset + float(c.get("subtitle_start", c["start"]))
            end = offset + float(c["end"])
            record = by_id.get(c["id"], c)
            pages = caption_pages(record, start, end, c.get("speech_duration"))
            lines = [page.get("text") or page.get("tex", "") for _, page, _, _ in pages]
            # Preserve the rendered scene's exact wording for old logs or
            # newly edited cues without a full set of plain-text pages.
            if " ".join(lines) != c["text"]:
                pages, lines = [(c["id"], c, start, end)], [c["text"]]
            for (_, _, t0, t1), line in zip(pages, lines):
                t0 = max(first, t0)
                if t0 >= t1:
                    raise ValueError(f"Subtitle starts too late for {c['id']}")
                srt_entries.append(
                    f"{idx}\n{fmt_srt_time(t0)} --> {fmt_srt_time(t1)}\n{wrap_caption(line)}\n"
                )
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
                "-c", "copy", "-video_track_timescale", str(FRAME_RATES[args.quality]),
                str(args.mux_mp4),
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
                "-c:v", "copy",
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
