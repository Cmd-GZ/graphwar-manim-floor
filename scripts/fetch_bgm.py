#!/usr/bin/env python3
"""Download curated CC-BY 4.0 ambient/minimal piano BGM tracks from Scott Buckley's official library.

Writes `assets/bgm/tracks.json` and `assets/bgm/CREDITS.txt` with required CC-BY 4.0 attributions.
To swap in custom tracks later (e.g. licensed 3B1B music), simply edit `assets/bgm/tracks.json`
and re-run `scripts/mix_audio.py`.
"""

from __future__ import annotations

import json
import re
import subprocess
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BGM_DIR = ROOT / "assets" / "bgm"

CURATED_TRACKS = [
    ("solstice", "Solstice", ["s01", "s02"], "Ch 1-2: Intro, Graphwar Rules & Trivial Solutions"),
    ("static", "Static", ["s03", "s04"], "Ch 3-4: Arctan Evolution, Function.java & Continuous Cot"),
    ("luminance", "Luminance", ["s05"], "Ch 5: The Arcsin Plot Twist & Algebraic Collapse"),
    ("adrift-among-infinite-stars", "Adrift Among Infinite Stars", ["s06", "s07"], "Ch 6-7: DLC 1 ODE & DLC 2 Fixed Points"),
    ("snowfall", "Snowfall", ["s08"], "Ch 8: DLC 3 Rademacher Binary Series"),
    ("a-kind-of-hope", "A Kind of Hope", ["s09"], "Ch 9: Eight Paths Comparison, Champions & Outro"),
]

HEADERS = {
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36",
    "Accept": "text/html,application/xhtml+xml,*/*",
}


def probe_duration(path: Path) -> float:
    out = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(path),
        ],
        text=True,
    ).strip()
    return float(out)


def main() -> None:
    BGM_DIR.mkdir(parents=True, exist_ok=True)
    records = []
    credit_lines = [
        "Background Music (CC-BY 4.0, www.scottbuckley.com.au):",
        "",
    ]

    for slug, title, scenes, role in CURATED_TRACKS:
        page_url = f"https://www.scottbuckley.com.au/library/{slug}/"
        html = urllib.request.urlopen(
            urllib.request.Request(page_url, headers=HEADERS), timeout=25
        ).read().decode("utf-8", errors="ignore")
        mp3s = re.findall(r"https?://[^\s\"'<>]+\.mp3", html)
        if not mp3s:
            print(f"WARN: no mp3 found on {page_url}")
            continue
        mp3_url = mp3s[0].replace("http://", "https://")
        dest = BGM_DIR / f"sb_{slug.replace('-', '_')}.mp3"
        if not dest.exists() or dest.stat().st_size < 10000:
            data = urllib.request.urlopen(
                urllib.request.Request(mp3_url, headers=HEADERS), timeout=60
            ).read()
            dest.write_bytes(data)

        dur = probe_duration(dest)
        print(f"OK: {title:28s} ({dur:5.1f}s, {dest.stat().st_size/1e6:.2f} MB) -> {dest}")
        records.append({
            "slug": slug,
            "title": title,
            "artist": "Scott Buckley",
            "license": "CC-BY 4.0",
            "scenes": scenes,
            "source_url": page_url,
            "mp3_url": mp3_url,
            "file": str(dest.relative_to(ROOT)),
            "duration": round(dur, 2),
            "role": role,
        })
        credit_lines.append(f"- '{title}' by Scott Buckley - released under CC-BY 4.0. www.scottbuckley.com.au")

    (BGM_DIR / "tracks.json").write_text(json.dumps(records, indent=2) + "\n", encoding="utf-8")
    (BGM_DIR / "CREDITS.txt").write_text("\n".join(credit_lines) + "\n", encoding="utf-8")
    print(f"Wrote {BGM_DIR / 'tracks.json'} and {BGM_DIR / 'CREDITS.txt'}")


if __name__ == "__main__":
    main()
