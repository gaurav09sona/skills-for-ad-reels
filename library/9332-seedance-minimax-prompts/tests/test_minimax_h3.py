"""Tests for the MiniMax H3 prompt compiler.

Run from the repo root with the repo venv:

    source .venv/bin/activate && pytest -q tests/test_minimax_h3.py
"""

import sys
from pathlib import Path

import pytest
import yaml

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "src"))

from ai_video_director.compilers.minimax_h3 import (  # noqa: E402
    COMPILER_ID,
    MODE_SPECS,
    compile,
)

REQUIRED_FIELDS = (
    "model",
    "mode",
    "prompt",
    "reference_manifest",
    "duration_seconds",
    "resolution_hints",
    "provider",
    "evidence",
)

H3_MODES = (
    "text-to-video",
    "first-frame",
    "last-frame",
    "first-last-frame",
    "ref2va",
)


def make_valid_spec(**overrides):
    """Build a schema-valid VideoProjectSpec targeting MiniMax H3."""
    spec = {
        "spec_version": "1.0",
        "project_goal": "Show a paper boat crossing a puddle in the rain.",
        "target_audience": "short-form viewers who like calm visuals",
        "model": "minimax-h3",
        "mode": "text-to-video",
        "platform": "MiniMax Hailuo",
        "duration_seconds": 8,
        "aspect_ratio": "9:16",
        "subject": "a small white paper boat",
        "scene": {
            "setting": "a city street puddle at dusk, light rain",
            "lighting": "dim amber streetlight",
            "mood": "calm",
        },
        "action": "the boat drifts from left to right across the puddle",
        "camera": {
            "movement": "pushes in slowly",
            "angle": "low angle",
            "lens": "35mm",
            "shot_size": "close-up",
        },
        "audio": {
            "dialogue": "no dialogue",
            "ambient": "steady rain on asphalt",
            "music": "a sparse piano motif",
        },
        "constraints": ["no text overlays"],
        "evidence": {
            "evidence_level": "official-doc",
            "checked_at": "2026-08-19",
            "source_url": "https://github.com/MiniMax-AI/MiniMax-H3",
        },
    }
    spec.update(overrides)
    return spec


def make_ref2va_spec(num_images=2, num_videos=0, num_audio=0, **overrides):
    """Build a ref2va spec with the requested reference counts."""
    references = {}
    if num_images:
        references["images"] = [
            {"id": f"img-{i}", "path": f"assets/img-{i}.png", "role": "subject"}
            for i in range(num_images)
        ]
    if num_videos:
        references["videos"] = [
            {
                "id": f"vid-{i}",
                "path": f"assets/vid-{i}.mp4",
                "role": "motion reference",
                "duration_seconds": 4,
            }
            for i in range(num_videos)
        ]
    if num_audio:
        references["audio"] = [
            {
                "id": f"aud-{i}",
                "path": f"assets/aud-{i}.mp3",
                "role": "soundtrack",
                "duration_seconds": 4,
            }
            for i in range(num_audio)
        ]
    return make_valid_spec(mode="ref2va", references=references, **overrides)


def test_valid_spec_compiles():
    request = compile(make_valid_spec())
    assert request["model"] == "minimax-h3"
    assert request["mode"] == "text-to-video"
    assert isinstance(request["prompt"], str) and len(request["prompt"]) > 50
    assert request["duration_seconds"] == 8.0
    assert request["resolution_hints"]["aspect_ratio"] == "9:16"
    assert request["reference_manifest"] is None


def test_duration_3s_raises():
    with pytest.raises(ValueError, match="4-15"):
        compile(make_valid_spec(duration_seconds=3))


def test_duration_16s_raises():
    with pytest.raises(ValueError, match="4-15"):
        compile(make_valid_spec(duration_seconds=16))


def test_duration_15s_ok():
    request = compile(make_valid_spec(duration_seconds=15))
    assert request["duration_seconds"] == 15.0


def test_duration_4s_ok():
    request = compile(make_valid_spec(duration_seconds=4))
    assert request["duration_seconds"] == 4.0


def test_missing_duration_raises():
    spec = make_valid_spec()
    del spec["duration_seconds"]
    with pytest.raises(ValueError, match="duration_seconds"):
        compile(spec)


