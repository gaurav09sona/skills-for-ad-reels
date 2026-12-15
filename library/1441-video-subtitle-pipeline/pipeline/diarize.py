import json
import os
from pathlib import Path

import torch
from pyannote.audio import Pipeline

from pipeline.audio import get_cache_dir

_HF_TOKEN = os.getenv("HUGGINGFACE_TOKEN")


def diarize(video_path: Path) -> list[dict]:
    if not _HF_TOKEN:
        raise RuntimeError(
            "HUGGINGFACE_TOKEN is not set. Add it to .env and accept the "
            "pyannote model licences at huggingface.co."
        )

    cache = get_cache_dir(video_path)
    diar_path = cache / "diarization.json"

    if diar_path.exists():
        print(f"  [diarize] cache hit")
        return json.loads(diar_path.read_text())

    wav_path = cache / "audio.wav"
    print(f"  [diarize] running pyannote (this may take a while)...")

    pipeline = Pipeline.from_pretrained(
        "pyannote/speaker-diarization-3.1",
        token=_HF_TOKEN,
    )
    pipeline.to(torch.device("mps"))

    output = pipeline(str(wav_path))
    result = [
        {"speaker": str(label), "start": segment.start, "end": segment.end}
        for segment, _, label in output.speaker_diarization.itertracks(yield_label=True)
    ]

    diar_path.write_text(json.dumps(result, ensure_ascii=False, indent=2))
    return result
