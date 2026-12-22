#!/usr/bin/env python3
"""Sample-accurate narration assembly + chapter-mapped BGM auto-mixer with voice sidechain ducking.

Reads (for `--video <slug>`):
- Exact rendered scene durations (`media/<slug>/videos/<stem>/<qdir>/<cls>.mp4`)
- Exact cue timestamps (`build/<slug>/cues/<stem>.json`)
- Synthesized TTS WAVs (`build/<slug>/tts_audio/<voice>/<cid>.wav`)
- Per-video BGM mapping (`videos/<slug>/tracks.json` pointing into shared `assets/bgm/`)

Produces:
- Sample-accurate 48kHz stereo voice track (`build/<slug>/audio_mix/voice_<q>.wav`)
- Chapter-mapped crossfaded BGM track (`build/<slug>/audio_mix/bgm_<q>.wav`)
- Sidechain-ducked, -14 LUFS broadcast-normalized master audio (`build/<slug>/audio_mix/master_<q>.m4a`)
- Optional muxed MP4 (`--mux-in <video.mp4> --mux-out <out.mp4>`)
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from scripts.build_srt import probe_duration
from shared.project import SceneSpec, VideoProject, add_video_arg, load_project

SR = 48000


def decode_to_f32_stereo(audio_path: Path, sr: int = SR) -> np.ndarray:
    """Decode any audio file (MP3/WAV/FLAC) to float32 stereo array shape (N, 2) in [-1, 1]."""
    raw = subprocess.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-i",
            str(audio_path),
            "-ar",
            str(sr),
            "-ac",
            "2",
            "-f",
            "f32le",
            "-",
        ]
    )
    arr = np.frombuffer(raw, dtype=np.float32)
    return arr.reshape(-1, 2).copy()


def write_wav_stereo(path: Path, samples: np.ndarray, sr: int = SR) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    clipped = np.clip(samples, -1.0, 1.0)
    pcm16 = (clipped * 32767.0).astype(np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm16.tobytes())


def loop_with_crossfade(track: np.ndarray, target_len: int, xfade_s: float = 4.0) -> np.ndarray:
    """Seamlessly extend a stereo track to target_len samples using equal-power crossfades."""
    n = len(track)
    if n >= target_len:
        return track[:target_len].copy()

    xf = min(int(xfade_s * SR), n // 4)
    out = np.zeros((target_len, 2), dtype=np.float32)

    # First copy
    out[:n] = track
    pos = n - xf
    while pos < target_len:
        rem = target_len - pos
        take = min(n, rem)
        seg = track[:take].copy()
        actual_xf = min(xf, take, target_len - pos)
        if actual_xf > 0:
            t = np.linspace(0.0, np.pi / 2.0, actual_xf, dtype=np.float32)[:, None]
            out[pos : pos + actual_xf] *= np.cos(t)
            seg[:actual_xf] *= np.sin(t)
        out[pos : pos + take] += seg
        pos += n - xf
    return out


def build_voice_track(
    proj: VideoProject,
    scene_offsets: dict[str, tuple[float, float]],
    selected: list[SceneSpec],
    tts_dir: Path,
    total_dur: float,
) -> np.ndarray:
    total_samples = round(total_dur * SR) + SR
    voice = np.zeros((total_samples, 2), dtype=np.float32)
    placed = 0

    for spec in selected:
        t_off, _ = scene_offsets[spec.id]
        cue_file = proj.scene_cue_log(spec)
        if not cue_file.is_file():
            raise FileNotFoundError(cue_file)
        for c in json.loads(cue_file.read_text(encoding="utf-8")):
            cid = c["id"]
            wav_p = tts_dir / f"{cid}.wav"
            if not wav_p.is_file():
                raise FileNotFoundError(wav_p)
            clip = decode_to_f32_stereo(wav_p, sr=SR)
            start_idx = max(0, int(round((t_off + float(c["start"])) * SR)))
            end_idx = min(total_samples, start_idx + len(clip))
            take = end_idx - start_idx
            if take > 0:
                voice[start_idx:end_idx] += clip[:take]
                placed += 1

    print(f"Assembled voice track: {placed} TTS clips across {total_dur:.1f}s", flush=True)
    return voice[: round(total_dur * SR)]


def build_bgm_track(
    scene_offsets: dict[str, tuple[float, float]],
    tracks_json: Path,
    total_dur: float,
    project_root: Path | None = None,
) -> np.ndarray:
    total_samples = round(total_dur * SR)
    bgm = np.zeros((total_samples, 2), dtype=np.float32)
    records = json.loads(tracks_json.read_text(encoding="utf-8"))

    # Group contiguous time intervals per track record
    intervals: list[tuple[float, float, dict]] = []
    for rec in records:
        sids = [s for s in rec.get("scenes", []) if s in scene_offsets]
        if not sids:
            continue
        t0 = min(scene_offsets[s][0] for s in sids)
        t1 = max(scene_offsets[s][1] for s in sids)
        intervals.append((t0, t1, rec))
    intervals.sort(key=lambda x: x[0])

    xfade_s = 3.2
    xf = int(xfade_s * SR)

    for idx, (t0, t1, rec) in enumerate(intervals):
        fpath = Path(rec["file"])
        if not fpath.is_absolute():
            candidate = ROOT / fpath
            if not candidate.is_file() and project_root is not None:
                candidate = project_root / fpath
            fpath = candidate
        if not fpath.is_file():
            print(f"WARN: missing BGM file {fpath}, skipping", flush=True)
            continue

        # Overlap boundaries slightly for smooth equal-power crossfades between chapters
        s0 = max(0, int(round(t0 * SR)) - (xf // 2 if idx > 0 else 0))
        s1 = min(total_samples, int(round(t1 * SR)) + (xf // 2 if idx < len(intervals) - 1 else 0))
        seg_len = max(1, s1 - s0)

        raw_track = decode_to_f32_stereo(fpath, sr=SR)
        # Normalize each BGM track's RMS gently so chapter transitions have consistent bed loudness
        rms = float(np.sqrt(np.mean(raw_track ** 2)) + 1e-9)
        target_rms = 0.12
        raw_track = raw_track * min(2.5, target_rms / rms)

        seg = loop_with_crossfade(raw_track, seg_len, xfade_s=4.0)

        # Fade in / out edges
        fi = min(int((1.8 if idx == 0 else xfade_s) * SR), seg_len // 3)
        fo = min(int((4.0 if idx == len(intervals) - 1 else xfade_s) * SR), seg_len // 3)
        if fi > 0:
            seg[:fi] *= np.sin(np.linspace(0.0, np.pi / 2.0, fi, dtype=np.float32))[:, None]
        if fo > 0:
            seg[-fo:] *= np.cos(np.linspace(0.0, np.pi / 2.0, fo, dtype=np.float32))[:, None]

        bgm[s0:s1] += seg
        print(f"  BGM [{t0:6.1f}s .. {t1:6.1f}s] <- {rec['title']} ({rec['artist']}, {rec['license']})", flush=True)

    return bgm


def _master_filter(samples: int) -> str:
    """Keep the mix on the video clock even when loudnorm rounds its last block."""
    return (
        f"loudnorm=I=-14:TP=-1.5:LRA=11,aresample={SR},"
        f"apad=whole_len={samples},atrim=end_sample={samples},"
        # loudnorm can also leave a timestamp gap before its final flush.
        # Count samples at the output rate to make the AAC packets contiguous.
        "asetpts=N/SR/TB"
    )


def mix_with_sidechain_ducking(
    voice_wav: Path,
    bgm_wav: Path,
    out_m4a: Path,
    bgm_db: float = -14.5,
) -> None:
    """Mix voice + BGM matching Finnley's warm steady balance (~-16 dB under speech) and -14 LUFS norm."""
    out_m4a.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(voice_wav), "rb") as recording:
        samples = recording.getnframes()
    # 1. Split voice into [v_main] + [v_sc]
    # 2. Steady warm BGM bed (-14.5 dB) with ultra-gentle ~2 dB sidechain dip under speech
    # 3. Sum voice + ducked BGM and apply EBU R128 loudnorm (-14 LUFS for YouTube/Bilibili)
    fc = (
        f"[0:a]asplit=2[v_main][v_sc];"
        f"[1:a]volume={bgm_db}dB[bgm_bed];"
        f"[bgm_bed][v_sc]sidechaincompress=threshold=0.04:ratio=1.5:attack=180:release=750:makeup=1[bgm_duck];"
        f"[v_main][bgm_duck]amix=inputs=2:duration=longest:dropout_transition=2:normalize=0,"
        f"{_master_filter(samples)}[out]"
    )
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-v",
            "warning",
            "-i",
            str(voice_wav),
            "-i",
            str(bgm_wav),
            "-filter_complex",
            fc,
            "-map",
            "[out]",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-ar",
            str(SR),
            "-movie_timescale", str(SR),
            str(out_m4a),
        ],
        check=True,
    )
    print(f"Master mixed audio (-14 LUFS AAC 192k) -> {out_m4a}", flush=True)


