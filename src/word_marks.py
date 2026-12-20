"""Listen-checked word onsets and subtitle breaks, in seconds from a take's start."""

from __future__ import annotations

from hashlib import sha256
from pathlib import Path


def verified_timing(cue: dict, wav: Path) -> dict:
    """Ignore manual corrections after a retake, even if its length is unchanged."""
    timing = cue.get("timing", {})
    if timing and wav.is_file() and timing.get("sha256") == sha256(wav.read_bytes()).hexdigest():
        return timing
    return {}
