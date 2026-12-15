"""Tests for the Seedance 2.5 prompt compiler.

Run from the repo root with the repo venv:

    source .venv/bin/activate && pytest -q tests/test_seedance_25.py
"""

import pytest

from ai_video_director.compilers.seedance_25 import (
    COMPILER_ID,
    MODE_SPECS,
    compile,
)
from ai_video_director.validators import ValidationError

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


def make_valid_spec(**overrides):
    spec = {
        "spec_version": "1.0",
        "project_goal": "Show a paper boat crossing a puddle in the rain.",
        "model": "seedance-2.5",
        "mode": "text-to-video",
        "duration_seconds": 24,
        "aspect_ratio": "9:16",
        "resolution": {"aspect_ratio": "9:16"},
        "subject": "a small white paper boat",
        "scene": {
            "setting": "a city street puddle at dusk",
            "lighting": "soft ambient street light",
            "mood": "calm and quiet",
        },
        "action": "the boat drifts from left to right across the puddle",
        "camera": {"movement": "gentle tracking shot", "angle": "low angle"},
        "audio": {"ambient": "soft rain, distant traffic"},
        "continuity": "the same boat, the same puddle, the same palette",
        "constraints": ["no text overlays", "no captions"],
        "evidence": {
            "evidence_level": "official-doc",
            "checked_at": "2026-08-19",
            "source_url": "https://seed.bytedance.com/en/seedance2_5",
        },
    }
    spec.update(overrides)
    return spec


def test_valid_spec_compiles():
    request = compile(make_valid_spec())
    assert request["model"] == "seedance-2.5"
    assert request["mode"] == "text-to-video"
    assert isinstance(request["prompt"], str) and len(request["prompt"]) > 50
    assert request["duration_seconds"] == 24
    assert request["resolution_hints"]["aspect_ratio"] == "9:16"
    assert request["reference_manifest"] is None


def test_duration_31s_raises():
    with pytest.raises(ValidationError, match="30-second"):
        compile(make_valid_spec(duration_seconds=31))


def test_duration_35s_raises_even_with_extension_flag():
    spec = make_valid_spec(
        duration_seconds=35,
        mode="video-extension",
        extension={"count": 1},
        references={"videos": [{"id": "video-1", "role": "base clip"}]},
    )
    with pytest.raises(ValidationError, match="30-second"):
        compile(spec)


def test_missing_subject_raises():
    with pytest.raises(ValidationError, match="subject"):
        compile(make_valid_spec(subject=""))


def test_unknown_mode_raises():
    with pytest.raises(ValidationError, match="unknown"):
        compile(make_valid_spec(mode="text-to-foobar"))


def test_output_has_all_required_fields():
    request = compile(make_valid_spec())
    for field in REQUIRED_FIELDS:
        assert field in request, f"missing generation-request field: {field}"
    assert request["evidence"]["source_url"] == (
        "https://seed.bytedance.com/en/seedance2_5"
    )
    assert request["evidence"]["checked_at"] == "2026-08-19"


def test_compiler_id_and_modes_exported():
    assert COMPILER_ID == "seedance-2.5"
    assert set(MODE_SPECS) == {
        "text-to-video",
        "image-to-video",
        "video-extension",
        "video-edit",
    }


def test_mode_inferred_from_video_reference():
    spec = make_valid_spec(
        mode=None,
        references={"videos": [{"id": "clip-1", "role": "base clip"}]},
    )
    request = compile(spec)
    assert request["mode"] == "video-extension"


def test_mode_inferred_from_edit_role_video():
    spec = make_valid_spec(
        mode=None,
        references={"videos": [{"id": "clip-1", "role": "edit-source"}]},
    )
    request = compile(spec)
    assert request["mode"] == "video-edit"


def test_mode_inferred_from_image_reference():
    spec = make_valid_spec(
        mode=None,
        references={"images": [{"id": "img-1", "role": "first frame"}]},
    )
    request = compile(spec)
    assert request["mode"] == "image-to-video"


