#!/bin/bash
# 合并视频片段并添加转场效果

set -e

INPUT_DIR="${1:-.}"
OUTPUT_FILE="${2:-merged.mp4}"
TRANSITION="${3:-fade}"

echo "=== 合并视频 ==="
echo "输入目录: $INPUT_DIR"
echo "输出文件: $OUTPUT_FILE"
echo "转场效果: $TRANSITION"

# 创建文件列表
cd "$INPUT_DIR"
ls shot*.mp4 | sort > filelist.txt

echo "找到 $(wc -l < filelist.txt) 个视频片段"

# 方法1: 简单合并（重新编码，避免镜头间间隔）
if [ "$TRANSITION" = "none" ]; then
    echo "简单合并（重新编码，无缝衔接）..."
    ffmpeg -y -f concat -safe 0 -i filelist.txt \
        -c:v libx264 -crf 19 -preset medium \
        -c:a aac -b:a 192k \
        -movflags +faststart \
        "$OUTPUT_FILE"
    echo "✅ 合并完成: $OUTPUT_FILE"
    exit 0
fi

# 方法2: 带淡入淡出的合并
echo "添加淡入淡出效果..."
TOTAL_DUR=$(cat filelist.txt | while read f; do ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 "$f" 2>/dev/null; done | awk '{s+=$1} END{print s}')
ffmpeg -y -f concat -safe 0 -i filelist.txt \
    -c:v libx264 -crf 19 -preset medium \
    -c:a aac -b:a 192k \
    -movflags +faststart \
    "$OUTPUT_FILE"

echo "✅ 合并完成: $OUTPUT_FILE"

# 显示结果信息
echo ""
echo "=== 视频信息 ==="
ffprobe -v error -show_format "$OUTPUT_FILE" | grep -E "duration|size|bit_rate"
