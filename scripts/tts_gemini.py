#!/usr/bin/env python3
"""Gemini API TTS generator with ZERO-CLIPPING envelope trimming, raw archiving,
SHA-256 caching, optional 2-cue batching (using faster-whisper boundary alignment),
and loudness normalization.

Reads GEMINI_API_KEY (or GOOGLE_API_KEY) from environment or local `.env` (gitignored).
Never prints or logs the API key.
"""

from __future__ import annotations

import argparse
import base64
import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request
import wave
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from shared.project import add_video_arg, load_project
DEFAULT_STYLE = (
    "calm, curious, thoughtful math educator tone like 3Blue1Brown, "
    "clear unhurried pacing, warm and understated"
)

AUDITION_VOICES = [
    ("Charon", "Calm, informative, lower-pitch narrator"),
    ("Orus", "Calm, clear, firm lower-middle narrator"),
    ("Iapetus", "Clear, grounded, conversational narrator"),
    ("Puck", "Upbeat, curious, middle-pitch narrator"),
]

AUDITION_TEXT = (
    "In Graphwar, you type a mathematical formula, and its graph fires across the battlefield. "
    "Right around epsilon equals zero point zero zero zero seven, the peak slope slips just beneath Graphwar One's cutoff. "
    "And then came the real plot twist: we never needed cotangent at all."
)


def load_api_key() -> str:
    """Load GEMINI_API_KEY / GOOGLE_API_KEY from env or project `.env` safely."""
    for env_name in ("GEMINI_API_KEY", "GOOGLE_API_KEY"):
        val = os.environ.get(env_name, "").strip()
        if val:
            return val

    env_path = ROOT / ".env"
    if env_path.exists():
        for raw_line in env_path.read_text(encoding="utf-8").splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#"):
                continue
            if line.startswith("export "):
                line = line[len("export "):].strip()
            if "=" not in line:
                continue
            k, v = line.split("=", 1)
            k = k.strip()
            v = v.strip().strip('"').strip("'")
            if k in ("GEMINI_API_KEY", "GOOGLE_API_KEY") and v:
                return v

    raise SystemExit(
        "ERROR: GEMINI_API_KEY not found in environment or .env. "
        "Add GEMINI_API_KEY=... to your gitignored .env file."
    )


def api_request(url: str, api_key: str, payload: dict | None = None, timeout: int = 120) -> dict:
    headers = {
        "x-goog-api-key": api_key,
        "Content-Type": "application/json",
    }
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    req = urllib.request.Request(url, data=data, headers=headers, method="POST" if data else "GET")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace").replace(api_key, "[redacted]")
        if exc.code == 429 and re.search(r"per[\s_-]*day|daily|\bRPD\b", body, flags=re.I):
            raise DailyQuotaExceeded("Gemini TTS daily quota exhausted. Completed cues are cached.") from exc
        raise RuntimeError(f"HTTP {exc.code} from Gemini API: {body[:600]}") from exc


class DailyQuotaExceeded(RuntimeError):
    """Retrying this request immediately would spend time without producing audio."""


def list_tts_models(api_key: str) -> list[str]:
    url = "https://generativelanguage.googleapis.com/v1beta/models?pageSize=200"
    data = api_request(url, api_key)
    names: list[str] = []
    for m in data.get("models", []):
        name = m.get("name", "").removeprefix("models/")
        if "tts" in name.lower():
            names.append(name)
    return sorted(names)


def pick_default_model(api_key: str) -> str:
    models = list_tts_models(api_key)
    preferred = [
        "gemini-3.8-flash-tts",
        "gemini-3.1-flash-tts",
        "gemini-3.0-flash-tts",
        "gemini-2.5-flash-preview-tts",
        "gemini-2.5-pro-preview-tts",
    ]
    for p in preferred:
        if p in models:
            return p
    for m in models:
        if "flash" in m and "lite" not in m:
            return m
    if models:
        return models[0]
    return "gemini-2.5-flash-preview-tts"