def test_mode_inferred_from_first_frame_description():
    spec = make_valid_spec(mode=None, first_frame="the boat at the left edge")
    request = compile(spec)
    assert request["mode"] == "image-to-video"


def test_image_to_video_requires_image_reference():
    spec = make_valid_spec(mode="image-to-video")
    with pytest.raises(ValidationError, match="reference image"):
        compile(spec)


def test_video_extension_requires_video_reference():
    spec = make_valid_spec(mode="video-extension")
    with pytest.raises(ValidationError, match="reference video"):
        compile(spec)


def test_video_edit_requires_video_reference():
    spec = make_valid_spec(mode="video-edit")
    with pytest.raises(ValidationError, match="reference video"):
        compile(spec)


def test_extension_count_above_two_raises():
    spec = make_valid_spec(
        mode="video-extension",
        extension={"count": 3},
        references={"videos": [{"id": "clip-1", "role": "base clip"}]},
    )
    with pytest.raises(ValidationError, match="extended twice"):
        compile(spec)


def test_extension_count_only_valid_in_video_extension():
    spec = make_valid_spec(
        mode="text-to-video",
        extension={"count": 1},
    )
    with pytest.raises(ValidationError, match="video-extension"):
        compile(spec)


def test_reference_manifest_keyed_by_kind():
    spec = make_valid_spec(
        mode="image-to-video",
        references={
            "images": [
                {
                    "id": "img-1",
                    "path": "assets/frame.png",
                    "role": "first frame",
                    "description": "the boat at the left edge",
                }
            ]
        },
    )
    request = compile(spec)
    manifest = request["reference_manifest"]
    assert manifest is not None
    assert "images" in manifest and "videos" in manifest and "audio" in manifest
    assert manifest["images"][0]["id"] == "img-1"
    assert manifest["images"][0]["role"] == "first frame"


def test_first_frame_becomes_image_asset():
    spec = make_valid_spec(
        mode="image-to-video",
        first_frame="the boat at the left edge of the puddle",
    )
    request = compile(spec)
    manifest = request["reference_manifest"]
    assert manifest is not None
    assert manifest["images"][0]["id"] == "first-frame"
    assert manifest["images"][0]["role"] == "first frame"


def test_manifest_assets_are_collected():
    spec = make_valid_spec(
        mode="video-extension",
        references={"videos": [{"id": "clip-1", "role": "base clip"}]},
    )
    manifest = {
        "assets": [
            {
                "id": "clip-1",
                "type": "video",
                "path": "assets/base.mp4",
                "role": "base clip",
            }
        ]
    }
    request = compile(spec, manifest)
    assert request["reference_manifest"]["videos"][0]["id"] == "clip-1"


def test_provider_and_evidence_defaults():
    request = compile(make_valid_spec())
    assert request["provider"] == {
        "kind": "official",
        "name": "ByteDance Seed",
        "source_url": "https://seed.bytedance.com/en/seedance2_5",
    }
    assert request["evidence"]["evidence_level"] == "official-doc"


def test_provider_string_passthrough():
    request = compile(make_valid_spec(provider="Dreamina"))
    assert request["provider"] == "Dreamina"


def test_wrong_model_raises():
    with pytest.raises(ValidationError, match="seedance-2.5"):
        compile(make_valid_spec(model="minimax-h3"))


def test_action_beats_object_renders():
    spec = make_valid_spec(
        action={
            "beats": [
                {"at": "0-6s", "description": "the boat drifts left to right"},
                {"at": "6-12s", "description": "a hand picks up the boat"},
            ]
        }
    )
    request = compile(spec)
    assert "0-6s: the boat drifts left to right" in request["prompt"]
    assert "6-12s: a hand picks up the boat" in request["prompt"]


def test_constraints_object_renders():
    spec = make_valid_spec(
        constraints={
            "preserve": ["the white paper"],
            "modify": ["the puddle size"],
            "forbidden": ["text overlays"],
        }
    )
    request = compile(spec)
    assert "preserve the white paper" in request["prompt"]
    assert "may change the puddle size" in request["prompt"]
    assert "no text overlays" in request["prompt"]
