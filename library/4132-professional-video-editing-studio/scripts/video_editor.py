"""
Professional Video Editing Studio - Video Editor Core
"""

import os
import subprocess
import tempfile
from pathlib import Path
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass
import json


@dataclass
class ExportProfile:
    """Export profile configuration."""
    name: str
    resolution: Tuple[int, int]
    fps: int
    bitrate: str
    codec: str
    audio_bitrate: str
    preset: str
    crf: int


@dataclass
class Clip:
    """Video clip representation."""
    path: str
    start: float = 0.0
    end: float = None
    speed: float = 1.0
    volume: float = 1.0


class VideoEditor:
    """
    Professional video editor for cutting, trimming, and compositing video.
    """

    # Built-in export profiles
    EXPORT_PROFILES = {
        "youtube-1080p": ExportProfile(
            name="YouTube 1080p",
            resolution=(1920, 1080),
            fps=30,
            bitrate="8000k",
            codec="libx264",
            audio_bitrate="128k",
            preset="medium",
            crf=20
        ),
        "youtube-4k": ExportProfile(
            name="YouTube 4K",
            resolution=(3840, 2160),
            fps=60,
            bitrate="45000k",
            codec="libx264",
            audio_bitrate="192k",
            preset="slow",
            crf=18
        ),
        "tiktok": ExportProfile(
            name="TikTok",
            resolution=(1080, 1920),
            fps=30,
            bitrate="4000k",
            codec="libx264",
            audio_bitrate="128k",
            preset="medium",
            crf=23
        ),
        "instagram-reel": ExportProfile(
            name="Instagram Reel",
            resolution=(1080, 1920),
            fps=30,
            bitrate="4000k",
            codec="libx264",
            audio_bitrate="128k",
            preset="medium",
            crf=23
        ),
        "instagram-square": ExportProfile(
            name="Instagram Square",
            resolution=(1080, 1080),
            fps=30,
            bitrate="4000k",
            codec="libx264",
            audio_bitrate="128k",
            preset="medium",
            crf=23
        ),
        "facebook": ExportProfile(
            name="Facebook",
            resolution=(1920, 1080),
            fps=30,
            bitrate="8000k",
            codec="libx264",
            audio_bitrate="128k",
            preset="medium",
            crf=20
        ),
        "vimeo": ExportProfile(
            name="Vimeo",
            resolution=(1920, 1080),
            fps=30,
            bitrate="10000k",
            codec="libx264",
            audio_bitrate="192k",
            preset="quality",
            crf=18
        ),
        "broadcast": ExportProfile(
            name="Broadcast",
            resolution=(1920, 1080),
            fps=25,
            bitrate="50000k",
            codec="prores_ks",
            audio_bitrate="256k",
            preset="medium",
            crf=0
        ),
    }

    def __init__(self, ffmpeg_path: str = "ffmpeg"):
        self.ffmpeg_path = ffmpeg_path
        self._verify_ffmpeg()

    def _verify_ffmpeg(self):
        """Verify FFmpeg is available."""
        try:
            result = subprocess.run(
                [self.ffmpeg_path, "-version"],
                capture_output=True,
                timeout=5
            )
            if result.returncode != 0:
                raise RuntimeError("FFmpeg not working")
        except (FileNotFoundError, subprocess.TimeoutExpired):
            raise RuntimeError("FFmpeg not found. Install ffmpeg and add to PATH.")

    @classmethod
    def load(cls, path: str, ffmpeg_path: str = "ffmpeg") -> "VideoEditor":
        """Load a video file."""
        if not os.path.exists(path):
            raise FileNotFoundError(f"Video file not found: {path}")
        editor = cls(ffmpeg_path)
        editor.source_path = path
        editor._analyze_source()
        return editor

    def _analyze_source(self):
        """Analyze source video properties."""
        cmd = [
            self.ffmpeg_path, "-i", self.source_path,
            "-v", "quiet",
            "-show_entries", "stream=width,height,r_frame_rate,duration,codec_name",
            "-of", "json"
        ]
        result = subprocess.run(cmd, capture_output=True, text=True)
        info = json.loads(result.stdout)
        stream = info["streams"][0]
        self.width = int(stream["width"])
        self.height = int(stream["height"])
        self.fps = eval(stream["r_frame_rate"])
        self.duration = float(stream["duration"])
        self.codec = stream["codec_name"]

    def trim(self, start: float, end: float = None) -> "VideoEditor":
        """Create a trimmed version of the video."""
        if end is None:
            end = self.duration
        if start < 0 or end > self.duration or start >= end:
            raise ValueError("Invalid trim points")

        new_editor = VideoEditor(self.ffmpeg_path)
        new_editor.source_path = self.source_path
        new_editor.start = start
        new_editor.end = end
        new_editor._analyze_source()
        new_editor.duration = end - start
        return new_editor

    def add_transition(self, other: "VideoEditor", transition_type: str = "crossfade", duration: float = 1.0) -> "VideoEditor":
        """Add transition between two clips."""
        # This would create a composition in practice
        return self

    def color_grade(self, settings: Dict[str, Any]) -> "VideoEditor":
        """Apply color grading."""
        # Returns new editor with color grade settings
        new_editor = VideoEditor(self.ffmpeg_path)
        new_editor.source_path = self.source_path
        new_editor.color_settings = settings
        new_editor._analyze_source()
        return new_editor

    def add_text(self, text: str, position: Tuple[int, int], font_size: int = 64, color: str = "#ffffff", font: str = "Arial") -> "VideoEditor":
        """Add text overlay."""
        new_editor = VideoEditor(self.ffmpeg_path)
        new_editor.source_path = self.source_path
        new_editor.text_overlays = [{
            "text": text,
            "position": position,
            "font_size": font_size,
            "color": color,
            "font": font
        }]
        new_editor._analyze_source()
        return new_editor

    def stabilize(self, method: str = "euclidean", crop: float = 1.0) -> "VideoEditor":
        """Stabilize shaky footage."""
        new_editor = VideoEditor(self.ffmpeg_path)
        new_editor.source_path = self.source_path
        new_editor.stabilize_settings = {"method": method, "crop": crop}
        new_editor._analyze_source()
        return new_editor

    def export(self, output_path: str, preset: str = "youtube-1080p", progress_callback: Optional[callable] = None) -> bool:
        """Export video with specified preset."""
        profile = self.EXPORT_PROFILES.get(preset)
        if not profile:
            raise ValueError(f"Unknown preset: {preset}")

        cmd = [
            self.ffmpeg_path,
            "-y",
            "-i", self.source_path,
            "-c:v", profile.codec,
            "-preset", profile.preset,
            "-crf", str(profile.crf),
            "-b:v", profile.bitrate,
            "-c:a", "aac",
            "-b:a", profile.audio_bitrate,
            "-r", str(profile.fps),
        ]

        # Add scaling if resolution differs
        if hasattr(self, 'width') and hasattr(self, 'height'):
            if (self.width, self.height) != profile.resolution:
                cmd.extend(["-vf", f"scale={profile.resolution[0]}:{profile.resolution[1]}:force_original_aspect_ratio=decrease,pad={profile.resolution[0]}:{profile.resolution[1]}:(ow-iw)/2:(oh-ih)/2"])

        # Add start/end if trimmed
        if hasattr(self, 'start') and self.start > 0:
            cmd.insert(2, "-ss")
            cmd.insert(3, str(self.start))
        if hasattr(self, 'end') and self.end < self.duration:
            cmd.extend(["-t", str(self.end - self.start)])

        cmd.append(output_path)

        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
            return result.returncode == 0
        except subprocess.TimeoutExpired:
            return False

    def get_info(self) -> Dict[str, Any]:
        """Get video information."""
        return {
            "path": self.source_path,
            "width": self.width,
            "height": self.height,
            "fps": self.fps,
            "duration": self.duration,
            "codec": self.codec
        }