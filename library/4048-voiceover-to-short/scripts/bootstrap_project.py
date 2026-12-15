#!/usr/bin/env python3
"""Create an isolated Short run from one untouched voiceover file."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
import wave
from datetime import datetime, timezone
from pathlib import Path


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def slugify(value: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")
    return slug or "voiceover"


def resolve_program(explicit: str | None, name: str) -> str | None:
    if explicit:
        candidate = Path(explicit).expanduser()
        if not candidate.is_file():
            raise FileNotFoundError(f"{name} not found: {candidate}")
        return str(candidate.resolve())
    return shutil.which(name)


def duration_ms(path: Path, ffprobe: str | None) -> int | None:
    if path.suffix.lower() == ".wav":
        try:
            with wave.open(str(path), "rb") as audio:
                return round(audio.getnframes() / audio.getframerate() * 1000)
        except (wave.Error, EOFError):
            pass
    if not ffprobe:
        return None
    result = subprocess.run(
        [
            ffprobe,
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(path),
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    try:
        return round(float(result.stdout.strip()) * 1000) if result.returncode == 0 else None
    except ValueError:
        return None


def write_json(path: Path, value: object) -> None:
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Create a new, non-destructive voiceover-to-Short run folder. The original "
            "audio is byte-copied and its SHA-256 is recorded."
        )
    )
    parser.add_argument("audio", type=Path, help="Input WAV, MP3, M4A, AAC, FLAC, or OGG voiceover")
    parser.add_argument("--output", type=Path, help="New run folder (default: ./<audio>-channel-run)")
    parser.add_argument("--template", type=Path, help="Remotion template folder to copy")
    parser.add_argument("--ffprobe", help="Path to ffprobe (optional; used for compressed-audio duration)")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    audio = args.audio.expanduser().resolve()
    if not audio.is_file():
        raise FileNotFoundError(f"Voiceover not found: {audio}")
    allowed = {".wav", ".mp3", ".m4a", ".aac", ".flac", ".ogg", ".opus"}
    if audio.suffix.lower() not in allowed:
        raise ValueError(f"Unsupported voiceover type {audio.suffix!r}; expected one of {sorted(allowed)}")

    ffprobe = resolve_program(args.ffprobe, "ffprobe")
    length_ms = duration_ms(audio, ffprobe)
    if length_ms is None or length_ms <= 0:
        raise ValueError(
            "Could not determine voiceover duration. For compressed audio, install ffprobe "
            "or pass --ffprobe <path>."
        )

    output = (args.output or Path.cwd() / f"{slugify(audio.stem)}-channel-run").expanduser().resolve()
    if output.exists() and any(output.iterdir()):
        raise FileExistsError(
            f"Refusing to mix runs: output folder is not empty: {output}\n"
            "Choose a new --output path."
        )
    output.mkdir(parents=True, exist_ok=True)

    default_template = Path(__file__).resolve().parents[1] / "assets" / "remotion-template"
    template = (args.template.expanduser().resolve() if args.template else default_template)
    if template.exists():
        if not template.is_dir():
            raise NotADirectoryError(f"Template is not a folder: {template}")
        shutil.copytree(template, output, dirs_exist_ok=True)

    for relative in (
        "input",
        "input/sources",
        "work/source_index/contact_sheets",
        "work/source_index/targeted_frames",
        "work/rights",
        "build/background_segments",
        "public/media/audio",
        "public/media/video",
        "out",
        "qc",
    ):
        (output / relative).mkdir(parents=True, exist_ok=True)

    original = output / "input" / f"original_voiceover{audio.suffix.lower()}"
    runtime_audio = output / "public" / "channel" / "audio" / f"voiceover{audio.suffix.lower()}"
    shutil.copy2(audio, original)
    shutil.copy2(audio, runtime_audio)
    original_hash = sha256_file(audio)
    if sha256_file(original) != original_hash or sha256_file(runtime_audio) != original_hash:
        raise RuntimeError("Voiceover copy hash mismatch")

    created = datetime.now(timezone.utc).isoformat()
    write_json(
        output / "run_manifest.json",
        {
            "schemaVersion": 1,
            "createdAtUtc": created,
            "runRoot": str(output),
            "voiceover": {
                "originalPath": str(original.relative_to(output)).replace("\\", "/"),
                "runtimePath": str(runtime_audio.relative_to(output)).replace("\\", "/"),
                "sourceFilename": audio.name,
                "sha256": original_hash,
                "durationMs": length_ms,
                "semanticallyModified": False,
            },
            "isolation": {"externalAgentArtifactsAllowed": False},
        },
    )
    write_json(
        output / "work" / "source_manifest.json",
        {"schemaVersion": 1, "sources": []},
    )
    write_json(
        output / "work" / "semantic_visual_map.json",
        {"schemaVersion": 1, "durationMs": length_ms, "scenes": []},
    )
    initial_copy_beats = [
        {
            "id": "voiceover-full",
            "fromMs": 0,
            "toMs": length_ms,
            "chapter": "VOICEOVER",
            "tag": "SEMANTIC MAP PENDING",
            "accent": "gold",
        }
    ]
    write_json(output / "work" / "copy_beats.json", initial_copy_beats)
    write_json(
        output / "project.json",
        {
            "schemaVersion": 1,
            "canvas": {"width": 1080, "height": 1920, "fps": 60},
            "durationMs": length_ms,
            "voiceover": str(runtime_audio.relative_to(output)).replace("\\", "/"),
            "backgroundVideo": "public/media/video/background_precomposed.mp4",
            "layout": {
                "foreground": {"x": 0, "y": 656, "width": 1080, "height": 608},
                "captionBottom": 300,
                "progressBottom": 238,
            },
        },
    )

    template_project = output / "src" / "data" / "project.json"
    if template_project.is_file():
        try:
            template_config = json.loads(template_project.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            raise ValueError(f"Template project.json is invalid: {exc}") from exc
        template_config["durationSeconds"] = length_ms / 1000
        # The run always starts as the voice-only build: v1 has to be renderable
        # and deliverable before the music assets even exist.
        template_config["scorePath"] = None
        template_config["bassPath"] = None
        template_config["entrySfxPath"] = None
        write_json(template_project, template_config)
        write_json(output / "work" / "project.v1.json", template_config)
        music_config = dict(
            template_config,
            scorePath="channel/audio/score.wav",
            bassPath="channel/audio/bass_hit.wav",
            entrySfxPath="channel/audio/entry_sfx.wav",
        )
        write_json(output / "work" / "project.v2.json", music_config)
    template_beats = output / "src" / "data" / "copy_beats.json"
    if template_beats.parent.is_dir():
        write_json(template_beats, initial_copy_beats)
    # Ship the pipeline itself into the run so the agent never has to remember
    # which scripts exist, and so a finished run is reproducible on its own.
    skill_scripts = Path(__file__).resolve().parent
    run_scripts = output / "scripts"
    run_scripts.mkdir(parents=True, exist_ok=True)
    copied = 0
    for script in sorted(skill_scripts.glob("*.py")):
        if script.name == "bootstrap_project.py":
            continue
        shutil.copy2(script, run_scripts / script.name)
        copied += 1

    frames = -(-length_ms * 60 // 1000)   # ceil(seconds * 60), the authority
    print(f"Run ready: {output}")
    print(f"Voiceover preserved: {original.relative_to(output)} ({original_hash})")
    print(f"Voiceover duration: {length_ms} ms")
    print(f"Frame count (authoritative): {frames} @ 60 fps")
    print(f"Pipeline scripts copied: {copied}")
    print()
    print("Next:")
    print(f"  cd {output} && npm install")
    print("  python scripts/transcribe_chunked.py input/original_voiceover"
          f"{audio.suffix.lower()} work/asr_chunked.json large-v3 hi")
    print("  python scripts/rms_profile.py input/original_voiceover"
          f"{audio.suffix.lower()} work/asr_chunked.json --report work/asr_coverage.json")
    print()
    print("Deliver out/final.mp4 (voice only) BEFORE building out/final_v2_music.mp4.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (FileNotFoundError, FileExistsError, NotADirectoryError, ValueError, RuntimeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        raise SystemExit(2)
