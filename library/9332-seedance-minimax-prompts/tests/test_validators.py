"""Validator tests: schema checks plus per-model hard constraints."""

from __future__ import annotations

import json

import pytest
from conftest import make_generation_request, make_spec

from ai_video_director.validators import (
    ValidationError,
    load_model_constraints,
    validate_example,
    validate_generation_request,
    validate_spec,
)


def test_valid_seedance_spec_passes() -> None:
    assert validate_spec(make_spec(model="seedance-2.5", duration=10)) is not None


def test_valid_h3_spec_passes_at_boundaries() -> None:
    validate_spec(make_spec(model="minimax-h3", duration=4))
    validate_spec(make_spec(model="minimax-h3", duration=15))


def test_h3_duration_above_15_raises() -> None:
    with pytest.raises(ValidationError, match="at most 15s"):
        validate_spec(make_spec(model="minimax-h3", duration=16))


def test_h3_duration_below_4_raises() -> None:
    with pytest.raises(ValidationError, match="at least 4s"):
        validate_spec(make_spec(model="minimax-h3", duration=3))


def test_seedance_duration_within_default_max_passes() -> None:
    validate_spec(make_spec(model="seedance-2.5", duration=30))


def test_seedance_duration_above_default_max_raises() -> None:
    with pytest.raises(ValidationError, match="at most 30s"):
        validate_spec(make_spec(model="seedance-2.5", duration=31))


def test_unknown_model_in_spec_raises() -> None:
    spec = make_spec(model="seedance-2.5", duration=10)
    spec["model"] = "unknown-model"
    with pytest.raises(ValidationError):
        validate_spec(spec)


def test_schema_invalid_spec_missing_subject_raises() -> None:
    spec = make_spec(model="seedance-2.5", duration=10)
    del spec["subject"]
    with pytest.raises(ValidationError, match="schema"):
        validate_spec(spec)


def test_spec_mode_isolation_h3_spec_rejects_seedance_mode() -> None:
    spec = make_spec(model="minimax-h3", duration=10)
    spec["mode"] = "video-edit"  # a Seedance-only mode
    with pytest.raises(ValidationError, match="not an official minimax-h3 mode"):
        validate_spec(spec)


def test_spec_missing_evidence_raises() -> None:
    spec = make_spec(model="seedance-2.5", duration=10)
    del spec["evidence"]
    with pytest.raises(ValidationError, match="schema"):
        validate_spec(spec)


def test_valid_generation_request_passes() -> None:
    validate_generation_request(
        make_generation_request(model="seedance-2.5", mode="video-extension")
    )
    validate_generation_request(make_generation_request(model="seedance-2.5", mode="video-edit"))
    validate_generation_request(make_generation_request(model="minimax-h3", mode="ref2va"))


def test_generation_request_mode_isolation_h3_rejects_seedance_mode() -> None:
    # image-to-video is a Seedance mode; it must never leak into MiniMax H3.
    request = make_generation_request(model="minimax-h3", mode="image-to-video", duration=10)
    with pytest.raises(ValidationError, match="not an official minimax-h3 mode"):
        validate_generation_request(request)


def test_generation_request_mode_isolation_seedance_rejects_h3_mode() -> None:
    request = make_generation_request(model="seedance-2.5", mode="first-last-frame", duration=10)
    with pytest.raises(ValidationError, match="not an official seedance-2.5 mode"):
        validate_generation_request(request)


def test_generation_request_duration_enforced_per_model() -> None:
    request = make_generation_request(model="minimax-h3", mode="text-to-video", duration=20)
    with pytest.raises(ValidationError, match="at most 15s"):
        validate_generation_request(request)


def test_generation_request_missing_prompt_raises() -> None:
    request = make_generation_request()
    del request["prompt"]
    with pytest.raises(ValidationError, match="schema"):
        validate_generation_request(request)


def test_validate_example_accepts_valid_json(tmp_path) -> None:
    path = tmp_path / "example.json"
    path.write_text(json.dumps(make_spec()), encoding="utf-8")
    assert validate_example(path)["model"] == "seedance-2.5"


def test_validate_example_rejects_invalid(tmp_path) -> None:
    spec = make_spec(model="minimax-h3", duration=60)
    path = tmp_path / "bad.json"
    path.write_text(json.dumps(spec), encoding="utf-8")
    with pytest.raises(ValidationError, match="bad.json"):
        validate_example(path)


def test_validate_example_missing_file_raises() -> None:
    with pytest.raises(ValidationError, match="not found"):
        validate_example("does-not-exist.json")


def test_load_model_constraints_defaults_without_capability_files() -> None:
    seedance = load_model_constraints("seedance-2.5")
    h3 = load_model_constraints("minimax-h3")
    assert seedance["max_duration_seconds"] == 30
    assert h3["max_duration_seconds"] == 15
    assert h3["min_duration_seconds"] == 4
    assert "video-extension" in seedance["modes"]
    assert "ref2va" in h3["modes"]


def test_load_model_constraints_unknown_model_raises() -> None:
    with pytest.raises(ValidationError, match="Unknown model"):
        load_model_constraints("not-a-model")
