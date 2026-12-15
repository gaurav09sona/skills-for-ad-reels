"""Shared fixtures. Tests must never import ai_video_director.compilers."""

from __future__ import annotations

import pytest


def make_spec(model: str = "seedance-2.5", duration: float = 10) -> dict:
    """Build a minimal valid VideoProjectSpec."""
    return {
        "spec_version": "1.0",
        "project_goal": "Show a paper boat crossing a puddle in the rain.",
        "target_audience": "short-form viewers who like calm visuals",
        "model": model,
        "mode": "text-to-video",
        "platform": "Dreamina" if model == "seedance-2.5" else "MiniMax Hailuo",
        "duration_seconds": duration,
        "aspect_ratio": "9:16",
        "resolution": {"aspect_ratio": "9:16"},
        "subject": "a small white paper boat",
        "scene": {
            "setting": "a city street puddle at dusk",
            "lighting": "soft ambient street light",
            "mood": "calm and quiet",
        },
        "action": "the boat drifts from left to right across the puddle",
        "camera": {"movement": "gentle tracking shot", "angle": "low angle", "lens": "35mm"},
        "audio": {"ambient": "soft rain, distant traffic"},
        "evidence": {
            "evidence_level": "official-doc",
            "checked_at": "2026-08-19",
            "source_url": "https://example.com/model-docs",
        },
    }


def make_generation_request(
    model: str = "seedance-2.5",
    mode: str = "text-to-video",
    duration: float = 10,
) -> dict:
    """Build a minimal valid generation request."""
    return {
        "request_version": "1.0",
        "model": model,
        "mode": mode,
        "prompt": "A small white paper boat drifts across a rainy puddle at dusk.",
        "duration_seconds": duration,
        "resolution_hints": {"width": 1080, "height": 1920, "aspect_ratio": "9:16"},
        "provider": {"kind": "official", "name": "Dreamina"},
        "evidence": {
            "evidence_level": "official-doc",
            "checked_at": "2026-08-19",
            "source_url": "https://example.com/model-docs",
        },
    }


@pytest.fixture
def seedance_spec() -> dict:
    return make_spec(model="seedance-2.5", duration=10)


@pytest.fixture
def h3_spec() -> dict:
    return make_spec(model="minimax-h3", duration=10)
