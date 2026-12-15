from __future__ import annotations

import argparse
import json
import math
import re
from pathlib import Path
from typing import Any

from common import json_dump, json_load, sha256_file
from library_index import load_clips

DIRECTOR_KIND = "mbvc.director_timeline"
COMPILED_KIND = "mbvc.compiled_timeline"
SCHEMA_VERSION = 1
TIME_TOLERANCE = 1e-3
SAFE_COLOR_RE = re.compile(r"^(?:#[0-9a-fA-F]{6}|0x[0-9a-fA-F]{6}|[a-zA-Z]+)$")


class TimelineValidationError(ValueError):
    pass


def _fail(message: str) -> None:
    raise TimelineValidationError(message)


def _finite_number(value: Any, field: str) -> float:
    try:
        result = float(value)
    except (TypeError, ValueError):
        _fail(f"{field} must be a number")
    if not math.isfinite(result):
        _fail(f"{field} must be finite")
    return result


def _positive_int(value: Any, field: str) -> int:
    if isinstance(value, bool):
        _fail(f"{field} must be an integer")
    try:
        numeric = float(value)
    except (TypeError, ValueError):
        _fail(f"{field} must be an integer")
    if not math.isfinite(numeric) or not numeric.is_integer():
        _fail(f"{field} must be an integer")
    result = int(numeric)
    if result <= 0:
        _fail(f"{field} must be greater than zero")
    return result


def _output_label(value: Any, field: str) -> str:
    label = str(value or "").strip()
    if not label:
        _fail(f"{field} is required")
    if any(ord(char) < 32 for char in label):
        _fail(f"{field} contains control characters")
    return label[:120]


def _safe_output_name(label: str, field: str) -> str:
    safe = "".join(ch if ch.isalnum() or ch in "-_" else "_" for ch in label).strip("_")
    if not safe:
        _fail(f"{field} does not contain a usable filename")
    if safe.upper() in {"CON", "PRN", "AUX", "NUL", *(f"COM{i}" for i in range(1, 10)), *(f"LPT{i}" for i in range(1, 10))}:
        safe = f"_{safe}"
    return safe[:120]


def normalize_render_config(raw: Any) -> dict[str, Any]:
    if not isinstance(raw, dict):
        _fail("render must be an object")

    aspect_ratio = str(raw.get("aspect_ratio") or "").strip()
    if aspect_ratio not in {"9:16", "16:9"}:
        _fail("render.aspect_ratio must be 9:16 or 16:9")

    resolution = raw.get("resolution")
    if resolution is None:
        resolution = [1080, 1920] if aspect_ratio == "9:16" else [1920, 1080]
    if not isinstance(resolution, list) or len(resolution) != 2:
        _fail("render.resolution must be [width, height]")
    width = _positive_int(resolution[0], "render.resolution[0]")
    height = _positive_int(resolution[1], "render.resolution[1]")
    if aspect_ratio == "9:16" and width >= height:
        _fail("render.resolution must be portrait for aspect_ratio 9:16")
    if aspect_ratio == "16:9" and width <= height:
        _fail("render.resolution must be landscape for aspect_ratio 16:9")
    if width > 7680 or height > 7680:
        _fail("render.resolution must not exceed 7680 pixels on either axis")
    if width % 2 or height % 2:
        _fail("render.resolution width and height must be even for yuv420p output")
    expected_ratio = 9.0 / 16.0 if aspect_ratio == "9:16" else 16.0 / 9.0
    if abs((width / height) - expected_ratio) > 0.01:
        _fail(f"render.resolution does not match aspect_ratio {aspect_ratio}")

    presentation_mode = str(raw.get("presentation_mode") or "").strip()
    if presentation_mode not in {"fullscreen", "centered_widescreen"}:
        _fail("render.presentation_mode must be fullscreen or centered_widescreen")
    if aspect_ratio == "16:9" and presentation_mode != "fullscreen":
        _fail("16:9 output requires presentation_mode=fullscreen")

    config: dict[str, Any] = {
        "aspect_ratio": aspect_ratio,
        "resolution": [width, height],
        "fps": _positive_int(raw.get("fps", 30), "render.fps"),
        "presentation_mode": presentation_mode,
        "speed_min": _finite_number(raw.get("speed_min", 0.85), "render.speed_min"),
        "speed_max": _finite_number(raw.get("speed_max", 1.20), "render.speed_max"),
    }
    if config["fps"] > 120:
        _fail("render.fps must not exceed 120")
    if config["speed_min"] < 0.25 or config["speed_max"] < config["speed_min"] or config["speed_max"] > 4.0:
        _fail("render speed range must satisfy 0.25 <= speed_min <= speed_max <= 4.0")

    if presentation_mode == "centered_widescreen":
        if width >= height:
            _fail("centered_widescreen requires a portrait resolution")
        background_style = str(raw.get("background_style") or "").strip()
        if background_style not in {"black", "blur", "solid"}:
            _fail("centered_widescreen requires background_style black, blur, or solid")
        config["background_style"] = background_style
        content_aspect_ratio = str(raw.get("content_aspect_ratio") or "16:9")
        try:
            aspect_width, aspect_height = [float(part) for part in content_aspect_ratio.split(":", 1)]
        except (TypeError, ValueError):
            _fail("render.content_aspect_ratio must use width:height notation")
        if aspect_width <= aspect_height or aspect_height <= 0:
            _fail("render.content_aspect_ratio must be wider than 1:1")
        config["content_aspect_ratio"] = content_aspect_ratio
        config["background_blur_strength"] = min(max(_positive_int(raw.get("background_blur_strength", 24), "render.background_blur_strength"), 1), 80)
        if background_style == "solid":
            color = str(raw.get("background_color") or "").strip()
            if not SAFE_COLOR_RE.fullmatch(color):
                _fail("solid background requires a safe named color or six-digit RGB value")
            config["background_color"] = color
    return config