def test_unknown_mode_raises():
    with pytest.raises(ValueError, match="unknown mode"):
        compile(make_valid_spec(mode="text-to-foobar"))


def test_ref2va_with_10_images_raises():
    with pytest.raises(ValueError, match="9"):
        compile(make_ref2va_spec(num_images=10))


def test_ref2va_with_total_13_files_raises():
    # 7 images + 3 videos + 3 audio = 13 files total (> 12)
    with pytest.raises(ValueError, match="12"):
        compile(make_ref2va_spec(num_images=7, num_videos=3, num_audio=3))


def test_ref2va_with_max_limits_ok():
    request = compile(make_ref2va_spec(num_images=9, num_videos=3, num_audio=0))
    assert request["mode"] == "ref2va"
    assert len(request["reference_manifest"]["assets"]) == 12


def test_ref2va_with_no_references_raises():
    with pytest.raises(ValueError, match="at least one reference"):
        compile(make_ref2va_spec(num_images=0, num_videos=0, num_audio=0))


def test_ref2va_requires_video_and_audio_durations():
    spec = make_ref2va_spec(num_images=1, num_videos=1)
    del spec["references"]["videos"][0]["duration_seconds"]
    with pytest.raises(ValueError, match="duration_seconds"):
        compile(spec)


def test_ref2va_rejects_video_duration_over_15_seconds():
    spec = make_ref2va_spec(num_images=1, num_videos=1)
    spec["references"]["videos"][0]["duration_seconds"] = 16
    with pytest.raises(ValueError, match="2-15s"):
        compile(spec)


def test_ref2va_rejects_total_reference_duration_over_15_seconds():
    spec = make_ref2va_spec(num_images=1, num_videos=2)
    for ref in spec["references"]["videos"]:
        ref["duration_seconds"] = 8
    with pytest.raises(ValueError, match="total video reference duration"):
        compile(spec)


def test_first_frame_mode_requires_image():
    # one image with role first-frame compiles
    spec = make_valid_spec(mode="first-frame")
    spec["references"] = {
        "images": [{"id": "ff-1", "path": "assets/first.png", "role": "first frame"}]
    }
    request = compile(spec)
    assert request["mode"] == "first-frame"

    # two images raise
    spec["references"]["images"].append(
        {"id": "ff-2", "path": "assets/extra.png", "role": "first frame"}
    )
    with pytest.raises(ValueError, match="exactly one"):
        compile(spec)


def test_text_to_video_rejects_references():
    spec = make_valid_spec(mode="text-to-video")
    spec["references"] = {
        "images": [{"id": "img-1", "path": "assets/x.png", "role": "style"}]
    }
    with pytest.raises(ValueError, match="no reference media"):
        compile(spec)


def test_output_has_all_required_fields():
    request = compile(make_valid_spec())
    for field in REQUIRED_FIELDS:
        assert field in request, f"missing generation-request field: {field}"
    assert request["evidence"]["checked_at"] == "2026-08-19"


def test_compiler_id_and_modes_exported():
    assert COMPILER_ID == "minimax-h3"
    assert set(MODE_SPECS) == set(H3_MODES)
    assert MODE_SPECS["ref2va"]["allowed_references"] == ["images", "videos", "audio"]


def test_all_examples_round_trip():
    """Every example spec.yaml compiles to exactly its prompt.txt."""
    examples_dir = REPO_ROOT / "examples" / "minimax-h3"
    example_dirs = sorted(p for p in examples_dir.iterdir() if p.is_dir())
    assert len(example_dirs) >= 6
    for directory in example_dirs:
        spec_path = directory / "spec.yaml"
        prompt_path = directory / "prompt.txt"
        assert spec_path.is_file(), f"missing {spec_path}"
        assert prompt_path.is_file(), f"missing {prompt_path}"
        spec = yaml.safe_load(spec_path.read_text(encoding="utf-8"))
        assert spec["model"] == "minimax-h3"
        assert 4 <= spec["duration_seconds"] <= 15
        request = compile(spec)
        assert request["prompt"] == prompt_path.read_text(encoding="utf-8").rstrip("\n")
        # every example covers one of the five official modes
        assert request["mode"] in H3_MODES
