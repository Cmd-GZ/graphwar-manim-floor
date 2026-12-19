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
import json
import subprocess
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from scripts.build_srt import QUALITY_DIRS, SCENE_META, probe_duration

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
    from src.style import SUBTITLE_Y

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
        en_wrapped = r"\parbox{12.2cm}{\centering " + primary_tex + "}"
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
        segs = entry.get("segments")
        dur = max(0.1, t1 - t0)
        # Anchor intra-cue split ratios against real speech_duration when available
        # so bilingual subtitle flips land right on the speaker's natural breath pause!
        split_span = min(dur, float(speech_dur)) if (speech_dur is not None and speech_dur > 0.2) else dur
        if segs:
            weights = [float(s.get("weight", max(1, len(s.get("tex", s.get("text", "")))))) for s in segs]
            w_sum = sum(weights) or 1.0
            cur = t0
            for j, (seg, w) in enumerate(zip(segs, weights), start=1):
                sid = f"{cid}_p{j}"
                if "start_ratio" in seg and "end_ratio" in seg:
                    st = t0 if j == 1 else (t0 + split_span * float(seg["start_ratio"]))
                    et = t1 if j == len(segs) else (t0 + split_span * float(seg["end_ratio"]))
                else:
                    seg_d = split_span * (w / w_sum)
                    st = cur
                    et = t1 if j == len(segs) else (cur + seg_d)
                    cur = et
                en_tex = seg.get("tex") or seg.get("text") or ""
                zh_tex = seg.get("zh") or ""
                items.append({
                    "id": sid,
                    "primary": zh_tex if mode == "bilingual" else en_tex,
                    "secondary": en_tex if mode == "bilingual" else "",
                })
                expanded_tl.append((sid, st, et))
        else:
            en_tex = entry.get("tex") or entry["text"]
            zh_tex = entry.get("zh") or ""
            items.append({
                "id": cid,
                "primary": zh_tex if (mode == "bilingual" and zh_tex) else en_tex,
                "secondary": en_tex if (mode == "bilingual" and zh_tex) else "",
            })
            expanded_tl.append((cid, t0, t1))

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

    for idx, it in enumerate(items, start=1):
        sid = it["id"]
        primary = it["primary"]
        secondary = it["secondary"]
        cache_key = f"{mode}_v2|{width}x{height}|{primary}|{secondary}"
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


def composite_subtitles(
    base_mp4: Path,
    timeline: list[tuple[str, float, float]],
    total_duration: float,
    png_map: dict[str, Path],
    out_mp4: Path,
    fps: int,
) -> None:
    """Composite transparent Manim subtitle PNGs onto base_mp4 via ffmpeg concat overlay."""
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    concat_file = out_mp4.with_suffix(".sub_concat.txt")
    blank = png_map["_blank"].resolve()

    lines: list[str] = []
    cursor = 0.0
    for sid, t0, t1 in timeline:
        t0 = max(cursor, t0)
        t1 = max(t0 + 0.05, t1)
        if t0 > cursor + 0.005:
            lines.append(f"file '{blank}'")
            lines.append(f"duration {t0 - cursor:.4f}")
        p = png_map[sid].resolve()
        lines.append(f"file '{p}'")
        lines.append(f"duration {t1 - t0:.4f}")
        cursor = t1

    if total_duration > cursor + 0.005:
        lines.append(f"file '{blank}'")
        lines.append(f"duration {total_duration - cursor:.4f}")
    lines.append(f"file '{blank}'")

    concat_file.write_text("\n".join(lines) + "\n", encoding="utf-8")

    cmd = [
        "ffmpeg", "-y", "-v", "warning",
        "-i", str(base_mp4),
        "-f", "concat", "-safe", "0", "-i", str(concat_file),
        "-filter_complex", f"[1:v]fps={fps},format=rgba[sub];[0:v][sub]overlay=0:0:shortest=1[out]",
        "-map", "[out]",
        "-map", "0:a?",
        "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p",
        "-c:a", "copy",
        str(out_mp4),
    ]
    subprocess.run(cmd, check=True)
    concat_file.unlink(missing_ok=True)
    print(f"Composited Manim LaTeX subtitles onto: {out_mp4}")


