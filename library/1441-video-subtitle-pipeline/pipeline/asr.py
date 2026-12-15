import json
import os
from pathlib import Path

import mlx_whisper

from pipeline.audio import get_cache_dir

DEFAULT_MODEL = os.getenv("WHISPER_MODEL", "large-v3")


def _model_repo(name: str) -> str:
    if "/" in name:
        return name
    return f"mlx-community/whisper-{name}-mlx"


def transcribe(video_path: Path, model: str = DEFAULT_MODEL) -> dict:
    cache = get_cache_dir(video_path)
    asr_path = cache / "asr.json"

    if asr_path.exists():
        print(f"  [asr] cache hit")
        return json.loads(asr_path.read_text())

    wav_path = cache / "audio.wav"
    print(f"  [asr] transcribing with {model} ...")
    result = mlx_whisper.transcribe(
        str(wav_path),
        path_or_hf_repo=_model_repo(model),
        word_timestamps=True,
        language=None,
    )
    asr_path.write_text(json.dumps(result, ensure_ascii=False, indent=2))
    return result
