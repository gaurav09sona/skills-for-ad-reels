#!/usr/bin/env python3
"""Generate one WAV per narration text file with a project-local TTS runtime."""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import tempfile
import time
import wave
from pathlib import Path


def input_files(source: Path, pattern: str) -> list[Path]:
    if source.is_file():
        return [source]
    if source.is_dir():
        files = sorted(source.glob(pattern))
        if files:
            return files
        raise SystemExit(f"no narration files matching {pattern!r} found in {source}")
    raise SystemExit(f"narration source not found: {source}")


def wav_info(path: Path) -> dict[str, float | int | str]:
    with wave.open(str(path), "rb") as handle:
        frames = handle.getnframes()
        rate = handle.getframerate()
        return {
            "path": str(path.resolve()),
            "duration": frames / rate if rate else 0.0,
            "sample_rate": rate,
            "channels": handle.getnchannels(),
            "sample_width_bytes": handle.getsampwidth(),
        }


def semantic_chunks(text: str, maximum: int) -> list[str]:
    """Split long narration at sentence/clause boundaries before model limits."""
    if maximum < 20:
        raise SystemExit("--max-chars must be at least 20")
    sentences = [part.strip() for part in re.split(r"(?<=[。！？!?；;])\s*", text) if part.strip()]
    pieces: list[str] = []
    for sentence in sentences:
        if len(sentence) <= maximum:
            pieces.append(sentence)
            continue
        clauses = [part.strip() for part in re.split(r"(?<=[，、,:：])\s*", sentence) if part.strip()]
        for clause in clauses:
            if len(clause) <= maximum:
                pieces.append(clause)
            else:
                pieces.extend(clause[index:index + maximum] for index in range(0, len(clause), maximum))

    chunks: list[str] = []
    current = ""
    for piece in pieces:
        if current and len(current) + len(piece) > maximum:
            chunks.append(current)
            current = piece
        else:
            current += piece
    if current:
        chunks.append(current)
    return chunks


def concatenate_wavs(parts: list[Path], output: Path, pause_ms: int) -> None:
    parameters = None
    payloads: list[bytes] = []
    for part in parts:
        with wave.open(str(part), "rb") as handle:
            current = (
                handle.getnchannels(),
                handle.getsampwidth(),
                handle.getframerate(),
                handle.getcomptype(),
            )
            if parameters is None:
                parameters = current
            elif current != parameters:
                raise SystemExit(f"generated WAV formats do not match: {part}")
            payloads.append(handle.readframes(handle.getnframes()))
    if parameters is None:
        raise SystemExit("no WAV parts were generated")
    channels, sample_width, sample_rate, compression = parameters
    if compression != "NONE":
        raise SystemExit("generated WAV must be uncompressed PCM")
    silence_frames = round(sample_rate * pause_ms / 1000)
    silence = b"\x00" * silence_frames * channels * sample_width
    with wave.open(str(output), "wb") as handle:
        handle.setnchannels(channels)
        handle.setsampwidth(sample_width)
        handle.setframerate(sample_rate)
        for index, payload in enumerate(payloads):
            if index:
                handle.writeframes(silence)
            handle.writeframes(payload)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="one narration .txt file or a directory of .txt files")
    parser.add_argument("--pattern", default="*.txt", help="glob used when source is a directory")
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--runtime-dir", type=Path, default=Path(".local-tts/kokoro-mlx"))
    parser.add_argument("--model", default="mlx-community/Kokoro-82M-bf16")
    parser.add_argument("--voice", default="zf_xiaoxiao")
    parser.add_argument("--lang-code", default="z")
    parser.add_argument("--speed", type=float, default=1.0)
    parser.add_argument("--max-chars", type=int, default=120, help="maximum characters sent in one model call")
    parser.add_argument("--pause-ms", type=int, default=180, help="silence inserted between generated chunks")
    parser.add_argument("--allow-download", action="store_true", help="allow missing model files to be fetched")
    parser.add_argument("--overwrite", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()

    source = args.source.expanduser().resolve()
    output_dir = args.output_dir.expanduser().resolve()
    runtime = args.runtime_dir.expanduser().resolve()
    executable = runtime / ".venv" / "bin" / "mlx_audio.tts.generate"
    if not executable.is_file() and not args.dry_run:
        raise SystemExit(f"local TTS generator not found: {executable}; run setup_local_tts.py first")
    if args.speed <= 0:
        raise SystemExit("--speed must be positive")

    files = input_files(source, args.pattern)
    output_dir.mkdir(parents=True, exist_ok=True)
    cache = runtime / "hf-cache"
    env = os.environ.copy()
    env["HF_HOME"] = str(cache)
    if args.allow_download:
        env.pop("HF_HUB_OFFLINE", None)
        env.pop("TRANSFORMERS_OFFLINE", None)
    else:
        env["HF_HUB_OFFLINE"] = "1"

    rows = []
    for text_path in files:
        output = output_dir / f"{text_path.stem}.wav"
        if output.exists() and not args.overwrite and not args.dry_run:
            raise SystemExit(f"output exists; pass --overwrite to replace it: {output}")
        text = text_path.read_text(encoding="utf-8").strip()
        if not text:
            raise SystemExit(f"empty narration file: {text_path}")

        chunks = semantic_chunks(text, args.max_chars)

        if args.dry_run:
            rows.append({
                "source": str(text_path),
                "output": str(output),
                "chunk_count": len(chunks),
                "chunks": chunks,
            })
            continue

        started = time.perf_counter()
        with tempfile.TemporaryDirectory(prefix="local-tts-", dir=output_dir) as temporary:
            temp_dir = Path(temporary)
            parts: list[Path] = []
            for index, chunk in enumerate(chunks, start=1):
                prefix = f"{text_path.stem}_part_{index:03d}"
                command = [
                    str(executable), "--model", args.model, "--text", chunk,
                    "--voice", args.voice, "--lang_code", args.lang_code,
                    "--speed", str(args.speed), "--output_path", str(temp_dir),
                    "--file_prefix", prefix, "--audio_format", "wav", "--join_audio",
                ]
                subprocess.run(command, check=True, env=env)
                exact = temp_dir / f"{prefix}.wav"
                candidates = [exact] if exact.is_file() else sorted(temp_dir.glob(f"{prefix}*.wav"))
                if len(candidates) != 1:
                    hint = (
                        " The selected model or voice may not be cached; inspect the generator output "
                        "and rerun with --allow-download only after download permission is granted."
                        if not args.allow_download
                        else " Inspect the generator output and model/voice compatibility."
                    )
                    raise SystemExit(
                        f"expected one generated WAV for {text_path.name} chunk {index}, "
                        f"found {len(candidates)}.{hint}"
                    )
                parts.append(candidates[0])
            concatenate_wavs(parts, output, args.pause_ms)

        info = wav_info(output)
        elapsed = time.perf_counter() - started
        info.update({
            "source": str(text_path),
            "model": args.model,
            "voice": args.voice,
            "language": args.lang_code,
            "speed": args.speed,
            "chunk_count": len(chunks),
            "pause_ms": args.pause_ms,
            "generation_seconds": elapsed,
            "real_time_factor": elapsed / float(info["duration"]) if info["duration"] else None,
        })
        rows.append(info)
        print(json.dumps(info, ensure_ascii=False))

    report = {
        "backend": "kokoro-mlx",
        "runtime_dir": str(runtime),
        "offline": not args.allow_download,
        "files": rows,
    }
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if args.dry_run:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