def _clip_map(library_db_path: str | Path) -> dict[int, dict[str, Any]]:
    clips = load_clips(library_db_path)
    result: dict[int, dict[str, Any]] = {}
    for clip in clips:
        clip_id = int(clip["id"])
        if clip_id in result:
            _fail(f"library contains duplicate clip id {clip_id}")
        result[clip_id] = clip
    if not result:
        _fail("library database contains no video clips")
    return result


def _resolve_source(shot: dict[str, Any], clip: dict[str, Any], field: str) -> tuple[float, float, str]:
    source = shot.get("source")
    if not isinstance(source, dict):
        _fail(f"{field}.source must be an object")
    mode = str(source.get("mode") or "").strip()
    duration = float(clip["duration"])
    if duration <= 0:
        _fail(f"{field} references clip {clip['id']} with invalid indexed duration")

    if mode == "whole_clip":
        extra = set(source) - {"mode"}
        if extra:
            _fail(f"{field}.source whole_clip accepts only the mode field")
        return 0.0, duration, mode
    if mode != "range":
        _fail(f"{field}.source.mode must be whole_clip or range")

    start = _finite_number(source.get("start"), f"{field}.source.start")
    end = _finite_number(source.get("end"), f"{field}.source.end")
    if start < 0 or end <= start:
        _fail(f"{field}.source range must satisfy 0 <= start < end")
    if end > duration + 0.02:
        _fail(f"{field}.source.end {end:.3f}s exceeds indexed clip duration {duration:.3f}s")
    return start, min(end, duration), mode


def _presentation_crop(clip: dict[str, Any], render: dict[str, Any]) -> dict[str, int] | None:
    if bool(clip.get("is_blacklisted")):
        _fail(f"clip {clip['id']} is blacklisted: {clip.get('blacklist_reason') or 'unknown reason'}")
    mode = render["presentation_mode"]
    if mode == "fullscreen" and not bool(clip.get("fullscreen_vertical_ok", True)):
        _fail(f"clip {clip['id']} is not eligible for fullscreen presentation")
    if mode == "centered_widescreen" and not bool(clip.get("widescreen_center_ok", True)):
        _fail(f"clip {clip['id']} is not eligible for centered_widescreen presentation")
    if mode != "centered_widescreen" or clip.get("presentation_profile") != "widescreen_center_only":
        return None
    crop = (clip.get("quality") or {}).get("median_crop")
    if not isinstance(crop, dict):
        _fail(f"clip {clip['id']} requires an indexed median_crop for centered_widescreen")
    try:
        return {key: int(crop[key]) for key in ("w", "h", "x", "y")}
    except (KeyError, TypeError, ValueError):
        _fail(f"clip {clip['id']} has invalid indexed median_crop")


