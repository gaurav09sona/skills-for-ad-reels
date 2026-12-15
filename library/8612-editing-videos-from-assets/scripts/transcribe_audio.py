"""Optionally transcribe source speech and build timeline-aligned subtitles."""

from __future__ import annotations

import argparse
import statistics
import sys
from pathlib import Path
from typing import Any, Iterable, Optional

from media_utils import atomic_write_json, find_executable, read_json, run_command


PUNCTUATION = set("。！？!?；;，,")


def timeline_segment_starts(timeline: dict[str, Any]) -> list[float]:
    """Calculate each segment's output start, including transition overlap."""
    starts: list[float] = []
    for index, segment in enumerate(timeline["segments"]):
        if index == 0:
            starts.append(0.0)
            continue
        transition = segment.get("transition") or {}
        overlap = (
            float(transition.get("duration", 0.0))
            if transition.get("type") == "crossfade"
            else 0.0
        )
        previous = timeline["segments"][index - 1]
        starts.append(starts[-1] + float(previous["duration"]) - overlap)
    return starts


def _transcript_words(transcript: dict[str, Any]) -> Iterable[dict[str, Any]]:
    for segment in transcript.get("segments") or []:
        yield from segment.get("words") or []


def map_words_to_timeline(
    transcripts: dict[str, dict[str, Any]],
    timeline: dict[str, Any],
) -> list[dict[str, Any]]:
    """Map source word timestamps onto the edited output timeline."""
    if timeline.get("audio_mode") == "none":
        return []
    mapped: list[dict[str, Any]] = []
    starts = timeline_segment_starts(timeline)
    for output_start, segment in zip(starts, timeline["segments"]):
        audio = segment.get("audio") or {}
        if audio.get("mode") != "keep":
            continue
        transcript = transcripts.get(segment["asset_id"])
        if not transcript or transcript.get("status") != "ok":
            continue
        source_in = float(
            audio.get("source_in", segment.get("source_in") or 0.0)
        )
        source_out_value = audio.get("source_out", segment.get("source_out"))
        source_out = None if source_out_value is None else float(source_out_value)
        speed = float(segment.get("speed", 1.0))
        audio_start = output_start + float(audio.get("output_offset", 0.0))
        for word in _transcript_words(transcript):
            word_start = float(word["start"])
            word_end = float(word["end"])
            if word_start < source_in - 1e-6:
                continue
            if source_out is not None and word_end > source_out + 1e-6:
                continue
            mapped.append(
                {
                    "start": max(0.0, audio_start + (word_start - source_in) / speed),
                    "end": max(0.0, audio_start + (word_end - source_in) / speed),
                    "text": str(word["text"]).strip(),
                    "probability": word.get("probability"),
                    "asset_id": segment["asset_id"],
                    "segment_id": segment["id"],
                }
            )
    return sorted(mapped, key=lambda word: (word["start"], word["end"]))


def _joined_text(words: list[dict[str, Any]], language: str) -> str:
    pieces = [str(word["text"]).strip() for word in words if str(word["text"]).strip()]
    return "".join(pieces) if language.startswith(("zh", "ja", "ko")) else " ".join(pieces)


def _wrap_caption(text: str, language: str, width: int = 18) -> str:
    if language.startswith(("zh", "ja", "ko")):
        return "\n".join(text[index : index + width] for index in range(0, len(text), width))
    words = text.split()
    lines: list[str] = []
    current = ""
    for word in words:
        candidate = word if not current else f"{current} {word}"
        if current and len(candidate) > width:
            lines.append(current)
            current = word
        else:
            current = candidate
    if current:
        lines.append(current)
    return "\n".join(lines)


