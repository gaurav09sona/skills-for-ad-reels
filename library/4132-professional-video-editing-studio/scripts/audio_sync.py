"""
Professional Video Editing Studio - Audio Synchronization
"""

import subprocess
import tempfile
from pathlib import Path
from typing import Dict, Any, Optional, Tuple
import json


class AudioSynchronizer:
    """Synchronize external audio with video using waveform analysis."""

    def __init__(self, ffmpeg_path: str = "ffmpeg"):
        self.ffmpeg_path = ffmpeg_path

    def extract_audio(self, video_path: str, output_path: str, sample_rate: int = 48000) -> bool:
        """Extract audio from video file."""
        cmd = [
            self.ffmpeg_path, "-y",
            "-i", video_path,
            "-vn",
            "-acodec", "pcm_s16le",
            "-ar", str(sample_rate),
            "-ac", "2",
            output_path
        ]
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
            return result.returncode == 0
        except subprocess.TimeoutExpired:
            return False

    def get_audio_fingerprint(self, audio_path: str, sample_rate: int = 48000) -> list:
        """Get audio fingerprint for sync detection."""
        # Extract raw audio data for cross-correlation
        cmd = [
            self.ffmpeg_path, "-y",
            "-i", audio_path,
            "-acodec", "pcm_s16le",
            "-ar", str(sample_rate),
            "-ac", "1",
            "-f", "s16le",
            "-"
        ]
        try:
            result = subprocess.run(cmd, capture_output=True, timeout=30)
            if result.returncode == 0:
                # Convert to list of samples
                import struct
                samples = struct.unpack(f"<{len(result.stdout)//2}h", result.stdout)
                # Downsample for fingerprint
                step = len(samples) // 48000  # 1 second of fingerprint
                fingerprint = [samples[i] for i in range(0, len(samples), max(1, step))]
                return fingerprint[:48000]
        except Exception:
            pass
        return []

    def find_sync_offset(self, video_audio: str, external_audio: str,
                         search_window: float = 10.0) -> Optional[float]:
        """Find synchronization offset between two audio tracks."""
        # Extract fingerprint from both
        video_fp = self.get_audio_fingerprint(video_audio)
        external_fp = self.get_audio_fingerprint(external_audio)

        if not video_fp or not external_fp:
            return None

        # Cross-correlation to find best alignment
        max_corr = -1
        best_offset = 0

        # Search within window
        window_samples = int(search_window * 48000 / len(video_fp) * len(external_fp))

        for offset in range(-window_samples, window_samples):
            if offset < 0:
                corr = sum(a * b for a, b in zip(video_fp[-offset:], external_fp[:offset]))
            else:
                corr = sum(a * b for a, b in zip(video_fp, external_fp[offset:]))

            if corr > max_corr:
                max_corr = corr
                best_offset = offset

        # Convert offset to seconds
        offset_seconds = best_offset / (48000 / len(video_fp))
        return offset_seconds

    def sync_audio(self, video_path: str, audio_path: str, output_path: str,
                   offset: Optional[float] = None, clap_sync: bool = False) -> bool:
        """Synchronize external audio with video."""
        if offset is None and not clap_sync:
            # Try automatic sync
            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp_vid_audio:
                if not self.extract_audio(video_path, tmp_vid_audio.name):
                    return False
                offset = self.find_sync_offset(tmp_vid_audio.name, audio_path)
                if offset is None:
                    return False

        if clap_sync:
            # Use clap detection (simplified - would use actual clap detection)
            offset = 0.0

        # Build FFmpeg command to mix audio
        if offset is not None:
            if offset > 0:
                # External audio starts later
                delay = int(offset * 1000)
                audio_filter = f"[1:a]adelay={delay}|{delay}[a1];[0:a][a1]amix=inputs=2:duration=first[aout]"
            else:
                # External audio starts earlier
                delay = int(-offset * 1000)
                audio_filter = f"[0:a]adelay={delay}|{delay}[a0];[a0][1:a]amix=inputs=2:duration=first[aout]"
        else:
            audio_filter = "[0:a][1:a]amix=inputs=2:duration=first[aout]"

        cmd = [
            self.ffmpeg_path, "-y",
            "-i", video_path,
            "-i", audio_path,
            "-filter_complex", audio_filter,
            "-map", "0:v",
            "-map", "[aout]",
            "-c:v", "copy",
            "-c:a", "aac",
            "-b:a", "192k",
            output_path
        ]

        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
            return result.returncode == 0
        except subprocess.TimeoutExpired:
            return False

    def normalize_loudness(self, input_path: str, output_path: str, target_lufs: float = -14.0) -> bool:
        """Normalize audio loudness to target LUFS."""
        cmd = [
            self.ffmpeg_path, "-y",
            "-i", input_path,
            "-af", f"loudnorm=I={target_lufs}:TP=-1.5:LRA=11",
            "-c:a", "aac",
            "-b:a", "192k",
            output_path
        ]
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
            return result.returncode == 0
        except subprocess.TimeoutExpired:
            return False

    def reduce_noise(self, input_path: str, output_path: str, noise_profile: str = None) -> bool:
        """Reduce background noise from audio."""
        if noise_profile:
            # Use noise profile
            cmd = [
                self.ffmpeg_path, "-y",
                "-i", input_path,
                "-af", f"afftdn=nr=10:nf=-40:tn=1",
                "-c:a", "aac",
                "-b:a", "192k",
                output_path
            ]
        else:
            # Simple noise gate
            cmd = [
                self.ffmpeg_path, "-y",
                "-i", input_path,
                "-af", "agate=threshold=0.01:ratio=2:attack=10:release=100",
                "-c:a", "aac",
                "-b:a", "192k",
                output_path
            ]
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
            return result.returncode == 0
        except subprocess.TimeoutExpired:
            return False

    def equalize(self, input_path: str, output_path: str, eq_settings: Dict[str, float]) -> bool:
        """Apply equalization to audio."""
        filters = []
        if "bass" in eq_settings:
            filters.append(f"bass=g={eq_settings['bass']}")
        if "treble" in eq_settings:
            filters.append(f"treble=g={eq_settings['treble']}")
        if "mid" in eq_settings:
            filters.append(f"equalizer=f=1000:width_type=h:width=200:g={eq_settings['mid']}")

        if not filters:
            return False

        cmd = [
            self.ffmpeg_path, "-y",
            "-i", input_path,
            "-af", ",".join(filters),
            "-c:a", "aac",
            "-b:a", "192k",
            output_path
        ]
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
            return result.returncode == 0
        except subprocess.TimeoutExpired:
            return False