"""ElevenLabs music, sound effects, voices and speech for a motion project.

The API key comes from the ELEVENLABS_API_KEY environment variable. If that is unset, it is read from a
credentials file (a line ELEVENLABS_API_KEY=...) at the path in the ELEVENLABS_CREDENTIALS environment
variable, when that is set. Keep the file out of version control. The key is never printed. Every generate
call spends ElevenLabs credits, so get the user's yes before running one. Only the standard library is used.
MS_FAKE_ELEVENLABS=1 swaps voices and speech for a local tone voice: no network, no credits (for testing).

  python elevenlabs.py check
  python elevenlabs.py music "<prompt>" --dur <piece dur + 2> [--out audio/track.mp3]
  python elevenlabs.py sfx "<prompt>" --dur 0.6 --out audio/sfx/tap.mp3 [--influence 0.5]
  python elevenlabs.py voices
  python elevenlabs.py tts "<text>" --voice NAME --out audio/x.mp3 --spend

Then use the files: a music file becomes audio.track (mode "track", beats.py analyze --write),
and an effect becomes an sfx entry {"t": 1.32, "file": "audio/sfx/tap.mp3", "gain_db": -16}.
"""
from __future__ import annotations

import argparse
import base64
import io
import json
import os
import sys
import urllib.error
import urllib.request
import wave
from pathlib import Path

import common

API = "https://api.elevenlabs.io"
CREDENTIALS_ENV = "ELEVENLABS_CREDENTIALS"   # optional: path to a file holding a line ELEVENLABS_API_KEY=...


def api_key() -> str:
    key = os.environ.get("ELEVENLABS_API_KEY", "").strip()
    cred = os.environ.get(CREDENTIALS_ENV, "").strip()
    key_file = Path(cred).expanduser() if cred else None
    if not key and key_file is not None and key_file.is_file():
        for line in key_file.read_text(encoding="utf-8-sig").splitlines():
            if line.strip().startswith("ELEVENLABS_API_KEY="):
                key = line.split("=", 1)[1].strip().strip('"').strip("'")
    if not key:
        common.die("no ElevenLabs key: set ELEVENLABS_API_KEY, or set ELEVENLABS_CREDENTIALS to the path of a "
                   "file that holds a line ELEVENLABS_API_KEY=...")
    return key


def call(method: str, path: str, body: dict | None = None, accept: str = "application/json") -> bytes:
    req = urllib.request.Request(API + path, method=method, headers={
        "xi-api-key": api_key(), "Accept": accept, "Content-Type": "application/json"},
        data=json.dumps(body).encode("utf-8") if body is not None else None)
    try:
        with urllib.request.urlopen(req, timeout=300) as res:
            return res.read()
    except urllib.error.HTTPError as e:
        detail = e.read().decode("utf-8", "replace")[:500]
        common.die(f"ElevenLabs {method} {path} failed: HTTP {e.code} {detail}")
    except urllib.error.URLError as e:
        common.die(f"ElevenLabs is unreachable: {e.reason}")


def save(data: bytes, out: str) -> None:
    path = Path(out) if Path(out).is_absolute() else common.BUILD / out
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    try:
        dur = float(common.ffprobe_json(path)["format"]["duration"])
        print(f"wrote {common.rel(path)}: {len(data) / 1024:.0f} KB, {dur:.2f} s")
    except Exception:
        print(f"wrote {common.rel(path)}: {len(data) / 1024:.0f} KB")


FAKE_ENV = "MS_FAKE_ELEVENLABS"   # testing only: a deterministic tone voice, no network, no credits
CREDITS_PER_CHAR = {"eleven_multilingual_v2": 1.0, "eleven_v3": 1.0, "eleven_flash_v2_5": 0.5, "eleven_turbo_v2_5": 0.5}


def _fake() -> bool:
    return bool(os.environ.get(FAKE_ENV))


def voices() -> list[dict]:
    """The account's voices (GET, spends nothing)."""
    if _fake():
        return [{"voice_id": "fake-voice", "name": "My Voice", "category": "cloned"}]
    return json.loads(call("GET", "/v2/voices?page_size=100")).get("voices", [])


