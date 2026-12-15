"""
Professional Video Editing Studio - Chroma Key (Green Screen)
"""

import subprocess
import tempfile
from pathlib import Path
from typing import Optional, Tuple, Dict, Any
from dataclasses import dataclass


@dataclass
class ChromaKeySettings:
    """Chroma key configuration."""
    key_color: str = "#00ff00"        # Hex color to key out
    similarity: float = 0.1           # Color similarity threshold (0-1)
    blend: float = 0.0                # Blend with background (0-1)
    spill_reduction: float = 0.5      # Green spill reduction (0-1)
    edge_feather: float = 2.0         # Edge feathering in pixels
    despill: bool = True              # Enable despill
    alpha_threshold: float = 0.0      # Alpha threshold for hard edges


class ChromaKeyer:
    """Chroma key (green/blue screen) removal."""

    def __init__(self, ffmpeg_path: str = "ffmpeg"):
        self.ffmpeg_path = ffmpeg_path

    def hex_to_rgb(self, hex_color: str) -> Tuple[int, int, int]:
        """Convert hex color to RGB."""
        hex_color = hex_color.lstrip("#")
        return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))

    def key_out(self, input_path: str, output_path: str,
                settings: ChromaKeySettings = None,
                background_path: Optional[str] = None) -> bool:
        """Remove chroma key color and optionally composite over background."""
        if settings is None:
            settings = ChromaKeySettings()

        r, g, b = self.hex_to_rgb(settings.key_color)
        similarity = int(settings.similarity * 255)
        blend = settings.blend
        edge_feather = int(settings.edge_feather)

        # Build chromakey filter
        chromakey_filter = (
            f"chromakey={r}:{g}:{b}:{similarity}:{blend}"
        )

        if settings.despill:
            # Add despill filter
            despill_filter = f"despill={r}:{g}:{b}:{settings.spill_reduction}"
            filter_chain = f"{chromakey_filter},{despill_filter}"
        else:
            filter_chain = chromakey_filter

        if settings.edge_feather > 0:
            filter_chain += f",geq='if(gt(alpha(X,Y),{settings.alpha_threshold*255}),255,0)'"

        # If background provided, composite
        if background_path:
            cmd = [
                self.ffmpeg_path, "-y",
                "-i", input_path,
                "-i", background_path,
                "-filter_complex",
                f"[0:v]{filter_chain}[keyed];"
                f"[1:v]scale={self._get_video_width(input_path)}:{self._get_video_height(input_path)}[bg];"
                f"[bg][keyed]overlay=0:0",
                "-c:v", "libx264",
                "-preset", "medium",
                "-crf", "20",
                "-c:a", "copy",
                output_path
            ]
        else:
            # Just output with alpha channel
            cmd = [
                self.ffmpeg_path, "-y",
                "-i", input_path,
                "-vf", filter_chain,
                "-c:v", "libx264",
                "-preset", "medium",
                "-crf", "20",
                "-pix_fmt", "yuva420p",
                "-c:a", "copy",
                output_path
            ]

        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
            return result.returncode == 0
        except subprocess.TimeoutExpired:
            return False

    def _get_video_width(self, path: str) -> int:
        """Get video width."""
        cmd = [
            self.ffmpeg_path,
            "-i", path,
            "-v", "quiet",
            "-show_entries", "stream=width",
            "-of", "csv=p=0"
        ]
        result = subprocess.run(cmd, capture_output=True, text=True)
        try:
            return int(result.stdout.strip())
        except:
            return 1920

    def _get_video_height(self, path: str) -> int:
        """Get video height."""
        cmd = [
            self.ffmpeg_path,
            "-i", path,
            "-v", "quiet",
            "-show_entries", "stream=height",
            "-of", "csv=p=0"
        ]
        result = subprocess.run(cmd, capture_output=True, text=True)
        try:
            return int(result.stdout.strip())
        except:
            return 1080

    def auto_detect_key_color(self, input_path: str, sample_region: str = "top-left") -> Optional[str]:
        """Auto-detect key color from video frame."""
        # Extract a frame and analyze corner pixels
        with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as tmp:
            frame_path = tmp.name

        try:
            # Extract first frame
            cmd = [
                self.ffmpeg_path, "-y",
                "-i", input_path,
                "-vframes", "1",
                "-vf", "scale=320:180",
                frame_path
            ]
            result = subprocess.run(cmd, capture_output=True, text=True)
            if result.returncode != 0:
                return None

            # Analyze with PIL
            from PIL import Image
            img = Image.open(frame_path)
            img = img.convert("RGB")

            # Sample corners
            w, h = img.size
            corners = [
                (10, 10),           # top-left
                (w-10, 10),         # top-right
                (10, h-10),         # bottom-left
                (w-10, h-10)        # bottom-right
            ]

            # Get most common color in corners
            colors = [img.getpixel(c) for c in corners]
            # Find dominant color (simple approach - most frequent)
            from collections import Counter
            color_counts = Counter(colors)
            dominant = color_counts.most_common(1)[0][0]

            return f"#{dominant[0]:02x}{dominant[1]:02x}{dominant[2]:02x}"

        except Exception:
            return None
        finally:
            try:
                Path(frame_path).unlink()
            except:
                pass

    def create_difference_key(self, input_path: str, clean_plate_path: str,
                              output_path: str, threshold: float = 0.1) -> bool:
        """Create key using difference from clean plate (no green screen needed)."""
        cmd = [
            self.ffmpeg_path, "-y",
            "-i", input_path,
            "-i", clean_plate_path,
            "-filter_complex",
            f"[0:v][1:v]blend=all_mode=difference:all_opacity=1,"
            f"geq='if(gt(lum(X,Y),{threshold*255}),255,0):0:0:0'",
            "-c:v", "libx264",
            "-preset", "medium",
            "-crf", "20",
            "-pix_fmt", "yuva420p",
            "-c:a", "copy",
            output_path
        ]
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
            return result.returncode == 0
        except subprocess.TimeoutExpired:
            return False


# Common key color presets
KEY_COLOR_PRESETS = {
    "green": "#00ff00",
    "blue": "#0000ff",
    "red": "#ff0000",
    "yellow": "#ffff00",
    "magenta": "#ff00ff",
    "cyan": "#00ffff",
}