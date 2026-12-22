"""Timing tests run offline with synthetic recordings and the project's cue book."""

from hashlib import sha256
import json
import shutil
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import av
import numpy as np
from PIL import Image

from scripts import tts_gemini
from scripts.build_srt import caption_pages, tex_to_unicode
from scripts.mix_audio import SR, _master_filter
from scripts.render_subtitles import composite_subtitles, expand_items_and_timeline
from shared.project import ROOT_DIR, list_projects, load_project
from shared.word_marks import verified_timing


class TimingTests(unittest.TestCase):
    @unittest.skipUnless(shutil.which("ffmpeg"), "Requires FFmpeg")
    def test_master_keeps_the_last_partial_loudness_block(self):
        # 221 frames at 60 fps have the same sub-second remainder as this edit.
        samples = 221 * SR // 60
        signal = (0.1*np.sin(np.arange(samples)*2*np.pi*440/SR)).astype("<f4")
        result = subprocess.check_output([
            "ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1",
            "-i", "-", "-af", _master_filter(samples), "-f", "f32le", "-",
        ], input=signal.tobytes())
        self.assertEqual(len(result), samples*4)
        self.assertGreater(np.max(np.abs(np.frombuffer(result, dtype="<f4")[-800:])), 0.01)

        # A raw audio stream does not expose a timestamp gap. Check the actual
        # compressed packet timeline too, including the final partial second.
        with TemporaryDirectory() as tmp:
            master = Path(tmp) / "test.m4a"
            subprocess.run([
                "ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1",
                "-i", "-", "-af", _master_filter(samples), "-c:a", "aac", "-movie_timescale",
                str(SR), str(master),
            ], input=signal.tobytes(), check=True)
            with av.open(str(master)) as media:
                stream = media.streams.audio[0]
                self.assertEqual(stream.duration*stream.time_base*SR, samples)
                pts = [p.pts for p in media.demux(stream) if p.pts is not None]
                self.assertTrue(all(b-a == 1024 for a, b in zip(pts, pts[1:])))

    def test_recording_specific_marks(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "voice.wav"
            path.write_bytes(b"first")
            marks = {"sha256": sha256(b"first").hexdigest(), "words": {"five": 2.1}, "breaks": [3.2]}
            cue = {"timing": marks}
            self.assertEqual(verified_timing(cue, path), marks)
            path.write_bytes(b"other")
            self.assertEqual(verified_timing(cue, path), {})

    def test_skip_short_gaps_before_a_consonant(self):
        samples = np.full(2000, 0.25)
        samples[910:970] = 0  # Quiet for 60 ms, then a final consonant.
        samples[1130:1430] = 0
        self.assertAlmostEqual(tts_gemini.quiet_boundary(samples, 1000, .91, .97), 1.28)
        samples[1130:1430] = .25
        with self.assertRaisesRegex(RuntimeError, "No safe pause"):
            tts_gemini.quiet_boundary(samples, 1000, .91, .97)

    def test_both_texts_affect_pair_cache(self):
        def key(a, b):
            return tts_gemini.cache_key("model", "voice", "style", f"{a} <long pause> {b}", True)
        self.assertNotEqual(key("a", "b"), key("new", "b"))
        self.assertNotEqual(key("a", "b"), key("a", "new"))

    def test_dry_run_counts_unpaired_tail_offline(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            book = root / "cues.json"
            book.write_text(json.dumps({"scene": [{"id": k, "text": k} for k in "abc"]}))
            out = root / "takes"
            argv = ["tts_gemini", "--all", "--batch-pairs", "--dry-run",
                    "--subtitles", str(book), "--out-dir", str(out)]
            with patch.object(tts_gemini, "load_api_key", side_effect=AssertionError), \
                    patch("sys.argv", argv), patch("builtins.print") as log:
                tts_gemini.main()
            self.assertIn("Planned synthesis requests: 2 ", str(log.call_args_list))
            self.assertFalse(out.exists())

    def test_accepted_mixed_voice_cache_stays_offline(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            book = root / "cues.json"
            cues = [{"id": "a", "text": "First."}, {"id": "b", "text": "Second."}]
            book.write_text(json.dumps({"sample": cues}))
            out = root / "charon"
            out.mkdir()
            manifest = {}
            for cue, model in zip(cues, ("gemini-3.8-flash-tts", "gemini-3.8-flash-lite-tts")):
                cid = cue["id"]
                entry = {"key": tts_gemini.cache_key(model, "Charon", tts_gemini.DEFAULT_STYLE,
                                                     cue["text"], True)}
                if cid == "b":
                    entry["model"] = model
                manifest[cid] = entry
                (out / f"{cid}.wav").write_bytes(b"existing")
            (out / "_manifest.json").write_text(json.dumps(manifest))
            argv = ["tts_gemini", "--all", "--subtitles", str(book), "--out-dir", str(out)]
            with patch.object(tts_gemini, "load_api_key", side_effect=AssertionError), \
                    patch("sys.argv", argv):
                tts_gemini.main()

    def test_pages_follow_speech_not_the_tail_pause(self):
        cue = {
            "id": "example",
            "segments": [
                {"tex": "A", "zh": "甲", "start_ratio": 0, "end_ratio": .6},
                {"tex": "B", "zh": "乙", "start_ratio": .6, "end_ratio": 1},
            ],
        }
        pages = caption_pages(cue, 20, 31, 10)
        self.assertEqual([p[2:] for p in pages], [(20, 26), (26, 31)])
        for mode in ("en", "bilingual"):
            _, cuts = expand_items_and_timeline({"example": cue}, [("example", 20, 31, 10)], mode)
            self.assertEqual(cuts, [("example_p1", 20, 26), ("example_p2", 26, 31)])

    @unittest.skipUnless(shutil.which("ffmpeg"), "Requires FFmpeg")
    def test_60_fps_overlay_does_not_snap_to_25_fps(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            base = root / "base.mp4"
            subprocess.run([
                "ffmpeg", "-v", "error", "-f", "lavfi", "-i", "color=black:s=160x90:r=60:d=2",
                "-f", "lavfi", "-i", "sine=d=2:r=48000", "-c:v", "libx264", "-c:a", "aac", str(base),
            ], check=True)
            pngs = {}
            for name, color in [("_blank", "black"), ("a", "white"), ("b", "gray")]:
                pngs[name] = root / (name + ".png")
                Image.new("RGBA", (160, 90), color).save(pngs[name])
            # The second page lasts three frames. The last crosses the
            # one-second splice and extends to the very last frame.
            events = [("a", 2 / 60, 19 / 60), ("b", 19 / 60, 22 / 60), ("a", 41 / 60, 2)]

            def audio_packets(path):
                with av.open(str(path)) as clip:
                    return [bytes(p) for p in clip.demux(audio=0) if p.size]

            master_audio = audio_packets(base)
            for seconds in (0, 1):
                with self.subTest(chunk_seconds=seconds), patch("scripts.render_subtitles.ROOT", root):
                    result = root / f"test_{seconds}.mp4"
                    composite_subtitles(base, events, 2, pngs, result, 60, chunk_seconds=seconds)
                    self.assertEqual(master_audio, audio_packets(result))
                    with av.open(str(result)) as clip:
                        values = []
                        for i, frame in enumerate(clip.decode(video=0)):
                            self.assertEqual(frame.pts * frame.time_base * 60, i)
                            gray = frame.to_ndarray(format="gray").mean()
                            values.append("a" if gray > 190 else "b" if gray > 60 else ".")
                    self.assertEqual("".join(values), ".." + "a" * 17 + "b" * 3 + "." * 19 + "a" * 79)
                    if seconds:
                        # An audio-only retake must not re-encode the picture.
                        cache = root / "build" / "subtitle_parts" / result.stem
                        pieces = {p.name: p.stat().st_mtime_ns for p in cache.glob("*.mp4")}
                        self.assertEqual(len(pieces), 2)
                        remix = root / "remix.mp4"
                        subprocess.run([
                            "ffmpeg", "-v", "error", "-i", str(base), "-c:v", "copy",
                            "-af", "volume=0.5", "-c:a", "aac", str(remix),
                        ], check=True)
                        composite_subtitles(remix, events, 2, pngs, result, 60, chunk_seconds=seconds)
                        self.assertEqual(pieces, {p.name: p.stat().st_mtime_ns for p in cache.glob("*.mp4")})
                        self.assertNotEqual(audio_packets(remix), master_audio)
                        self.assertEqual(audio_packets(result), audio_packets(remix))

    def test_project_registry(self):
        slugs = list_projects()
        self.assertIn("floor", slugs)
        proj = load_project("floor")
        self.assertEqual(proj.slug, "floor")
        self.assertEqual(len(proj.scenes), 9)
        self.assertTrue(proj.subtitles_path.is_file())
        self.assertTrue(proj.tracks_path.is_file())
        self.assertTrue(proj.crops_dir.is_dir())
        self.assertEqual(proj.build_dir, ROOT_DIR / "build" / "floor")
        self.assertEqual(proj.media_dir, ROOT_DIR / "media" / "floor")
        self.assertEqual(proj.outputs_dir, ROOT_DIR / "outputs" / "floor")
        self.assertEqual([s.id for s in proj.select_scenes(["s04", "s01"])], ["s01", "s04"])
        with self.assertRaises(ValueError):
            proj.select_scenes(["s99"])

    def test_tex_to_unicode(self):
        self.assertEqual(tex_to_unicode(r"$\lfloor x \rfloor$"), "⌊x⌋")
        self.assertEqual(tex_to_unicode(r"$\frac{1}{2}$ and $\varepsilon \le 10^{-5}$"), "1/2 and ε ≤ 10⁻⁵")
        self.assertEqual(tex_to_unicode(r"$\sqrt{34}$ and $\pi x$"), "√(34) and πx")

    def test_caption_books_and_manifests(self):
        slugs = list_projects()
        self.assertTrue(slugs)
        for slug in slugs:
            proj = load_project(slug)
            for spec in proj.scenes:
                with self.subTest(video=slug, scene=spec.id):
                    self.assertTrue(proj.scene_file(spec).is_file())
            entries = tts_gemini.load_all_cues(proj.subtitles_path)
            self.assertEqual(len(entries), len({c["id"] for c in entries}))
            for c in entries:
                with self.subTest(video=slug, cue=c["id"]):
                    segments = c.get("segments") or [c]
                    self.assertEqual(" ".join(s.get("text") or s["tex"] for s in segments), c["text"])
                    self.assertTrue(all(s["zh"] and s["tex"] for s in segments))
                    for left, right in zip(segments, segments[1:]):
                        self.assertEqual(left["end_ratio"], right["start_ratio"])
                    caption_pages(c, 0, 10, 9)


if __name__ == "__main__":
    unittest.main()
