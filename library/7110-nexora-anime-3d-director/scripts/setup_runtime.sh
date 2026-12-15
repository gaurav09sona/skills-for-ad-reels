#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
command -v node >/dev/null || { echo 'Node.js 22+ required'; exit 1; }
NODE_MAJOR="$(node -p 'Number(process.versions.node.split(".")[0])')"
[[ "$NODE_MAJOR" -ge 22 ]] || { echo 'Node.js 22+ required by the pinned Playwright runtime'; exit 1; }
command -v npm >/dev/null || { echo 'npm required'; exit 1; }
command -v ffmpeg >/dev/null || { echo 'FFmpeg required'; exit 1; }
command -v ffprobe >/dev/null || { echo 'ffprobe required'; exit 1; }
command -v python3 >/dev/null || { echo 'Python 3.10+ required'; exit 1; }

if [[ ! -d .venv ]]; then python3 -m venv .venv; fi
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
# Neural TTS is optional. Skip its download entirely when the user supplied a dialogue track.
if [[ "${NEXORA_SKIP_VOICE_DOWNLOAD:-0}" != "1" ]]; then
  python -m pip install piper-tts || echo '[NEXORA] Piper install failed; system TTS fallback will be used.'
  python scripts/download_voice_models.py || echo '[NEXORA] Piper voice download unavailable; system TTS fallback will be used.'
else
  echo '[NEXORA] User dialogue provided; neural voice download skipped.'
fi

# Install eSpeak-NG only when apt is available and the user has permission. No sudo escalation.
if ! command -v espeak-ng >/dev/null && ! command -v espeak >/dev/null && command -v apt-get >/dev/null && [[ "$(id -u)" == "0" ]]; then
  apt-get update && apt-get install -y espeak-ng || true
fi

npm install
npx playwright install chromium
python scripts/install_rhubarb.py || echo '[NEXORA] Rhubarb unavailable; use timestamped visemes or transcript fallback.'
mkdir -p web/lib/examples/jsm/loaders web/lib/examples/jsm/utils
cp node_modules/three/build/three.module.js web/lib/three.module.js
cp node_modules/three/examples/jsm/loaders/GLTFLoader.js web/lib/examples/jsm/loaders/GLTFLoader.js
cp node_modules/three/examples/jsm/utils/BufferGeometryUtils.js web/lib/examples/jsm/utils/BufferGeometryUtils.js
find_first() { for p in "$@"; do if [[ -f "$p" ]]; then echo "$p"; return 0; fi; done; return 1; }
VRM_FILE="$(find_first node_modules/@pixiv/three-vrm/lib/three-vrm.module.js node_modules/@pixiv/three-vrm/lib/three-vrm.module.min.js)" || { echo 'three-vrm ESM bundle missing'; exit 1; }
VRMA_FILE="$(find_first node_modules/@pixiv/three-vrm-animation/lib/three-vrm-animation.module.js node_modules/@pixiv/three-vrm-animation/lib/three-vrm-animation.module.min.js)" || { echo 'three-vrm-animation ESM bundle missing'; exit 1; }
cp "$VRM_FILE" web/lib/three-vrm.module.js
cp "$VRMA_FILE" web/lib/three-vrm-animation.module.js
python scripts/doctor.py
printf '\nNEXORA runtime setup complete. All local setup is handled here; no .env file is required for zero-asset mode.\n'
