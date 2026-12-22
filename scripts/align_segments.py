#!/usr/bin/env python3
"""Estimate word timings with faster-whisper and apply take-specific listening corrections.

Does three things in one pass over the synthesized TTS WAVs:
1. Transcribes every WAV with `faster-whisper` (`base.en`, `word_timestamps=True`)
   and saves word-level timestamps to `<tts-dir>/_words.json` (used by `CueScene`
   for exact word-synced Manim animations like `1-bit`, `2-bit`, `4-bit`!).
2. Aligns multi-segment bilingual cues in `subtitles/en.json`, with a small visual lead.
3. Flags suspected acoustic edge clipping and missing first/last words for review.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from shared.project import add_video_arg, load_project
from shared.word_marks import verified_timing

# Expand common LaTeX / symbol tokens to likely Whisper spoken words for matching
TEX_TO_WORDS = [
    (r"\\lfloor\s*x\s*\\rfloor", "floor of x"),
    (r"\\lfloor[^$]*\\rfloor", "floor"),
    (r"\\arctan", "arctangent arctan"),
    (r"\\arcsin", "arcsine arcsin"),
    (r"\\operatorname\{sgn\}", "sign"),
    (r"\\operatorname\{sech\}", "hyperbolic secant"),
    (r"\\tanh", "hyperbolic tangent tanh"),
    (r"\\cot", "cotangent cot"),
    (r"\\sin", "sine sin"),
    (r"\\cos", "cosine cos"),
    (r"\\tan", "tangent tan"),
    (r"\\exp", "exponential exp"),
    (r"\\varepsilon", "epsilon"),
    (r"\\delta", "delta"),
    (r"\\psi", "psi"),
    (r"\\phi", "phi"),
    (r"\\pi", "pi"),
    (r"\\theta", "theta"),
    (r"\\infty", "infinity"),
    (r"\\Delta\s*x", "delta x"),
    (r"\\Delta\s*y", "delta y"),
    (r"\\sqrt", "square root"),
    (r"\\tfrac\{1\}\{2\}", "one half"),
    (r"\\frac\{1\}\{2\}", "one half"),
    (r"\\texttt\{([^}]*)\}", r"\1"),
    (r"\\bmod", "modulo"),
    (r"10\^\{-11\}", "ten to the minus eleven"),
    (r"10\^\{-5\}", "ten to the minus five"),
    (r"2\^k", "two to the k"),
    (r"y''", "y double prime"),
    (r"y'", "y prime"),
    (r"f'\(0\)", "f prime of zero"),
    (r"x_0", "x naught zero"),
    (r"y_0", "y naught zero"),
    (r"t_0", "t naught zero"),
    (r"t_1", "t one"),
    (r"t_2", "t two"),
    (r"t_k", "t sub k"),
    (r"g_M", "g sub m"),
    (r"d_\{k\+1\}", "d sub k plus one"),
    (r"-25", "minus twenty five"),
    (r"-15", "minus fifteen"),
    (r"1-bit", "one bit"),
    (r"2-bit", "two bit"),
    (r"4-bit", "four bit"),
    (r"18-char", "eighteen character"),
    (r"four-\$x\$", "four x"),
    (r"Graphwar II", "graphwar two"),
    (r"Graphwar I", "graphwar one"),
    (r"GW I", "graphwar one"),
]


def load_audio_16k(wav_path: Path) -> np.ndarray:
    raw = subprocess.check_output(
        [
            "ffmpeg", "-v", "error", "-i", str(wav_path),
            "-ar", "16000", "-ac", "1", "-f", "f32le", "-",
        ]
    )
    return np.frombuffer(raw, dtype=np.float32).copy()


def probe_duration(wav_path: Path) -> float:
    with wave.open(str(wav_path), "rb") as wf:
        return wf.getnframes() / float(wf.getframerate())


def tex_to_search_tokens(tex_s: str) -> list[str]:
    s = tex_s
    for pat, rep in TEX_TO_WORDS:
        s = re.sub(pat, f" {rep} ", s)
    s = re.sub(r"\\[a-zA-Z]+", " ", s)
    s = re.sub(r"[^a-zA-Z0-9\s]", " ", s)
    return [w.lower() for w in s.split() if w]


def tok_sim(a: str, b: str) -> float:
    if a == b:
        return 1.0
    # Handle number/word equivalents & prefixes (e.g. "sin"/"sine", "13"/"thirteen", "logs"/"logarithms")
    num_map = {
        "0": "zero", "1": "one", "2": "two", "3": "three", "4": "four",
        "5": "five", "6": "six", "7": "seven", "8": "eight", "9": "nine",
        "10": "ten", "11": "eleven", "13": "thirteen", "15": "fifteen",
        "18": "eighteen", "25": "twenty", "32": "thirty", "34": "thirty",
        "51": "fifty", "60": "sixty",
    }
    if num_map.get(a) == b or num_map.get(b) == a:
        return 0.95
    if len(a) >= 3 and len(b) >= 3 and (a.startswith(b) or b.startswith(a)):
        return 0.85
    # Common stem similarity
    if len(a) >= 4 and len(b) >= 4 and a[:4] == b[:4]:
        return 0.70
    return 0.0


def find_segment_boundary(
    words: list[dict],
    seg_left_tex: str,
    seg_right_tex: str,
    fallback_ratio: float,
    dur: float,
) -> tuple[float, str]:
    """Find exact start time (in seconds) where seg_right begins inside `words`."""
    if len(words) < 3:
        return fallback_ratio * dur, "fallback_short"

    tl = tex_to_search_tokens(seg_left_tex)
    tr = tex_to_search_tokens(seg_right_tex)
    tail_l = tl[-4:] if len(tl) >= 4 else tl
    head_r = tr[:5] if len(tr) >= 5 else tr
    wtoks = [w["tok"] for w in words]

    expected_idx = max(1, min(len(words) - 1, int(round(len(words) * fallback_ratio))))
    best_score = -1e9
    best_i = expected_idx

    for i in range(1, len(words)):
        # Compare right head starting at words[i..]
        r_score = 0.0
        for k, target_tok in enumerate(head_r):
            # Look within small window [i+k-1 .. i+k+2] for alignment robustness
            best_m = 0.0
            for j in range(max(i, i + k - 1), min(len(words), i + k + 3)):
                sim = tok_sim(wtoks[j], target_tok)
                if j == i + k:
                    sim *= 1.25  # bonus for exact position match, especially word 0!
                if k == 0 and j == i:
                    sim *= 1.60  # strong bonus for exact first word of Segment 2!
                best_m = max(best_m, sim)
            r_score += best_m * (1.4 if k == 0 else (1.1 if k == 1 else 0.8))

        # Compare left tail ending at words[..i-1]
        l_score = 0.0
        for k, target_tok in enumerate(reversed(tail_l)):
            best_m = 0.0
            for j in range(max(0, i - 1 - k - 2), min(i, i - 1 - k + 2)):
                sim = tok_sim(wtoks[j], target_tok)
                if j == i - 1 - k:
                    sim *= 1.25
                best_m = max(best_m, sim)
            l_score += best_m * (1.2 if k == 0 else 0.8)

        # Gentle preference for natural speech pause right before words[i]
        gap = max(0.0, words[i]["start"] - words[i - 1]["end"])
        pause_bonus = min(1.2, gap * 2.0)
        # Very mild prior toward proportional expected position (only breaks ties!)
        dist_pen = 0.04 * abs(i - expected_idx)

        score = r_score + 0.75 * l_score + pause_bonus - dist_pen
        if score > best_score:
            best_score = score
            best_i = i

    # Flip 70ms before Segment 2's first word (or at midpoint of pause if gap > 140ms)
    prev_end = words[best_i - 1]["end"]
    next_start = words[best_i]["start"]
    if next_start - prev_end >= 0.14:
        flip_t = max(prev_end + 0.04, next_start - 0.07)
    else:
        flip_t = max(0.05, next_start - 0.06)

    anchor_word = words[best_i]["word"].strip()
    return min(dur - 0.15, max(0.15, flip_t)), f"@{best_i}:{anchor_word}({flip_t:.2f}s)"


def audit_wav_edges(wav_path: Path) -> tuple[float, float]:
    """Return (head_5ms_peak, tail_10ms_peak) to verify zero hard clipping."""
    with wave.open(str(wav_path), "rb") as wf:
        sr = wf.getframerate()
        raw = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
    h_pk = float(np.max(np.abs(raw[: max(1, int(0.008 * sr))])))
    t_pk = float(np.max(np.abs(raw[-max(1, int(0.012 * sr)) :])))
    return h_pk, t_pk


def main() -> None:
    ap = argparse.ArgumentParser(description="Word-level align bilingual splits & audit all TTS WAVs.")
    add_video_arg(ap)
    ap.add_argument("--subtitles", type=Path, default=None)
    ap.add_argument("--tts-dir", type=Path, default=None)
    ap.add_argument("--model-size", default="base.en", help="faster-whisper model (default: base.en)")
    ap.add_argument("--force", action="store_true", help="Re-run Whisper even if _words.json cache matches")
    args = ap.parse_args()

    from faster_whisper import WhisperModel

    proj = load_project(args.video)
    subtitles_path = args.subtitles or proj.subtitles_path
    tts_dir = args.tts_dir or proj.tts_dir
    preview_set = set(proj.preview_cues)

    data = json.loads(subtitles_path.read_text(encoding="utf-8"))
    words_cache_path = tts_dir / "_words.json"
    words_cache: dict[str, dict] = (
        json.loads(words_cache_path.read_text(encoding="utf-8"))
        if (words_cache_path.is_file() and not args.force)
        else {}
    )

    cues: list[dict] = [c for v in data.values() if isinstance(v, list) for c in v]
    wmodel = None

    edge_warnings: list[str] = []
    word_warnings: list[str] = []
    aligned_count = 0

    for idx, c in enumerate(cues, start=1):
        cid = c["id"]
        wav_path = tts_dir / f"{cid}.wav"
        if not wav_path.is_file():
            continue

        dur = probe_duration(wav_path)
        mtime = round(wav_path.stat().st_mtime, 2)
        cached = words_cache.get(cid)
        if cached and cached.get("mtime") == mtime and cached.get("duration") == round(dur, 4):
            words = cached["words"]
        else:
            if wmodel is None:
                print(f"Loading faster-whisper {args.model_size} on CPU...", flush=True)
                wmodel = WhisperModel(args.model_size, device="cpu", compute_type="int8")
            audio_16k = load_audio_16k(wav_path)
            segs, _ = wmodel.transcribe(audio_16k, language="en", word_timestamps=True)
            words = []
            for seg in segs:
                for w in (seg.words or []):
                    tok = re.sub(r"[^a-z0-9]", "", w.word.lower())
                    if tok:
                        words.append({
                            "word": w.word.strip(),
                            "tok": tok,
                            "start": round(float(w.start), 4),
                            "end": round(float(w.end), 4),
                        })
            words_cache[cid] = {"mtime": mtime, "duration": round(dur, 4), "words": words}
            if idx % 20 == 0 or idx == len(cues):
                print(f"Transcribed word timestamps: {idx}/{len(cues)}", flush=True)

        # Edge clipping audit
        h_pk, t_pk = audit_wav_edges(wav_path)
        if h_pk > 0.025 or t_pk > 0.025:
            edge_warnings.append(f"{cid} (head_pk={h_pk:.3f}, tail_pk={t_pk:.3f})")

        # Expected first/last word audit
        sp_toks = re.findall(r"[a-z0-9]+", (c.get("spoken") or c["text"]).lower())
        if words and sp_toks:
            first_sim = max(tok_sim(words[0]["tok"], sp_toks[0]), tok_sim(words[0]["tok"], sp_toks[1]) if len(sp_toks) > 1 else 0.0)
            last_sim = max(tok_sim(words[-1]["tok"], sp_toks[-1]), tok_sim(words[-1]["tok"], sp_toks[-2]) if len(sp_toks) > 1 else 0.0)
            if first_sim < 0.7 or last_sim < 0.7:
                word_warnings.append(
                    f"{cid}: expected [{sp_toks[0]}..{sp_toks[-1]}], heard [{words[0]['tok']}..{words[-1]['tok']}]"
                )

        # Exact word-level alignment for multi-segment bilingual cues
        segs_list = c.get("segments")
        if segs_list and len(segs_list) >= 2:
            lens = [max(4, len(tex_to_search_tokens(s.get("tex", "")))) for s in segs_list]
            tot_l = float(sum(lens))
            split_ratios: list[float] = []
            overrides = verified_timing(c, wav_path).get("breaks", [])
            acc = 0.0
            notes: list[str] = []
            for k in range(len(segs_list) - 1):
                acc += lens[k] / tot_l
                flip_t, note = find_segment_boundary(
                    words,
                    segs_list[k].get("tex", ""),
                    segs_list[k + 1].get("tex", ""),
                    fallback_ratio=acc,
                    dur=dur,
                )
                if len(overrides) == len(segs_list) - 1:
                    flip_t = overrides[k]
                    note = f"checked at {flip_t:.2f}s"
                split_ratios.append(flip_t / dur)
                notes.append(note)
                aligned_count += 1
            bounds = [0.0] + split_ratios + [1.0]
            if any(b <= a for a, b in zip(bounds, bounds[1:])):
                raise ValueError(f"Review the order of subtitle splits for {cid}: {bounds}")
            for s, r0, r1 in zip(segs_list, bounds[:-1], bounds[1:]):
                s["start_ratio"] = round(r0, 4)
                s["end_ratio"] = round(r1, 4)
            if cid in preview_set:
                print(f"  [check {cid}] dur={dur:.2f}s -> splits={[round(r,3) for r in split_ratios]} {notes}", flush=True)

    words_cache_path.write_text(json.dumps(words_cache, indent=2, ensure_ascii=False), encoding="utf-8")
    subtitles_path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print(f"\nSaved word timestamps for {len(words_cache)} cues -> {words_cache_path}")
    print(f"Word-aligned {aligned_count} bilingual split points in {subtitles_path}")
    print(f"Edge-clip warnings ({len(edge_warnings)}): {edge_warnings[:15]}")
    print(f"First/Last word mismatches ({len(word_warnings)}): {word_warnings[:15]}")


if __name__ == "__main__":
    main()
