"""Router tests.

Core routing tests inject fake compilers through the registry parameter and
never import ai_video_director.compilers, because compiler modules are written
by other agents and may not exist yet. One end-to-end test runs only when a
real compiler happens to be importable.
"""

from __future__ import annotations

import pytest
from conftest import make_generation_request, make_spec

from ai_video_director import router
from ai_video_director.router import CompilerNotAvailableError
from ai_video_director.validators import ValidationError


def _fake_compiler(returned_model: str, mode: str):
    calls: list[tuple[dict, dict | None]] = []

    def compile(spec: dict, manifest: dict | None) -> dict:  # noqa: ARG001
        calls.append((spec, manifest))
        return make_generation_request(model=returned_model, mode=mode, duration=10)

    compile.calls = calls
    return compile


def test_valid_seedance_spec_routes_to_seedance_compiler() -> None:
    spec = make_spec(model="seedance-2.5", duration=10)
    compiler = _fake_compiler("seedance-2.5", "text-to-video")
    registry = {"seedance-2.5": compiler}

    request = router.route(spec, registry=registry)

    assert len(compiler.calls) == 1
    assert compiler.calls[0][0] is spec
    assert request["model"] == "seedance-2.5"
    assert request["mode"] == "text-to-video"


def test_manifest_is_passed_through_to_compiler() -> None:
    spec = make_spec(model="seedance-2.5", duration=10)
    manifest = {"assets": [{"id": "a1", "type": "image", "role": "first-frame"}]}
    compiler = _fake_compiler("seedance-2.5", "image-to-video")

    router.route(spec, manifest=manifest, registry={"seedance-2.5": compiler})

    assert compiler.calls[0][1] is manifest


def test_minimax_h3_spec_with_16s_duration_raises() -> None:
    spec = make_spec(model="minimax-h3", duration=16)
    compiler = _fake_compiler("minimax-h3", "text-to-video")

    with pytest.raises(ValidationError, match="at most 15s"):
        router.route(spec, registry={"minimax-h3": compiler})

    assert compiler.calls == []


def test_missing_model_raises() -> None:
    spec = make_spec(model="seedance-2.5", duration=10)
    del spec["model"]

    with pytest.raises(ValidationError, match="schema"):
        router.route(spec, registry={})


def test_schema_invalid_spec_raises() -> None:
    spec = make_spec(model="seedance-2.5", duration=10)
    spec["aspect_ratio"] = "21:9"  # not in the enum

    with pytest.raises(ValidationError, match="schema"):
        router.route(spec, registry={})


def test_unknown_model_raises_validation_error() -> None:
    with pytest.raises(ValidationError, match="Unknown model"):
        router.get_compiler("some-other-model")


def test_missing_compiler_module_raises_not_available(monkeypatch) -> None:
    # Deterministic regardless of whether the parallel compiler agents have
    # landed their modules yet: point the registry at a nonexistent module.
    monkeypatch.setitem(
        router._COMPILER_MODULES, "seedance-2.5", "ai_video_director.compilers.does_not_exist"
    )
    with pytest.raises(CompilerNotAvailableError, match="not implemented yet"):
        router.get_compiler("seedance-2.5")


def test_compiler_returning_wrong_model_is_rejected() -> None:
    spec = make_spec(model="seedance-2.5", duration=10)
    bad = _fake_compiler("minimax-h3", "text-to-video")

    with pytest.raises(ValidationError, match="its own model"):
        router.route(spec, registry={"seedance-2.5": bad})


def test_available_models_metadata() -> None:
    assert set(router.AVAILABLE_MODELS) == {"seedance-2.5", "minimax-h3"}
    seedance = router.AVAILABLE_MODELS["seedance-2.5"]
    h3 = router.AVAILABLE_MODELS["minimax-h3"]
    assert seedance["max_duration_seconds"] == 30
    assert h3["max_duration_seconds"] == 15
    assert seedance["display_name"]
    assert h3["surfaces"]
