#!/usr/bin/env python3
"""Build a frame-accurate standalone .srt subtitle file from rendered scene cue logs."""

from __future__ import annotations

import argparse
import json
import re
import subprocess
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CUES_DIR = ROOT / "build" / "cues"

SCENE_META = [
    ("s01", "s01_intro", "S01Intro"),
    ("s02", "s02_trivial_finnley", "S02TrivialAndFinnley"),
    ("s03", "s03_arctan_evolution", "S03ArctanEvolution"),
    ("s04", "s04_breakpoints_cot", "S04BreakpointsCot"),
    ("s05", "s05_plot_twist", "S05PlotTwist"),
    ("s06", "s06_dlc_ode", "S06DlcOde"),
    ("s07", "s07_dlc_fixed_points", "S07DlcFixedPoints"),
    ("s08", "s08_dlc_rademacher", "S08DlcRademacher"),
    ("s09", "s09_outro_summary", "S09OutroSummary"),
]

QUALITY_DIRS = {"l": "480p15", "m": "720p30", "h": "1080p60", "k": "2160p60"}
FRAME_RATES = {"l": 15, "m": 30, "h": 60, "k": 60}


def fmt_srt_time(seconds: float) -> str:
    ms_total = max(0, int(round(seconds * 1000)))
    h, rem = divmod(ms_total, 3_600_000)
    m, rem = divmod(rem, 60_000)
    s, ms = divmod(rem, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def probe_duration(mp4: Path) -> float:
    """Measure Manim's constant-rate scenes by frame count.

    A chapter may end a few stream ticks early after concatenating animation
    fragments. Use the same frame grid as the final MP4 for every offset.
    """
    info = json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-select_streams", "v:0",
        "-show_entries", "stream=r_frame_rate,nb_frames:format=duration",
        "-of", "json", str(mp4),
    ], text=True))
    video = info["streams"][0]
    if "nb_frames" in video and video.get("r_frame_rate") not in (None, "0/0"):
        return float(int(video["nb_frames"]) / Fraction(video["r_frame_rate"]))
    return float(info["format"]["duration"])


def wrap_caption(text: str, max_chars: int = 58) -> str:
    """Wrap long English subtitle lines cleanly into at most 2 balanced lines."""
    if len(text) <= max_chars:
        return text
    words = text.split(" ")
    if len(words) < 2:
        return text
    mid = len(text) // 2
    best_i = 1
    best_dist = 10**9
    cur = 0
    for i, w in enumerate(words[:-1], start=1):
        cur += len(w) + (1 if i > 1 else 0)
        if abs(cur - mid) < best_dist:
            best_dist = abs(cur - mid)
            best_i = i
    return " ".join(words[:best_i]) + "\n" + " ".join(words[best_i:])


_SUP_MAP = str.maketrans("0123456789+-k", "⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻ᵏ")
_SUB_MAP = str.maketrans("0123456789+-k", "₀₁₂₃₄₅₆₇₈₉₊₋ₖ")


def _replace_balanced_macro(s: str, macro: str, n_args: int, fn) -> str:
    """Replace LaTeX macros with balanced-brace arguments (e.g. \\frac{a}{b}, \\sqrt{a})."""
    token = "\\" + macro
    out: list[str] = []
    i = 0
    n = len(s)
    while i < n:
        pos = s.find(token, i)
        if pos == -1:
            out.append(s[i:])
            break
        # Ensure whole macro name (not prefix of longer command)
        after = pos + len(token)
        if after < n and s[after].isalpha():
            out.append(s[i:after])
            i = after
            continue
        out.append(s[i:pos])
        j = after
        args: list[str] = []
        ok = True
        for _ in range(n_args):
            while j < n and s[j].isspace():
                j += 1
            if j >= n or s[j] != "{":
                ok = False
                break
            depth = 0
            start = j + 1
            while j < n:
                if s[j] == "{":
                    depth += 1
                elif s[j] == "}":
                    depth -= 1
                    if depth == 0:
                        args.append(s[start:j])
                        j += 1
                        break
                j += 1
            else:
                ok = False
                break
        if not ok:
            out.append(s[pos:after])
            i = after
        else:
            out.append(fn(*args))
            i = j
    return "".join(out)


