"""
Professional Video Editing Studio - Effects Processor
"""

import subprocess
from dataclasses import dataclass
from typing import Dict, Any, Optional, List
from pathlib import Path


@dataclass
class EffectSettings:
    """Color grading and effect settings."""
    exposure: float = 0.0          # -5.0 to +5.0
    contrast: float = 1.0          # 0.0 to 3.0
    saturation: float = 1.0        # 0.0 to 2.0
    highlights: float = 0.0        # -100 to 100
    shadows: float = 0.0           # -100 to 100
    temperature: int = 0           # -100 to 100 (Kelvin offset)
    tint: int = 0                  # -100 to 100 (green-magenta)
    vignette: float = 0.0          # 0.0 to 1.0
    sharpen: float = 0.0           # 0.0 to 2.0
    grain: float = 0.0             # 0.0 to 1.0
    lut_path: Optional[str] = None


class EffectsProcessor:
    """Process video effects and color grading."""

    def __init__(self, ffmpeg_path: str = "ffmpeg"):
        self.ffmpeg_path = ffmpeg_path

    def apply_color_grade(self, input_path: str, output_path: str, settings: EffectSettings) -> bool:
        """Apply color grading to video."""
        filters = []

        # Basic color adjustments
        if settings.exposure != 0:
            filters.append(f"eq=brightness={settings.exposure/5.0}")
        if settings.contrast != 1.0:
            filters.append(f"eq=contrast={settings.contrast}")
        if settings.saturation != 1.0:
            filters.append(f"eq=saturation={settings.saturation}")
        if settings.highlights != 0 or settings.shadows != 0:
            # Use colorbalance for highlights/shadows
            hl = settings.highlights / 100.0
            sh = settings.shadows / 100.0
            filters.append(f"colorbalance=rs={hl}:gs={hl}:bs={hl}:rm={sh}:gm={sh}:bm={sh}")
        if settings.temperature != 0:
            # Temperature adjustment via colorbalance
            temp = settings.temperature / 100.0
            filters.append(f"colorbalance=rs={temp}:gs=0:bs={-temp}")
        if settings.tint != 0:
            tint = settings.tint / 100.0
            filters.append(f"colorbalance=rs=0:gs={tint}:bs=0")

        # Vignette
        if settings.vignette > 0:
            filters.append(f"vignette=PI/4*{settings.vignette}")

        # Sharpen
        if settings.sharpen > 0:
            filters.append(f"unsharp=5:5:{settings.sharpen}:5:5:0.0")

        # Film grain
        if settings.grain > 0:
            filters.append(f"noise=alls={int(settings.grain * 20)}:allf=t+u")

        # LUT
        if settings.lut_path:
            filters.append(f"lut3d='{settings.lut_path}'")

        filter_string = ",".join(filters) if filters else "null"

        cmd = [
            "ffmpeg", "-y",
            "-i", input_path,
            "-vf", filter_string,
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

    def apply_creative_effect(self, input_path: str, output_path: str, effect: str, intensity: float = 1.0) -> bool:
        """Apply creative effects."""
        filters = []

        if effect == "film_grain":
            filters.append(f"noise=alls={int(intensity * 20)}:allf=t+u")
        elif effect == "vhs":
            filters.append("geq='if(gt(random(0),0.95),128,lt(X,W/2)*255+gt(X,W/2)*128):128:128'")
            filters.append("noise=alls=10:allf=t+u")
        elif effect == "bloom":
            filters.append(f"gblur=sigma={intensity * 10}")
            filters.append("blend=all_mode=screen:all_opacity=0.5")
        elif effect == "vignette":
            filters.append(f"vignette=PI/4*{intensity}")
        elif effect == "chromatic_aberration":
            filters.append("geq='r(X+2,Y):g(X,Y):b(X-2,Y)'")
        elif effect == "motion_blur":
            filters.append(f"minterpolate=fps=60:mi_mode=blend")

        if not filters:
            return False

        filter_string = ",".join(filters)

        cmd = [
            "ffmpeg", "-y",
            "-i", input_path,
            "-vf", filter_string,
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

    def chroma_key(self, input_path: str, output_path: str, color: str = "#00ff00", tolerance: float = 0.1, edge_feather: float = 2.0) -> bool:
        """Remove green/blue screen background."""
        # Convert hex color to RGB
        color = color.lstrip("#")
        r = int(color[0:2], 16)
        g = int(color[2:4], 16)
        b = int(color[4:6], 16)

        tolerance_val = int(tolerance * 255)
        feather = int(edge_feather)

        filter_string = f"chromakey={r}:{g}:{b}:{tolerance_val}:{feather}"

        cmd = [
            "ffmpeg", "-y",
            "-i", input_path,
            "-vf", filter_string,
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

    def stabilize(self, input_path: str, output_path: str, method: str = "euclidean", crop: float = 1.0) -> bool:
        """Stabilize shaky footage using vidstab."""
        # First pass - detect transforms
        transforms_file = f"{output_path}.trf"

        cmd1 = [
            "ffmpeg", "-y",
            "-i", input_path,
            "-vf", f"vidstabdetect=stepsize=6:shakiness=8:accuracy=9:result={transforms_file}",
            "-f", "null", "-"
        ]

        try:
            result1 = subprocess.run(cmd1, capture_output=True, text=True, timeout=300)
            if result1.returncode != 0:
                return False
        except subprocess.TimeoutExpired:
            return False

        # Second pass - apply stabilization
        zoom = "0" if crop >= 1.0 else str(int((1.0 - crop) * 100))

        cmd2 = [
            "ffmpeg", "-y",
            "-i", input_path,
            "-vf", f"vidstabtransform=input={transforms_file}:zoom={zoom}:smoothing=30",
            "-c:v", "libx264",
            "-preset", "medium",
            "-crf", "20",
            "-c:a", "copy",
            output_path
        ]

        try:
            result2 = subprocess.run(cmd2, capture_output=True, text=True, timeout=300)
            return result2.returncode == 0
        except subprocess.TimeoutExpired:
            return False


# Predefined effect presets
EFFECT_PRESETS = {
    "cinematic": EffectSettings(
        contrast=1.15,
        saturation=0.9,
        highlights=-20,
        shadows=10,
        temperature=-100,
        vignette=0.3,
        grain=0.15
    ),
    "vintage": EffectSettings(
        contrast=0.85,
        saturation=0.7,
        exposure=-0.5,
        highlights=-30,
        temperature=-200,
        tint=50,
        vignette=0.5,
        grain=0.4
    ),
    "neon": EffectSettings(
        contrast=1.3,
        saturation=1.5,
        highlights=20,
        shadows=-10,
        temperature=100,
        sharpen=0.5
    ),
    "monochrome": EffectSettings(
        saturation=0.0,
        contrast=1.2,
        highlights=10,
        shadows=-5,
        grain=0.1
    ),
    "warm": EffectSettings(
        temperature=200,
        saturation=1.1,
        contrast=1.05
    ),
    "cool": EffectSettings(
        temperature=-200,
        saturation=0.9,
        contrast=1.05
    ),
}