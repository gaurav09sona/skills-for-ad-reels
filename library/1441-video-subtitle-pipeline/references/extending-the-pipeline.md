# Extending the Pipeline

## Adding a New Pipeline Stage

Each stage follows the same pattern: check cache → compute → write cache → return result.

```python
# pipeline/my_stage.py
import json
from pathlib import Path
from pipeline.audio import get_cache_dir

def my_stage(video_path: Path, upstream_result: dict) -> dict:
    cache = get_cache_dir(video_path)
    out_path = cache / "my_stage.json"

    if out_path.exists():
        print("  [my_stage] cache hit")
        return json.loads(out_path.read_text())

    print("  [my_stage] running...")
    result = ...  # your logic
    out_path.write_text(json.dumps(result, ensure_ascii=False, indent=2))
    return result
```

Then import and call it in `transcribe.py` inside `process_video()`.

## Swapping the ASR Backend (Intel/Linux)

Replace `mlx-whisper` with `openai-whisper` in `pyproject.toml` and update `pipeline/asr.py`:

```python
import whisper  # pip install openai-whisper

def transcribe(video_path: Path, model: str = "large-v3") -> dict:
    cache = get_cache_dir(video_path)
    asr_path = cache / "asr.json"
    if asr_path.exists():
        return json.loads(asr_path.read_text())

    wav_path = cache / "audio.wav"
    m = whisper.load_model(model)
    result = m.transcribe(str(wav_path), word_timestamps=True)
    asr_path.write_text(json.dumps(result, ensure_ascii=False, indent=2))
    return result
```

## Adding Subtitle Translation

Insert a translation stage between `merge.py` and `srt_writer.py` in `transcribe.py`:

```python
from pipeline.translate import translate_segments  # new stage

segments = merge(asr_result, diar_result)
segments = translate_segments(segments, target_lang="zh-TW")  # add this
write_srt(segments, srt_path)
```

Example translation stage using Claude API:
```python
import anthropic

def translate_segments(segments: list[dict], target_lang: str) -> list[dict]:
    client = anthropic.Anthropic()
    texts = [s["text"] for s in segments]
    batch_text = "\n".join(f"{i}|{t}" for i, t in enumerate(texts))

    msg = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=4096,
        messages=[{
            "role": "user",
            "content": f"Translate each line to {target_lang}. Keep the index|text format.\n\n{batch_text}"
        }]
    )
    translated = {}
    for line in msg.content[0].text.strip().split("\n"):
        idx, _, text = line.partition("|")
        translated[int(idx)] = text

    return [{**s, "text": translated.get(i, s["text"])} for i, s in enumerate(segments)]
```

## Changing Output Format

### WebVTT (.vtt)

```python
def write_vtt(segments: list[dict], output_path: Path) -> None:
    lines = ["WEBVTT", ""]
    for i, seg in enumerate(segments, 1):
        lines.append(f"{i}")
        lines.append(f"{_vtt_time(seg['start'])} --> {_vtt_time(seg['end'])}")
        lines.append(seg["text"].strip())
        lines.append("")
    output_path.write_text("\n".join(lines), encoding="utf-8")

def _vtt_time(secs: float) -> str:
    # Same as SRT but with . instead of ,
    return seconds_to_srt_time(secs).replace(",", ".")
```

### ASS/SSA (with speaker colors)

For speaker-colored subtitles, preserve speaker info through the pipeline by not stripping it in `merge.py`:

```python
# In merge(), keep speaker in output
return [{"start": s["start"], "end": s["end"], "text": s["text"], "speaker": s["speaker"]} for s in segments]
```

Then write an ASS writer that maps `SPEAKER_00` → color 1, `SPEAKER_01` → color 2, etc.
