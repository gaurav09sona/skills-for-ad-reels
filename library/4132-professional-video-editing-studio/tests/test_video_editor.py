"""
Professional Video Editing Studio - Video Editor Tests
"""

import pytest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))

from scripts.video_editor import VideoEditor, ExportProfile


class TestVideoEditor:
    """Test VideoEditor functionality."""

    def test_export_profiles_exist(self):
        """Test all export profiles are defined."""
        profiles = VideoEditor.EXPORT_PROFILES

        expected = [
            "youtube-1080p", "youtube-4k", "tiktok",
            "instagram-reel", "instagram-square", "facebook",
            "vimeo", "broadcast"
        ]

        for exp in expected:
            assert exp in profiles, f"Missing profile: {exp}"

        # Check profile structure
        for name, profile in profiles.items():
            assert isinstance(profile, ExportProfile)
            assert profile.resolution[0] > 0
            assert profile.resolution[1] > 0
            assert profile.fps > 0
            assert profile.codec
            assert profile.bitrate

    def test_youtube_1080p_profile(self):
        """Test YouTube 1080p profile values."""
        profile = VideoEditor.EXPORT_PROFILES["youtube-1080p"]
        assert profile.resolution == (1920, 1080)
        assert profile.fps == 30
        assert profile.codec == "libx264"
        assert profile.bitrate == "8000k"
        assert profile.audio_bitrate == "128k"

    def test_tiktok_profile(self):
        """Test TikTok profile values (vertical)."""
        profile = VideoEditor.EXPORT_PROFILES["tiktok"]
        assert profile.resolution == (1080, 1920)  # Vertical
        assert profile.fps == 30

    def test_instagram_reel_profile(self):
        """Test Instagram Reel profile."""
        profile = VideoEditor.EXPORT_PROFILES["instagram-reel"]
        assert profile.resolution == (1080, 1920)  # Vertical

    def test_4k_profile(self):
        """Test 4K profile."""
        profile = VideoEditor.EXPORT_PROFILES["youtube-4k"]
        assert profile.resolution == (3840, 2160)
        assert profile.fps == 60
        assert profile.bitrate == "45000k"


class TestExportProfile:
    """Test ExportProfile dataclass."""

    def test_export_profile_creation(self):
        """Test creating export profile."""
        profile = ExportProfile(
            name="Test",
            resolution=(1280, 720),
            fps=30,
            bitrate="5000k",
            codec="libx264",
            audio_bitrate="128k",
            preset="fast",
            crf=23
        )
        assert profile.name == "Test"
        assert profile.resolution == (1280, 720)
        assert profile.fps == 30
        assert profile.crf == 23


if __name__ == "__main__":
    pytest.main([__file__, "-v"])