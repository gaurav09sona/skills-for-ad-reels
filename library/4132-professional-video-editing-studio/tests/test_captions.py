"""
Professional Video Editing Studio - Caption Tests
"""

import pytest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))

from scripts.captions import (
    CaptionGenerator, CaptionStyle, Caption,
    CAPTION_STYLES, create_captions_from_text
)


class TestCaptionStyle:
    """Test CaptionStyle dataclass."""

    def test_default_style(self):
        """Test default caption style."""
        style = CaptionStyle()
        assert style.font == "Arial"
        assert style.font_size == 48
        assert style.color == "#ffffff"
        assert style.outline_color == "#000000"
        assert style.outline_width == 2
        assert style.alignment == "bottom"

    def test_custom_style(self):
        """Test custom caption style."""
        style = CaptionStyle(
            font="Georgia",
            font_size=52,
            color="#ffffee",
            outline_color="#1a1a1a",
            outline_width=3,
            alignment="bottom",
            margin_v=80
        )
        assert style.font == "Georgia"
        assert style.font_size == 52
        assert style.margin_v == 80


class TestCaption:
    """Test Caption dataclass."""

    def test_caption_creation(self):
        """Test caption creation."""
        cap = Caption(start=0.0, end=5.0, text="Hello world")
        assert cap.start == 0.0
        assert cap.end == 5.0
        assert cap.text == "Hello world"
        assert cap.style is None

    def test_caption_with_style(self):
        """Test caption with custom style."""
        style = CaptionStyle(font_size=60)
        cap = Caption(start=1.0, end=3.0, text="Styled", style=style)
        assert cap.style.font_size == 60


class TestCaptionStyles:
    """Test preset caption styles."""

    def test_presets_exist(self):
        """Test all style presets exist."""
        expected = ["professional", "cinematic", "social_media", "minimal", "bold"]
        for exp in expected:
            assert exp in CAPTION_STYLES

    def test_professional_style(self):
        """Test professional style."""
        style = CAPTION_STYLES["professional"]
        assert style.font == "Arial"
        assert style.font_size == 48
        assert style.margin_v == 60

    def test_social_media_style(self):
        """Test social media style."""
        style = CAPTION_STYLES["social_media"]
        assert style.background_color == "#000000cc"
        assert style.alignment == "center"


class TestCaptionGenerator:
    """Test CaptionGenerator class."""

    def setup_method(self):
        """Set up test fixtures."""
        self.gen = CaptionGenerator()

    def test_initialization(self):
        """Test generator initialization."""
        assert self.gen.ffmpeg_path == "ffmpeg"

    def test_seconds_to_srt_time(self):
        """Test SRT time conversion."""
        assert self.gen._seconds_to_srt_time(0) == "00:00:00,000"
        assert self.gen._seconds_to_srt_time(1.5) == "00:00:01,500"
        assert self.gen._seconds_to_srt_time(61.5) == "00:01:01,500"
        assert self.gen._seconds_to_srt_time(3661.5) == "01:01:01,500"

    def test_seconds_to_vtt_time(self):
        """Test VTT time conversion."""
        assert self.gen._seconds_to_vtt_time(0) == "00:00:00.000"
        assert self.gen._seconds_to_vtt_time(1.5) == "00:00:01.500"

    def test_seconds_to_ass_time(self):
        """Test ASS time conversion."""
        assert self.gen._seconds_to_ass_time(0) == "0:00:00.00"
        assert self.gen._seconds_to_ass_time(1.5) == "0:00:01.50"

    def test_color_to_ass(self):
        """Test color to ASS format."""
        assert self.gen._color_to_ass("#ffffff") == "&Hffffff"
        assert self.gen._color_to_ass("#ff0000") == "&H0000ff"

    def test_create_captions_from_text(self):
        """Test creating captions from text."""
        text = "This is a test sentence for caption generation"
        captions = create_captions_from_text(text, duration_per_word=0.3, max_words_per_caption=4)
        assert len(captions) > 0
        assert all(isinstance(c, Caption) for c in captions)
        assert captions[0].start == 0.0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])