def tex_to_unicode(s: str) -> str:
    """Convert inline LaTeX math in subtitles/en.json to crisp plain Unicode for SRT/YouTube CC."""
    # Strip math delimiters and spacing macros
    s = s.replace(r"\dots", "…")
    s = _replace_balanced_macro(s, "texttt", 1, lambda a: a)
    s = _replace_balanced_macro(s, "operatorname", 1, lambda a: a)
    s = s.replace("$", "")
    s = s.replace(r"\!", "").replace(r"\,", " ").replace(r"\;", " ").replace(r"\quad", " ")
    s = s.replace(r"\left(", "(").replace(r"\right)", ")")
    s = s.replace(r"\left|", "|").replace(r"\right|", "|")
    s = s.replace(r"\big(", "(").replace(r"\big)", ")")
    s = s.replace("{,}", ",")

    # Convert fractions & roots (repeat to handle nested macros)
    def _fmt_frac(num: str, den: str) -> str:
        num = num.strip()
        den = den.strip()
        if num == "1" and den == "2":
            return "1/2"
        if num == r"\pi" and den == "2":
            return "π/2"
        if num == r"\pi" and den == "4":
            return "π/4"
        if num == "1" and den == r"2\pi":
            return "1/(2π)"
        if num == "M" and den == "2":
            return "(M/2) "
        n_wrap = f"({num})" if any(op in num for op in (" + ", " - ")) else num
        # Only wrap denominator if it has top-level +/- or space outside parens
        depth = 0
        has_top_op = False
        for ch in den:
            if ch in "([":
                depth += 1
            elif ch in ")]":
                depth = max(0, depth - 1)
            elif depth == 0 and ch in "+-":
                has_top_op = True
        d_wrap = f"({den})" if has_top_op else den
        return f"{n_wrap}/{d_wrap}"

    for _ in range(4):
        prev = s
        s = _replace_balanced_macro(s, "tfrac", 2, _fmt_frac)
        s = _replace_balanced_macro(s, "frac", 2, _fmt_frac)
        s = _replace_balanced_macro(s, "dfrac", 2, _fmt_frac)
        s = _replace_balanced_macro(s, "sqrt", 1, lambda a: f"√({a.strip()})")
        if s == prev:
            break

    # Math symbols & functions (order matters: ^\circ before \circ!)
    replacements = [
        (r"^\circ", "°"),
        (r"\lfloor", "⌊"),
        (r"\rfloor", "⌋"),
        (r"\Delta ", "Δ"),
        (r"\Delta", "Δ"),
        (r"\varepsilon", "ε"),
        (r"\pi ", "π"),
        (r"\pi", "π"),
        (r"\theta", "θ"),
        (r"\delta", "δ"),
        (r"\phi", "φ"),
        (r"\psi", "ψ"),
        (r"\infty", "∞"),
        (r"\approx", "≈"),
        (r"\pm", "±"),
        (r"\le", "≤"),
        (r"\ge", "≥"),
        (r"\ne", "≠"),
        (r"\circ", "∘"),
        (r"\arcsin", "arcsin"),
        (r"\arctan", "arctan"),
        (r"\tanh", "tanh"),
        (r"\sin", "sin"),
        (r"\cos", "cos"),
        (r"\tan", "tan"),
        (r"\cot", "cot"),
        (r"\exp", "exp"),
        (r"\bmod", "mod"),
        (r"^{∘ M}", "^(∘M)"),
        (r"^{∘M}", "^(∘M)"),
        (r"^{Msin(πx)}", "^(M sin(πx))"),
        (r"^{-Mx}", "^(-Mx)"),
        (r"_M", "_M"),
    ]
    for pat, rep in replacements:
        s = s.replace(pat, rep)

    # Clean simple numeric/k superscripts & subscripts into crisp Unicode
    s = re.sub(r"\^\{([0-9+\-k]+)\}", lambda m: m.group(1).translate(_SUP_MAP), s)
    s = re.sub(r"\^([0-9k])", lambda m: m.group(1).translate(_SUP_MAP), s)
    s = re.sub(r"_\{([0-9+\-k]+)\}", lambda m: m.group(1).translate(_SUB_MAP), s)
    s = re.sub(r"_([0-9k])", lambda m: m.group(1).translate(_SUB_MAP), s)
    # Any remaining braced exponent e.g. e^{...} -> e^(...)
    s = re.sub(r"\^\{([^}]+)\}", r"^(\1)", s)
    s = re.sub(r"_\{([^}]+)\}", r"_\1", s)

    # Clean tight floor/function spacing: "⌊ x ⌋" -> "⌊x⌋", keep floor spans unbroken
    s = re.sub(r"⌊\s+", "⌊", s)
    s = re.sub(r"\s+⌋", "⌋", s)
    s = re.sub(r"⌊([^⌋]+)⌋", lambda m: "⌊" + m.group(1).replace(" ", "\u00a0") + "⌋", s)
    # Restore a normal space after π when followed by English prose (e.g. "by π for")
    s = re.sub(r"π([a-z]{2,})", r"π \1", s)
    s = re.sub(r" {2,}", " ", s)
    return s.strip()


