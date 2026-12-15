#!/usr/bin/env python3
"""Download optional Piper neural voices into NEXORA's bundled local models directory.

No .env file or user-entered API key is required. Models are downloaded only during
runtime setup, never bundled in the small Claude Skill ZIP. Check each voice's model
card/license before commercial use.
"""
from __future__ import annotations
import argparse, shutil, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VOICE_DIR = ROOT / "models" / "voices"
DEFAULT_VOICES = ["en_US-amy-medium", "en_US-joe-medium"]
# Upstream Piper voice catalogue is used as a language/model reference. It currently
# lists English models but no Indonesian model. Third-party Indonesian models are
# intentionally not auto-downloaded because their model card/licence may be unclear.

def find_model(name: str) -> Path | None:
    found = list(VOICE_DIR.glob(f"{name}.onnx"))
    return found[0] if found else None

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--voice", action="append", default=[], help="Explicit Piper catalogue model ID (check its MODEL_CARD licence before use).")
    parser.add_argument("--offline", action="store_true", help="Only report already installed models.")
    args = parser.parse_args()
    VOICE_DIR.mkdir(parents=True, exist_ok=True)
    voices = args.voice or DEFAULT_VOICES
    print("[voice] Default catalogue models are English only. The official upstream Piper voice list does not currently list Indonesian.")
    print("[voice] For Indonesian natural voice, use an authorized user recording, a compatible licensed TTS connector, or a separately reviewed local model.")
    piper_module = subprocess.run([sys.executable, "-m", "pip", "show", "piper-tts"], capture_output=True, text=True)
    if piper_module.returncode != 0:
        if args.offline:
            print("Piper package not installed; skipping neural voice download.")
            return 0
        install = subprocess.run([sys.executable, "-m", "pip", "install", "piper-tts"], text=True)
        if install.returncode != 0:
            print("Piper installation failed; NEXORA will use the installed system speech fallback.")
            return 0
    for voice in voices:
        existing = find_model(voice)
        if existing:
            print(f"[voice] already installed: {existing}")
            continue
        if args.offline:
            print(f"[voice] not installed (offline mode): {voice}")
            continue
        cmd = [sys.executable, "-m", "piper.download_voices", voice, "--data-dir", str(VOICE_DIR)]
        print("[voice] downloading:", voice, flush=True)
        try:
            result = subprocess.run(cmd, text=True, capture_output=True, timeout=240)
        except subprocess.TimeoutExpired:
            print(f"[voice] timed out while downloading: {voice}")
            continue
        if result.returncode != 0 or not find_model(voice):
            detail = (result.stderr or result.stdout or "download did not produce an ONNX model")[-900:]
            print(f"[voice] unavailable: {voice}: {detail}")
            continue
        print(f"[voice] ready: {find_model(voice)}")
    installed = {v: str(find_model(v)) if find_model(v) else None for v in voices}
    report = VOICE_DIR / "voice_models.json"
    report.write_text(__import__("json").dumps({"models": installed, "note": "Check each model card/license before commercial distribution."}, indent=2) + "\n", encoding="utf-8")
    if not any(installed.values()):
        print("No Piper neural model was downloaded. eSpeak/macOS/Windows system voice remains the guide fallback.")
    if not any(name.lower().startswith("id_id") and path for name, path in installed.items()):
        print("No Indonesian Piper voice is installed. Indonesian dialogue will use a system guide voice or an external/user-supplied TTS source.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
