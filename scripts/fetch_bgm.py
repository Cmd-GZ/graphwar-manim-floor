#!/usr/bin/env python3
"""Download shared CC-BY 4.0 ambient/minimal piano BGM tracks from Scott Buckley's official library.

Writes the shared catalog `assets/bgm/library.json` and `assets/bgm/CREDITS.txt` with required
CC-BY 4.0 attributions. Individual videos map chapters to tracks in `videos/<slug>/tracks.json`.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BGM_DIR = ROOT / "assets" / "bgm"

CURATED_LIBRARY = [
    ("solstice", "Solstice"),
    ("static", "Static"),
    ("luminance", "Luminance"),
    ("adrift-among-infinite-stars", "Adrift Among Infinite Stars"),
    ("snowfall", "Snowfall"),
    ("a-kind-of-hope", "A Kind of Hope"),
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
    ap = argparse.ArgumentParser(description="Fetch shared CC-BY 4.0 Scott Buckley tracks into assets/bgm/.")
    ap.add_argument(
        "--add",
        nargs="*",
        default=[],
        help="Additional Scott Buckley library slugs to fetch (e.g. moonlight)",
    )
    args = ap.parse_args()

    BGM_DIR.mkdir(parents=True, exist_ok=True)
    tracks = list(CURATED_LIBRARY)
    existing_slugs = {slug for slug, _ in tracks}
    for slug in args.add:
        if slug not in existing_slugs:
            tracks.append((slug, slug.replace("-", " ").title()))
            existing_slugs.add(slug)

    records = []
    credit_lines = [
        "Background Music (CC-BY 4.0, www.scottbuckley.com.au):",
        "",
    ]

    for slug, title in tracks:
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
            "source_url": page_url,
            "mp3_url": mp3_url,
            "file": str(dest.relative_to(ROOT)),
            "duration": round(dur, 2),
        })
        credit_lines.append(f"- '{title}' by Scott Buckley - released under CC-BY 4.0. www.scottbuckley.com.au")

    (BGM_DIR / "library.json").write_text(json.dumps(records, indent=2) + "\n", encoding="utf-8")
    (BGM_DIR / "CREDITS.txt").write_text("\n".join(credit_lines) + "\n", encoding="utf-8")
    print(f"Wrote {BGM_DIR / 'library.json'} and {BGM_DIR / 'CREDITS.txt'}")


if __name__ == "__main__":
    main()
