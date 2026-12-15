"""
Advanced 2D Animation Studio - Video Renderer
"""

import os
import subprocess
import tempfile
from pathlib import Path
from typing import Dict, Any, Optional, Callable
from dataclasses import dataclass
import json

from .project import AnimationProject
from .scene import Scene, LayerType
from .character import Character


@dataclass
class RenderStats:
    """Statistics from a render operation."""
    frames_rendered: int = 0
    total_frames: int = 0
    render_time: float = 0.0
    encoding_time: float = 0.0
    errors: List[str] = None

    def __post_init__(self):
        if self.errors is None:
            self.errors = []


class VideoRenderer:
    """
    Renders animation projects to video files using FFmpeg.
    Supports multiple export profiles and quality settings.
    """

    def __init__(self, config):
        self.config = config
        self.ffmpeg_path = self._find_ffmpeg()

    def _find_ffmpeg(self) -> str:
        """Find FFmpeg executable."""
        # Check common locations
        candidates = [
            "ffmpeg",
            "ffmpeg.exe",
            "/usr/bin/ffmpeg",
            "/usr/local/bin/ffmpeg",
            "C:\\ffmpeg\\bin\\ffmpeg.exe",
        ]
        for candidate in candidates:
            try:
                result = subprocess.run([candidate, "-version"], capture_output=True)
                if result.returncode == 0:
                    return candidate
            except FileNotFoundError:
                continue
        return "ffmpeg"  # Default to PATH

    def render(
        self,
        project: AnimationProject,
        output_path: str,
        export_config: Dict[str, Any],
        quality_config: Dict[str, Any],
        progress_callback: Optional[Callable[[float, str], None]] = None
    ) -> bool:
        """
        Render a project to video.

        Args:
            project: AnimationProject to render
            output_path: Output file path
            export_config: Export profile configuration
            quality_config: Quality preset configuration
            progress_callback: Optional callback(progress: float, status: str)

        Returns:
            True if successful
        """
        try:
            width = export_config.get("width", 1920)
            height = export_config.get("height", 1080)
            fps = export_config.get("fps", 30)
            codec = export_config.get("codec", "libx264")
            bitrate = export_config.get("bitrate", "8000k")
            preset = export_config.get("preset", "medium")
            crf = export_config.get("crf", 20)
            audio_bitrate = export_config.get("audio_bitrate", "128k")
            pixel_format = export_config.get("pixel_format", "yuv420p")

            # Apply quality scaling
            resolution_scale = quality_config.get("resolution_scale", 1.0)
            render_width = int(width * resolution_scale)
            render_height = int(height * resolution_scale)
            render_fps = int(fps * quality_config.get("fps", 30) / 30)

            total_frames = int(project.duration * render_fps)

            if progress_callback:
                progress_callback(0.0, "Initializing render...")

            # Create temporary directory for frames
            with tempfile.TemporaryDirectory() as temp_dir:
                frames_dir = Path(temp_dir) / "frames"
                frames_dir.mkdir()

                # Render frames
                if progress_callback:
                    progress_callback(0.1, "Rendering frames...")

                frame_files = self._render_frames(
                    project=project,
                    frames_dir=frames_dir,
                    width=render_width,
                    height=render_height,
                    fps=render_fps,
                    total_frames=total_frames,
                    progress_callback=lambda p, s: progress_callback(0.1 + p * 0.7, s) if progress_callback else None
                )

                if not frame_files:
                    raise RuntimeError("No frames rendered")

                # Encode video
                if progress_callback:
                    progress_callback(0.8, "Encoding video...")

                success = self._encode_video(
                    frame_files=frame_files,
                    output_path=output_path,
                    fps=render_fps,
                    codec=codec,
                    bitrate=bitrate,
                    preset=preset,
                    crf=crf,
                    audio_bitrate=audio_bitrate,
                    pixel_format=pixel_format,
                    project=project,
                    export_config=export_config
                )

                if progress_callback:
                    progress_callback(1.0, "Complete" if success else "Failed")

                return success

        except Exception as e:
            print(f"Render error: {e}")
            if progress_callback:
                progress_callback(1.0, f"Error: {e}")
            return False

    def _render_frames(
        self,
        project: AnimationProject,
        frames_dir: Path,
        width: int,
        height: int,
        fps: int,
        total_frames: int,
        progress_callback: Optional[Callable[[float, str], None]] = None
    ) -> list:
        """
        Render individual frames using a combination of PIL and Cairo.
        This is a simplified implementation - in production would use Manim or similar.
        """
        frame_files = []

        # For now, create placeholder frames
        # In full implementation, this would use Manim/Cairo to render actual graphics
        try:
            from PIL import Image, ImageDraw, ImageFont
        except ImportError:
            print("PIL not available, creating minimal frames")
            return self._create_minimal_frames(frames_dir, total_frames, width, height)

        for frame_idx in range(total_frames):
            if progress_callback:
                progress_callback(frame_idx / total_frames, f"Rendering frame {frame_idx + 1}/{total_frames}")

            # Calculate current time
            current_time = frame_idx / fps

            # Create frame
            frame = self._render_frame(project, current_time, width, height)
            frame_path = frames_dir / f"frame_{frame_idx:06d}.png"
            frame.save(frame_path)
            frame_files.append(str(frame_path))

        return frame_files

    def _render_frame(
        self,
        project: AnimationProject,
        time: float,
        width: int,
        height: int
    ):
        """Render a single frame at the given time."""
        from PIL import Image, ImageDraw, ImageFont

        # Create base image
        bg_color = project.settings.background_color
        img = Image.new("RGB", (width, height), bg_color)
        draw = ImageDraw.Draw(img)

        # Find active scene
        scene_time = 0.0
        active_scene = None
        for scene in project.scenes:
            if scene_time <= time < scene_time + scene.duration:
                active_scene = scene
                break
            scene_time += scene.duration

        if not active_scene:
            # Past all scenes, show last frame
            active_scene = project.scenes[-1] if project.scenes else None

        if active_scene:
            # Render background
            bg_layers = [l for l in active_scene.layers if l.type == LayerType.BACKGROUND]
            for layer in bg_layers:
                if layer.start_time <= (time - scene_time) < (layer.end_time or float('inf')):
                    # In real implementation, load and draw background image
                    pass

            # Render characters
            char_layers = [l for l in active_scene.layers if l.type == LayerType.CHARACTER]
            for layer in char_layers:
                if layer.start_time <= (time - scene_time) < (layer.end_time or float('inf')):
                    # Draw placeholder for character
                    x, y = layer.position
                    scale = layer.scale
                    draw.ellipse([
                        x - 50 * scale, y - 100 * scale,
                        x + 50 * scale, y + 50 * scale
                    ], fill="#4ecdc4", outline="#ffffff", width=2)

            # Render text
            text_layers = [l for l in active_scene.layers if l.type == LayerType.TEXT]
            for layer in text_layers:
                if layer.start_time <= (time - scene_time) < (layer.end_time or float('inf')):
                    props = layer.properties
                    content = props.get("content", "")
                    font_size = int(props.get("size", 48) * (width / 1920))
                    color = props.get("color", "#ffffff")
                    x, y = layer.position

                    try:
                        font = ImageFont.truetype("arial.ttf", font_size)
                    except:
                        font = ImageFont.load_default()

                    # Calculate text position based on alignment
                    bbox = draw.textbbox((0, 0), content, font=font)
                    text_width = bbox[2] - bbox[0]
                    text_height = bbox[3] - bbox[1]

                    align = props.get("alignment", "center")
                    if align == "center":
                        x -= text_width / 2
                        y -= text_height / 2
                    elif align == "left":
                        y -= text_height / 2
                    elif align == "right":
                        x -= text_width
                        y -= text_height / 2

                    draw.text((x, y), content, fill=color, font=font)

            # Render shapes
            shape_layers = [l for l in active_scene.layers if l.type == LayerType.SHAPE]
            for layer in shape_layers:
                if layer.start_time <= (time - scene_time) < (layer.end_time or float('inf')):
                    props = layer.properties
                    shape_type = props.get("shape_type", "rectangle")
                    size = props.get("size", [100, 100])
                    color = props.get("color", "#ffffff")
                    x, y = layer.position

                    if shape_type == "rectangle":
                        draw.rectangle([x, y, x + size[0], y + size[1]], fill=color)
                    elif shape_type == "circle":
                        draw.ellipse([x, y, x + size[0], y + size[1]], fill=color)

        # Add frame number for debugging
        draw.text((10, 10), f"Frame @ {time:.2f}s", fill="#888888", font=ImageFont.load_default())

        return img

    def _create_minimal_frames(self, frames_dir: Path, total_frames: int, width: int, height: int) -> list:
        """Create minimal placeholder frames when PIL is not available."""
        frame_files = []
        for i in range(total_frames):
            frame_path = frames_dir / f"frame_{i:06d}.png"
            # Create a tiny 1x1 PNG as placeholder
            import base64
            # 1x1 transparent PNG
            png_data = base64.b64decode(
                "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=="
            )
            # Actually create a proper sized image using a simple approach
            with open(frame_path, 'wb') as f:
                f.write(png_data)
            frame_files.append(str(frame_path))
        return frame_files

    def _encode_video(
        self,
        frame_files: list,
        output_path: str,
        fps: int,
        codec: str,
        bitrate: str,
        preset: str,
        crf: int,
        audio_bitrate: str,
        pixel_format: str,
        project: AnimationProject,
        export_config: Dict[str, Any]
    ) -> bool:
        """Encode frames to video using FFmpeg."""
        if not frame_files:
            return False

        frames_dir = Path(frame_files[0]).parent
        frame_pattern = frames_dir / "frame_%06d.png"

        # Build FFmpeg command
        cmd = [
            self.ffmpeg_path,
            "-y",  # Overwrite output
            "-framerate", str(fps),
            "-i", str(frame_pattern),
            "-c:v", codec,
            "-preset", preset,
            "-crf", str(crf),
            "-b:v", bitrate,
            "-pix_fmt", pixel_format,
            "-movflags", "+faststart",
        ]

        # Add audio if project has audio
        audio_inputs = []
        filter_complex = []

        # Collect all audio from scenes
        # For simplicity, we'll skip complex audio mixing in this version

        cmd.append(output_path)

        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
            if result.returncode != 0:
                print(f"FFmpeg error: {result.stderr}")
                return False
            return True
        except subprocess.TimeoutExpired:
            print("FFmpeg encoding timed out")
            return False
        except Exception as e:
            print(f"Encoding error: {e}")
            return False

    def render_preview(
        self,
        project: AnimationProject,
        output_path: str,
        duration: float = 5.0,
        progress_callback: Optional[Callable[[float, str], None]] = None
    ) -> bool:
        """Render a short preview of the project."""
        # Create a temporary project with limited duration
        preview_project = AnimationProject(
            title=f"{project.title} (Preview)",
            duration=min(duration, project.duration),
            settings=project.settings.__dict__,
            studio=project.studio
        )
        preview_project.scenes = project.scenes[:1]  # Just first scene

        export_config = {
            "width": 1280,
            "height": 720,
            "fps": 24,
            "codec": "libx264",
            "bitrate": "2000k",
            "preset": "fast",
            "crf": 28,
            "audio_bitrate": "96k",
            "pixel_format": "yuv420p"
        }

        quality_config = {
            "resolution_scale": 0.5,
            "fps": 24
        }

        return self.render(preview_project, output_path, export_config, quality_config, progress_callback)