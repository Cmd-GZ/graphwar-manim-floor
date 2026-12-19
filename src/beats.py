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
from pathlib import Path
from typing import Dict, Iterator, List

from manim import FadeOut, Group, Scene

from .style import BEATS_BUILD_DIR, BG_COLOR, SUBTITLES_EN_PATH

# Natural unhurried reading / Grant Sanderson narration speed (~150 WPM = 2.5 words/sec)
DEFAULT_WORDS_PER_SEC = 2.50
MIN_CUE_DURATION = 2.60


class CueScene(Scene):
    scene_id: str = "scene"

    def setup(self) -> None:
        super().setup()
        self.camera.background_color = BG_COLOR
        self._cues_by_id: Dict[str, dict] = {}
        self._timings_override: Dict[str, float] = {}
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

    def estimate_cue_duration(self, cue_id: str) -> float:
        if cue_id in self._timings_override:
            return float(self._timings_override[cue_id])
        item = self._cues_by_id.get(cue_id)
        if not item:
            return MIN_CUE_DURATION
        if "duration" in item:
            return float(item["duration"])
        words = len(re.findall(r"[A-Za-z0-9']+", item["text"]))
        pause = float(item.get("pause", 0.5))
        return max(MIN_CUE_DURATION, words / DEFAULT_WORDS_PER_SEC + pause)

    @contextmanager
    def cue(self, cue_id: str, min_tail_wait: float = 0.25) -> Iterator[None]:
        """Synchronize a block of Manim animations with one standalone subtitle cue."""
        start_t = float(self.renderer.time)
        yield
        now_t = float(self.renderer.time)
        elapsed = now_t - start_t
        target = self.estimate_cue_duration(cue_id)
        pad = max(min_tail_wait, target - elapsed)
        if pad > 0:
            self.wait(pad)
        end_t = float(self.renderer.time)

        item = self._cues_by_id.get(cue_id, {})
        text = item.get("text", "")
        # Leave a tiny 0.12s subtitle gap before next cue for crisp SRT readability
        sub_end = max(start_t + 0.5, end_t - 0.12)
        self._cue_log.append(
            {
                "id": cue_id,
                "start": round(start_t, 3),
                "end": round(sub_end, 3),
                "beat_end": round(end_t, 3),
                "text": text,
            }
        )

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