def run_bilingual_preview(out_dir: Path) -> None:
    """Render two 1920x1080 bilingual subtitle mockups composited onto real scene frames."""
    out_dir.mkdir(parents=True, exist_ok=True)
    tpl = _make_bilingual_template()

    samples = [
        (
            "preview_s03_12_1080p.png",
            ROOT / "media" / "videos" / "s03_arctan_evolution" / "480p15" / "S03ArctanEvolution.mp4",
            96.0,
            r"最大 $\arctan$ 误差为 $0.0133$，换算到取整函数约为 $0.004$。",
            r"The maximum $\arctan$ error is $0.0133$, about $0.004$ for $\lfloor x \rfloor$ away from integers.",
        ),
        (
            "preview_s06_10_1080p.png",
            ROOT / "media" / "videos" / "s06_dlc_ode" / "480p15" / "S06DlcOde.mp4",
            91.5,
            r"回到 \texttt{Function.java}：\texttt{endFunc = true} 仅在普通模式下触发。",
            r"Back in \texttt{Function.java}: \texttt{endFunc = true} only runs in normal mode.",
        ),
    ]

    for fname, src_mp4, ts, zh_tex, en_tex in samples:
        bg_png = out_dir / f"_bg_{fname}"
        sub_png = out_dir / f"_sub_{fname}"
        final_png = out_dir / fname

        # Extract clean scene frame upscaled to 1920x1080 for exact layout proportion check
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
    parser.add_argument("targets", nargs="*", help="Optional scene IDs like s01 s02 (empty = all 9)")
    parser.add_argument("-q", "--quality", choices=["l", "m", "h", "k"], default="l")
    parser.add_argument("--mode", choices=["en", "bilingual"], default="en")
    parser.add_argument("--subtitles-json", type=Path, default=ROOT / "subtitles" / "en.json")
    parser.add_argument("--base-mp4", type=Path, default=None, help="Clean subtitle-free base MP4")
    parser.add_argument("-o", "--out", type=Path, default=None, help="Output composited MP4 with Manim LaTeX subtitles")
    parser.add_argument("--preview-bilingual", action="store_true", help="Render 2 full 1080p bilingual preview stills")
    args = parser.parse_args()

    if args.preview_bilingual:
        run_bilingual_preview(ROOT / "outputs" / "bilingual_preview")
        return

    if not args.base_mp4 or not args.out:
        parser.error("--base-mp4 and -o/--out are required unless --preview-bilingual is set.")

    width, height, fps = RES_MAP[args.quality]
    qdir = QUALITY_DIRS[args.quality]
    selected = [m for m in SCENE_META if not args.targets or m[0] in args.targets]

    sub_data = json.loads(args.subtitles_json.read_text(encoding="utf-8"))
    cues_by_id: dict[str, dict] = {}
    for _, items_list in sub_data.items():
        if isinstance(items_list, list):
            for item in items_list:
                cues_by_id[item["id"]] = item

    raw_timeline: list[tuple[str, float, float, float | None]] = []
    offset = 0.0
    for sid, stem, cls_name in selected:
        mp4 = ROOT / "media" / "videos" / stem / qdir / f"{cls_name}.mp4"
        cue_file = ROOT / "build" / "cues" / f"{stem}.json"
        if not mp4.exists() or not cue_file.exists():
            raise FileNotFoundError(f"Missing {mp4} or {cue_file}")
        for c in json.loads(cue_file.read_text(encoding="utf-8")):
            raw_timeline.append((
                c["id"],
                offset + float(c["start"]),
                offset + float(c["end"]),
                float(c["speech_duration"]) if "speech_duration" in c else None,
            ))
        offset += probe_duration(mp4)

    items, expanded_tl = expand_items_and_timeline(cues_by_id, raw_timeline, args.mode)
    png_dir = ROOT / "build" / f"subtitle_pngs_{args.mode}_{width}x{height}"
    png_map = render_items_pngs(items, png_dir, width, height, mode=args.mode)
    composite_subtitles(args.base_mp4, expanded_tl, offset, png_map, args.out, fps)


if __name__ == "__main__":
    main()