def compile_director_timeline(
    director_path: str | Path,
    profile_path: str | Path,
    library_db_path: str | Path,
    out_path: str | Path,
    output_dir: str | Path,
    *,
    allow_repeat_clips: bool = False,
    whole_clip_only: bool = False,
) -> dict[str, Any]:
    director_file = Path(director_path).expanduser().resolve()
    profile_file = Path(profile_path).expanduser().resolve()
    library_db_file = Path(library_db_path).expanduser().resolve()
    compiled_file = Path(out_path).expanduser().resolve()
    output_root = Path(output_dir).expanduser().resolve()

    director = json_load(director_file)
    profile = json_load(profile_file)
    if director.get("kind") != DIRECTOR_KIND or int(director.get("schema_version", 0)) != SCHEMA_VERSION:
        _fail(f"director timeline must declare kind={DIRECTOR_KIND} and schema_version={SCHEMA_VERSION}")

    profile_hash = str(profile.get("audio_hash") or "")
    if not profile_hash:
        _fail("music profile is missing audio_hash")
    if str(director.get("music_hash") or "") != profile_hash:
        _fail("director timeline music_hash does not match the supplied music profile")
    music = Path(str(profile.get("audio") or "")).expanduser().resolve()
    if not music.is_file():
        _fail(f"processed music file does not exist: {music}")
    if sha256_file(music) != profile_hash:
        _fail("processed music hash does not match music_profile.audio_hash")
    music_duration = _finite_number(profile.get("duration"), "music_profile.duration")
    if music_duration <= 0:
        _fail("music_profile.duration must be greater than zero")

    render = normalize_render_config(director.get("render"))
    output = director.get("output")
    if not isinstance(output, dict):
        _fail("output must be an object")
    default_name = _output_label(output.get("name"), "output.name")

    variants = director.get("variants")
    if not isinstance(variants, list) or not variants:
        _fail("variants must be a non-empty array")

    clips_by_id = _clip_map(library_db_file)
    compiled_variants: list[dict[str, Any]] = []
    variant_indices: set[int] = set()
    output_paths: set[Path] = set()

    for variant_pos, variant in enumerate(variants):
        field = f"variants[{variant_pos}]"
        if not isinstance(variant, dict):
            _fail(f"{field} must be an object")
        variant_index = _positive_int(variant.get("variant_index"), f"{field}.variant_index")
        if variant_index in variant_indices:
            _fail(f"duplicate variant_index {variant_index}")
        variant_indices.add(variant_index)
        variant_name = _output_label(variant.get("name", default_name), f"{field}.name")
        safe_variant_name = _safe_output_name(variant_name, f"{field}.name")
        duration = _finite_number(variant.get("duration"), f"{field}.duration")
        if duration <= 0 or duration > music_duration + 0.05:
            _fail(f"{field}.duration must be within the processed music duration ({music_duration:.3f}s)")

        shots = variant.get("shots")
        if not isinstance(shots, list) or not shots:
            _fail(f"{field}.shots must be a non-empty array")
        compiled_shots: list[dict[str, Any]] = []
        used_counts: dict[int, int] = {}
        previous_end = 0.0

        for shot_pos, shot in enumerate(shots):
            shot_field = f"{field}.shots[{shot_pos}]"
            if not isinstance(shot, dict):
                _fail(f"{shot_field} must be an object")
            clip_id = _positive_int(shot.get("clip_id"), f"{shot_field}.clip_id")
            clip = clips_by_id.get(clip_id)
            if clip is None:
                _fail(f"{shot_field} references unknown clip_id {clip_id}")
            path = Path(str(clip["path"])).expanduser().resolve()
            if not path.is_file():
                _fail(f"indexed source file no longer exists for clip {clip_id}: {path}")

            start = _finite_number(shot.get("timeline_start"), f"{shot_field}.timeline_start")
            end = _finite_number(shot.get("timeline_end"), f"{shot_field}.timeline_end")
            if start < -TIME_TOLERANCE or end <= start:
                _fail(f"{shot_field} must satisfy 0 <= timeline_start < timeline_end")
            if abs(start - previous_end) > TIME_TOLERANCE:
                relation = "gap" if start > previous_end else "overlap"
                _fail(f"{shot_field} creates a timeline {relation}: expected start {previous_end:.3f}, got {start:.3f}")
            if end > duration + TIME_TOLERANCE:
                _fail(f"{shot_field}.timeline_end exceeds variant duration {duration:.3f}s")

            repeat_count = used_counts.get(clip_id, 0)
            if repeat_count and not allow_repeat_clips:
                _fail(f"{shot_field} repeats clip_id {clip_id}; rerun compile with --allow-repeat-clips only after user consent")
            used_counts[clip_id] = repeat_count + 1

            source_start, source_end, source_mode = _resolve_source(shot, clip, shot_field)
            if whole_clip_only and source_mode != "whole_clip":
                _fail(f"{shot_field} uses source range but this task requires whole_clip")
            target_duration = end - start
            if target_duration + TIME_TOLERANCE < 1.0 / render["fps"]:
                _fail(f"{shot_field} is shorter than one output frame at {render['fps']} fps")
            source_take = source_end - source_start
            speed = source_take / target_duration
            if speed < render["speed_min"] - 1e-6 or speed > render["speed_max"] + 1e-6:
                _fail(
                    f"{shot_field} requires playback speed {speed:.4f}x, outside "
                    f"[{render['speed_min']:.4f}, {render['speed_max']:.4f}]"
                )
            source_crop = _presentation_crop(clip, render)
            compiled_shot: dict[str, Any] = {
                "order": shot_pos + 1,
                "clip_id": clip_id,
                "path": str(path),
                "filename": str(clip.get("filename") or path.name),
                "source_duration": round(float(clip["duration"]), 6),
                "source_start": round(source_start, 6),
                "source_take_duration": round(source_take, 6),
                "source_mode": source_mode,
                "timeline_start": round(previous_end, 6),
                "timeline_end": round(end, 6),
                "target_duration": round(target_duration, 6),
                "speed": round(speed, 9),
                "source_width": int(clip.get("width") or 0),
                "source_height": int(clip.get("height") or 0),
                "presentation_profile": str(clip.get("presentation_profile") or "standard"),
                "border_type": str(clip.get("border_type") or "none"),
                "repeated_within_video": repeat_count > 0,
                "director_note": str(shot.get("director_note") or "").strip(),
            }
            if source_crop is not None:
                compiled_shot["source_crop"] = source_crop
            compiled_shots.append(compiled_shot)
            previous_end = end

        if abs(previous_end - duration) > TIME_TOLERANCE:
            _fail(f"{field}.shots end at {previous_end:.3f}s but variant duration is {duration:.3f}s")
        output_path = output_root / f"{safe_variant_name}_{variant_index:03d}.mp4"
        if output_path in output_paths:
            _fail(f"multiple variants resolve to the same output path: {output_path}")
        output_paths.add(output_path)
        compiled_variants.append({
            "variant_index": variant_index,
            "name": variant_name,
            "output_path": str(output_path),
            "target_duration": round(duration, 6),
            "repeat_clips_user_approved": bool(allow_repeat_clips),
            "clips": compiled_shots,
        })

    payload = {
        "kind": COMPILED_KIND,
        "schema_version": SCHEMA_VERSION,
        "director_timeline": str(director_file),
        "music_profile": str(profile_file),
        "music": str(music),
        "music_hash": profile_hash,
        "library_db": str(library_db_file),
        "output_root": str(output_root),
        "source_policy": "whole_clip" if whole_clip_only else "allow_range",
        "render": render,
        "variants": compiled_variants,
    }
    assert_compiled_timeline(
        payload,
        allow_repeat_clips=allow_repeat_clips,
        whole_clip_only=whole_clip_only,
    )
    output_root.mkdir(parents=True, exist_ok=True)
    json_dump(compiled_file, payload)
    return payload


