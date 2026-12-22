# graphwar-manim

[![License: CC BY-NC-SA 4.0](https://img.shields.io/badge/License-CC%20BY--NC--SA%204.0-lightgrey.svg)](https://creativecommons.org/licenses/by-nc-sa/4.0/)

A multi-video [Manim Community](https://www.manim.community/) (`v0.22.1`) math animation repository dedicated to **Graphwar** constructions, engine mechanics, and mathematical guides.

Every video lives cleanly under [`videos/<slug>/`](./videos/) while sharing a single **3Blue1Brown-style** rendering library ([`shared/`](./shared/)), Graphwar I numerical simulation engine (`Function.java` adaptive step-halving, RK4, and RK42), curated CC-BY 4.0 background music catalog ([`assets/bgm/`](./assets/bgm/)), and end-to-end production pipeline ([`scripts/`](./scripts/)).

## Videos

| Slug | Title | Chapters | Watch | Source |
| :--- | :--- | :---: | :--- | :--- |
| `floor` | Constructing $\lfloor x \rfloor$ in Graphwar | 9 (23:06) | [YouTube](https://www.youtube.com/watch?v=K0bDfRCjbIQ) · [Bilibili](https://www.bilibili.com/video/BV1fKUWzKENM) | [`videos/floor/`](./videos/floor/) |

## Repository Layout

```text
├── LICENSE                        # Creative Commons Attribution-NonCommercial-ShareAlike 4.0 (CC BY-NC-SA 4.0)
├── manim.cfg                      # Shared 1080p60 pure-black (#000000) Manim defaults
├── shared/                        # Reusable Manim / 3B1B / Graphwar Python library
│   ├── project.py                 # VideoProject registry loading videos/<slug>/project.json
│   ├── style.py                   # Pure-black 3B1B palette, TEX_TEMPLATE, ZH_TEMPLATE, SAFE_BOTTOM = -2.42
│   ├── beats.py                   # Audio-driven CueScene base class (TTS durations + sync_to_word)
│   ├── word_marks.py              # SHA-256 verification binding listen-checked timing marks to source WAVs
│   ├── transitions.py             # Shared local_match (TransformMatchingTex) & value_label helpers
│   ├── graphwar_engine.py         # Authentic Graphwar I normal / RK4 / RK42 simulators & stable helpers
│   └── components.py              # 1:1 3B1B NumberPlane grids, Graphwar plane, Function.java snippet, plotters
├── scripts/                       # Video-agnostic production pipeline (all take --video <slug>)
│   ├── tts_gemini.py              # Gemini TTS cache, zero-clipping trimmer & pause-safe pair splitter
│   ├── align_segments.py          # faster-whisper word-level timestamp aligner & audio edge auditor
│   ├── fetch_bgm.py               # Download shared Scott Buckley CC-BY 4.0 BGM catalog into assets/bgm/
│   ├── render_all.py              # Render scenes into isolated media/<slug>/ (480p15 / 720p30 / 1080p60 / 4K)
│   ├── build_srt.py               # Build frame-accurate EN/ZH/Unicode .srt + clean .mp4 + soft-subtitled .mkv
│   ├── mix_audio.py               # Sample-accurate voice assembly + chapter BGM mixer (-14 LUFS)
│   └── render_subtitles.py        # Independent Manim LaTeX / XeLaTeX subtitle layer (en | bilingual)
├── assets/
│   └── bgm/                       # Shared CC-BY 4.0 BGM library (library.json, CREDITS.txt, sb_*.mp3)
├── videos/
│   └── floor/                     # Video #1: self-contained manifest, scenes, formulas, scripts, and assets
│       ├── README.md              # Video overview, links, playable formulas & chapter list
│       ├── project.json           # Declarative manifest (slug, title, voice, scenes, preview_cues)
│       ├── tracks.json            # Chapter-to-BGM mapping referencing assets/bgm/*.mp3
│       ├── draft.md               # Source article
│       ├── subtitles/en.json      # Master cue book (text, LaTeX tex, spoken, zh, segments, timing)
│       ├── script/narration_en.md # Cue-indexed narration script
│       ├── rawpics/               # Original reference screenshots
│       ├── assets/crops/          # Curated cropped screenshots
│       ├── math_utils.py          # Video-specific mathematical constructions
│       ├── formulae.py            # Video-specific MathTex groups & playable strings
│       ├── scripts/               # Video-specific helpers (crop_assets.py, render_thumbnail.py)
│       └── scenes/                # Manim Scene modules (s01..s09)
└── tests/                         # Offline shared pipeline + per-video regression tests
```

Generated caches and deliverables are gitignored and automatically isolated per video:
- `build/<slug>/`: TTS audio (`tts_audio/<voice>/`), scene cue logs (`cues/`), audio mixes (`audio_mix/`), and subtitle PNG/chunk caches (`subtitle_pngs_*`, `subtitle_parts/`).
- `media/<slug>/`: Manim scene renders and TeX caches (`--media_dir media/<slug>`).
- `outputs/<slug>/`: Final exported videos, `.srt` tracks, thumbnails, and previews.

## Production Pipeline

Run commands from the repository root inside the Manim CE `0.22.1` virtual environment (`source /home/user/manim/.venv/bin/activate`). The toolchain requires `ffmpeg`, `ffprobe`, LaTeX, XeLaTeX, `dvisvgm`, `faster-whisper` (`base.en`), and the Source Han Sans CN, Noto Sans, and JetBrainsMono Nerd Font typefaces.

Pass `--video <slug>` (for example `--video floor`) or set `GRAPHWAR_VIDEO=<slug>` once in your shell:

1. **Synthesize narration (`GEMINI_API_KEY` in gitignored `.env`), align words, and fetch shared BGM**:
   ```bash
   # Preview missing or modified cues offline before making API requests
   python scripts/tts_gemini.py --video floor --batch-pairs --all --dry-run

   # Synthesize pending cues, align word timestamps, and fetch CC-BY 4.0 BGM
   python scripts/tts_gemini.py --video floor --batch-pairs --all
   python scripts/align_segments.py --video floor
   python scripts/fetch_bgm.py
   ```
   A cached `build/<slug>/tts_audio/<voice>/` directory reproduces an edit completely offline. Listen-checked `timing` marks (`words`, `breaks`, `caption_in`) in `videos/<slug>/subtitles/en.json` are bound to each WAV's SHA-256 digest via [`shared/word_marks.py`](./shared/word_marks.py).

2. **Render scenes (audio-driven timing & word-synced animations)**:
   ```bash
   # Full 1080p60 render (-q h)
   python scripts/render_all.py --video floor -q h

   # Quick single-scene preview without overwriting 60 fps cue logs
   python scripts/render_all.py --video floor -q l s04 --dump-beats build/floor/preview_cues
   ```

3. **Build `.srt` tracks, clean master video, and `-14 LUFS` mixed audio**:
   ```bash
   # English SRT (plain or Unicode math) + clean concatenated master MP4
   python scripts/build_srt.py --video floor -q h --lang en --unicode \
     -o outputs/floor/final_1080p60/graphwar_floor_en_unicode.srt \
     --mux-mp4 build/floor/master/graphwar_floor_clean_1080p60.mp4

   # Simplified Chinese SRT (for YouTube CC)
   python scripts/build_srt.py --video floor -q h --lang zh \
     -o outputs/floor/final_1080p60/graphwar_floor_zh.srt

   # Assemble voice + sidechain-ducked chapter BGM (-14 LUFS) and mux onto clean video
   python scripts/mix_audio.py --video floor -q h \
     --mux-in build/floor/master/graphwar_floor_clean_1080p60.mp4 \
     --mux-out outputs/floor/final_1080p60/graphwar_floor_clean_audio_1080p60.mp4
   ```

4. **Composite burnt-in Manim LaTeX / XeLaTeX subtitle editions (optional)**:
   ```bash
   # English burnt-in edition (Latin Modern Sans + Computer Modern math)
   python scripts/render_subtitles.py --video floor -q h --mode en --chunk-seconds 100 \
     --base-mp4 outputs/floor/final_1080p60/graphwar_floor_clean_audio_1080p60.mp4 \
     -o outputs/floor/final_1080p60/graphwar_floor_en_1080p60.mp4

   # Bilingual edition (XeLaTeX: Source Han Sans CN + smaller Noto Sans EN + Computer Modern math)
   python scripts/render_subtitles.py --video floor -q h --mode bilingual --chunk-seconds 100 \
     --base-mp4 outputs/floor/final_1080p60/graphwar_floor_clean_audio_1080p60.mp4 \
     -o outputs/floor/final_1080p60/graphwar_floor_bilingual_1080p60.mp4
   ```
   Run the offline regression suite with `python -m unittest discover -s tests -v`.

## Adding a New Video

1. Create `videos/<slug>/` with `__init__.py`, `project.json`, `subtitles/en.json`, `tracks.json`, and `scenes/`.
2. Define a thin base scene in `videos/<slug>/scenes/__init__.py` inheriting from `shared.beats.CueScene` with `video_slug = "<slug>"`, so both `scripts/render_all.py --video <slug>` and direct `manim videos/<slug>/scenes/...` runs resolve the right project automatically.
3. Reuse `shared.style`, `shared.components`, `shared.transitions`, and `shared.graphwar_engine` for all 3B1B styling, grids, Graphwar arenas, and simulations, keeping only video-specific math, formulas, crops, and thumbnails inside `videos/<slug>/`.
4. Add `tests/test_<slug>_*.py` if the video introduces new numerical models or formula morphs (`tests/test_pipeline.py` automatically discovers and validates every `videos/<slug>/project.json` and its caption book).

## Music Attribution (CC-BY 4.0)

Shared background music is sourced from [Scott Buckley](https://www.scottbuckley.com.au) under the **Creative Commons Attribution 4.0 International (CC-BY 4.0)** license (see [`assets/bgm/CREDITS.txt`](./assets/bgm/CREDITS.txt)):
- *Solstice* by Scott Buckley (CC-BY 4.0)
- *Static* by Scott Buckley (CC-BY 4.0)
- *Luminance* by Scott Buckley (CC-BY 4.0)
- *Adrift Among Infinite Stars* by Scott Buckley (CC-BY 4.0)
- *Snowfall* by Scott Buckley (CC-BY 4.0)
- *A Kind of Hope* by Scott Buckley (CC-BY 4.0)

## License

Unless otherwise noted (such as third-party music tracks under CC-BY 4.0 above and original Graphwar gameplay screenshots), this project (including scripts, animations, source code, and rendered videos) is licensed under the **Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International License (CC BY-NC-SA 4.0)**. See [`LICENSE`](./LICENSE) for the full legal text.
