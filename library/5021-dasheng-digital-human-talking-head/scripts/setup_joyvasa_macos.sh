#!/usr/bin/env bash
set -euo pipefail

RUNTIME_ROOT="${DASHENG_DIGITAL_HUMAN_HOME:-$HOME/AI_MODELS/digital-human}"
REPO_DIR="$RUNTIME_ROOT/JoyVASA"
VENV_DIR="$RUNTIME_ROOT/.venv"
PY="$VENV_DIR/bin/python"
PYTHON_VERSION="${DASHENG_DIGITAL_HUMAN_PYTHON:-3.11}"
JOYVASA_COMMIT="${DASHENG_JOYVASA_COMMIT:-916a90f8de490e8648fee460c1200bd5d9a795af}"
HF_MIRROR="${DASHENG_HF_MIRROR:-https://hf-mirror.com}"
DOWNLOAD_WEIGHTS=1

export UV_CACHE_DIR="${DASHENG_UV_CACHE_DIR:-$RUNTIME_ROOT/.uv-cache}"
export HF_HOME="${DASHENG_HF_HOME:-$RUNTIME_ROOT/.hf-cache}"
export HF_HUB_CACHE="${HF_HUB_CACHE:-$HF_HOME/hub}"
export TMPDIR="${DASHENG_DIGITAL_HUMAN_TMP:-$RUNTIME_ROOT/.tmp}"

if [[ "${1:-}" == "--skip-weights" ]]; then
  DOWNLOAD_WEIGHTS=0
elif [[ -n "${1:-}" ]]; then
  echo "usage: setup_joyvasa_macos.sh [--skip-weights]" >&2
  exit 2
fi

if [[ "$(uname -s)" != "Darwin" || "$(uname -m)" != "arm64" ]]; then
  echo "This setup targets Apple Silicon macOS." >&2
  exit 1
fi

for tool in curl git ffmpeg ffprobe uv; do
  if ! command -v "$tool" >/dev/null 2>&1; then
    echo "Missing required tool: $tool" >&2
    exit 1
  fi
done

mkdir -p "$RUNTIME_ROOT" "$RUNTIME_ROOT/out" "$UV_CACHE_DIR" "$HF_HUB_CACHE" "$TMPDIR"

download_hf_file() {
  local repo="$1"
  local remote_path="$2"
  local destination="$3"
  if [[ -s "$destination" ]]; then
    return
  fi
  mkdir -p "$(dirname "$destination")"
  curl -L --fail --retry 3 --retry-delay 2 \
    "$HF_MIRROR/$repo/resolve/main/$remote_path?download=true" \
    -o "$destination"
}

if [[ ! -d "$REPO_DIR/.git" ]]; then
  git clone --depth 1 https://github.com/jdh-algo/JoyVASA.git "$REPO_DIR"
else
  echo "JoyVASA checkout already exists: $REPO_DIR" >&2
fi
git -C "$REPO_DIR" fetch --depth 1 origin "$JOYVASA_COMMIT"
git -C "$REPO_DIR" checkout --detach "$JOYVASA_COMMIT"

uv venv --python "$PYTHON_VERSION" "$VENV_DIR"
uv pip install --python "$PY" \
  torch==2.8.0 torchvision==0.23.0 torchaudio==2.8.0 \
  numpy==1.26.4 scipy==1.13.1 scikit-image==0.24.0 \
  opencv-python==4.10.0.84 imageio==2.34.2 imageio-ffmpeg==0.5.1 moviepy==1.0.3 \
  librosa==0.10.2.post1 transformers==4.39.2 \
  onnx==1.16.1 onnxruntime==1.18.0 \
  omegaconf==2.3.0 pyyaml==6.0.1 tyro==0.8.5 rich==13.7.1 tqdm==4.66.4 \
  einops==0.8.0 pykalman==0.9.7 ffmpeg-python==0.2.0 matplotlib==3.9.0 pillow \
  'huggingface_hub[cli,hf_xet]'

"$PY" - "$REPO_DIR" <<'PY'
from pathlib import Path
import sys

