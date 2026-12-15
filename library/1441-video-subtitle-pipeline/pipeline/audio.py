import hashlib
import subprocess
from pathlib import Path

CACHE_DIR = Path(".cache")


def get_hash(video_path: Path) -> str:
    return hashlib.md5(str(video_path.resolve()).encode()).hexdigest()[:8]


def get_cache_dir(video_path: Path) -> Path:
    cache = CACHE_DIR / get_hash(video_path)
    cache.mkdir(parents=True, exist_ok=True)
    return cache


def extract_audio(video_path: Path) -> Path:
    cache = get_cache_dir(video_path)
    wav_path = cache / "audio.wav"

    if wav_path.exists():
        print(f"  [audio] cache hit")
        return wav_path

    print(f"  [audio] extracting from {video_path.name}...")
    subprocess.run(
        [
            "ffmpeg", "-y", "-i", str(video_path),
            "-ac", "1", "-ar", "16000", str(wav_path),
        ],
        check=True,
        capture_output=True,
    )
    return wav_path
