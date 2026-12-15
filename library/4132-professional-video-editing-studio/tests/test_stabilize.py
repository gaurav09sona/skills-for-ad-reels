"""
Professional Video Editing Studio - Stabilization Tests
"""

import pytest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))

from scripts.stabilize import Stabilizer, StabilizationSettings, STABILIZATION_PRESETS


class TestStabilizationSettings:
    """Test StabilizationSettings dataclass."""

    def test_default_settings(self):
        """Test default stabilization settings."""
        settings = StabilizationSettings()
        assert settings.method == "euclidean"
        assert settings.crop == 1.0
        assert settings.shakiness == 8
        assert settings.accuracy == 9
        assert settings.stepsize == 6
        assert settings.smoothing == 30
        assert settings.tripod is False

    def test_custom_settings(self):
        """Test custom stabilization settings."""
        settings = StabilizationSettings(
            method="subpixel",
            shakiness=10,
            accuracy=10,
            smoothing=60,
            crop=1.05,
            tripod=False
        )
        assert settings.method == "subpixel"
        assert settings.shakiness == 10
        assert settings.accuracy == 10


class TestStabilizationPresets:
    """Test stabilization presets."""

    def test_presets_exist(self):
        """Test all presets are defined."""
        expected = ["mild", "standard", "strong", "tripod", "action_cam", "drone"]
        for exp in expected:
            assert exp in STABILIZATION_PRESETS

    def test_standard_preset(self):
        """Test standard preset."""
        preset = STABILIZATION_PRESETS["standard"]
        assert preset.method == "euclidean"
        assert preset.shakiness == 8
        assert preset.accuracy == 9
        assert preset.smoothing == 30

    def test_strong_preset(self):
        """Test strong preset."""
        preset = STABILIZATION_PRESETS["strong"]
        assert preset.method == "subpixel"
        assert preset.shakiness == 10
        assert preset.smoothing == 60

    def test_action_cam_preset(self):
        """Test action cam preset."""
        preset = STABILIZATION_PRESETS["action_cam"]
        assert preset.method == "subpixel"
        assert preset.optzoom == 2


class TestStabilizer:
    """Test Stabilizer class."""

    def setup_method(self):
        """Set up test fixtures."""
        self.stabilizer = Stabilizer()

    def test_initialization(self):
        """Test stabilizer initialization."""
        assert self.stabilizer.ffmpeg_path == "ffmpeg"

    def test_estimate_stabilization_quality(self):
        """Test stabilization quality estimation."""
        # Would need actual video file
        pass


if __name__ == "__main__":
    pytest.main([__file__, "-v"])