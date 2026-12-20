"""Subtitle-driven CueScene base class.

Every narration cue in `subtitles/en.json` pairs 1-to-1 with a `with self.cue(cue_id):`
block inside a Scene:
- Visual animations inside the `with` block play as the sentence is spoken/read.
- On exiting the block, the scene automatically pads wait time to match either
  external TTS durations (`CUE_TIMINGS_JSON`) or a comfortable reading pace (~150 WPM + pause).
- On scene teardown, exact `[start, end, text]` timestamps are saved to
  `build/cues/<scene_id>.json` so a frame-accurate standalone `.srt` file is generated cleanly.
"""

from __future__ import annotations

from contextlib import contextmanager
import json
import os
import re
import wave
from pathlib import Path
from typing import Dict, Iterator, List

import av
from manim import FadeOut, Group, Scene

from .style import BEATS_BUILD_DIR, BG_COLOR, SUBTITLES_EN_PATH
from .word_marks import verified_timing

_PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Natural unhurried reading / Grant Sanderson narration speed (~150 WPM = 2.5 words/sec)
DEFAULT_WORDS_PER_SEC = 2.50
MIN_CUE_DURATION = 2.60


def _probe_wav_duration_stdlib(wav_path: Path) -> float:
    with wave.open(str(wav_path), "rb") as wf:
        return wf.getnframes() / float(wf.getframerate())


