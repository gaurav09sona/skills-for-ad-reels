"""Canonical polish-profile and output-profile definitions.

Single source of truth for tier names, frame counts, and default output
profiles. Python code imports from here; documentation tables are checked
against these values by tests/test_docs_consistency.py so they cannot drift.

Stdlib-only.
"""

from __future__ import annotations

# Polish tiers: user-facing quality names -> frame counts.
# These four names and values are canonical. Do not redefine them elsewhere.
POLISH_PROFILES: dict[str, dict] = {
    "quick": {"frames": 90, "description": "Quick demo / prototype"},
    "standard": {"frames": 180, "description": "Standard splash"},
    "polished": {"frames": 240, "description": "Premium marketing page"},
    "wow": {"frames": 360, "description": "High-end showcase"},
}

DEFAULT_POLISH = "polished"

# Output profiles generated per build. Designed to allow future additions
# (low-bandwidth, tablet, retina, poster-only) without breaking consumers.
OUTPUT_PROFILES: dict[str, dict] = {
    "desktop": {
        "viewportClass": "desktop",
        "width": 1920,
        "height": 1080,
        "fallbackProfile": "mobile",
    },
    "mobile": {
        "viewportClass": "mobile",
        "width": 1080,
        "height": 1920,
        "fallbackProfile": None,
    },
}

DEFAULT_FORMAT = "webp"
DEFAULT_QUALITY = 82

# Frame filename convention: frame_0001.webp, frame_0002.webp, ...
FRAME_PREFIX = "frame_"
FRAME_PAD = 4
FRAME_START_INDEX = 1


def frame_filename(index: int, fmt: str = DEFAULT_FORMAT) -> str:
    """Deterministic frame filename for a 1-based sequence index."""
    return f"{FRAME_PREFIX}{index:0{FRAME_PAD}d}.{fmt}"


def polish_frame_count(polish: str) -> int:
    try:
        return POLISH_PROFILES[polish]["frames"]
    except KeyError:
        valid = ", ".join(POLISH_PROFILES)
        raise SystemExit(f"unknown polish tier '{polish}' (valid: {valid})")
