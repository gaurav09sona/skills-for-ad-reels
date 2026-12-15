"""
Advanced 2D Animation Studio - Audio Manager
"""

import os
import subprocess
import tempfile
from pathlib import Path
from typing import Dict, List, Optional, Any
from dataclasses import dataclass


@dataclass
class AudioConfig:
    """Audio configuration."""
    tts_engine: str = "pyttsx3"
    voice: str = "en-US"
    sample_rate: int = 48000
    channels: int = 2
    background_music_volume: float = 0.15
    sfx_volume: float = 0.5
    voiceover_volume: float = 1.0
    normalize_audio: bool = True


class AudioManager:
    """
    Manages audio generation, mixing, and processing for animations.
    """

    def __init__(self, config: AudioConfig):
        self.config = config
        self.ffmpeg_path = self._find_ffmpeg()

    def _find_ffmpeg(self) -> str:
        """Find FFmpeg executable."""
        candidates = ["ffmpeg", "ffmpeg.exe", "/usr/bin/ffmpeg", "/usr/local/bin/ffmpeg"]
        for candidate in candidates:
            try:
                result = subprocess.run([candidate, "-version"], capture_output=True)
                if result.returncode == 0:
                    return candidate
            except FileNotFoundError:
                continue
        return "ffmpeg"

    def generate_tts(
        self,
        text: str,
        output_path: str,
        voice: str = None,
        engine: str = None
    ) -> bool:
        """
        Generate text-to-speech audio.

        Args:
            text: Text to convert to speech
            output_path: Output audio file path
            voice: Voice to use
            engine: TTS engine (pyttsx3, gtts)

        Returns:
            True if successful
        """
        engine = engine or self.config.tts_engine
        voice = voice or self.config.voice

        try:
            if engine == "pyttsx3":
                return self._tts_pyttsx3(text, output_path, voice)
            elif engine == "gtts":
                return self._tts_gtts(text, output_path, voice)
            else:
                raise ValueError(f"Unknown TTS engine: {engine}")
        except Exception as e:
            print(f"TTS generation error: {e}")
            return False

    def _tts_pyttsx3(self, text: str, output_path: str, voice: str) -> bool:
        """Generate TTS using pyttsx3 (offline)."""
        try:
            import pyttsx3
            engine = pyttsx3.init()

            # Set voice
            voices = engine.getProperty('voices')
            for v in voices:
                if voice.lower() in v.name.lower() or voice.lower() in v.id.lower():
                    engine.setProperty('voice', v.id)
                    break

            engine.setProperty('rate', 150)
            engine.setProperty('volume', 1.0)

            engine.save_to_file(text, output_path)
            engine.runAndWait()
            return True
        except Exception as e:
            print(f"pyttsx3 error: {e}")
            return False

    def _tts_gtts(self, text: str, output_path: str, voice: str) -> bool:
        """Generate TTS using gTTS (requires internet)."""
        try:
            from gtts import gTTS

            # Map voice to language code
            lang_map = {
                "en-US": "en",
                "en-GB": "en",
                "es-ES": "es",
                "fr-FR": "fr",
                "de-DE": "de",
                "it-IT": "it",
                "pt-PT": "pt",
                "ja-JP": "ja",
                "ko-KR": "ko",
                "zh-CN": "zh-cn",
            }
            lang = lang_map.get(voice, "en")

            tts = gTTS(text=text, lang=lang, slow=False)
            tts.save(output_path)
            return True
        except Exception as e:
            print(f"gTTS error: {e}")
            return False

    def mix_audio(
        self,
        tracks: List[Dict[str, Any]],
        output_path: str,
        duration: float = None
    ) -> bool:
        """
        Mix multiple audio tracks into a single file.

        Args:
            tracks: List of track dicts with keys:
                - file: audio file path
                - start: start time in seconds
                - volume: volume multiplier (0.0-1.0)
                - fade_in: fade in duration
                - fade_out: fade out duration
            output_path: Output file path
            duration: Total duration (optional, auto-calculated)

        Returns:
            True if successful
        """
        if not tracks:
            return False

        # Calculate duration if not provided
        if duration is None:
            duration = max(
                t.get("start", 0) + self._get_audio_duration(t["file"])
                for t in tracks
            )

        # Build FFmpeg filter complex
        filter_parts = []
        input_files = []

        for i, track in enumerate(tracks):
            input_files.extend(["-i", track["file"]])
            volume = track.get("volume", 1.0)
            start = track.get("start", 0)
            fade_in = track.get("fade_in", 0)
            fade_out = track.get("fade_out", 0)

            # Build filter for this track
            filter_str = f"[{i}:a]volume={volume}"

            if fade_in > 0:
                filter_str += f",afade=t=in:st=0:d={fade_in}"

            if fade_out > 0:
                track_duration = self._get_audio_duration(track["file"])
                filter_str += f",afade=t=out:st={track_duration - fade_out}:d={fade_out}"

            # Add delay
            if start > 0:
                filter_str += f",adelay={int(start * 1000)}|{int(start * 1000)}"

            filter_parts.append(filter_str)

        # Combine all tracks
        if len(filter_parts) == 1:
            filter_complex = filter_parts[0]
        else:
            filter_complex = ";".join(filter_parts) + f";amix=inputs={len(tracks)}:duration=longest:normalize=0[aout]"

        cmd = [
            self.ffmpeg_path,
            "-y",
            *input_files,
            "-filter_complex", filter_complex,
            "-map", "[aout]" if len(filter_parts) > 1 else "0:a",
            "-t", str(duration),
            "-c:a", "aac",
            "-b:a", "192k",
            output_path
        ]

        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
            return result.returncode == 0
        except Exception as e:
            print(f"Audio mixing error: {e}")
            return False

    def _get_audio_duration(self, file_path: str) -> float:
        """Get audio file duration in seconds."""
        try:
            cmd = [
                self.ffmpeg_path, "-i", file_path,
                "-show_entries", "format=duration",
                "-v", "quiet", "-of", "csv=p=0"
            ]
            result = subprocess.run(cmd, capture_output=True, text=True)
            return float(result.stdout.strip())
        except Exception:
            return 0.0

    def normalize_audio(self, input_path: str, output_path: str, target_lufs: float = -14.0) -> bool:
        """Normalize audio to target loudness."""
        cmd = [
            self.ffmpeg_path,
            "-y",
            "-i", input_path,
            "-af", f"loudnorm=I={target_lufs}:TP=-1.5:LRA=11",
            "-c:a", "aac",
            "-b:a", "192k",
            output_path
        ]
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
            return result.returncode == 0
        except Exception as e:
            print(f"Audio normalization error: {e}")
            return False

    def extract_audio(self, video_path: str, output_path: str) -> bool:
        """Extract audio from video file."""
        cmd = [
            self.ffmpeg_path,
            "-y",
            "-i", video_path,
            "-vn",
            "-acodec", "copy",
            output_path
        ]
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
            return result.returncode == 0
        except Exception as e:
            print(f"Audio extraction error: {e}")
            return False

    def convert_audio(self, input_path: str, output_path: str, format: str = "wav") -> bool:
        """Convert audio to different format."""
        cmd = [
            self.ffmpeg_path,
            "-y",
            "-i", input_path,
            "-c:a", "pcm_s16le" if format == "wav" else "aac",
            "-ar", str(self.config.sample_rate),
            "-ac", str(self.config.channels),
            output_path
        ]
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
            return result.returncode == 0
        except Exception as e:
            print(f"Audio conversion error: {e}")
            return False

    def create_silence(self, duration: float, output_path: str) -> bool:
        """Create a silent audio file."""
        cmd = [
            self.ffmpeg_path,
            "-y",
            "-f", "lavfi",
            "-i", f"anullsrc=r={self.config.sample_rate}:cl=stereo",
            "-t", str(duration),
            "-c:a", "aac",
            "-b:a", "192k",
            output_path
        ]
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            return result.returncode == 0
        except Exception as e:
            print(f"Silence creation error: {e}")
            return False

    def adjust_speed(self, input_path: str, output_path: str, speed: float) -> bool:
        """Adjust audio playback speed without changing pitch."""
        if speed == 1.0:
            return True

        # Use atempo filter (supports 0.5 to 2.0)
        # For speeds outside this range, chain multiple filters
        atempo_filters = []
        remaining = speed
        while remaining > 2.0:
            atempo_filters.append("atempo=2.0")
            remaining /= 2.0
        while remaining < 0.5:
            atempo_filters.append("atempo=0.5")
            remaining /= 0.5
        atempo_filters.append(f"atempo={remaining}")

        cmd = [
            self.ffmpeg_path,
            "-y",
            "-i", input_path,
            "-af", ",".join(atempo_filters),
            "-c:a", "aac",
            "-b:a", "192k",
            output_path
        ]
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
            return result.returncode == 0
        except Exception as e:
            print(f"Speed adjustment error: {e}")
            return False