#!/usr/bin/env python3
"""Independent Manim LaTeX subtitle renderer & ffmpeg compositor.

Supports two rendering modes:
- `--mode en` (YouTube English): Latin Modern Sans prose + Computer Modern LaTeX `$...$` math.
- `--mode bilingual` (Bilibili EN+ZH): XeLaTeX with large bright `Source Han Sans CN` Chinese
  on top + smaller muted `Noto Sans` English underneath + Computer Modern LaTeX `$...$` math
  in both lines.

Also supports sub-cue splitting (`segments` list on any cue entry) so long 8-13s beats display
as 2-3 crisp short bilingual lines (1 line ZH + 1 line EN) synced to speech pauses, never
shrinking font size or touching `SAFE_BOTTOM = -2.42`.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from scripts.build_srt import caption_pages, probe_duration
from shared.project import VideoProject, add_video_arg, load_project

RES_MAP = {
    "l": (854, 480, 15),
    "m": (1280, 720, 30),
    "h": (1920, 1080, 60),
    "k": (3840, 2160, 60),
}


def _make_en_template():
    from manim import TexTemplate

    tpl = TexTemplate()
    tpl.add_to_preamble(r"\usepackage[T1]{fontenc}")
    tpl.add_to_preamble(r"\usepackage{lmodern}")
    tpl.add_to_preamble(r"\usepackage{amsmath}")
    tpl.add_to_preamble(r"\usepackage{amssymb}")
    tpl.add_to_preamble(r"\usepackage{mathtools}")
    tpl.add_to_preamble(r"\renewcommand{\familydefault}{\sfdefault}")
    return tpl


def _make_bilingual_template():
    from manim import TexTemplate

    tpl = TexTemplate(tex_compiler="xelatex", output_format=".xdv")
    tpl.add_to_preamble(r"\usepackage{amsmath}")
    tpl.add_to_preamble(r"\usepackage{amssymb}")
    tpl.add_to_preamble(r"\usepackage{mathtools}")
    tpl.add_to_preamble(r"\usepackage{fontspec}")
    tpl.add_to_preamble(r"\usepackage{xeCJK}")
    tpl.add_to_preamble(r"\setsansfont{Noto Sans}")
    tpl.add_to_preamble(r"\setmonofont{DejaVu Sans Mono}")
    tpl.add_to_preamble(r"\setCJKsansfont{Source Han Sans CN}")
    tpl.add_to_preamble(r"\setCJKmainfont{Source Han Sans CN}")
    tpl.add_to_preamble(r"\renewcommand{\familydefault}{\sfdefault}")
    return tpl


def _render_single_overlay(
    primary_tex: str,
    secondary_tex: str,
    mode: str,
    tpl,
    width: int,
    height: int,
    out_png: Path,
) -> None:
    from manim import Camera, DOWN, Rectangle, Tex, VGroup, config
    from shared.style import SUBTITLE_Y

    config.pixel_width = width
    config.pixel_height = height
    config.frame_width = 14.222222222222221
    config.frame_height = 8.0
    config.background_opacity = 0.0

    if mode == "bilingual":
        # Top: large bright Chinese (Source Han Sans CN); Bottom: smaller muted English (Noto Sans)
        zh_wrapped = r"\parbox{13.0cm}{\centering " + primary_tex + "}"
        zh_mob = Tex(zh_wrapped, tex_template=tpl, font_size=26.5, color="#F5F5F5")
        if zh_mob.width > 12.8:
            zh_mob.scale_to_fit_width(12.8)
        if zh_mob.height > 0.72:
            zh_mob.scale_to_fit_height(0.72)

        if secondary_tex:
            # Wider parbox compensates for smaller font_size (18.5 vs 26.5) so EN fits on 1 crisp line!
            en_wrapped = r"\parbox{18.2cm}{\centering " + secondary_tex + "}"
            en_mob = Tex(en_wrapped, tex_template=tpl, font_size=18.5, color="#BDBDBD")
            if en_mob.width > 12.9:
                en_mob.scale_to_fit_width(12.9)
            if en_mob.height > 0.56:
                en_mob.scale_to_fit_height(0.56)
            sub_group = VGroup(zh_mob, en_mob).arrange(DOWN, buff=0.11)
        else:
            sub_group = VGroup(zh_mob)

        if sub_group.height > 1.24:
            sub_group.scale_to_fit_height(1.24)
    else:
        # Standard \centering uses infinitely stretchable margins, so TeX
        # sees no cost in leaving one word on the last line. Finite, equal
        # margins favor balanced lines. Keep word spacing and inline math intact.
        en_wrapped = (
            r"\parbox{13.6cm}{\centering"
            r"\leftskip=0pt plus .2\linewidth\rightskip=\leftskip"
            r"\spaceskip=\fontdimen2\font\relpenalty=10000\binoppenalty=10000"
            r"\pretolerance=10000\hbadness=10000 " + primary_tex + "}"
        )
        en_mob = Tex(en_wrapped, tex_template=tpl, font_size=27.5, color="#F5F5F5")
        if en_mob.width > 12.8:
            en_mob.scale_to_fit_width(12.8)
        if en_mob.height > 1.05:
            en_mob.scale_to_fit_height(1.05)
        sub_group = VGroup(en_mob)

    sub_group.move_to([0.0, SUBTITLE_Y, 0.0])

    # Subtle dark transparent scrim strictly inside the bottom subtitle band
    scrim = Rectangle(
        width=sub_group.width + 0.52,
        height=sub_group.height + 0.24,
        fill_color="#000000",
        fill_opacity=0.72,
        stroke_width=0.0,
    ).move_to(sub_group)

    cam = Camera(pixel_width=width, pixel_height=height, background_opacity=0.0)
    cam.capture_mobjects([scrim, sub_group])
    out_png.parent.mkdir(parents=True, exist_ok=True)
    cam.get_image().save(out_png)


def expand_items_and_timeline(
    cues_by_id: dict[str, dict],
    raw_timeline: list[tuple[str, float, float, float | None]],
    mode: str,
) -> tuple[list[dict], list[tuple[str, float, float]]]:
    """Expand cues into display items (supporting optional `segments` sub-cues)."""
    items: list[dict] = []
    expanded_tl: list[tuple[str, float, float]] = []

    for cid, t0, t1, speech_dur in raw_timeline:
        entry = cues_by_id[cid]
        for sid, page, start, end in caption_pages(entry, t0, t1, speech_dur):
            en = page.get("tex") or page["text"]
            zh = page.get("zh", "")
            use_both = mode == "bilingual" and bool(zh)
            items.append({
                "id": sid,
                "primary": zh if use_both else en,
                "secondary": en if use_both else "",
            })
            expanded_tl.append((sid, start, end))

    return items, expanded_tl


def render_items_pngs(
    items: list[dict],
    out_dir: Path,
    width: int,
    height: int,
    mode: str = "en",
) -> dict[str, Path]:
    """Render every subtitle item PNG once with SHA-style manifest caching."""
    tpl = _make_bilingual_template() if mode == "bilingual" else _make_en_template()
    out_dir.mkdir(parents=True, exist_ok=True)

    blank_path = out_dir / "_blank.png"
    if not blank_path.exists():
        Image.new("RGBA", (width, height), (0, 0, 0, 0)).save(blank_path)

    manifest_path = out_dir / "_manifest.json"
    manifest: dict[str, str] = (
        json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}
    )
    rendered: dict[str, Path] = {"_blank": blank_path}

    layout_version = "v3" if mode == "en" else "v2"
    for idx, it in enumerate(items, start=1):
        sid = it["id"]
        primary = it["primary"]
        secondary = it["secondary"]
        cache_key = f"{mode}_{layout_version}|{width}x{height}|{primary}|{secondary}"
        out_png = out_dir / f"{sid}.png"

        if out_png.exists() and manifest.get(sid) == cache_key:
            rendered[sid] = out_png
            continue

        _render_single_overlay(primary, secondary, mode, tpl, width, height, out_png)
        manifest[sid] = cache_key
        rendered[sid] = out_png

        if idx % 20 == 0 or idx == len(items):
            print(f"Rendered subtitle PNGs ({mode}): {idx}/{len(items)}", flush=True)

    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    return rendered


def _video_key(path: Path) -> str:
    """Fingerprint encoded frames and their timestamps, excluding the audio.

    A new voice edit or music mix can reuse the same subtitled picture.
    """
    frames = subprocess.check_output([
        "ffmpeg", "-v", "error", "-xerror", "-i", str(path), "-map", "0:v:0",
        "-c:v", "copy", "-f", "framehash", "-hash", "sha256", "-",
    ])
    return hashlib.sha256(frames).hexdigest()


def _concat_path(path: Path) -> str:
    return path.resolve().as_posix().replace("'", "'\\''")


def composite_subtitles(
    base_mp4: Path,
    timeline: list[tuple[str, float, float]],
    total_duration: float,
    png_map: dict[str, Path],
    out_mp4: Path,
    fps: int,
    chunk_seconds: int = 0,
    parts_dir: Path | None = None,
) -> None:
    """Burn the captions, optionally resuming from complete video-only pieces."""
    if chunk_seconds < 0:
        raise ValueError("chunk_seconds cannot be negative")
    if base_mp4.resolve() == out_mp4.resolve():
        raise ValueError("Choose a separate output path to keep the clean master")
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    blank = png_map["_blank"]
    final_frame = round(total_duration * fps)
    # Snap absolute boundaries only once, before cutting the timeline. The PNG
    # demuxer defaults to 25 fps unless each image has an explicit framerate.
    pages = []
    cursor = 0
    for sid, t0, t1 in timeline:
        start = max(cursor, round(t0 * fps))
        end = min(final_frame, round(t1 * fps))
        if end <= start:
            raise ValueError(f"Subtitle {sid} has no visible frames")
        pages.append((png_map[sid], start, end))
        cursor = end

    if chunk_seconds:
        work = parts_dir if parts_dir is not None else (ROOT / "build" / "subtitle_parts" / out_mp4.stem)
    else:
        work = out_mp4.parent
    work.mkdir(parents=True, exist_ok=True)
    master_key = _video_key(base_mp4) if chunk_seconds else ""
    ffmpeg = ["ffmpeg", "-y", "-v", "warning", "-xerror"]
    video_opts = [
        "-c:v", "libx264", "-crf", "15", "-preset", "fast",
        "-pix_fmt", "yuv420p", "-fps_mode", "passthrough",
        "-video_track_timescale", str(fps),
    ]

    def render_range(left: int, right: int) -> Path:
        # Include the bounds, encoding settings and visible PNGs. A
        # subtitle edit only invalidates the pieces containing that page.
        signature = hashlib.sha256(json.dumps([master_key, left, right, video_opts]).encode())
        lines = ["ffconcat version 1.0"]

        def hold(png: Path, frames: int) -> None:
            if frames <= 0:
                return
            lines.extend([f"file '{_concat_path(png)}'", f"option framerate {fps}",
                          f"duration {frames / fps:.9f}"])
            if chunk_seconds:
                signature.update(png.read_bytes())

        pos = left
        for png, start, end in pages:
            if end <= left or start >= right:
                continue
            hold(blank, start - pos)
            hold(png, min(end, right) - max(start, left))
            pos = min(end, right)
        hold(blank, right - pos)
        hold(blank, 1)  # The concat demuxer needs a final packet.
        text = "\n".join(lines) + "\n"
        signature.update(text.encode())
        output = out_mp4
        if chunk_seconds:
            output = work / f"{left:05d}_{signature.hexdigest()[:16]}.mp4"
            if output.exists() and round(probe_duration(output) * fps) == right - left:
                return output
            print(f"Encoding frames {left}..{right - 1} of {final_frame}", flush=True)
        listing = output.with_suffix(".sub_concat.txt")
        listing.write_text(text, encoding="utf-8")
        temporary = output.with_suffix(".part.mp4")
        if chunk_seconds:
            output_opts = ["-frames:v", str(right - left), "-an"]
        else:
            output_opts = ["-map", "0:a?", "-c:a", "copy", "-movflags", "+faststart"]
        subprocess.run([
            *ffmpeg, "-ss", f"{left / fps:.9f}", "-i", str(base_mp4),
            "-f", "concat", "-safe", "0", "-i", str(listing),
            "-filter_complex",
            "[1:v]format=yuva420p[sub];[0:v][sub]overlay=x=0:y=0:eval=init:eof_action=pass[out]",
            "-map", "[out]", *output_opts, *video_opts, str(temporary),
        ], check=True)
        if round(probe_duration(temporary) * fps) != right - left:
            raise RuntimeError(f"Incomplete video range in {temporary}")
        temporary.replace(output)
        listing.unlink(missing_ok=True)
        return output

    if chunk_seconds:
        # A caption spanning two pieces is in both. Copy the full AAC stream
        # only once at the end, avoiding per-piece encoder padding or gaps.
        step = fps * chunk_seconds
        parts = [render_range(i, min(i + step, final_frame)) for i in range(0, final_frame, step)]
        listing = work / "parts.ffconcat"
        listing.write_text("ffconcat version 1.0\n" + "".join(
            f"file '{_concat_path(path)}'\n" for path in parts
        ), encoding="utf-8")
        temporary = out_mp4.with_suffix(".part.mp4")
        subprocess.run([
            *ffmpeg, "-f", "concat", "-safe", "0", "-i", str(listing), "-i", str(base_mp4),
            "-map", "0:v", "-map", "1:a?", "-c", "copy", "-video_track_timescale", str(fps),
            "-movflags", "+faststart", str(temporary),
        ], check=True)
        if round(probe_duration(temporary) * fps) != final_frame:
            raise RuntimeError(f"Incomplete subtitle export in {temporary}")
        temporary.replace(out_mp4)
    else:
        render_range(0, final_frame)
    print(f"Composited Manim LaTeX subtitles onto: {out_mp4}")


def run_bilingual_preview(
    proj: VideoProject,
    out_dir: Path,
    quality: str = "l",
    subtitles: Path | None = None,
) -> None:
    """Spot-check 1080p bilingual subtitle layout on representative cues."""
    out_dir.mkdir(parents=True, exist_ok=True)
    tpl = _make_bilingual_template()
    sub_path = subtitles or proj.subtitles_path
    book = json.loads(sub_path.read_text(encoding="utf-8"))
    scenes = {s.id: s for s in proj.scenes}

    preview_ids = list(proj.preview_cues)
    if not preview_ids:
        all_ids = [c["id"] for chapter in book.values() if isinstance(chapter, list) for c in chapter]
        preview_ids = all_ids[:2]

    # Cue-local positions survive a change of narration or chapter length.
    for cid in preview_ids:
        spec = scenes[cid.split("_", 1)[0]]
        src_mp4 = proj.scene_video_path(spec, quality)
        log = json.loads(proj.scene_cue_log(spec).read_text(encoding="utf-8"))
        cue = next(c for c in log if c["id"] == cid)
        entry = next(c for c in book[spec.stem] if c["id"] == cid)
        _, page, start, end = caption_pages(entry, cue["start"], cue["end"], cue.get("speech_duration"))[-1]
        ts = start + 0.80 * (end - start)
        zh_tex, en_tex = page["zh"], page.get("tex") or page["text"]
        fname = f"preview_{cid}_1080p.png"
        bg_png = out_dir / f"_bg_{fname}"
        sub_png = out_dir / f"_sub_{fname}"
        final_png = out_dir / fname

        # Use the same 1080p caption layout for every input resolution.
        subprocess.run(
            [
                "ffmpeg", "-y", "-loglevel", "error",
                "-ss", f"{ts:.2f}", "-i", str(src_mp4),
                "-vf", "scale=1920:1080:flags=lanczos",
                "-frames:v", "1", str(bg_png),
            ],
            check=True,
        )
        _render_single_overlay(zh_tex, en_tex, "bilingual", tpl, 1920, 1080, sub_png)
        bg = Image.open(bg_png).convert("RGBA")
        ov = Image.open(sub_png).convert("RGBA")
        Image.alpha_composite(bg, ov).convert("RGB").save(final_png)
        bg_png.unlink(missing_ok=True)
        sub_png.unlink(missing_ok=True)
        print(f"Created 1080p bilingual preview: {final_png}", flush=True)


def main() -> None:
    parser = argparse.ArgumentParser(description="Render independent Manim LaTeX subtitles & composite onto video.")
    add_video_arg(parser)
    parser.add_argument("targets", nargs="*", help="Optional scene IDs like s01 s02 (empty = all)")
    parser.add_argument("-q", "--quality", choices=["l", "m", "h", "k"], default="l")
    parser.add_argument("--mode", choices=["en", "bilingual"], default="en")
    parser.add_argument("--subtitles-json", type=Path, default=None)
    parser.add_argument("--base-mp4", type=Path, default=None, help="Clean subtitle-free base MP4")
    parser.add_argument("-o", "--out", type=Path, default=None, help="Output composited MP4 with Manim LaTeX subtitles")
    parser.add_argument("--chunk-seconds", type=int, default=0,
                        help="Cache video-only pieces for resumable encoding (0 = single pass)")
    parser.add_argument("--preview-bilingual", action="store_true", help="Render 1080p bilingual preview stills")
    args = parser.parse_args()

    proj = load_project(args.video)
    subtitles_json = args.subtitles_json or proj.subtitles_path

    if args.preview_bilingual:
        run_bilingual_preview(proj, proj.outputs_dir / "bilingual_preview", args.quality, subtitles_json)
        return

    if not args.base_mp4 or not args.out:
        parser.error("--base-mp4 and -o/--out are required unless --preview-bilingual is set.")

    width, height, fps = RES_MAP[args.quality]
    selected = proj.select_scenes(args.targets)

    sub_data = json.loads(subtitles_json.read_text(encoding="utf-8"))
    cues_by_id: dict[str, dict] = {}
    for _, items_list in sub_data.items():
        if isinstance(items_list, list):
            for item in items_list:
                cues_by_id[item["id"]] = item

    raw_timeline: list[tuple[str, float, float, float | None]] = []
    caption_starts = {}
    offset = 0.0
    for spec in selected:
        mp4 = proj.scene_video_path(spec, args.quality)
        cue_file = proj.scene_cue_log(spec)
        if not mp4.exists() or not cue_file.exists():
            raise FileNotFoundError(f"Missing {mp4} or {cue_file}")
        for c in json.loads(cue_file.read_text(encoding="utf-8")):
            if "subtitle_start" in c:
                first = c["id"] + ("_p1" if cues_by_id[c["id"]].get("segments") else "")
                caption_starts[first] = offset + float(c["subtitle_start"])
            raw_timeline.append((
                c["id"],
                offset + float(c["start"]),
                offset + float(c["end"]),
                float(c["speech_duration"]) if "speech_duration" in c else None,
            ))
        offset += probe_duration(mp4)

    items, expanded_tl = expand_items_and_timeline(cues_by_id, raw_timeline, args.mode)
    expanded_tl = [(sid, caption_starts.get(sid, start), end) for sid, start, end in expanded_tl]
    png_dir = proj.build_dir / f"subtitle_pngs_{args.mode}_{width}x{height}"
    png_map = render_items_pngs(items, png_dir, width, height, mode=args.mode)
    composite_subtitles(
        args.base_mp4,
        expanded_tl,
        offset,
        png_map,
        args.out,
        fps,
        args.chunk_seconds,
        parts_dir=proj.subtitle_parts_dir / args.out.stem,
    )


if __name__ == "__main__":
    main()