def mux_audio_onto_video(video_in: Path, audio_in: Path, video_out: Path) -> None:
    video_out.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-v",
            "warning",
            "-i",
            str(video_in),
            "-i",
            str(audio_in),
            "-map",
            "0:v:0",
            "-map",
            "1:a:0",
            "-c:v",
            "copy",
            "-c:a",
            "copy",
            "-movflags",
            "+faststart",
            "-movie_timescale", str(SR),
            str(video_out),
        ],
        check=True,
    )
    print(f"Muxed audio onto video -> {video_out}", flush=True)


def main() -> None:
    ap = argparse.ArgumentParser(description="Assemble TTS voice + sidechain-ducked CC-BY BGM master track.")
    add_video_arg(ap)
    ap.add_argument("targets", nargs="*", help="Optional scene IDs like s01 s02 (empty = all)")
    ap.add_argument("-q", "--quality", choices=["l", "m", "h", "k"], default="l")
    ap.add_argument("--tts-dir", type=Path, default=None)
    ap.add_argument("--tracks-json", type=Path, default=None)
    ap.add_argument("--bgm-db", type=float, default=-14.5, help="BGM bed attenuation relative to voice (dB)")
    ap.add_argument("--no-bgm", action="store_true", help="Export voice-only master without BGM")
    ap.add_argument("--out-audio", type=Path, default=None, help="Output master .m4a path")
    ap.add_argument("--mux-in", type=Path, default=None, help="Optional video MP4 to mux master audio onto")
    ap.add_argument("--mux-out", type=Path, default=None, help="Output muxed MP4 path")
    args = ap.parse_args()

    proj = load_project(args.video)
    selected = proj.select_scenes(args.targets)
    tts_dir = args.tts_dir or proj.tts_dir
    tracks_json = args.tracks_json or proj.tracks_path

    scene_offsets: dict[str, tuple[float, float]] = {}
    offset = 0.0
    for spec in selected:
        mp4 = proj.scene_video_path(spec, args.quality)
        if not mp4.is_file():
            raise FileNotFoundError(f"Missing rendered scene video: {mp4}")
        dur = probe_duration(mp4)
        scene_offsets[spec.id] = (offset, offset + dur)
        offset += dur

    mix_dir = proj.audio_mix_dir
    mix_dir.mkdir(parents=True, exist_ok=True)
    voice_wav = mix_dir / f"voice_{args.quality}.wav"
    bgm_wav = mix_dir / f"bgm_{args.quality}.wav"
    out_m4a = args.out_audio or (mix_dir / f"master_{args.quality}.m4a")

    voice = build_voice_track(proj, scene_offsets, selected, tts_dir, offset)
    write_wav_stereo(voice_wav, voice, sr=SR)

    if args.no_bgm or not tracks_json.is_file():
        subprocess.run(
            [
                "ffmpeg", "-y", "-v", "warning",
                "-i", str(voice_wav),
                "-af", _master_filter(len(voice)),
                "-c:a", "aac", "-b:a", "192k", "-ar", str(SR),
                "-movie_timescale", str(SR),
                str(out_m4a),
            ],
            check=True,
        )
        print(f"Voice-only master (-14 LUFS AAC 192k) -> {out_m4a}")
    else:
        bgm = build_bgm_track(scene_offsets, tracks_json, offset, project_root=proj.root)
        write_wav_stereo(bgm_wav, bgm, sr=SR)
        mix_with_sidechain_ducking(voice_wav, bgm_wav, out_m4a, bgm_db=args.bgm_db)

    if args.mux_in and args.mux_out:
        mux_audio_onto_video(args.mux_in, out_m4a, args.mux_out)


if __name__ == "__main__":
    main()
