"""
Professional Video Editing Studio - Video Stabilization
"""

import subprocess
import tempfile
from pathlib import Path
from typing import Optional, Dict, Any
from dataclasses import dataclass
import json


@dataclass
class StabilizationSettings:
    """Stabilization configuration."""
    method: str = "euclidean"       # euclidean, subpixel, translation
    crop: float = 1.0               # 0.0 to 1.0, zoom factor
    shakiness: int = 8              # 1-10, shakiness level
    accuracy: int = 9               # 1-10, detection accuracy
    stepsize: int = 6               # step size for detection
    mincontrast: float = 0.3        # minimum contrast for features
    smoothing: int = 30             # smoothing window
    zoom: float = 0.0               # zoom percentage (negative = zoom out)
    optzoom: int = 2                # optimal zoom (0=none, 1=auto, 2=auto+crop)
    tripod: bool = False            # tripod mode (minimal movement)


class Stabilizer:
    """Video stabilization using vidstab."""

    def __init__(self, ffmpeg_path: str = "ffmpeg"):
        self.ffmpeg_path = ffmpeg_path

    def analyze(self, input_path: str, output_transforms: str,
                settings: StabilizationSettings = None) -> bool:
        """First pass - analyze video and generate transform data."""
        if settings is None:
            settings = StabilizationSettings()

        cmd = [
            self.ffmpeg_path, "-y",
            "-i", input_path,
            "-vf", f"vidstabdetect="
                   f"stepsize={settings.stepsize}:"
                   f"shakiness={settings.shakiness}:"
                   f"accuracy={settings.accuracy}:"
                   f"mincontrast={settings.mincontrast}:"
                   f"result={output_transforms}",
            "-f", "null", "-"
        ]

        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
            return result.returncode == 0
        except subprocess.TimeoutExpired:
            return False

    def apply(self, input_path: str, output_path: str,
              transforms_file: str, settings: StabilizationSettings = None) -> bool:
        """Second pass - apply stabilization using transform data."""
        if settings is None:
            settings = StabilizationSettings()

        zoom = settings.zoom if settings.zoom != 0 else "0"
        optzoom = settings.optzoom if settings.optzoom > 0 else "0"

        cmd = [
            self.ffmpeg_path, "-y",
            "-i", input_path,
            "-vf", f"vidstabtransform="
                   f"input={transforms_file}:"
                   f"smoothing={settings.smoothing}:"
                   f"zoom={zoom}:"
                   f"optzoom={optzoom}:"
                   f"tripod={'1' if settings.tripod else '0'}",
            "-c:v", "libx264",
            "-preset", "medium",
            "-crf", "20",
            "-c:a", "copy",
            output_path
        ]

        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
            return result.returncode == 0
        except subprocess.TimeoutExpired:
            return False

    def stabilize(self, input_path: str, output_path: str,
                  settings: StabilizationSettings = None) -> bool:
        """Complete stabilization in one call (two passes)."""
        with tempfile.NamedTemporaryFile(suffix=".trf", delete=False) as tmp:
            transforms_file = tmp.name

        try:
            # Pass 1: Analyze
            if not self.analyze(input_path, transforms_file, settings):
                return False

            # Pass 2: Apply
            if not self.apply(input_path, output_path, transforms_file, settings):
                return False

            return True
        finally:
            # Cleanup
            try:
                Path(transforms_file).unlink()
            except:
                pass

    def stabilize_gpu(self, input_path: str, output_path: str,
                      settings: StabilizationSettings = None) -> bool:
        """GPU-accelerated stabilization (requires NVIDIA GPU with NVENC)."""
        if settings is None:
            settings = StabilizationSettings()

        # Use vidstab with CUDA
        with tempfile.NamedTemporaryFile(suffix=".trf", delete=False) as tmp:
            transforms_file = tmp.name

        try:
            # Pass 1: Analyze (CPU)
            if not self.analyze(input_path, transforms_file, settings):
                return False

            # Pass 2: Apply with GPU
            cmd = [
                self.ffmpeg_path, "-y",
                "-hwaccel", "cuda",
                "-i", input_path,
                "-vf", f"vidstabtransform="
                       f"input={transforms_file}:"
                       f"smoothing={settings.smoothing}:"
                       f"zoom={settings.zoom}:"
                       f"optzoom={settings.optzoom}",
                "-c:v", "h264_nvenc",
                "-preset", "medium",
                "-cq", "23",
                "-c:a", "copy",
                output_path
            ]

            result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
            return result.returncode == 0
        finally:
            try:
                Path(transforms_file).unlink()
            except:
                pass

    def get_stabilization_info(self, input_path: str) -> Dict[str, Any]:
        """Get video info for stabilization planning."""
        cmd = [
            self.ffmpeg_path,
            "-i", input_path,
            "-v", "quiet",
            "-show_entries", "stream=width,height,r_frame_rate,duration,codec_name",
            "-of", "json"
        ]
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            return {}

        info = json.loads(result.stdout)
        stream = info["streams"][0]

        return {
            "width": int(stream["width"]),
            "height": int(stream["height"]),
            "fps": eval(stream["r_frame_rate"]),
            "duration": float(stream["duration"]),
            "codec": stream["codec_name"]
        }

    def estimate_stabilization_quality(self, input_path: str) -> Dict[str, Any]:
        """Estimate how well the video can be stabilized."""
        info = self.get_stabilization_info(input_path)

        # Heuristics based on video properties
        width = info.get("width", 1920)
        height = info.get("height", 1080)
        fps = info.get("fps", 30)
        duration = info.get("duration", 10)

        # Resolution factor
        if width >= 3840:
            res_factor = 1.0
        elif width >= 1920:
            res_factor = 0.9
        else:
            res_factor = 0.7

        # FPS factor
        if fps >= 60:
            fps_factor = 1.0
        elif fps >= 30:
            fps_factor = 0.9
        else:
            fps_factor = 0.7

        # Duration factor
        if duration >= 10:
            dur_factor = 1.0
        elif duration >= 5:
            dur_factor = 0.8
        else:
            dur_factor = 0.6

        quality_score = res_factor * fps_factor * dur_factor

        return {
            "quality_score": quality_score,
            "estimated_crop_loss": 1.0 - quality_score * 0.15,
            "recommended_settings": {
                "method": "subpixel" if quality_score > 0.8 else "euclidean",
                "shakiness": 5 if quality_score > 0.8 else 8,
                "accuracy": 9 if quality_score > 0.8 else 7,
                "smoothing": 30 if quality_score > 0.8 else 15
            }
        }


# Preset configurations
STABILIZATION_PRESETS = {
    "mild": StabilizationSettings(
        method="euclidean",
        shakiness=5,
        accuracy=7,
        smoothing=15,
        crop=0.95
    ),
    "standard": StabilizationSettings(
        method="euclidean",
        shakiness=8,
        accuracy=9,
        smoothing=30,
        crop=1.0
    ),
    "strong": StabilizationSettings(
        method="subpixel",
        shakiness=10,
        accuracy=10,
        smoothing=60,
        crop=1.0
    ),
    "tripod": StabilizationSettings(
        method="euclidean",
        shakiness=2,
        accuracy=5,
        smoothing=5,
        tripod=True,
        crop=0.98
    ),
    "action_cam": StabilizationSettings(
        method="subpixel",
        shakiness=10,
        accuracy=10,
        smoothing=60,
        crop=1.05,
        optzoom=2
    ),
    "drone": StabilizationSettings(
        method="euclidean",
        shakiness=6,
        accuracy=8,
        smoothing=20,
        crop=1.0
    ),
}