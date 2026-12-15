"""
Professional Video Editing Studio - Chroma Key Tests
"""

import pytest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))

from scripts.chroma_key import ChromaKeyer, ChromaKeySettings, KEY_COLOR_PRESETS


class TestChromaKeySettings:
    """Test ChromaKeySettings dataclass."""

    def test_default_settings(self):
        """Test default chroma key settings."""
        settings = ChromaKeySettings()
        assert settings.key_color == "#00ff00"
        assert settings.similarity == 0.1
        assert settings.blend == 0.0
        assert settings.spill_reduction == 0.5
        assert settings.edge_feather == 2.0
        assert settings.despill is True

    def test_custom_settings(self):
        """Test custom chroma key settings."""
        settings = ChromaKeySettings(
            key_color="#0000ff",
            similarity=0.2,
            blend=0.1,
            spill_reduction=0.8,
            edge_feather=5.0,
            despill=False
        )
        assert settings.key_color == "#0000ff"
        assert settings.similarity == 0.2
        assert settings.despill is False


class TestChromaKeyer:
    """Test ChromaKeyer class."""

    def setup_method(self):
        """Set up test fixtures."""
        self.keyer = ChromaKeyer()

    def test_hex_to_rgb(self):
        """Test hex to RGB conversion."""
        r, g, b = self.keyer.hex_to_rgb("#00ff00")
        assert (r, g, b) == (0, 255, 0)

        r, g, b = self.keyer.hex_to_rgb("#ff0000")
        assert (r, g, b) == (255, 0, 0)

        r, g, b = self.keyer.hex_to_rgb("#0000ff")
        assert (r, g, b) == (0, 0, 255)

    def test_presets_exist(self):
        """Test color presets."""
        expected = ["green", "blue", "red", "yellow", "magenta", "cyan"]
        for exp in expected:
            assert exp in KEY_COLOR_PRESETS


if __name__ == "__main__":
    pytest.main([__file__, "-v"])