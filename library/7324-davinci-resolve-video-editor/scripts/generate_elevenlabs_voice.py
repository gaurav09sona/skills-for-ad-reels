#!/usr/bin/env python3
"""Generate ElevenLabs narration audio without storing API keys."""

from __future__ import annotations

import argparse
import json
import os
import pathlib
import sys
import urllib.error
import urllib.parse
import urllib.request


API_BASE = "https://api.elevenlabs.io/v1"


def load_local_secrets() -> pathlib.Path | None:
    candidates: list[pathlib.Path] = []
    explicit = os.environ.get("DAVINCI_VIDEO_EDITOR_SECRETS")
    if explicit:
        candidates.append(pathlib.Path(explicit))
    candidates.append(pathlib.Path.home() / "Documents" / "Codex" / ".local-secrets" / "davinci-resolve-video-editor.env")
    candidates.append(pathlib.Path.cwd() / ".davinci-resolve-video-editor.env")

    for path in candidates:
        if not path.exists():
            continue
        for raw_line in path.read_text(encoding="utf-8").splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            key = key.strip()
            value = value.strip().strip('"').strip("'")
            if key and value and key not in os.environ:
                os.environ[key] = value
        return path
    return None


def read_text(args: argparse.Namespace) -> str:
    if args.text:
        return args.text
    if args.text_file:
        return pathlib.Path(args.text_file).read_text(encoding="utf-8")
    raise SystemExit("Provide --text or --text-file")


def post_tts(args: argparse.Namespace) -> bytes:
    load_local_secrets()
    api_key = os.environ.get("ELEVENLABS_API_KEY")
    if not api_key:
        raise SystemExit(
            "ELEVENLABS_API_KEY is not set. Add it to ELEVENLABS_API_KEY or "
            "C:\\Users\\aless\\Documents\\Codex\\.local-secrets\\davinci-resolve-video-editor.env"
        )

    voice_id = args.voice_id or os.environ.get("ELEVENLABS_VOICE_ID")
    if not voice_id:
        raise SystemExit("Provide --voice-id, set ELEVENLABS_VOICE_ID, or add ELEVENLABS_VOICE_ID to the local secrets file")

    query = urllib.parse.urlencode({"output_format": args.output_format})
    url = f"{API_BASE}/text-to-speech/{urllib.parse.quote(voice_id)}?{query}"
    payload: dict[str, object] = {
        "text": read_text(args),
        "model_id": args.model_id,
    }
    if args.stability is not None or args.similarity_boost is not None:
        payload["voice_settings"] = {
            "stability": args.stability if args.stability is not None else 0.5,
            "similarity_boost": args.similarity_boost if args.similarity_boost is not None else 0.75,
        }

    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "xi-api-key": api_key,
            "Content-Type": "application/json",
            "Accept": "audio/mpeg",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=args.timeout) as response:
            return response.read()
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        raise SystemExit(f"ElevenLabs request failed: HTTP {exc.code}: {body}") from exc


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate ElevenLabs voice-over audio.")
    parser.add_argument("--text", help="Narration text")
    parser.add_argument("--text-file", help="UTF-8 file containing narration text")
    parser.add_argument("--out", required=True, help="Output audio path")
    parser.add_argument("--voice-id", help="ElevenLabs voice id; defaults to ELEVENLABS_VOICE_ID")
    parser.add_argument("--model-id", default="eleven_multilingual_v2")
    parser.add_argument("--output-format", default="mp3_44100_128")
    parser.add_argument("--stability", type=float)
    parser.add_argument("--similarity-boost", type=float)
    parser.add_argument("--timeout", type=int, default=120)
    args = parser.parse_args()

    audio = post_tts(args)
    out_path = pathlib.Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_bytes(audio)
    print(f"Wrote ElevenLabs voice-over: {out_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