def assert_compiled_timeline(
    payload: Any,
    *,
    allow_repeat_clips: bool = False,
    whole_clip_only: bool = False,
) -> None:
    if not isinstance(payload, dict):
        _fail("compiled timeline must be an object")
    if payload.get("kind") != COMPILED_KIND or int(payload.get("schema_version", 0)) != SCHEMA_VERSION:
        _fail(
            f"renderer accepts only compiler output kind={COMPILED_KIND}, schema_version={SCHEMA_VERSION}; "
            "run mvc.py compile first"
        )
    render = normalize_render_config(payload.get("render"))
    music_path = Path(str(payload.get("music") or "")).expanduser().resolve()
    if not music_path.is_file():
        _fail(f"compiled timeline music file does not exist: {music_path}")
    music_hash = str(payload.get("music_hash") or "")
    if not music_hash or sha256_file(music_path) != music_hash:
        _fail("compiled timeline music_hash does not match the processed music file")

    library_db = Path(str(payload.get("library_db") or "")).expanduser().resolve()
    if not library_db.is_file():
        _fail(f"compiled timeline library database does not exist: {library_db}")
    clips_by_id = _clip_map(library_db)
    output_root = Path(str(payload.get("output_root") or "")).expanduser().resolve()
    if not str(payload.get("output_root") or ""):
        _fail("compiled timeline is missing output_root")

    source_policy = str(payload.get("source_policy") or "")
    if source_policy not in {"whole_clip", "allow_range"}:
        _fail("compiled timeline has an invalid source_policy")
    if whole_clip_only and source_policy != "whole_clip":
        _fail("compiled timeline does not satisfy the required whole_clip source policy")

    variants = payload.get("variants")
    if not isinstance(variants, list) or not variants:
        _fail("compiled timeline has no variants")
    variant_indices: set[int] = set()
    output_paths: set[Path] = set()
    for index, variant in enumerate(variants):
        if not isinstance(variant, dict) or not isinstance(variant.get("clips"), list) or not variant["clips"]:
            _fail(f"compiled variants[{index}] has no clips")
        variant_index = _positive_int(variant.get("variant_index"), f"compiled variants[{index}].variant_index")
        if variant_index in variant_indices:
            _fail(f"compiled timeline contains duplicate variant_index {variant_index}")
        variant_indices.add(variant_index)
        duration = _finite_number(variant.get("target_duration"), f"compiled variants[{index}].target_duration")
        if duration <= 0:
            _fail(f"compiled variants[{index}].target_duration must be positive")
        output_path = Path(str(variant.get("output_path") or "")).expanduser().resolve()
        try:
            output_path.relative_to(output_root)
        except ValueError:
            _fail(f"compiled variants[{index}].output_path escapes output_root")
        if output_path in output_paths:
            _fail(f"compiled timeline contains duplicate output_path {output_path}")
        output_paths.add(output_path)

        previous_end = 0.0
        seen_clip_ids: set[int] = set()
        repeat_approved = bool(variant.get("repeat_clips_user_approved"))
        if repeat_approved and not allow_repeat_clips:
            _fail("compiled timeline contains repeated-clip consent but render was not given --allow-repeat-clips")
        for shot_pos, compiled_clip in enumerate(variant["clips"]):
            shot_field = f"compiled variants[{index}].clips[{shot_pos}]"
            if not isinstance(compiled_clip, dict):
                _fail(f"{shot_field} must be an object")
            start = _finite_number(compiled_clip.get("timeline_start"), f"{shot_field}.timeline_start")
            end = _finite_number(compiled_clip.get("timeline_end"), f"{shot_field}.timeline_end")
            if abs(start - previous_end) > TIME_TOLERANCE or end <= start:
                _fail(f"{shot_field} is not contiguous")
            clip_id = _positive_int(compiled_clip.get("clip_id"), f"{shot_field}.clip_id")
            if clip_id in seen_clip_ids and not (repeat_approved and allow_repeat_clips):
                _fail(f"{shot_field} repeats clip_id {clip_id} without explicit render consent")
            seen_clip_ids.add(clip_id)

            indexed = clips_by_id.get(clip_id)
            if indexed is None:
                _fail(f"{shot_field} references unknown clip_id {clip_id}")
            indexed_path = Path(str(indexed["path"])).expanduser().resolve()
            source_path = Path(str(compiled_clip.get("path") or "")).expanduser().resolve()
            if source_path != indexed_path or not indexed_path.is_file():
                _fail(f"{shot_field}.path does not match the current library index")
            if source_policy == "whole_clip" and compiled_clip.get("source_mode") != "whole_clip":
                _fail(f"{shot_field} violates compiled whole_clip source policy")
            expected_crop = _presentation_crop(indexed, render)
            if compiled_clip.get("source_crop") != expected_crop:
                _fail(f"{shot_field}.source_crop does not match the current library index")

            source_start = _finite_number(compiled_clip.get("source_start"), f"{shot_field}.source_start")
            source_take = _finite_number(compiled_clip.get("source_take_duration"), f"{shot_field}.source_take_duration")
            source_mode = str(compiled_clip.get("source_mode") or "")
            if source_mode not in {"whole_clip", "range"}:
                _fail(f"{shot_field}.source_mode is invalid")
            indexed_duration = float(indexed["duration"])
            if abs(_finite_number(compiled_clip.get("source_duration"), f"{shot_field}.source_duration") - indexed_duration) > 1e-4:
                _fail(f"{shot_field}.source_duration does not match the current library index")
            if int(compiled_clip.get("source_width") or 0) != int(indexed.get("width") or 0) or int(compiled_clip.get("source_height") or 0) != int(indexed.get("height") or 0):
                _fail(f"{shot_field} source geometry does not match the current library index")
            if str(compiled_clip.get("presentation_profile") or "") != str(indexed.get("presentation_profile") or "standard"):
                _fail(f"{shot_field}.presentation_profile does not match the current library index")
            if source_start < 0 or source_take <= 0 or source_start + source_take > indexed_duration + 0.02:
                _fail(f"{shot_field} source range exceeds the indexed media duration")
            if source_mode == "whole_clip" and (abs(source_start) > TIME_TOLERANCE or abs(source_take - indexed_duration) > 0.02):
                _fail(f"{shot_field} no longer represents the complete indexed source clip")
            target = _finite_number(compiled_clip.get("target_duration"), f"{shot_field}.target_duration")
            if target <= 0 or abs(target - (end - start)) > TIME_TOLERANCE:
                _fail(f"{shot_field}.target_duration does not match its timeline range")
            speed = _finite_number(compiled_clip.get("speed"), f"{shot_field}.speed")
            if abs(speed - (source_take / target)) > 1e-5:
                _fail(f"{shot_field}.speed does not match source_take_duration / target_duration")
            if speed < render["speed_min"] - 1e-6 or speed > render["speed_max"] + 1e-6:
                _fail(f"{shot_field}.speed is outside the compiled render range")
            previous_end = end
        if abs(previous_end - duration) > TIME_TOLERANCE:
            _fail(f"compiled variants[{index}] does not end at target_duration")

