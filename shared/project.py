"""Multi-video project registry and path resolution for graphwar-manim.

Each video lives under `videos/<slug>/` with a declarative `project.json`:
{
  "slug": "floor",
  "title": "Constructing floor(x) in Graphwar",
  "voice": "Charon",
  "subtitles": "subtitles/en.json",
  "tracks": "tracks.json",
  "preview_cues": ["s03_12", "s06_06"],
  "scenes": [
    {"id": "s01", "file": "scenes/s01_intro.py", "class": "S01Intro"},
    ...
  ]
}
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass
import json
import os
from pathlib import Path
from typing import List, Optional, Tuple

ROOT_DIR = Path(__file__).resolve().parent.parent
VIDEOS_DIR = ROOT_DIR / "videos"
SHARED_BGM_DIR = ROOT_DIR / "assets" / "bgm"

QUALITY_DIRS = {
    "l": "480p15",
    "m": "720p30",
    "h": "1080p60",
    "k": "2160p60",
}

FRAME_RATES = {
    "l": 15,
    "m": 30,
    "h": 60,
    "k": 60,
}

_ACTIVE_SLUG: Optional[str] = None


@dataclass(frozen=True)
class SceneSpec:
    id: str
    file: str        # Relative to project.root (e.g. "scenes/s01_intro.py")
    cls_name: str    # Manim Scene subclass name

    @property
    def stem(self) -> str:
        return Path(self.file).stem

    def as_meta_tuple(self) -> Tuple[str, str, str]:
        return (self.id, self.stem, self.cls_name)


@dataclass(frozen=True)
class VideoProject:
    slug: str
    title: str
    root: Path
    voice: str
    subtitles_rel: str
    tracks_rel: str
    scenes: Tuple[SceneSpec, ...]
    preview_cues: Tuple[str, ...] = ()

    @property
    def subtitles_path(self) -> Path:
        return self.root / self.subtitles_rel

    @property
    def tracks_path(self) -> Path:
        return self.root / self.tracks_rel

    @property
    def crops_dir(self) -> Path:
        return self.root / "assets" / "crops"

    @property
    def rawpics_dir(self) -> Path:
        return self.root / "rawpics"

    @property
    def build_dir(self) -> Path:
        return ROOT_DIR / "build" / self.slug

    @property
    def cues_dir(self) -> Path:
        return self.build_dir / "cues"

    @property
    def tts_dir(self) -> Path:
        return self.build_dir / "tts_audio" / self.voice.lower()

    @property
    def audio_mix_dir(self) -> Path:
        return self.build_dir / "audio_mix"

    @property
    def subtitle_parts_dir(self) -> Path:
        return self.build_dir / "subtitle_parts"

    @property
    def media_dir(self) -> Path:
        return ROOT_DIR / "media" / self.slug

    @property
    def outputs_dir(self) -> Path:
        return ROOT_DIR / "outputs" / self.slug

    def scene_file(self, spec: SceneSpec) -> Path:
        return self.root / spec.file

    def scene_video_path(self, spec: SceneSpec, quality: str) -> Path:
        qdir = QUALITY_DIRS[quality]
        return self.media_dir / "videos" / spec.stem / qdir / f"{spec.cls_name}.mp4"

    def scene_cue_log(self, spec: SceneSpec) -> Path:
        return self.cues_dir / f"{spec.stem}.json"

    def select_scenes(self, targets: Optional[List[str]] = None) -> List[SceneSpec]:
        if not targets:
            return list(self.scenes)
        wanted = set(targets)
        known = {s.id for s in self.scenes}
        unknown = sorted(wanted - known)
        if unknown:
            raise ValueError(f"Unknown scene IDs for video '{self.slug}': {unknown} (available: {sorted(known)})")
        return [s for s in self.scenes if s.id in wanted]


def list_projects() -> List[str]:
    """Return sorted slugs of all videos having a `videos/<slug>/project.json`."""
    if not VIDEOS_DIR.is_dir():
        return []
    return sorted(
        p.parent.name
        for p in VIDEOS_DIR.glob("*/project.json")
        if p.is_file() and not p.parent.name.startswith("_")
    )


def default_project_slug() -> str:
    """Resolve default video slug from GRAPHWAR_VIDEO env var or single-project repo."""
    env_slug = os.environ.get("GRAPHWAR_VIDEO", "").strip()
    if env_slug:
        return env_slug
    slugs = list_projects()
    if len(slugs) == 1:
        return slugs[0]
    if "floor" in slugs:
        return "floor"
    raise ValueError(
        f"Multiple videos exist ({slugs}); pass --video <slug> or set GRAPHWAR_VIDEO."
    )


def load_project(slug: Optional[str] = None) -> VideoProject:
    chosen = slug or default_project_slug()
    proj_dir = VIDEOS_DIR / chosen
    manifest = proj_dir / "project.json"
    if not manifest.is_file():
        avail = list_projects()
        raise FileNotFoundError(
            f"No project.json found for video '{chosen}' at {manifest}. Available: {avail}"
        )
    data = json.loads(manifest.read_text(encoding="utf-8"))
    scenes = tuple(
        SceneSpec(id=s["id"], file=s["file"], cls_name=s["class"])
        for s in data.get("scenes", [])
    )
    return VideoProject(
        slug=data.get("slug", chosen),
        title=data.get("title", chosen),
        root=proj_dir,
        voice=data.get("voice", "Charon"),
        subtitles_rel=data.get("subtitles", "subtitles/en.json"),
        tracks_rel=data.get("tracks", "tracks.json"),
        scenes=scenes,
        preview_cues=tuple(data.get("preview_cues", ())),
    )


def set_active_project(slug: Optional[str]) -> None:
    global _ACTIVE_SLUG
    _ACTIVE_SLUG = slug


def active_project() -> VideoProject:
    return load_project(_ACTIVE_SLUG)


def add_video_arg(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        "--video",
        default=None,
        help="Video slug under videos/<slug>/ (defaults to GRAPHWAR_VIDEO or sole video)",
    )
