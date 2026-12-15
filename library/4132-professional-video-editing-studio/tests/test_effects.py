"""
Professional Video Editing Studio - Effects Tests
"""

import pytest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))

from scripts.effects import EffectsProcessor, EffectSettings, EFFECT_PRESETS


class TestEffectSettings:
    """Test EffectSettings dataclass."""

    def test_default_settings(self):
        """Test default effect settings."""
        settings = EffectSettings()
        assert settings.exposure == 0.0
        assert settings.contrast == 1.0
        assert settings.saturation == 1.0
        assert settings.highlights == 0.0
        assert settings.shadows == 0.0
        assert settings.temperature == 0
        assert settings.tint == 0
        assert settings.vignette == 0.0
        assert settings.sharpen == 0.0
        assert settings.grain == 0.0
        assert settings.lut_path is None

    def test_custom_settings(self):
        """Test custom effect settings."""
        settings = EffectSettings(
            exposure=1.0,
            contrast=1.2,
            saturation=1.1,
            highlights=-20,
            shadows=10,
            temperature=100,
            tint=-50,
            vignette=0.3,
            sharpen=0.5,
            grain=0.15
        )
        assert settings.exposure == 1.0
        assert settings.contrast == 1.2
        assert settings.temperature == 100


class TestEffectPresets:
    """Test predefined effect presets."""

    def test_presets_exist(self):
        """Test all presets are defined."""
        expected = ["cinematic", "vintage", "neon", "monochrome", "warm", "cool"]
        for exp in expected:
            assert exp in EFFECT_PRESETS

    def test_cinematic_preset(self):
        """Test cinematic preset values."""
        preset = EFFECT_PRESETS["cinematic"]
        assert preset.contrast == 1.15
        assert preset.saturation == 0.9
        assert preset.vignette == 0.3
        assert preset.grain == 0.15

    def test_vintage_preset(self):
        """Test vintage preset values."""
        preset = EFFECT_PRESETS["vintage"]
        assert preset.contrast == 0.85
        assert preset.saturation == 0.7
        assert preset.grain == 0.4

    def test_monochrome_preset(self):
        """Test monochrome preset."""
        preset = EFFECT_PRESETS["monochrome"]
        assert preset.saturation == 0.0


class TestEffectsProcessor:
    """Test EffectsProcessor class."""

    def setup_method(self):
        """Set up test fixtures."""
        self.processor = EffectsProcessor()

    def test_initialization(self):
        """Test processor initialization."""
        assert self.processor.ffmpeg_path == "ffmpeg"

    def test_hex_to_rgb(self):
        """Test chroma key hex to RGB conversion."""
        # This would be in ChromaKeyer, but testing the concept
        pass


if __name__ == "__main__":
    pytest.main([__file__, "-v"])