def main() -> int:
    ap = argparse.ArgumentParser(description="Validate and compile an LLM-authored director timeline for FFmpeg rendering")
    ap.add_argument("--director", required=True, help="LLM-authored mbvc.director_timeline JSON")
    ap.add_argument("--profile", required=True, help="music_profile.json created by mvc.py analyze")
    ap.add_argument("--library-db", required=True, help="library.sqlite3 created by mvc.py index")
    ap.add_argument("--out", required=True, help="Output path for mbvc.compiled_timeline JSON")
    ap.add_argument("--output-dir", required=True, help="Directory for rendered video outputs")
    ap.add_argument(
        "--allow-repeat-clips",
        action="store_true",
        help="Permit a source clip ID to repeat within one variant only after explicit user consent",
    )
    ap.add_argument(
        "--whole-clip-only",
        action="store_true",
        help="Reject every director shot whose source.mode is not whole_clip",
    )
    args = ap.parse_args()
    try:
        payload = compile_director_timeline(
            args.director,
            args.profile,
            args.library_db,
            args.out,
            args.output_dir,
            allow_repeat_clips=args.allow_repeat_clips,
            whole_clip_only=args.whole_clip_only,
        )
    except TimelineValidationError as exc:
        print(f"Director timeline validation failed: {exc}")
        return 2
    print(json.dumps({
        "compiled_timeline": str(Path(args.out).expanduser().resolve()),
        "variants": len(payload["variants"]),
        "shots": sum(len(v["clips"]) for v in payload["variants"]),
        "outputs": [v["output_path"] for v in payload["variants"]],
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