def segment_captions(
    words: list[dict[str, Any]],
    language: str,
    *,
    max_line_chars: int = 18,
    max_lines: int = 2,
    max_duration: float = 6.0,
) -> list[dict[str, Any]]:
    """Group mapped words into readable, bounded subtitle captions."""
    usable = [word for word in words if str(word.get("text", "")).strip()]
    captions: list[dict[str, Any]] = []
    current: list[dict[str, Any]] = []
    max_chars = max_line_chars * max_lines

    def flush() -> None:
        if not current:
            return
        text = _joined_text(current, language)
        probabilities = [
            float(word["probability"])
            for word in current
            if word.get("probability") is not None
        ]
        captions.append(
            {
                "start": float(current[0]["start"]),
                "end": max(float(current[-1]["end"]), float(current[0]["start"]) + 0.8),
                "text": _wrap_caption(text, language, max_line_chars),
                "probability": statistics.fmean(probabilities) if probabilities else None,
            }
        )
        current.clear()

    for word in usable:
        projected = _joined_text([*current, word], language)
        gap = float(word["start"]) - float(current[-1]["end"]) if current else 0.0
        duration = float(word["end"]) - float(current[0]["start"]) if current else 0.0
        if current and (gap > 0.65 or len(projected) > max_chars or duration > max_duration):
            flush()
        current.append(word)
        if str(word["text"])[-1:] in PUNCTUATION:
            flush()
    flush()

    for index in range(len(captions) - 1):
        captions[index]["end"] = min(
            captions[index]["end"],
            max(captions[index]["start"] + 0.1, captions[index + 1]["start"] - 0.05),
        )
    return captions