def caption_pages(
    entry: dict, start: float, end: float, speech_duration: float | None,
) -> list[tuple[str, dict, float, float]]:
    """One set of absolute cut points for plain captions and both burnt-in tracks.

    Ratios refer to the untrimmed recording. A delayed first caption or the
    extra pause at the end of a beat must not displace the intermediate cuts.
    """
    cid = entry["id"]
    pages = entry.get("segments")
    if not pages:
        return [(cid, entry, start, end)]
    span = end - start
    if speech_duration and speech_duration > 0.2:
        span = min(span, speech_duration)
    weights = [float(p.get("weight", max(1, len(p.get("tex") or p.get("text", ""))))) for p in pages]
    total = sum(weights) or 1.0
    cuts = [start]
    for i in range(1, len(pages)):
        ratio = pages[i].get("start_ratio", pages[i-1].get("end_ratio", sum(weights[:i]) / total))
        cuts.append(start + float(ratio) * span)
    cuts.append(end)
    if any(left >= right for left, right in zip(cuts, cuts[1:])):
        raise ValueError(f"Invalid caption order for {cid}")
    return [(f"{cid}_p{i+1}", page, cuts[i], cuts[i+1]) for i, page in enumerate(pages)]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("targets", nargs="*", help="Scene IDs like s01 s02 (empty = all)")
    parser.add_argument("-q", "--quality", choices=["l", "m", "h", "k"], default="l")
    parser.add_argument("-o", "--out", type=Path, required=True, help="Output .srt path")
    parser.add_argument("--lang", choices=["en", "zh"], default="en", help="Subtitle language (default: en)")
    parser.add_argument("--unicode", action="store_true", help="Render LaTeX math as crisp Unicode (always used for --lang zh)")
    parser.add_argument("--subtitles-json", type=Path, default=ROOT / "subtitles" / "en.json")
    parser.add_argument("--mux-mp4", type=Path, default=None, help="Optional: concat video and mux soft .srt into .mkv")
    args = parser.parse_args()

    selected = [m for m in SCENE_META if not args.targets or m[0] in args.targets]
    qdir = QUALITY_DIRS[args.quality]

    book = json.loads(args.subtitles_json.read_text(encoding="utf-8"))
    by_id = {cue["id"]: cue for chapter in book.values() for cue in chapter}
    offset = 0.0
    srt_entries = []
    mp4s = []
    idx = 1

    for sid, stem, cls_name in selected:
        mp4 = ROOT / "media" / "videos" / stem / qdir / f"{cls_name}.mp4"
        cue_file = CUES_DIR / f"{stem}.json"
        if not mp4.exists() or not cue_file.exists():
            raise FileNotFoundError(f"Missing {mp4} or {cue_file}")
        mp4s.append(mp4)
        cues = json.loads(cue_file.read_text(encoding="utf-8"))
        for c in cues:
            start = offset + float(c["start"])
            first = offset + float(c.get("subtitle_start", c["start"]))
            end = offset + float(c["end"])
            record = by_id.get(c["id"], c)
            pages = caption_pages(record, start, end, c.get("speech_duration"))
            plain_lines = [page.get("text") or page.get("tex", "") for _, page, _, _ in pages]
            # Preserve the rendered scene's exact wording for old logs or
            # newly edited cues without a full set of plain-text pages.
            if " ".join(plain_lines) != c["text"]:
                pages = [(c["id"], c, start, end)]
                plain_lines = [c["text"]]
            if args.lang == "zh":
                lines = [tex_to_unicode(page.get("zh", "")) for _, page, _, _ in pages]
            elif args.unicode:
                lines = [tex_to_unicode(page.get("tex") or page.get("text", "")) for _, page, _, _ in pages]
            else:
                lines = plain_lines
            for (_, _, t0, t1), line in zip(pages, lines):
                t0 = max(first, t0)
                if t0 >= t1:
                    raise ValueError(f"Subtitle starts too late for {c['id']}")
                formatted = line if args.lang == "zh" else wrap_caption(line)
                srt_entries.append(
                    f"{idx}\n{fmt_srt_time(t0)} --> {fmt_srt_time(t1)}\n{formatted}\n"
                )
                idx += 1
        offset += probe_duration(mp4)

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text("\n".join(srt_entries), encoding="utf-8")
    print(f"Wrote {idx - 1} subtitle cues to {args.out} (total duration={offset:.1f}s)")

    if args.mux_mp4 is not None:
        args.mux_mp4.parent.mkdir(parents=True, exist_ok=True)
        list_file = args.mux_mp4.with_suffix(".concat.txt")
        list_file.write_text("\n".join(f"file '{p.resolve()}'" for p in mp4s) + "\n", encoding="utf-8")
        subprocess.run(
            [
                "ffmpeg", "-y", "-v", "warning",
                "-f", "concat", "-safe", "0", "-i", str(list_file),
                "-c", "copy", "-video_track_timescale", str(FRAME_RATES[args.quality]),
                str(args.mux_mp4),
            ],
            check=True,
        )
        list_file.unlink(missing_ok=True)
        # Also create soft-subtitled .mkv so players auto-display independent SRT!
        mkv_path = args.mux_mp4.with_suffix(".mkv")
        subprocess.run(
            [
                "ffmpeg", "-y", "-v", "warning",
                "-i", str(args.mux_mp4),
                "-i", str(args.out),
                "-c:v", "copy",
                "-c:s", "srt",
                "-metadata:s:s:0", "language=eng",
                "-disposition:s:0", "default",
                str(mkv_path),
            ],
            check=True,
        )
        print(f"Created clean video {args.mux_mp4} + soft-subtitled {mkv_path}")


if __name__ == "__main__":
    main()