def pcm_to_wav_bytes(raw_bytes: bytes, mime_type: str) -> bytes:
    """Wrap raw PCM (`audio/L16;codec=pcm;rate=24000`) into a proper RIFF WAV header."""
    if raw_bytes[:4] == b"RIFF":
        return raw_bytes

    rate = 24000
    m = re.search(r"rate=(\d+)", mime_type)
    if m:
        rate = int(m.group(1))

    buf = io.BytesIO()
    with wave.open(buf, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(rate)
        wf.writeframes(raw_bytes)
    return buf.getvalue()


def read_wav_f32(wav_path: Path) -> tuple[np.ndarray, int]:
    with wave.open(str(wav_path), "rb") as wf:
        sr = wf.getframerate()
        nch = wf.getnchannels()
        pcm = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
        if nch > 1:
            pcm = pcm.reshape(-1, nch).mean(axis=1)
    return pcm, sr


def write_wav_f32(wav_path: Path, samples: np.ndarray, sr: int) -> None:
    wav_path.parent.mkdir(parents=True, exist_ok=True)
    pcm16 = (np.clip(samples, -1.0, 1.0) * 32767.0).astype(np.int16)
    with wave.open(str(wav_path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm16.tobytes())


def safe_trim_samples(
    samples: np.ndarray,
    sr: int,
    threshold: float = 0.0010,  # -60 dB: detects even softest initial [ð]/[f]/[s] breath!
    pre_roll_s: float = 0.080,  # generous 80 ms before first sound
    post_roll_s: float = 0.140, # generous 140 ms after final release/fricative
    fade_s: float = 0.006,      # tiny 6 ms cosine taper strictly on outer silent margin
) -> np.ndarray:
    """Zero-clipping envelope trimmer: preserves EVERY soft consonant onset and trailing sibilant."""
    active = np.flatnonzero(np.abs(samples) > threshold)
    if len(active) == 0:
        return samples
    i0 = max(0, int(active[0]) - int(pre_roll_s * sr))
    i1 = min(len(samples), int(active[-1]) + int(post_roll_s * sr))
    trimmed = samples[i0:i1].copy()

    # If the source had < 25ms leading silence, pad tiny 25ms zero buffer so onset never clicks
    lead_pad = max(0, int(0.025 * sr) - int(active[0] - i0))
    tail_pad = max(0, int(0.045 * sr) - int(i1 - active[-1]))
    if lead_pad > 0 or tail_pad > 0:
        trimmed = np.pad(trimmed, (lead_pad, tail_pad), mode="constant")

    fn = min(int(fade_s * sr), len(trimmed) // 8)
    if fn > 1:
        ramp = 0.5 * (1.0 - np.cos(np.linspace(0.0, np.pi, fn, dtype=np.float32)))
        trimmed[:fn] *= ramp
        trimmed[-fn:] *= ramp[::-1]
    return trimmed


def trim_and_normalize_wav(in_wav: Path, out_wav: Path) -> None:
    """Zero-clipping trim + EBU R128 -16 LUFS normalization at 48kHz mono PCM."""
    samples, sr = read_wav_f32(in_wav)
    trimmed = safe_trim_samples(samples, sr)
    tmp_trim = out_wav.with_suffix(".trimmed.wav")
    write_wav_f32(tmp_trim, trimmed, sr)
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-loglevel",
            "error",
            "-i",
            str(tmp_trim),
            "-af",
            "loudnorm=I=-16:TP=-1.5:LRA=11",
            "-ar",
            "48000",
            "-ac",
            "1",
            "-c:a",
            "pcm_s16le",
            str(out_wav),
        ],
        check=True,
    )
    tmp_trim.unlink(missing_ok=True)


def probe_wav_duration(wav_path: Path) -> float:
    with wave.open(str(wav_path), "rb") as wf:
        return wf.getnframes() / float(wf.getframerate())


def call_gemini_tts_raw(
    api_key: str,
    model: str,
    voice: str,
    text: str,
    style: str,
    max_retries: int = 5,
) -> bytes:
    """Call Gemini TTS API and return standard RIFF WAV bytes (untouched)."""
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"

    use_structured_style = "2.5" not in model
    if use_structured_style:
        part: dict = {"text": text}
        if style:
            part["speechMetadata"] = {"style": style}
        contents = [{"role": "user", "parts": [part]}]
    else:
        prompt_text = f"Read aloud in a {style}:\n{text}" if style else text
        contents = [{"role": "user", "parts": [{"text": prompt_text}]}]

    payload = {
        "contents": contents,
        "generationConfig": {
            "responseModalities": ["AUDIO"],
            "speechConfig": {
                "voiceConfig": {
                    "prebuiltVoiceConfig": {
                        "voiceName": voice,
                    }
                }
            },
        },
    }

    last_err: Exception | None = None
    for attempt in range(max_retries):
        try:
            resp = api_request(url, api_key, payload=payload)
            candidates = resp.get("candidates") or []
            if not candidates:
                raise RuntimeError(f"Empty candidates from Gemini TTS: {json.dumps(resp)[:400]}")
            parts = candidates[0].get("content", {}).get("parts", [])
            audio_part = None
            for p in parts:
                if "inlineData" in p:
                    audio_part = p["inlineData"]
                    break
            if not audio_part:
                raise RuntimeError(f"No inlineData audio part returned: {json.dumps(resp)[:400]}")

            raw_bytes = base64.b64decode(audio_part["data"])
            mime = audio_part.get("mimeType", "audio/L16;codec=pcm;rate=24000")
            return pcm_to_wav_bytes(raw_bytes, mime)
        except DailyQuotaExceeded:
            raise
        except Exception as exc:
            last_err = exc
            if use_structured_style and "speechMetadata" in str(exc):
                use_structured_style = False
                prompt_text = f"Read aloud in a {style}:\n{text}" if style else text
                payload["contents"] = [{"role": "user", "parts": [{"text": prompt_text}]}]
                continue
            wait_s = min(30.0, 2.0 ** (attempt + 1))
            print(f"  [retry {attempt + 1}/{max_retries}] {exc} -> sleeping {wait_s:.1f}s", flush=True)
            time.sleep(wait_s)

    raise RuntimeError(f"Failed after {max_retries} attempts: {last_err}")


def synthesize_one(
    api_key: str,
    model: str,
    voice: str,
    text: str,
    style: str,
    out_wav: Path,
    raw_wav: Path | None = None,
    normalize: bool = True,
) -> float:
    wav_bytes = call_gemini_tts_raw(api_key, model, voice, text, style)
    out_wav.parent.mkdir(parents=True, exist_ok=True)
    if raw_wav is not None:
        raw_wav.parent.mkdir(parents=True, exist_ok=True)
        raw_wav.write_bytes(wav_bytes)
        src_wav = raw_wav
    else:
        src_wav = out_wav.with_suffix(".raw.wav")
        src_wav.write_bytes(wav_bytes)

    if normalize:
        trim_and_normalize_wav(src_wav, out_wav)
        if raw_wav is None:
            src_wav.unlink(missing_ok=True)
    else:
        if src_wav != out_wav:
            out_wav.write_bytes(wav_bytes)
            if raw_wav is None:
                src_wav.unlink(missing_ok=True)

    return probe_wav_duration(out_wav)


def _norm_words(s: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", s.lower())


def load_audio_16k(wav_path: Path) -> np.ndarray:
    """Decode any audio file via ffmpeg to 16kHz mono float32 ndarray (avoids PyAV version quirks)."""
    raw = subprocess.check_output(
        [
            "ffmpeg", "-v", "error", "-i", str(wav_path),
            "-ar", "16000", "-ac", "1", "-f", "f32le", "-",
        ]
    )
    return np.frombuffer(raw, dtype=np.float32).copy()


def find_pair_split_time(
    pair_wav: Path,
    text_a: str,
    text_b: str,
    whisper_model,
) -> tuple[float, float, float]:
    """Use faster-whisper word timestamps + energy valley to locate exact silence split between A and B.

    Returns (split_sec, a_last_end_sec, b_first_start_sec).
    """
    audio_16k = load_audio_16k(pair_wav)
    segments, _ = whisper_model.transcribe(audio_16k, language="en", word_timestamps=True)
    words: list[dict] = []
    for seg in segments:
        for w in (seg.words or []):
            tok = re.sub(r"[^a-z0-9]", "", w.word.lower())
            if tok:
                words.append({"tok": tok, "start": float(w.start), "end": float(w.end)})

    if len(words) < 4:
        raise RuntimeError(f"Too few recognized words ({len(words)}) in {pair_wav}")

    wa = _norm_words(text_a)
    wb = _norm_words(text_b)
    tail_a = wa[-4:] if len(wa) >= 4 else wa
    head_b = wb[:4] if len(wb) >= 4 else wb
    expected_idx = int(round(len(words) * (len(wa) / max(1, len(wa) + len(wb)))))

    best_score = -1e9
    best_i = max(1, min(len(words) - 1, expected_idx))
    for i in range(max(1, expected_idx - 8), min(len(words), expected_idx + 9)):
        left_toks = [w["tok"] for w in words[max(0, i - 4) : i]]
        right_toks = [w["tok"] for w in words[i : min(len(words), i + 4)]]
        # Match end of A and start of B
        m_left = sum(1 for a, b in zip(reversed(left_toks), reversed(tail_a)) if a == b)
        m_right = sum(1 for a, b in zip(right_toks, head_b) if a == b)
        # Also reward matching in unordered neighborhood (handles "twenty five" vs "25")
        m_set_l = len(set(left_toks) & set(tail_a))
        m_set_r = len(set(right_toks) & set(head_b))
        gap = max(0.0, words[i]["start"] - words[i - 1]["end"])
        dist_pen = 0.08 * abs(i - expected_idx)
        score = 3.0 * m_left + 3.0 * m_right + 1.0 * m_set_l + 1.0 * m_set_r + min(2.0, gap * 2.5) - dist_pen
        if score > best_score:
            best_score = score
            best_i = i

    a_end = words[best_i - 1]["end"]
    b_start = words[best_i]["start"]

    # Whisper can group a final /ks/ with the following word or place both
    # endpoints *before* the pause. Prefer the middle of sustained quiet.
    samples, sr = read_wav_f32(pair_wav)
    split_sec = quiet_boundary(samples, sr, a_end, b_start)

    return split_sec, a_end, b_start


def quiet_boundary(samples: np.ndarray, sr: int, a_end: float, b_start: float) -> float:
    """Find a real pause near an ASR boundary. Never silently cut through a word."""
    center = 0.5 * (a_end + b_start)
    lo = max(0, int((a_end - 0.55) * sr))
    hi = min(len(samples), int((b_start + 0.65) * sr))
    size = max(1, round(0.01 * sr))
    count = (hi - lo) // size
    chunks = samples[lo : lo + count * size].reshape(count, size)
    quiet = np.max(np.abs(chunks), axis=1) < 0.003
    spans = np.flatnonzero(np.diff(np.r_[False, quiet, False])).reshape(-1, 2)
    candidates = []
    for start, end in spans:
        length = (end - start) * size / sr
        if length >= 0.08:
            midpoint = (lo + 0.5 * (start + end) * size) / sr
            candidates.append((length - 0.5 * abs(midpoint - center), midpoint))
    if not candidates:
        raise RuntimeError(f"No safe pause around {center:.2f}s. Generate these cues separately.")
    return max(candidates)[1]


def load_all_cues(sub_json: Path) -> list[dict]:
    data = json.loads(sub_json.read_text(encoding="utf-8"))
    ordered: list[dict] = []
    for _, v in data.items():
        if isinstance(v, list):
            ordered.extend(v)
    return ordered


def cache_key(model: str, voice: str, style: str, spoken: str, normalize: bool) -> str:
    """Also hash the complete prompt for a pair, so edits invalidate its raw recording."""
    return hashlib.sha256(
        f"v2_noclip|{model}|{voice}|{style}|{spoken}|{normalize}".encode("utf-8")
    ).hexdigest()[:16]


def main() -> None:
    ap = argparse.ArgumentParser(description="Gemini API TTS generator (zero-clipping v2)")
    add_video_arg(ap)
    ap.add_argument("--list-models", action="store_true", help="List TTS models available on API key")
    ap.add_argument("--audition", action="store_true", help="Generate 4 candidate voice audition WAVs")
    ap.add_argument("--all", action="store_true", help="Generate all cues from the video's subtitles JSON")
    ap.add_argument("--dry-run", action="store_true",
                    help="Check local takes and estimate synthesis requests without accessing the API")
    ap.add_argument("--batch-pairs", action="store_true", help="Synthesize 2 cues per API call (halves RPD!) and split at exact silence boundary")
    ap.add_argument("--cues", nargs="*", help="Generate specific cue IDs (e.g. s01_01 s01_02)")
    ap.add_argument("--model", default="", help="Override Gemini TTS model name")
    ap.add_argument("--voice", default="", help="Prebuilt voice name (default: project.json voice or Charon)")
    ap.add_argument("--style", default=DEFAULT_STYLE, help="Delivery style prompt")
    ap.add_argument("--subtitles", default="", help="Override subtitles JSON path")
    ap.add_argument("--out-dir", default="", help="Output directory override")
    ap.add_argument("--sleep", type=float, default=5.8, help="Delay between API requests (seconds)")
    ap.add_argument("--no-normalize", action="store_true", help="Skip trim & loudness normalization")
    args = ap.parse_args()

    if args.dry_run and (args.list_models or args.audition):
        ap.error("--dry-run is for --all or --cues")

    if args.list_models:
        models = list_tts_models(load_api_key())
        print("Available TTS models:")
        for m in models:
            print(f"  - {m}")
        return

    need_proj = bool(args.video) or (not args.subtitles) or (not args.out_dir)
    proj = load_project(args.video) if (need_proj and not args.audition) else (load_project(args.video) if args.video else None)
    voice = args.voice or (proj.voice if proj else "Charon")

    if args.audition:
        api_key = load_api_key()
        model = args.model or pick_default_model(api_key)
        print(f"Using Gemini TTS model: {model}", flush=True)
        out_dir = Path(args.out_dir) if args.out_dir else ((proj.outputs_dir if proj else ROOT / "outputs") / "tts_audition")
        out_dir.mkdir(parents=True, exist_ok=True)
        for idx, (vname, desc) in enumerate(AUDITION_VOICES, start=1):
            out_wav = out_dir / f"{idx:02d}_{vname.lower()}.wav"
            dur = synthesize_one(
                api_key=api_key,
                model=model,
                voice=vname,
                text=AUDITION_TEXT,
                style=args.style,
                out_wav=out_wav,
                normalize=not args.no_normalize,
            )
            print(f"  [{idx}/{len(AUDITION_VOICES)}] {vname:10s} ({dur:5.2f}s) -> {out_wav}  # {desc}", flush=True)
            time.sleep(args.sleep)
        return

    subtitles_path = Path(args.subtitles) if args.subtitles else proj.subtitles_path
    cues = load_all_cues(subtitles_path)
    if args.cues:
        wanted = set(args.cues)
        unknown = wanted.difference(c["id"] for c in cues)
        if unknown:
            ap.error(f"Unknown cue IDs: {sorted(unknown)}")
        cues = [c for c in cues if c["id"] in wanted]
    elif not args.all:
        ap.error("Specify one of --list-models, --audition, --all, or --cues ...")

    out_dir = Path(args.out_dir) if args.out_dir else (proj.build_dir / "tts_audio" / voice.lower())
    raw_dir = out_dir.parent / f"{out_dir.name}_raw"
    manifest_path = out_dir / "_manifest.json"
    manifest: dict[str, dict] = (
        json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}
    )

    # Charon recordings in one project can come from several models. Reuse
    # accepted takes offline, but respect --model when explicitly supplied.
    # The previous manifest format had no model field. Its hash still has to
    # match the exact model used for this project's original narration.
    normalize = not args.no_normalize
    pending: list[dict] = []
    for c in cues:
        cid = c["id"]
        sp = c.get("spoken") or c["text"]
        out_wav = out_dir / f"{cid}.wav"
        entry = manifest.get(cid, {})
        recorded = args.model or entry.get("model", "gemini-3.8-flash-tts")
        expected = cache_key(recorded, voice, args.style, sp, normalize)
        if out_wav.is_file() and entry.get("key") == expected:
            continue
        pending.append(c)

    print(f"Total cues: {len(cues)}, already v2-cached: {len(cues) - len(pending)}, pending: {len(pending)}", flush=True)

    if args.dry_run:
        requests = (len(pending) + 1) // 2 if args.batch_pairs else len(pending)
        print(f"Planned synthesis requests: {requests} (before raw pair cache hits or retries)")
        if pending:
            print("Pending cue IDs:", " ".join(c["id"] for c in pending))
        return

    if not pending:
        return

    out_dir.mkdir(parents=True, exist_ok=True)
    raw_dir.mkdir(parents=True, exist_ok=True)
    api_key = load_api_key()
    model = args.model or pick_default_model(api_key)
    print(f"Using Gemini TTS model: {model}", flush=True)

    def save_take(cue_id: str, spoken: str, duration: float) -> None:
        manifest[cue_id] = {
            "key": cache_key(model, voice, args.style, spoken, normalize),
            "model": model, "duration": round(duration, 4), "spoken": spoken,
        }

    if args.batch_pairs:
        from faster_whisper import WhisperModel

        print("Loading faster-whisper base.en on CPU for exact pair boundary alignment...", flush=True)
        wmodel = WhisperModel("base.en", device="cpu", compute_type="int8")

        i = 0
        call_num = 0
        total_calls = (len(pending) + 1) // 2
        while i < len(pending):
            if i + 1 < len(pending):
                c1, c2 = pending[i], pending[i + 1]
                call_num += 1
                sp1 = c1.get("spoken") or c1["text"]
                sp2 = c2.get("spoken") or c2["text"]
                # Use Gemini 3.8 inline <long pause> tag to ensure a clean silent valley between cues
                combined = f"{sp1} <long pause> {sp2}"
                key = cache_key(model, voice, args.style, combined, normalize)
                pair_raw = raw_dir / f"pair_{c1['id']}_{c2['id']}_{key}.wav"
                if not pair_raw.is_file() or pair_raw.stat().st_size < 4000:
                    wav_bytes = call_gemini_tts_raw(api_key, model, voice, combined, args.style)
                    pair_raw.write_bytes(wav_bytes)

                split_s, a_end, b_start = find_pair_split_time(pair_raw, sp1, sp2, wmodel)
                gap_ms = (b_start - a_end) * 1000.0
                samples, sr = read_wav_f32(pair_raw)
                split_idx = max(1, min(len(samples) - 1, int(round(split_s * sr))))

                raw1 = raw_dir / f"{c1['id']}.wav"
                raw2 = raw_dir / f"{c2['id']}.wav"
                write_wav_f32(raw1, samples[:split_idx], sr)
                write_wav_f32(raw2, samples[split_idx:], sr)

                w1 = out_dir / f"{c1['id']}.wav"
                w2 = out_dir / f"{c2['id']}.wav"
                for raw, out in ((raw1, w1), (raw2, w2)):
                    if normalize:
                        trim_and_normalize_wav(raw, out)
                    else:
                        shutil.copyfile(raw, out)
                d1, d2 = probe_wav_duration(w1), probe_wav_duration(w2)

                save_take(c1["id"], sp1, d1)
                save_take(c2["id"], sp2, d2)
                manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
                print(
                    f"  [pair {call_num:2d}/{total_calls}] {c1['id']} ({d1:5.2f}s) | gap={gap_ms:5.0f}ms | {c2['id']} ({d2:5.2f}s)",
                    flush=True,
                )
                i += 2
            else:
                c1 = pending[i]
                call_num += 1
                sp1 = c1.get("spoken") or c1["text"]
                w1 = out_dir / f"{c1['id']}.wav"
                r1 = raw_dir / f"{c1['id']}.wav"
                d1 = synthesize_one(api_key, model, voice, sp1, args.style, w1, raw_wav=r1, normalize=not args.no_normalize)
                save_take(c1["id"], sp1, d1)
                manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
                print(f"  [solo {call_num:2d}/{total_calls}] {c1['id']} ({d1:5.2f}s)", flush=True)
                i += 1
            if i < len(pending):
                time.sleep(args.sleep)
    else:
        for idx, cue in enumerate(pending, start=1):
            cid = cue["id"]
            spoken = cue.get("spoken") or cue["text"]
            out_wav = out_dir / f"{cid}.wav"
            raw_wav = raw_dir / f"{cid}.wav"
            dur = synthesize_one(
                api_key=api_key,
                model=model,
                voice=voice,
                text=spoken,
                style=args.style,
                out_wav=out_wav,
                raw_wav=raw_wav,
                normalize=not args.no_normalize,
            )
            save_take(cid, spoken, dur)
            manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
            print(f"  [{idx:3d}/{len(pending)}] {cid} -> {dur:5.2f}s (generated)", flush=True)
            if idx < len(pending):
                time.sleep(args.sleep)

    tot = sum(manifest[c["id"]]["duration"] for c in cues if c["id"] in manifest)
    print(f"Done: {len(cues)} cues ready (total speech={tot:.1f}s) -> {out_dir}")


if __name__ == "__main__":
    main()