def _fake_tts(text: str) -> dict:
    """70 ms per character (14 chars/s, a reading pace) after 50 ms of silence, a quiet 220 Hz tone for meters."""
    import math
    import struct
    sr, per, lead, tail = 22050, 0.07, 0.05, 0.1
    starts = [lead + k * per for k in range(len(text))]
    n = int((lead + len(text) * per + tail) * sr)
    frames = b"".join(struct.pack("<h", int(3000 * math.sin(2 * math.pi * 220 * i / sr))
                                  if lead * sr <= i < (lead + len(text) * per) * sr else 0) for i in range(n))
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(frames)
    return {"audio_base64": base64.b64encode(buf.getvalue()).decode(),
            "alignment": {"characters": list(text), "character_start_times_seconds": starts,
                          "character_end_times_seconds": [s + per for s in starts]}}


def tts(voice_id: str, text: str, model_id: str, settings: dict, previous_text: str | None = None,
        next_text: str | None = None) -> dict:
    """Text to speech with character timestamps (spends credits). Returns audio_base64 + alignment as sent."""
    if _fake():
        return _fake_tts(text)
    body = {"text": text, "model_id": model_id, "voice_settings": settings}
    if previous_text:
        body["previous_text"] = previous_text
    if next_text:
        body["next_text"] = next_text
    return json.loads(call("POST", f"/v1/text-to-speech/{voice_id}/with-timestamps?output_format=mp3_44100_128", body))


def voice_id(name: str) -> str:
    """Resolve a voice name (case-insensitive) to its id, or die listing what exists."""
    vs = voices()
    for v in vs:
        if v["name"].lower() == name.lower():
            return v["voice_id"]
    common.die(f'no ElevenLabs voice named "{name}"; voices: {", ".join(sorted(v["name"] for v in vs))}')


def cmd_check(_args) -> None:
    sub = json.loads(call("GET", "/v1/user/subscription"))
    used, limit = sub.get("character_count"), sub.get("character_limit")
    print(f"key OK: plan {sub.get('tier', '?')}, {used:,} of {limit:,} credits used" if used is not None else "key OK")


def cmd_music(args) -> None:
    body = {"prompt": args.prompt, "music_length_ms": int(round(args.dur * 1000))}
    if args.model:
        body["model_id"] = args.model
    save(call("POST", "/v1/music", body, accept="audio/mpeg"), args.out)


def cmd_sfx(args) -> None:
    body = {"text": args.prompt, "duration_seconds": args.dur, "prompt_influence": args.influence}
    save(call("POST", "/v1/sound-generation", body, accept="audio/mpeg"), args.out)


def cmd_voices(_args) -> None:
    for v in sorted(voices(), key=lambda v: (v.get("category") != "cloned", v["name"])):
        print(f"{v.get('category', '?'):12s} {v['name']}  ({v['voice_id']})")


def cmd_tts(args) -> None:
    if not args.spend:
        print(f"tts spends about {len(args.text) * CREDITS_PER_CHAR.get(args.model, 1.0):.0f} credits; "
              "re-run with --spend after the user approves")
        sys.exit(2)
    r = tts(voice_id(args.voice), args.text, args.model, {})
    save(base64.b64decode(r["audio_base64"]), args.out)
    Path(common.BUILD / args.out).with_suffix(".json").write_text(json.dumps(r["alignment"]), encoding="utf-8")


def main() -> None:
    ap = argparse.ArgumentParser(description="ElevenLabs music and sound effects (spends credits; ask first)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check", help="confirm the key works").set_defaults(fn=cmd_check)
    m = sub.add_parser("music", help="generate a music track")
    m.add_argument("prompt")
    m.add_argument("--dur", type=float, required=True, help="seconds")
    m.add_argument("--out", default="audio/track.mp3")
    m.add_argument("--model", default=None, help="model id, if ElevenLabs needs one named")
    m.set_defaults(fn=cmd_music)
    s = sub.add_parser("sfx", help="generate one sound effect")
    s.add_argument("prompt")
    s.add_argument("--dur", type=float, default=None, help="0.5-22 s; omit to let ElevenLabs choose")
    s.add_argument("--out", required=True)
    s.add_argument("--influence", type=float, default=0.5, help="0-1: how literally to follow the prompt")
    s.set_defaults(fn=cmd_sfx)
    sub.add_parser("voices", help="list the account's voices (spends nothing)").set_defaults(fn=cmd_voices)
    t = sub.add_parser("tts", help="one line of speech with timestamps (spends credits; needs --spend)")
    t.add_argument("text")
    t.add_argument("--voice", default="My Voice")
    t.add_argument("--model", default="eleven_multilingual_v2")
    t.add_argument("--out", required=True)
    t.add_argument("--spend", action="store_true")
    t.set_defaults(fn=cmd_tts)
    args = ap.parse_args()
    args.fn(args)


if __name__ == "__main__":
    main()
