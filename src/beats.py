"""TTS-ready BeatScene base class.

Supports automatic synchronization when BEAT_TIMINGS_JSON is provided (mapping
beat_id -> desired beat duration in seconds), and optionally exports rendered
beat timestamps to DUMP_BEATS_DIR for automated subtitle / TTS alignment.
"""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Dict, List, Optional

from manim import Scene, FadeOut, Group

from .style import BG_COLOR


class BeatScene(Scene):
    """Scene with named timing beats for future TTS voiceover & subtitle alignment."""

    scene_id: str = "scene"

    def setup(self) -> None:
        super().setup()
        self.camera.background_color = BG_COLOR
        self._timings: Dict[str, float] = {}
        self._beat_log: List[Dict[str, object]] = []
        self._active_beat_id: Optional[str] = None
        self._active_beat_start: float = 0.0

        timings_path = os.environ.get("BEAT_TIMINGS_JSON")
        if timings_path and Path(timings_path).is_file():
            with open(timings_path, "r", encoding="utf-8") as f:
                self._timings = json.load(f)

    def start_beat(self, beat_id: str) -> None:
        self._active_beat_id = beat_id
        self._active_beat_start = float(self.renderer.time)

    def end_beat(self, default_wait: float = 1.0, min_wait: float = 0.25) -> None:
        beat_id = self._active_beat_id or f"{self.scene_id}_anon_{len(self._beat_log)}"
        now = float(self.renderer.time)
        elapsed = now - self._active_beat_start

        if beat_id in self._timings:
            target = float(self._timings[beat_id])
            wait_time = max(min_wait, target - elapsed)
        else:
            wait_time = max(min_wait, default_wait)

        if wait_time > 0:
            self.wait(wait_time)

        end_t = float(self.renderer.time)
        self._beat_log.append(
            {
                "beat_id": beat_id,
                "start": round(self._active_beat_start, 3),
                "end": round(end_t, 3),
                "duration": round(end_t - self._active_beat_start, 3),
            }
        )
        self._active_beat_id = None

    def beat(self, beat_id: str, default_wait: float = 1.2, min_wait: float = 0.25) -> None:
        """Standalone pause beat (useful after a block of animations)."""
        self.start_beat(beat_id)
        self.end_beat(default_wait=default_wait, min_wait=min_wait)

    def clear_stage(self, *exclude, run_time: float = 0.5) -> None:
        """Fade out all current mobjects except those listed in `exclude`."""
        excl_set = set(exclude)
        to_remove = [m for m in self.mobjects if m not in excl_set]
        if to_remove:
            self.play(FadeOut(Group(*to_remove)), run_time=run_time)

    def tear_down(self) -> None:
        dump_dir = os.environ.get("DUMP_BEATS_DIR")
        if dump_dir and self._beat_log:
            out_dir = Path(dump_dir)
            out_dir.mkdir(parents=True, exist_ok=True)
            out_file = out_dir / f"{self.scene_id}_beats.json"
            with open(out_file, "w", encoding="utf-8") as f:
                json.dump(self._beat_log, f, indent=2)
        super().tear_down()
