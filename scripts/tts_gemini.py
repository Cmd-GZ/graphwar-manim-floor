#!/usr/bin/env python3
"""Gemini API TTS generator with SHA-256 caching, loudness normalization, and voice auditioning.

Reads GEMINI_API_KEY (or GOOGLE_API_KEY) from environment or local `.env` (gitignored).
Never prints or logs the API key.

Usage:
    # 1. List available TTS models on your API key
    python3 scripts/tts_gemini.py --list-models

    # 2. Generate 4 candidate voice auditions (~$0.02 total)
    python3 scripts/tts_gemini.py --audition

    # 3. Generate all 124 cues for the chosen voice (cached in build/tts_audio/<voice>/)
    python3 scripts/tts_gemini.py --voice Charon --all
"""

from __future__ import annotations

import argparse
import base64
import hashlib
import io
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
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
        body = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"HTTP {exc.code} from Gemini API: {body[:600]}") from exc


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
        wf.setsampwidth(2)  # 16-bit signed LE PCM
        wf.setframerate(rate)
        wf.writeframes(raw_bytes)
    return buf.getvalue()


def trim_and_normalize_wav(in_wav: Path, out_wav: Path) -> None:
    """Trim leading/trailing digital silence gently and normalize to -16 LUFS speech level."""
    af = (
        "silenceremove=start_periods=1:start_duration=0.04:start_threshold=-50dB,"
        "areverse,"
        "silenceremove=start_periods=1:start_duration=0.06:start_threshold=-50dB,"
        "areverse,"
        "apad=pad_dur=0.05,"
        "loudnorm=I=-16:TP=-1.5:LRA=11"
    )
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-loglevel",
            "error",
            "-i",
            str(in_wav),
            "-af",
            af,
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


def probe_wav_duration(wav_path: Path) -> float:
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


def synthesize_one(
    api_key: str,
    model: str,
    voice: str,
    text: str,
    style: str,
    out_wav: Path,
    normalize: bool = True,
    max_retries: int = 5,
) -> float:
    """Call Gemini TTS API and write a standard WAV file. Returns duration in seconds."""
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"

    # Gemini 3.x+ supports structured speechMetadata; 2.5 preview uses prefix prompt.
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
            wav_bytes = pcm_to_wav_bytes(raw_bytes, mime)

            out_wav.parent.mkdir(parents=True, exist_ok=True)
            if normalize:
                tmp_raw = out_wav.with_suffix(".raw.wav")
                tmp_raw.write_bytes(wav_bytes)
                trim_and_normalize_wav(tmp_raw, out_wav)
                tmp_raw.unlink(missing_ok=True)
            else:
                out_wav.write_bytes(wav_bytes)

            return probe_wav_duration(out_wav)
        except Exception as exc:
            last_err = exc
            # Fallback if speechMetadata is rejected by a model variant
            if use_structured_style and "speechMetadata" in str(exc):
                use_structured_style = False
                prompt_text = f"Read aloud in a {style}:\n{text}" if style else text
                payload["contents"] = [{"role": "user", "parts": [{"text": prompt_text}]}]
                continue
            wait_s = min(30.0, 2.0 ** (attempt + 1))
            print(f"  [retry {attempt + 1}/{max_retries}] {exc} -> sleeping {wait_s:.1f}s", flush=True)
            time.sleep(wait_s)

    raise RuntimeError(f"Failed after {max_retries} attempts: {last_err}")


def load_all_cues(sub_json: Path) -> list[dict]:
    data = json.loads(sub_json.read_text(encoding="utf-8"))
    ordered: list[dict] = []
    for k, v in data.items():
        if isinstance(v, list):
            ordered.extend(v)
    return ordered


def main() -> None:
    ap = argparse.ArgumentParser(description="Gemini API TTS generator for Graphwar Floor video")
    ap.add_argument("--list-models", action="store_true", help="List TTS models available on API key")
    ap.add_argument("--audition", action="store_true", help="Generate 4 candidate voice audition WAVs")
    ap.add_argument("--all", action="store_true", help="Generate all cues from subtitles/en.json")
    ap.add_argument("--cues", nargs="*", help="Generate specific cue IDs (e.g. s01_01 s01_02)")
    ap.add_argument("--model", default="", help="Override Gemini TTS model name")
    ap.add_argument("--voice", default="Charon", help="Prebuilt voice name (default: Charon)")
    ap.add_argument("--style", default=DEFAULT_STYLE, help="Delivery style prompt")
    ap.add_argument("--subtitles", default=str(ROOT / "subtitles" / "en.json"))
    ap.add_argument("--out-dir", default="", help="Output directory override")
    ap.add_argument("--sleep", type=float, default=0.35, help="Delay between requests (seconds)")
    ap.add_argument("--no-normalize", action="store_true", help="Skip silence trim & loudness normalization")
    args = ap.parse_args()

    api_key = load_api_key()

    if args.list_models:
        models = list_tts_models(api_key)
        print("Available TTS models:")
        for m in models:
            print(f"  - {m}")
        if not models:
            print("  (none matched 'tts'; check API access)")
        return

    model = args.model or pick_default_model(api_key)
    print(f"Using Gemini TTS model: {model}", flush=True)

    if args.audition:
        out_dir = Path(args.out_dir) if args.out_dir else (ROOT / "outputs" / "tts_audition")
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

    cues = load_all_cues(Path(args.subtitles))
    if args.cues:
        wanted = set(args.cues)
        cues = [c for c in cues if c["id"] in wanted]
    elif not args.all:
        ap.error("Specify one of --list-models, --audition, --all, or --cues ...")

    out_dir = Path(args.out_dir) if args.out_dir else (ROOT / "build" / "tts_audio" / args.voice.lower())
    out_dir.mkdir(parents=True, exist_ok=True)
    manifest_path = out_dir / "_manifest.json"
    manifest: dict[str, dict] = (
        json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}
    )

    total_dur = 0.0
    generated = 0
    for idx, cue in enumerate(cues, start=1):
        cid = cue["id"]
        spoken = cue.get("spoken") or cue["text"]
        cache_key = hashlib.sha256(
            f"{model}|{args.voice}|{args.style}|{spoken}|{not args.no_normalize}".encode("utf-8")
        ).hexdigest()[:16]
        out_wav = out_dir / f"{cid}.wav"

        if out_wav.exists() and manifest.get(cid, {}).get("key") == cache_key:
            dur = manifest[cid]["duration"]
            total_dur += dur
            continue

        dur = synthesize_one(
            api_key=api_key,
            model=model,
            voice=args.voice,
            text=spoken,
            style=args.style,
            out_wav=out_wav,
            normalize=not args.no_normalize,
        )
        manifest[cid] = {"key": cache_key, "duration": round(dur, 4), "spoken": spoken}
        manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
        total_dur += dur
        generated += 1
        print(f"  [{idx:3d}/{len(cues)}] {cid} -> {dur:5.2f}s (generated)", flush=True)
        time.sleep(args.sleep)

    print(
        f"Done: {len(cues)} cues ({generated} newly synthesized, {len(cues) - generated} cached), "
        f"total speech={total_dur:.1f}s -> {out_dir}"
    )


if __name__ == "__main__":
    main()
