"""
Professional Video Editing Studio - Composition Tests
"""

import pytest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))

from scripts.composition import Composition, Track


class TestComposition:
    """Test Composition functionality."""

    def setup_method(self):
        """Set up test fixtures."""
        self.comp = Composition(width=1920, height=1080, fps=30)

    def test_composition_creation(self):
        """Test basic composition creation."""
        assert self.comp.width == 1920
        assert self.comp.height == 1080
        assert self.comp.fps == 30
        assert len(self.comp.tracks) == 0

    def test_add_video_track(self):
        """Test adding video track."""
        track = self.comp.add_track("main_video", "video")
        assert track.name == "main_video"
        assert track.track_type == "video"
        assert "main_video" in self.comp.tracks

    def test_add_audio_track(self):
        """Test adding audio track."""
        track = self.comp.add_track("music", "audio", volume=0.5)
        assert track.track_type == "audio"
        assert track.volume == 0.5

    def test_add_subtitle_track(self):
        """Test adding subtitle track."""
        track = self.comp.add_track("subs", "subtitle")
        assert track.track_type == "subtitle"

    def test_add_clip_to_track(self):
        """Test adding clip to track."""
        self.comp.add_track("video1", "video")
        self.comp.add_clip_to_track("video1", "clip.mp4", start=0.0, duration=10.0)
        track = self.comp.tracks["video1"]
        assert len(track.clips) == 1
        assert track.clips[0]["path"] == "clip.mp4"
        assert track.clips[0]["start"] == 0.0
        assert track.clips[0]["duration"] == 10.0

    def test_add_video_convenience(self):
        """Test add_video convenience method."""
        self.comp.add_video("main", "footage.mp4", position=(100, 100), start=0.0, duration=5.0)
        assert "main" in self.comp.tracks
        assert self.comp.tracks["main"].track_type == "video"
        assert len(self.comp.tracks["main"].clips) == 1
        clip = self.comp.tracks["main"].clips[0]
        assert clip["position"] == (100, 100)

    def test_add_audio_convenience(self):
        """Test add_audio convenience method."""
        self.comp.add_audio("music", "song.mp3", start=0.0, volume=0.3, fade_in=2.0, fade_out=3.0)
        assert "music" in self.comp.tracks
        assert self.comp.tracks["music"].track_type == "audio"
        clip = self.comp.tracks["music"].clips[0]
        assert clip["volume"] == 0.3
        assert clip["fade_in"] == 2.0
        assert clip["fade_out"] == 3.0

    def test_duration_tracking(self):
        """Test composition duration updates."""
        self.comp.add_video("v1", "clip1.mp4", start=0.0, duration=10.0)
        self.comp.add_video("v2", "clip2.mp4", start=5.0, duration=10.0)
        assert self.comp.duration == 15.0  # max end time

    def test_get_info(self):
        """Test get_info method."""
        self.comp.add_video("v1", "clip.mp4", duration=10.0)
        self.comp.add_audio("a1", "audio.mp3", duration=10.0)
        info = self.comp.get_info()
        assert info["width"] == 1920
        assert info["height"] == 1080
        assert info["duration"] == 10.0
        assert len(info["tracks"]) == 2
        assert info["tracks"]["v1"]["type"] == "video"
        assert info["tracks"]["a1"]["type"] == "audio"


class TestTrack:
    """Test Track dataclass."""

    def test_track_creation(self):
        """Test track creation."""
        track = Track(name="test", track_type="video")
        assert track.name == "test"
        assert track.track_type == "video"
        assert track.volume == 1.0
        assert track.muted is False
        assert track.clips == []


if __name__ == "__main__":
    pytest.main([__file__, "-v"])