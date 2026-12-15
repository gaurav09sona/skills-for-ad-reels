"""
Professional Video Editing Studio - Multi-track Composition
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any, Tuple
from pathlib import Path
import json


@dataclass
class Track:
    """A single track in the composition."""
    name: str
    track_type: str  # video, audio, subtitle
    clips: List[Dict[str, Any]] = field(default_factory=list)
    volume: float = 1.0
    muted: bool = False


@dataclass
class Composition:
    """Multi-track video composition."""
    width: int = 1920
    height: int = 1080
    fps: int = 30
    tracks: Dict[str, Track] = field(default_factory=dict)
    duration: float = 0.0

    def add_track(self, name: str, track_type: str, **kwargs) -> Track:
        """Add a new track."""
        track = Track(name=name, track_type=track_type, **kwargs)
        self.tracks[name] = track
        return track

    def add_clip_to_track(self, track_name: str, clip_path: str, start: float = 0.0, duration: float = None, **kwargs):
        """Add a clip to an existing track."""
        if track_name not in self.tracks:
            raise ValueError(f"Track '{track_name}' not found")
        track = self.tracks[track_name]
        clip_info = {
            "path": clip_path,
            "start": start,
            "duration": duration,
            **kwargs
        }
        track.clips.append(clip_info)
        # Update composition duration
        end_time = start + (duration or 0)
        if end_time > self.duration:
            self.duration = end_time

    def add_video(self, name: str, clip_path: str, position: Tuple[int, int] = (0, 0), start: float = 0.0, duration: float = None, scale: float = 1.0):
        """Add a video clip to a video track."""
        if name not in self.tracks:
            self.add_track(name, "video")
        self.add_clip_to_track(name, clip_path, start=start, duration=duration, position=position, scale=scale)

    def add_audio(self, name: str, clip_path: str, start: float = 0.0, volume: float = 1.0, fade_in: float = 0.0, fade_out: float = 0.0):
        """Add an audio clip to an audio track."""
        if name not in self.tracks:
            self.add_track(name, "audio", volume=volume)
        self.add_clip_to_track(name, clip_path, start=start, volume=volume, fade_in=fade_in, fade_out=fade_out)

    def add_subtitle(self, name: str, subtitle_path: str, start: float = 0.0):
        """Add subtitle track."""
        if name not in self.tracks:
            self.add_track(name, "subtitle")
        self.add_clip_to_track(name, subtitle_path, start=start)

    def render(self, output_path: str, ffmpeg_path: str = "ffmpeg", preset: str = "youtube-1080p") -> bool:
        """Render composition to video file using FFmpeg filter complex."""
        import subprocess

        # Build filter complex
        video_inputs = []
        audio_inputs = []
        filter_parts = []

        # Map tracks to inputs
        video_track_names = [name for name, track in self.tracks.items() if track.track_type == "video"]
        audio_track_names = [name for name, track in self.tracks.items() if track.track_type == "audio"]

        # Build input list
        input_files = []
        input_index = 0
        track_to_input = {}

        # Video tracks first
        for name in video_track_names:
            track = self.tracks[name]
            for clip in track.clips:
                input_files.extend(["-i", clip["path"]])
                track_to_input[name] = input_index
                input_index += 1

        # Audio tracks
        for name in audio_track_names:
            track = self.tracks[name]
            for clip in track.clips:
                input_files.extend(["-i", clip["path"]])
                track_to_input[name] = input_index
                input_index += 1

        # Build filter complex for video
        if video_track_names:
            # Start with base video
            filter_parts.append(f"[{track_to_input[video_track_names[0]}]:v]scale={self.width}:{self.height}[base]")
            last_video = "base"

            # Overlay additional video tracks
            for i, name in enumerate(video_track_names[1:], 1):
                track = self.tracks[name]
                pos = track.clips[0].get("position", (0, 0)) if track.clips else (0, 0)
                scale = track.clips[0].get("scale", 1.0) if track.clips else 1.0
                filter_parts.append(f"[{track_to_input[name]}:v]scale=iw*{scale}:ih*{scale}[overlay{i}]")
                filter_parts.append(f"[{last_video}][overlay{i}]overlay={pos[0]}:{pos[1]}[v{i}]")
                last_video = f"v{i}"

        # Build filter complex for audio
        if audio_track_names:
            audio_parts = []
            for name in audio_track_names:
                track = self.tracks[name]
                vol = track.clips[0].get("volume", 1.0) if track.clips else 1.0
                fade_in = track.clips[0].get("fade_in", 0.0) if track.clips else 0.0
                fade_out = track.clips[0].get("fade_out", 0.0) if track.clips else 0.0

                filter = f"[{track_to_input[name]}:a]volume={vol}"
                if fade_in > 0:
                    filter += f",afade=t=in:st=0:d={fade_in}"
                if fade_out > 0:
                    filter += f",afade=t=out:st={self.duration-fade_out}:d={fade_out}"
                audio_parts.append(filter)

            if len(audio_parts) > 1:
                filter_parts.append(";".join(audio_parts) + f";amix=inputs={len(audio_parts)}:duration=longest[aout]")
            elif audio_parts:
                filter_parts.append(audio_parts[0] + "[aout]")

        filter_complex = ";".join(filter_parts)

        # Build FFmpeg command
        cmd = ["ffmpeg", "-y"] + input_files
        if filter_complex:
            cmd.extend(["-filter_complex", filter_complex])
            cmd.extend(["-map", "[v]"])
            if audio_track_names:
                cmd.extend(["-map", "[aout]"])
        else:
            cmd.extend(["-map", "0"])

        # Export profile settings
        profiles = {
            "youtube-1080p": {"codec": "libx264", "preset": "medium", "crf": "20", "bitrate": "8000k", "audio_bitrate": "128k", "fps": 30},
            "youtube-4k": {"codec": "libx264", "preset": "slow", "crf": "18", "bitrate": "45000k", "audio_bitrate": "192k", "fps": 60},
            "tiktok": {"codec": "libx264", "preset": "medium", "crf": "23", "bitrate": "4000k", "audio_bitrate": "128k", "fps": 30},
            "instagram-reel": {"codec": "libx264", "preset": "medium", "crf": "23", "bitrate": "4000k", "audio_bitrate": "128k", "fps": 30},
            "facebook": {"codec": "libx264", "preset": "medium", "crf": "20", "bitrate": "8000k", "audio_bitrate": "128k", "fps": 30},
        }

        profile = profiles.get(preset, profiles["youtube-1080p"])

        cmd.extend([
            "-c:v", profile["codec"],
            "-preset", profile["preset"],
            "-crf", profile["crf"],
            "-b:v", profile["bitrate"],
            "-c:a", "aac",
            "-b:a", profile["audio_bitrate"],
            "-r", str(profile["fps"]),
            "-movflags", "+faststart",
            output_path
        ])

        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
            return result.returncode == 0
        except subprocess.TimeoutExpired:
            return False

    def get_info(self) -> Dict[str, Any]:
        """Get composition information."""
        return {
            "width": self.width,
            "height": self.height,
            "fps": self.fps,
            "duration": self.duration,
            "tracks": {
                name: {
                    "type": track.track_type,
                    "clip_count": len(track.clips),
                    "volume": track.volume,
                    "muted": track.muted
                }
                for name, track in self.tracks.items()
            }
        }