repo = Path(sys.argv[1])
patches = {
    "src/modules/common.py": [
        ("def enc_dec_mask(T, S, frame_width=2, expansion=0, device='cuda'):",
         "def enc_dec_mask(T, S, frame_width=2, expansion=0, device=None):"),
        ("    return (mask == 1).to(device=device)",
         "    return (mask == 1) if device is None else (mask == 1).to(device=device)"),
    ],
    "src/utils/helper.py": [
        ("                               n_diff_steps=model_args.n_diff_steps,)",
         "                               n_diff_steps=model_args.n_diff_steps,\n"
         "                               device=device,)"),
    ],
    "src/live_portrait_wmg_pipeline_animal.py": [
        ("        self.cropper: Cropper = Cropper(crop_cfg=crop_cfg, image_type='animal_face', flag_use_half_precision=inference_cfg.flag_use_half_precision)",
         "        # X-Pose does not support macOS. Pre-cropped animal portraits do not need it.\n"
         "        self.cropper = (\n"
         "            Cropper(crop_cfg=crop_cfg, image_type='animal_face', flag_use_half_precision=inference_cfg.flag_use_half_precision)\n"
         "            if inference_cfg.flag_do_crop\n"
         "            else None\n"
         "        )"),
        ("        crop_cfg = self.cropper.crop_cfg",
         "        crop_cfg = self.cropper.crop_cfg if self.cropper is not None else None"),
    ],
}
for rel, replacements in patches.items():
    path = repo / rel
    text = path.read_text(encoding="utf-8")
    updated = text
    for old, new in replacements:
        updated = updated.replace(old, new)
    if updated != text:
        path.write_text(updated, encoding="utf-8")
        print(f"patched {rel}")
PY

if [[ "$DOWNLOAD_WEIGHTS" -eq 1 ]]; then
  PW="$REPO_DIR/pretrained_weights"
  mkdir -p "$PW"
  download_hf_file jdh-algo/JoyVASA config.json "$PW/JoyVASA/config.json"
  download_hf_file jdh-algo/JoyVASA motion_generator/motion_generator_hubert_chinese.pt "$PW/JoyVASA/motion_generator/motion_generator_hubert_chinese.pt"
  download_hf_file jdh-algo/JoyVASA motion_template/motion_template.pkl "$PW/JoyVASA/motion_template/motion_template.pkl"
  download_hf_file TencentGameMate/chinese-hubert-base config.json "$PW/TencentGameMate:chinese-hubert-base/config.json"
  download_hf_file TencentGameMate/chinese-hubert-base preprocessor_config.json "$PW/TencentGameMate:chinese-hubert-base/preprocessor_config.json"
  download_hf_file TencentGameMate/chinese-hubert-base pytorch_model.bin "$PW/TencentGameMate:chinese-hubert-base/pytorch_model.bin"

  for remote_path in \
    liveportrait/base_models/appearance_feature_extractor.pth \
    liveportrait/base_models/motion_extractor.pth \
    liveportrait/base_models/spade_generator.pth \
    liveportrait/base_models/warping_module.pth \
    liveportrait/retargeting_models/stitching_retargeting_module.pth \
    liveportrait/landmark.onnx \
    liveportrait_animals/base_models/appearance_feature_extractor.pth \
    liveportrait_animals/base_models/motion_extractor.pth \
    liveportrait_animals/base_models/spade_generator.pth \
    liveportrait_animals/base_models/warping_module.pth \
    insightface/models/buffalo_l/2d106det.onnx \
    insightface/models/buffalo_l/det_10g.onnx; do
    download_hf_file KlingTeam/LivePortrait "$remote_path" "$PW/$remote_path"
  done
fi

PYTORCH_ENABLE_MPS_FALLBACK=1 "$PY" - <<'PY'
import torch
print(f"torch={torch.__version__}")
print(f"mps_available={torch.backends.mps.is_available()}")
if not torch.backends.mps.is_available():
    raise SystemExit("MPS is unavailable in the runtime venv")
PY

echo "$PY"
