#!/usr/bin/env python3
"""Align multi-segment bilingual subtitle flip points to natural speech pauses in TTS WAVs.

For every cue in `subtitles/en.json` with a `segments` list, inspects the synthesized
WAV with `ffmpeg silencedetect` to find the natural breath/clause pause closest to the
text-length proportional split point, and stores exact `start_ratio` / `end_ratio` on
each segment.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def probe_duration(wav_path: Path) -> float:
    out = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(wav_path),
        ],
        text=True,
    ).strip()
    return float(out)


def detect_pauses(wav_path: Path, noise_db: float = -34.0, min_dur: float = 0.14) -> list[tuple[float, float, float]]:
    """Return list of (start, end, midpoint) for detected speech pauses inside wav_path."""
    proc = subprocess.run(
        [
            "ffmpeg",
            "-i",
            str(wav_path),
            "-af",
            f"silencedetect=noise={noise_db}dB:d={min_dur}",
            "-f",
            "null",
            "-",
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    stderr = proc.stderr
    starts = [float(x) for x in re.findall(r"silence_start:\s*([0-9.]+)", stderr)]
    ends = [float(x) for x in re.findall(r"silence_end:\s*([0-9.]+)", stderr)]
    pauses: list[tuple[float, float, float]] = []
    for s, e in zip(starts, ends):
        if s > 0.25:  # ignore initial silence
            pauses.append((s, e, 0.5 * (s + e)))
    return pauses


def main() -> None:
    ap = argparse.ArgumentParser(description="Snap bilingual segment split ratios to natural TTS pauses.")
    ap.add_argument("--subtitles", type=Path, default=ROOT / "subtitles" / "en.json")
    ap.add_argument("--tts-dir", type=Path, default=ROOT / "build" / "tts_audio" / "charon")
    args = ap.parse_args()

    data = json.loads(args.subtitles.read_text(encoding="utf-8"))
    aligned = 0
    fallback = 0

    for _, cues in data.items():
        if not isinstance(cues, list):
            continue
        for c in cues:
            segs = c.get("segments")
            if not segs or len(segs) < 2:
                continue
            wav_path = args.tts_dir / f"{c['id']}.wav"
            if not wav_path.is_file():
                continue

            dur = probe_duration(wav_path)
            if dur <= 0.5:
                continue

            # Compute text-proportional target split points based on English segment length
            lens = [max(4, len(re.sub(r"\\[a-zA-Z]+|[\$\{\}]", "", s.get("tex", "")))) for s in segs]
            tot = float(sum(lens))
            targets: list[float] = []
            acc = 0.0
            for ln in lens[:-1]:
                acc += ln / tot
                targets.append(acc)

            # Detect pauses (try tighter threshold first, relax if none found)
            pauses = detect_pauses(wav_path, noise_db=-34.0, min_dur=0.14)
            if not pauses:
                pauses = detect_pauses(wav_path, noise_db=-28.0, min_dur=0.09)

            split_ratios: list[float] = []
            prev_r = 0.08
            for idx_t, targ in enumerate(targets):
                lo = max(prev_r + 0.12, targ - 0.22)
                hi = min(0.88 - 0.12 * (len(targets) - 1 - idx_t), targ + 0.22)
                candidates = [(p[2] / dur, p[1] - p[0]) for p in pauses if lo <= (p[2] / dur) <= hi]
                if candidates:
                    # Prefer pause close to target weighted slightly toward longer natural pauses
                    best_r = min(candidates, key=lambda item: abs(item[0] - targ) - 0.15 * min(0.5, item[1]))[0]
                    split_ratios.append(best_r)
                    aligned += 1
                else:
                    split_ratios.append(targ)
                    fallback += 1
                prev_r = split_ratios[-1]

            bounds = [0.0] + split_ratios + [1.0]
            for seg, r0, r1 in zip(segs, bounds[:-1], bounds[1:]):
                seg["start_ratio"] = round(r0, 4)
                seg["end_ratio"] = round(r1, 4)

    args.subtitles.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Aligned segment split points: {aligned} snapped to natural speech pauses, {fallback} proportional fallback.")


if __name__ == "__main__":
    main()
