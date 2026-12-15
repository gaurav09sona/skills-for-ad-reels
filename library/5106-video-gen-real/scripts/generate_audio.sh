#!/bin/bash
# 生成配音

set -e

TEXT_FILE="${1:-}"
OUTPUT_FILE="${2:-narration.mp3}"
VOICE="${3:-zh-CN-YunxiNeural}"

if [ -z "$TEXT_FILE" ]; then
    echo "Usage: $0 <text_file> [output_file] [voice]"
    echo ""
    echo "Voices:"
    echo "  zh-CN-YunxiNeural - 男声，沉稳"
    echo "  zh-CN-YunyangNeural - 男声，新闻"
    echo "  zh-CN-XiaoxiaoNeural - 女声，温柔"
    exit 1
fi

echo "=== 生成配音 ==="
echo "文本文件: $TEXT_FILE"
echo "输出文件: $OUTPUT_FILE"
echo "声音: $VOICE"

# 检查 edge-tts 是否安装
if ! command -v edge-tts &> /dev/null; then
    echo "edge-tts 不在 PATH，尝试使用虚拟环境..."
    if [ -f "/home/USER/.hermes/hermes-agent/venv/bin/edge-tts" ]; then
        EDGE_TTS="/home/USER/.hermes/hermes-agent/venv/bin/edge-tts"
    else
        echo "❌ edge-tts 未安装"
        exit 1
    fi
else
    EDGE_TTS="edge-tts"
fi

# 生成配音
$EDGE_TTS --voice "$VOICE" --file "$TEXT_FILE" --rate +6% --volume +12% --pitch +12Hz --write-media "$OUTPUT_FILE"

# 音频增强（edge-tts 默认输出太小声，约 -24dB）
echo "🔊 音频增强..."
ENHANCED_FILE="${OUTPUT_FILE%.mp3}_enhanced.mp3"
ffmpeg -y -i "$OUTPUT_FILE" \
    -af "highpass=f=80, equalizer=f=3000:g=3, equalizer=f=5000:g=2, acompressor=threshold=-20dB:ratio=4, volume=14dB" \
    -c:a aac -b:a 192k \
    "$ENHANCED_FILE" 2>/dev/null

if [ -f "$ENHANCED_FILE" ] && [ -s "$ENHANCED_FILE" ]; then
    mv "$ENHANCED_FILE" "$OUTPUT_FILE"
    echo "✅ 增强完成"
else
    echo "⚠️ 增强失败，使用原始音频"
fi

echo "✅ 配音生成完成: $OUTPUT_FILE"
ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 "$OUTPUT_FILE"