def _srt_time(seconds: float) -> str:
    milliseconds = max(0, round(seconds * 1000))
    hours, remainder = divmod(milliseconds, 3_600_000)
    minutes, remainder = divmod(remainder, 60_000)
    secs, millis = divmod(remainder, 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"


def _ass_time(seconds: float) -> str:
    centiseconds = max(0, round(seconds * 100))
    hours, remainder = divmod(centiseconds, 360_000)
    minutes, remainder = divmod(remainder, 6_000)
    secs, centis = divmod(remainder, 100)
    return f"{hours}:{minutes:02d}:{secs:02d}.{centis:02d}"


def write_srt(captions: list[dict[str, Any]], path: Path) -> None:
    """Write captions as UTF-8 with BOM SRT for Windows compatibility."""
    blocks = []
    for index, caption in enumerate(captions, start=1):
        blocks.append(
            f"{index}\n{_srt_time(caption['start'])} --> {_srt_time(caption['end'])}\n"
            f"{caption['text']}"
        )
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n\n".join(blocks) + ("\n" if blocks else ""), encoding="utf-8-sig")


def write_ass(
    captions: list[dict[str, Any]],
    path: Path,
    *,
    font_name: str,
    title: bool = False,
) -> None:
    """Write ASS text using bottom captions or a larger top-centered title."""
    header = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, Italic, Alignment, MarginL, MarginR, MarginV, Outline, Shadow
Style: Default,{font_name},{72 if title else 52},&H00FFFFFF,&H00101010,&H80000000,0,0,{8 if title else 2},80,80,64,3,0

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    events = []
    for caption in captions:
        text = str(caption["text"]).replace("{", r"\{").replace("}", r"\}")
        text = text.replace("\n", r"\N")
        events.append(
            f"Dialogue: 0,{_ass_time(caption['start'])},{_ass_time(caption['end'])},"
            f"Default,,0,0,0,,{text}"
        )
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(header + "\n".join(events) + ("\n" if events else ""), encoding="utf-8-sig")


def _unavailable(asset: dict[str, Any], reason: str) -> dict[str, Any]:
    return {
        "schema_version": 2,
        "asset_id": asset["id"],
        "source_fingerprint": asset.get("fingerprint"),
        "status": "unavailable",
        "reason": reason,
        "segments": [],
    }


def _transcribe_asset(
    asset: dict[str, Any],
    *,
    model: Any,
    model_label: str,
    ffmpeg: str,
    audio_dir: Path,
    language: Optional[str],
) -> dict[str, Any]:
    wav_path = audio_dir / f"{asset['id']}.wav"
    wav_path.parent.mkdir(parents=True, exist_ok=True)
    run_command(
        [
            ffmpeg,
            "-y",
            "-v",
            "error",
            "-i",
            asset["path"],
            "-vn",
            "-ac",
            "1",
            "-ar",
            "16000",
            "-c:a",
            "pcm_s16le",
            str(wav_path),
        ]
    )
    try:
        segments_iter, info = model.transcribe(
            str(wav_path),
            language=language,
            beam_size=5,
            vad_filter=True,
            vad_parameters={"min_silence_duration_ms": 500},
            word_timestamps=True,
        )
        result_segments = []
        for segment in list(segments_iter):
            words = [
                {
                    "start": float(word.start),
                    "end": float(word.end),
                    "text": str(word.word).strip(),
                    "probability": float(word.probability),
                }
                for word in (segment.words or [])
            ]
            probabilities = [word["probability"] for word in words]
            result_segments.append(
                {
                    "start": float(segment.start),
                    "end": float(segment.end),
                    "text": str(segment.text).strip(),
                    "probability": statistics.fmean(probabilities) if probabilities else None,
                    "words": words,
                }
            )
        return {
            "schema_version": 2,
            "asset_id": asset["id"],
            "source_fingerprint": asset.get("fingerprint"),
            "status": "ok",
            "model": model_label,
            "language": getattr(info, "language", None),
            "language_probability": getattr(info, "language_probability", None),
            "segments": result_segments,
        }
    finally:
        wav_path.unlink(missing_ok=True)


def parse_args(argv: Optional[list[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--model", default="small")
    parser.add_argument("--allow-model-download", action="store_true")
    parser.add_argument("--device", choices=["cpu", "cuda"], default="cpu")
    parser.add_argument("--compute-type")
    parser.add_argument("--language")
    parser.add_argument("--timeline", type=Path)
    parser.add_argument("--font-name", default="Arial")
    parser.add_argument("--ffmpeg", default="ffmpeg")
    return parser.parse_args(argv)


def main(argv: Optional[list[str]] = None) -> int:
    args = parse_args(argv)
    manifest = read_json(args.manifest)
    output_dir = args.output_dir.expanduser().resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    assets = [asset for asset in manifest.get("assets", []) if asset.get("audio_streams")]

    model_path = Path(args.model).expanduser()
    unavailable_reason: Optional[str] = None
    model = None
    if not model_path.exists() and not args.allow_model_download:
        unavailable_reason = "Named model download was not authorized"
    else:
        try:
            from faster_whisper import WhisperModel

            compute_type = args.compute_type or (
                "float16" if args.device == "cuda" else "int8"
            )
            model = WhisperModel(
                str(model_path.resolve()) if model_path.exists() else args.model,
                device=args.device,
                compute_type=compute_type,
            )
        except (ImportError, OSError, RuntimeError) as error:
            unavailable_reason = f"faster-whisper unavailable: {error}"

    ffmpeg = find_executable(args.ffmpeg)
    transcripts: dict[str, dict[str, Any]] = {}
    for asset in assets:
        if unavailable_reason is not None:
            transcript = _unavailable(asset, unavailable_reason)
        else:
            try:
                transcript = _transcribe_asset(
                    asset,
                    model=model,
                    model_label=args.model,
                    ffmpeg=ffmpeg,
                    audio_dir=output_dir / "_audio",
                    language=args.language,
                )
            except Exception as error:
                transcript = {
                    "schema_version": 2,
                    "asset_id": asset["id"],
                    "source_fingerprint": asset.get("fingerprint"),
                    "status": "error",
                    "reason": str(error),
                    "segments": [],
                }
        transcripts[asset["id"]] = transcript
        atomic_write_json(output_dir / f"{asset['id']}.json", transcript)

    summary = {
        "schema_version": 2,
        "status": "ok" if any(item.get("status") == "ok" for item in transcripts.values()) else "unavailable",
        "transcripts": [str((output_dir / f"{asset_id}.json").resolve()) for asset_id in transcripts],
    }
    atomic_write_json(output_dir / "transcription-summary.json", summary)

    if args.timeline is not None:
        timeline = read_json(args.timeline)
        words = map_words_to_timeline(transcripts, timeline)
        language = next(
            (
                str(item.get("language"))
                for item in transcripts.values()
                if item.get("language")
            ),
            args.language or "zh",
        )
        captions = segment_captions(words, language)
        atomic_write_json(output_dir / "captions.json", {"schema_version": 2, "captions": captions})
        write_srt(captions, output_dir / "captions.srt")
        write_ass(captions, output_dir / "captions.ass", font_name=args.font_name)

    print(output_dir / "transcription-summary.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
