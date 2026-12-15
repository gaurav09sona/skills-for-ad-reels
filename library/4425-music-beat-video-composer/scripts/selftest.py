from __future__ import annotations

import copy
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

from analyze_music import preprocess_audio
from common import _configure_windows_numba_environment, ffprobe_duration, json_dump, sha256_file, which
from library_catalog import export_catalog
from library_index import load_clips, scan_library
from renderer import render
from timeline_compiler import TimelineValidationError, assert_compiled_timeline, compile_director_timeline

HERE = Path(__file__).resolve().parent


def ffmpeg(args: list[str]) -> None:
    exe = which("ffmpeg")
    if not exe:
        raise RuntimeError("ffmpeg not found")
    cp = subprocess.run([exe, "-hide_banner", "-loglevel", "error", "-nostdin", "-y", *args])
    if cp.returncode != 0:
        raise RuntimeError("ffmpeg self-test command failed")


def expect_validation_error(fn, contains: str) -> None:
    try:
        fn()
    except TimelineValidationError as exc:
        if contains not in str(exc):
            raise RuntimeError(f"Unexpected validation error: {exc}") from exc
    else:
        raise RuntimeError(f"Expected validation failure containing: {contains}")


def main() -> int:
    with tempfile.TemporaryDirectory(prefix="mvc_director_selftest_") as td:
        root = Path(td)

        old_disable = os.environ.pop("NUMBA_DISABLE_JIT", None)
        old_cache = os.environ.pop("NUMBA_CACHE_DIR", None)
        try:
            numba_runtime_parent = root / "numba runtime parent"
            _configure_windows_numba_environment(numba_runtime_parent, {})
            if os.name == "nt" and os.environ.get("NUMBA_DISABLE_JIT") != "1":
                raise RuntimeError("Windows Numba deadlock guard did not set NUMBA_DISABLE_JIT=1")
            expected_numba_cache = numba_runtime_parent / "numba-cache"
            if Path(os.environ.get("NUMBA_CACHE_DIR", "")) != expected_numba_cache or not expected_numba_cache.is_dir():
                raise RuntimeError("Numba cache directory was not prepared")
        finally:
            if old_disable is None:
                os.environ.pop("NUMBA_DISABLE_JIT", None)
            else:
                os.environ["NUMBA_DISABLE_JIT"] = old_disable
            if old_cache is None:
                os.environ.pop("NUMBA_CACHE_DIR", None)
            else:
                os.environ["NUMBA_CACHE_DIR"] = old_cache

        library = root / "素材库 test"
        library.mkdir()
        regular_specs = [
            ("漫威 钢铁侠 开场 1.00.mp4", "red"),
            ("漫威 雷神 重拍 02.mp4", "blue"),
            ("漫威 黑豹 收尾 03.mp4", "green"),
        ]
        for name, color in regular_specs:
            ffmpeg(["-f", "lavfi", "-i", f"color=c={color}:s=320x240:d=1", "-an", "-c:v", "libx264", "-pix_fmt", "yuv420p", str(library / name)])

        blackbar_name = "漫威 中置宽屏 黑边素材.mp4"
        ffmpeg([
            "-f", "lavfi", "-i", "color=c=yellow:s=320x120:d=1",
            "-vf", "pad=320:240:0:60:black",
            "-an", "-c:v", "libx264", "-pix_fmt", "yuv420p", str(library / blackbar_name),
        ])
        malformed_name = "漫威 异常柱状黑边.mp4"
        ffmpeg([
            "-f", "lavfi", "-i", "color=c=purple:s=80x240:d=1",
            "-vf", "pad=320:240:120:0:black",
            "-an", "-c:v", "libx264", "-pix_fmt", "yuv420p", str(library / malformed_name),
        ])

        source_music = root / "开头有静音 music.wav"
        ffmpeg([
            "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo:d=1",
            "-f", "lavfi", "-i", "sine=frequency=440:sample_rate=44100:duration=3",
            "-filter_complex", "[1:a]aformat=channel_layouts=stereo[t];[0:a][t]concat=n=2:v=0:a=1[a]",
            "-map", "[a]", "-c:a", "pcm_s16le", str(source_music),
        ])
        processed_music = root / "music.processed.wav"
        prep = preprocess_audio(source_music, processed_music)
        trimmed = float(prep["trimmed_leading_silence_seconds"])
        if not (0.85 <= trimmed <= 1.05):
            raise RuntimeError(f"Leading-silence trim failed: {trimmed}")

        db = root / "library.sqlite3"
        stats = scan_library(library, db, workers=2)
        if stats.get("centered_widescreen_only") != 1 or stats.get("blacklisted_malformed_frame_layout") != 1:
            raise RuntimeError(f"Presentation classification failed: {stats}")
        clips = load_clips(db)
        by_name = {str(clip["filename"]): clip for clip in clips}
        regular = [by_name[name] for name, _ in regular_specs]
        blackbar = by_name[blackbar_name]
        malformed = by_name[malformed_name]

        catalog_path = root / "material_catalog.json"
        catalog = export_catalog(db, catalog_path)
        if catalog["clip_count"] != len(clips) or not all(item["duration"] > 0 for item in catalog["clips"]):
            raise RuntimeError("Material catalog did not export indexed physical durations")

        profile = {
            "schema_version": 4,
            "source_audio": str(source_music),
            "audio": str(processed_music),
            "audio_hash": sha256_file(processed_music),
            "duration": 3.0,
            "preprocessing": prep,
            "bpm": 120.0,
            "beats": [0.5, 1.0, 1.5, 2.0, 2.5],
            "downbeats": [0.5, 2.5],
            "beat_positions": [1, 2, 3, 4, 1],
            "sections": [{"start": 0.0, "end": 1.5, "label": "verse"}, {"start": 1.5, "end": 3.0, "label": "chorus"}],
            "energy_curve": [{"time": 0.25, "value": 0.2}, {"time": 2.75, "value": 0.9}],
        }
        profile_path = root / "music_profile.json"
        json_dump(profile_path, profile)

        render_config = {
            "aspect_ratio": "16:9",
            "resolution": [320, 180],
            "fps": 24,
            "presentation_mode": "fullscreen",
            "speed_min": 0.75,
            "speed_max": 1.25,
        }
        shots = []
        cursor = 0.0
        for clip in regular:
            duration = float(clip["duration"])
            shots.append({
                "clip_id": int(clip["id"]),
                "timeline_start": round(cursor, 6),
                "timeline_end": round(cursor + 1.0, 6),
                "source": {"mode": "whole_clip"},
                "director_note": "由测试中的大模型导演明确选择",
            })
            if not (0.75 <= duration <= 1.25):
                raise RuntimeError(f"Unexpected indexed fixture duration: {duration}")
            cursor += 1.0
        director = {
            "kind": "mbvc.director_timeline",
            "schema_version": 1,
            "music_hash": profile["audio_hash"],
            "output": {"name": "导演模式 自测"},
            "render": render_config,
            "variants": [{"variant_index": 1, "name": "导演模式 自测", "duration": 3.0, "shots": shots}],
        }
        director_path = root / "director_timeline.json"
        compiled_path = root / "compiled_timeline.json"
        output_dir = root / "output"
        json_dump(director_path, director)
        compiled = compile_director_timeline(
            director_path,
            profile_path,
            db,
            compiled_path,
            output_dir,
            whole_clip_only=True,
        )
        if compiled["kind"] != "mbvc.compiled_timeline" or len(compiled["variants"][0]["clips"]) != 3:
            raise RuntimeError("Director timeline did not compile")
        if compiled["variants"][0]["name"] != "导演模式 自测" or Path(compiled["variants"][0]["output_path"]).name != "导演模式_自测_001.mp4":
            raise RuntimeError("Director display name was not preserved separately from its safe filename")
        if any(clip["source_mode"] != "whole_clip" for clip in compiled["variants"][0]["clips"]):
            raise RuntimeError("Whole-clip director decisions were not preserved")

        outputs = render(compiled_path, whole_clip_only=True)
        duration = ffprobe_duration(outputs[0])
        if not (2.9 <= duration <= 3.1):
            raise RuntimeError(f"Unexpected render duration: {duration}")

        def compile_case(mutator, *, allow_repeat: bool = False) -> None:
            case = copy.deepcopy(director)
            mutator(case)
            case_path = root / "invalid_director.json"
            json_dump(case_path, case)
            compile_director_timeline(case_path, profile_path, db, root / "invalid_compiled.json", output_dir, allow_repeat_clips=allow_repeat)

        expect_validation_error(lambda: compile_case(lambda value: value["variants"][0]["shots"][0].update({"clip_id": 999999})), "unknown clip_id")
        expect_validation_error(lambda: compile_case(lambda value: value["variants"][0]["shots"][1].update({"timeline_start": 1.2})), "timeline gap")
        expect_validation_error(lambda: compile_case(lambda value: value["variants"][0]["shots"][0].update({"source": {"mode": "range", "start": 0.0, "end": 9.0}})), "exceeds indexed clip duration")
        expect_validation_error(lambda: compile_case(lambda value: value["variants"][0]["shots"][1].update({"clip_id": int(regular[0]["id"])})), "repeats clip_id")
        expect_validation_error(lambda: compile_case(lambda value: value["variants"][0]["shots"][0].update({"clip_id": int(blackbar["id"])})), "not eligible for fullscreen")
        expect_validation_error(lambda: compile_case(lambda value: value["variants"][0]["shots"][0].update({"clip_id": int(malformed["id"])})), "blacklisted")

        ranged = copy.deepcopy(director)
        ranged["variants"][0]["shots"][0]["source"] = {"mode": "range", "start": 0.1, "end": 0.9}
        ranged["variants"][0]["shots"][0]["timeline_end"] = 0.8
        ranged["variants"][0]["shots"][1]["timeline_start"] = 0.8
        ranged_path = root / "ranged_director.json"
        json_dump(ranged_path, ranged)
        ranged_compiled = compile_director_timeline(ranged_path, profile_path, db, root / "ranged_compiled.json", output_dir)
        if ranged_compiled["variants"][0]["clips"][0]["source_mode"] != "range":
            raise RuntimeError("Explicit director source range was not preserved")
        expect_validation_error(
            lambda: compile_director_timeline(
                ranged_path,
                profile_path,
                db,
                root / "whole_only_invalid.json",
                output_dir,
                whole_clip_only=True,
            ),
            "requires whole_clip",
        )
        expect_validation_error(
            lambda: assert_compiled_timeline(ranged_compiled, whole_clip_only=True),
            "does not satisfy the required whole_clip",
        )

        centered = copy.deepcopy(director)
        centered["render"] = {
            "aspect_ratio": "9:16",
            "resolution": [180, 320],
            "fps": 24,
            "presentation_mode": "centered_widescreen",
            "background_style": "black",
            "content_aspect_ratio": "16:9",
            "speed_min": 0.75,
            "speed_max": 1.25,
        }
        centered["variants"][0]["shots"][0]["clip_id"] = int(blackbar["id"])
        centered_path = root / "centered_director.json"
        json_dump(centered_path, centered)
        centered_compiled = compile_director_timeline(centered_path, profile_path, db, root / "centered_compiled.json", output_dir)
        if not isinstance(centered_compiled["variants"][0]["clips"][0].get("source_crop"), dict):
            raise RuntimeError("Centered-widescreen compiler did not inject indexed source_crop")

        repeated = copy.deepcopy(director)
        repeated["variants"][0]["shots"][1]["clip_id"] = int(regular[0]["id"])
        repeated_path = root / "repeated_director.json"
        repeated_compiled_path = root / "repeated_compiled.json"
        json_dump(repeated_path, repeated)
        repeated_compiled = compile_director_timeline(repeated_path, profile_path, db, repeated_compiled_path, output_dir, allow_repeat_clips=True)
        if not repeated_compiled["variants"][0]["repeat_clips_user_approved"]:
            raise RuntimeError("Repeat consent was not recorded")
        expect_validation_error(lambda: assert_compiled_timeline(repeated_compiled), "render was not given --allow-repeat-clips")
        assert_compiled_timeline(repeated_compiled, allow_repeat_clips=True)

        tampered = copy.deepcopy(compiled)
        tampered["variants"][0]["clips"][0]["path"] = str(root / "invented.mp4")
        expect_validation_error(lambda: assert_compiled_timeline(tampered), "does not match the current library index")
        tampered_whole = copy.deepcopy(compiled)
        tampered_whole["variants"][0]["clips"][0]["source_take_duration"] = 0.5
        tampered_whole["variants"][0]["clips"][0]["speed"] = 0.5
        expect_validation_error(lambda: assert_compiled_timeline(tampered_whole), "complete indexed source clip")
        legacy = {"schema_version": 2, "music": str(processed_music), "job": {}, "variants": []}
        expect_validation_error(lambda: assert_compiled_timeline(legacy), "renderer accepts only compiler output")

        generated = output_dir / "old-output.mp4"
        generated.touch()
        rescan = scan_library(library, db, workers=2)
        if rescan["total"] != stats["total"]:
            raise RuntimeError("Generated output was unexpectedly re-indexed")

        for removed in ("plan", "generate"):
            cp = subprocess.run([sys.executable, str(HERE / "mvc.py"), removed], capture_output=True, text=True)
            if cp.returncode != 2 or "removed" not in cp.stderr.lower():
                raise RuntimeError(f"Legacy command {removed} did not fail with migration guidance")

        print(json.dumps({
            "ok": True,
            "indexed_clips": stats["total"],
            "catalog_physical_durations": True,
            "director_authored_shots": len(shots),
            "compiled_schema_enforced": True,
            "whole_clip_and_range_supported": True,
            "repeat_consent_double_checked": True,
            "presentation_and_blacklist_checked": True,
            "tampered_compiled_timeline_rejected": True,
            "legacy_plan_and_generate_removed": True,
            "render_duration": duration,
            "leading_silence_trimmed_seconds": trimmed,
            "unicode_path_tested": True,
        }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