class CueScene(Scene):
    scene_id: str = "scene"

    def setup(self) -> None:
        super().setup()
        self.camera.background_color = BG_COLOR
        self._cues_by_id: Dict[str, dict] = {}
        self._timings_override: Dict[str, float] = {}
        self._tts_durations: Dict[str, float] = {}
        self._word_timings: Dict[str, List[dict]] = {}
        self._manual_marks: Dict[str, dict] = {}
        self._active_cue_id: str | None = None
        self._active_cue_start: float = 0.0
        self._cue_log: List[dict] = []

        if SUBTITLES_EN_PATH.is_file():
            with open(SUBTITLES_EN_PATH, "r", encoding="utf-8") as f:
                all_data = json.load(f)
            for item in all_data.get(self.scene_id, []):
                self._cues_by_id[item["id"]] = item

        override_path = os.environ.get("CUE_TIMINGS_JSON")
        if override_path and Path(override_path).is_file():
            with open(override_path, "r", encoding="utf-8") as f:
                self._timings_override = json.load(f)

        # Auto-discover synthesized TTS WAV durations & word-level timestamps
        tts_env = os.environ.get("GRAPHWAR_TTS_DIR", "").strip()
        if tts_env.lower() != "none":
            tts_dir = Path(tts_env) if tts_env else (_PROJECT_ROOT / "build" / "tts_audio" / "charon")
            if tts_dir.is_dir():
                manifest_p = tts_dir / "_manifest.json"
                if manifest_p.is_file():
                    mdata = json.loads(manifest_p.read_text(encoding="utf-8"))
                    for cid, info in mdata.items():
                        if isinstance(info, dict) and "duration" in info:
                            self._tts_durations[cid] = float(info["duration"])
                words_p = tts_dir / "_words.json"
                if words_p.is_file():
                    wdata = json.loads(words_p.read_text(encoding="utf-8"))
                    for cid, info in wdata.items():
                        if isinstance(info, dict) and "words" in info:
                            self._word_timings[cid] = info["words"]
                for cid in self._cues_by_id:
                    wp = tts_dir / f"{cid}.wav"
                    self._manual_marks[cid] = verified_timing(self._cues_by_id[cid], wp)
                    if cid not in self._tts_durations:
                        if wp.is_file():
                            self._tts_durations[cid] = _probe_wav_duration_stdlib(wp)

    def play(self, *args, **kwargs) -> None:
        """Keep Cairo's clock on the encoded frame grid, even on a cache hit.

        CE counts actual frames for a new animation, but adds the requested
        fractional duration when it reuses a partial movie. In particular
        frozen waits round down. The difference can accumulate across a scene.
        """
        before = self.renderer.time
        super().play(*args, **kwargs)
        fps = self.camera.frame_rate
        if self.renderer.skip_animations:
            partials = getattr(self.renderer.file_writer, "partial_movie_files", ())
            if not partials or not partials[-1]:
                return  # An intentionally skipped animation has no movie.
            with av.open(partials[-1]) as clip:
                frames = clip.streams.video[0].frames
            if frames:
                self.renderer.time = before + frames / fps
        self.renderer.time = round(self.renderer.time * fps) / fps

    def word_offset(
        self,
        cue_id: str,
        keywords: List[str],
        min_t: float = 0.0,
        fallback: float = 0.0,
    ) -> float:
        """Return exact spoken offset (seconds from cue start) of first matching keyword >= min_t."""
        words = self._word_timings.get(cue_id, [])
        targets = {k.lower().strip() for k in keywords}
        overrides = self._manual_marks.get(cue_id, {}).get("words", {})
        checked = [t for k, t in overrides.items() if k in targets and t >= min_t]
        if checked:
            return min(checked)
        for w in words:
            t = float(w.get("start", 0.0))
            if t < min_t:
                continue
            tok = str(w.get("tok", "")).lower()
            raw = str(w.get("word", "")).lower().strip(".,;:!?\"'()")
            if tok in targets or raw in targets or any(tok.startswith(k) for k in targets if len(k) >= 4):
                return t
        return fallback

    def sync_to_word(
        self,
        keywords: List[str],
        min_t: float = 0.0,
        fallback: float = 0.0,
        lead: float = 0.12,
    ) -> None:
        """Inside a `with self.cue(...)` block, wait cleanly until just before Charon says `keywords`."""
        if not self._active_cue_id:
            return
        target_off = self.word_offset(self._active_cue_id, keywords, min_t=min_t, fallback=fallback)
        elapsed = float(self.renderer.time) - self._active_cue_start
        delta = (target_off - lead) - elapsed
        if delta > 0.06:
            self.wait(delta)

    def estimate_cue_duration(self, cue_id: str) -> float:
        if cue_id in self._timings_override:
            return float(self._timings_override[cue_id])
        item = self._cues_by_id.get(cue_id)
        if cue_id in self._tts_durations:
            wav_dur = self._tts_durations[cue_id]
            raw_pause = float(item.get("pause", 0.55)) if item else 0.55
            # Natural breathing room after spoken cue finishes (0.35s - 0.85s)
            tail_pause = min(0.85, max(0.35, raw_pause * 0.65))
            return wav_dur + tail_pause
        if not item:
            return MIN_CUE_DURATION
        if "duration" in item:
            return float(item["duration"])
        words = len(re.findall(r"[A-Za-z0-9']+", item["text"]))
        pause = float(item.get("pause", 0.5))
        return max(MIN_CUE_DURATION, words / DEFAULT_WORDS_PER_SEC + pause)

    @contextmanager
    def cue(self, cue_id: str, min_tail_wait: float = 0.25) -> Iterator[None]:
        """Synchronize a block of Manim animations with one standalone subtitle/audio cue."""
        start_t = float(self.renderer.time)
        self._active_cue_id = cue_id
        self._active_cue_start = start_t
        try:
            yield
        finally:
            self._active_cue_id = None
        now_t = float(self.renderer.time)
        elapsed = now_t - start_t
        target = self.estimate_cue_duration(cue_id)
        pad = max(min_tail_wait, target - elapsed)
        if pad > 0:
            self.wait(pad)
        end_t = float(self.renderer.time)

        item = self._cues_by_id.get(cue_id, {})
        text = item.get("text", "")
        speech_dur = self._tts_durations.get(cue_id)
        # Keep subtitle on screen through speech + slight settle, leaving crisp gap before next cue
        sub_end = max(start_t + 0.5, end_t - 0.10)
        entry = {
            "id": cue_id,
            "start": round(start_t, 3),
            "end": round(sub_end, 3),
            "beat_end": round(end_t, 3),
            "text": text,
        }
        if speech_dur is not None:
            entry["speech_duration"] = round(speech_dur, 4)
            # A take can open with a breath. This moves only the first
            # caption, preserving the audio origin and all later word marks.
            caption_in = self._manual_marks.get(cue_id, {}).get("caption_in")
            if caption_in is not None and 0 < caption_in < speech_dur:
                entry["subtitle_start"] = round(start_t + caption_in, 3)
        self._cue_log.append(entry)

    def clear_stage(self, *exclude, run_time: float = 0.6) -> None:
        excl = set(exclude)
        mobs = [m for m in self.mobjects if m not in excl]
        if mobs:
            self.play(FadeOut(Group(*mobs)), run_time=run_time)

    def tear_down(self) -> None:
        if self._cue_log:
            out_dir = Path(os.environ.get("DUMP_CUES_DIR", str(BEATS_BUILD_DIR)))
            out_dir.mkdir(parents=True, exist_ok=True)
            out_path = out_dir / f"{self.scene_id}.json"
            with open(out_path, "w", encoding="utf-8") as f:
                json.dump(self._cue_log, f, indent=2)
        super().tear_down()
