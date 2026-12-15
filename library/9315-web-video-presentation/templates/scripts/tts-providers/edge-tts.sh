#!/usr/bin/env bash
# ────────────────────────────────────────────────────────────────────
# edge-tts.sh — 微软 Edge 大声部（免费、无需 API key）
#
# 本仓库的**默认 provider**：clone 下来 pip 装一个包就能出声，
# 不用注册、不用充值、不用配 key。中文音色也够用。
#
# 安装：
#   pipx install edge-tts        # 推荐（隔离环境）
#   # 或
#   pip install --user edge-tts
#
# 常用中文音色（`edge-tts --list-voices | grep zh-CN` 看全量）：
#   zh-CN-YunxiNeural       男 · 少年感，轻快        ← 本文件默认
#   zh-CN-YunjianNeural     男 · 沉稳，适合叙述
#   zh-CN-YunyangNeural     男 · 新闻播报腔
#   zh-CN-XiaoxiaoNeural    女 · 通用
#   zh-CN-XiaoyiNeural      女 · 活泼
#   en-US-AndrewNeural      英文男
#   en-US-AvaNeural         英文女
#
# 换音色：
#   PRESENTATION_TTS_VOICE=zh-CN-YunjianNeural npm run synthesize-audio
#   npm run synthesize-audio -- --voice=zh-CN-XiaoxiaoNeural
#
# 调语速/音量（可选环境变量，格式同 edge-tts 原生参数）：
#   EDGE_TTS_RATE="+10%"     EDGE_TTS_VOLUME="+0%"
#
# ⚠️ edge-tts 走微软公网服务，需要联网；偶发 503 时本函数会退避重试 2 次。
# ────────────────────────────────────────────────────────────────────

EDGE_TTS_DEFAULT_VOICE="${EDGE_TTS_DEFAULT_VOICE:-zh-CN-YunxiNeural}"

tts_check() {
  command -v edge-tts >/dev/null 2>&1 || {
    echo "edge-tts 未安装"
    return 1
  }
  command -v ffmpeg >/dev/null 2>&1 || {
    echo "ffmpeg 未安装（用于统一采样率/声道）"
    return 1
  }
}

tts_install_help() {
  cat <<'EOF'
装 edge-tts（二选一）：
  pipx install edge-tts          # 推荐
  pip install --user edge-tts

装 ffmpeg：
  macOS   brew install ffmpeg
  Ubuntu  sudo apt install ffmpeg
  Windows winget install Gyan.FFmpeg
EOF
}

tts_synthesize() {
  local text="$1" out="$2" voice="${3:-$EDGE_TTS_DEFAULT_VOICE}"
  local raw attempt=0
  raw="$(mktemp -t edgetts).mp3"

  while [ "$attempt" -lt 3 ]; do
    if edge-tts \
        --voice "$voice" \
        ${EDGE_TTS_RATE:+--rate="$EDGE_TTS_RATE"} \
        ${EDGE_TTS_VOLUME:+--volume="$EDGE_TTS_VOLUME"} \
        --text "$text" \
        --write-media "$raw" >/dev/null 2>&1 && [ -s "$raw" ]; then
      break
    fi
    attempt=$((attempt + 1))
    [ "$attempt" -lt 3 ] && sleep $((attempt * 2))
  done

  if [ ! -s "$raw" ]; then
    rm -f "$raw"
    echo "edge-tts 连续 3 次没产出音频（多半是网络或音色名写错）" >&2
    return 1
  fi

  # 统一成 48kHz / 单声道 / 128kbps —— 各 provider 出来的规格不一，
  # 不统一的话逐帧渲染器拼整片音轨时会出现采样率跳变。
  ffmpeg -y -loglevel error -i "$raw" -ar 48000 -ac 1 -b:a 128k "$out"
  local rc=$?
  rm -f "$raw"
  return $rc
}
