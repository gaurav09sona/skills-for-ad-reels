#!/bin/bash
# 只测试视频渲染和音视频合成

set -e

PROJECT_DIR="/data/20260412_流程测试"
SCRIPT_FILE="$PROJECT_DIR/script_test_5s.json"
SKILL_DIR="$HOME/.hermes/skills/video-gen"
SCRIPTS_DIR="$SKILL_DIR/scripts"

echo "=== 视频渲染测试 ==="

# 检查音频文件
AUDIO_FILE="$PROJECT_DIR/audio_5s/narration_raw_test.mp3"
if [ ! -f "$AUDIO_FILE" ]; then
    echo "❌ 音频文件不存在: $AUDIO_FILE"
    exit 1
fi

# 检查音频时长
AUDIO_DUR=$(ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 "$AUDIO_FILE")
echo "音频时长: ${AUDIO_DUR}秒"

# 创建 timings.json
TIMINGS_FILE="$PROJECT_DIR/audio_5s/timings_test.json"
echo "[{\"shot\":1,\"start\":0,\"end\":$AUDIO_DUR,\"duration\":$AUDIO_DUR}]" | jq '.' > "$TIMINGS_FILE"
echo "✅ timings.json 已创建"

# 视频渲染
SHOT_ID="shot1_test"
OUTPUT_MP4="$PROJECT_DIR/raw_5s/${SHOT_ID}.mp4"
WORKFLOW_JSON="$PROJECT_DIR/workflow_5s/${SHOT_ID}.json"

if [ -f "$OUTPUT_MP4" ]; then
    echo "⏭️  $SHOT_ID 已存在"
else
    SHOT_DUR=$AUDIO_DUR
    SHOT_DATA=$(jq ".shots[0]" "$SCRIPT_FILE")
    VIDEO_PROMPT=$(echo "$SHOT_DATA" | jq -r '.video_prompt')
    SEED=$((10000 + $(date +%s) % 10000))
    
    echo "📽️ $SHOT_ID (${SHOT_DUR}s)"
    
    # 生成工作流
    node "$SCRIPTS_DIR/workflow_generator.js" "$VIDEO_PROMPT" "$SEED" "$SHOT_ID" "" "$SHOT_DUR" 2>/dev/null > "$WORKFLOW_JSON"
    
    # 检查工作流中的 num_frames
    NUM_FRAMES=$(grep "num_frames" "$WORKFLOW_JSON" | grep -o '[0-9]*')
    echo "工作流 num_frames: $NUM_FRAMES (预期: $(echo "$SHOT_DUR * 24" | bc | cut -d. -f1))"
    
    # 提交渲染
    echo "提交工作流到 ComfyUI..."
    timeout 300 node "$SCRIPTS_DIR/submit_workflow.js" "$WORKFLOW_JSON" "$SHOT_ID" "high" 2>&1
    
    if [ -f "$OUTPUT_MP4" ]; then
        echo "✅ $SHOT_ID 视频生成成功"
    else
        echo "❌ $SHOT_ID 视频生成失败"
        exit 1
    fi
fi

# 音视频合成
echo "=== 音视频合成 ==="
VIDEO_FILE="$PROJECT_DIR/raw_5s/${SHOT_ID}.mp4"
ALIGNED_FILE="$PROJECT_DIR/aligned_5s/${SHOT_ID}.mp4"
AUDIO_SEG="$PROJECT_DIR/audio_5s/${SHOT_ID}_seg.mp3"

if [ -f "$VIDEO_FILE" ]; then
    START=0
    DUR=$AUDIO_DUR
    
    # 切分音频
    ffmpeg -y -i "$AUDIO_FILE" -ss "$START" -t "$DUR" -c copy "$AUDIO_SEG" 2>/dev/null
    
    # 合成视频
    ffmpeg -y -i "$VIDEO_FILE" -i "$AUDIO_SEG" \
        -c:v libx264 -c:a aac \
        -map 0:v:0 -map 1:a:0 \
        -shortest \
        "$ALIGNED_FILE" 2>/dev/null
    
    echo "✅ $SHOT_ID 合成完成"
    
    # 检查时长
    VIDEO_DUR=$(ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 "$VIDEO_FILE")
    ALIGNED_DUR=$(ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 "$ALIGNED_FILE")
    AUDIO_SEG_DUR=$(ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 "$AUDIO_SEG")
    
    echo "=== 时长验证 ==="
    echo "原始视频: ${VIDEO_DUR}秒"
    echo "音频片段: ${AUDIO_SEG_DUR}秒"
    echo "对齐视频: ${ALIGNED_DUR}秒"
    echo "预期时长: ${DUR}秒"
    
    # 检查是否匹配
    if [ "$(echo "$VIDEO_DUR >= $DUR * 0.9" | bc)" -eq 1 ] && [ "$(echo "$VIDEO_DUR <= $DUR * 1.1" | bc)" -eq 1 ]; then
        echo "✅ 视频时长匹配（允许±10%误差）"
    else
        echo "❌ 视频时长不匹配"
    fi
    
    # 检查音频视频同步
    if [ "$(echo "$ALIGNED_DUR >= $DUR * 0.9" | bc)" -eq 1 ] && [ "$(echo "$ALIGNED_DUR <= $DUR * 1.1" | bc)" -eq 1 ]; then
        echo "✅ 音视频同步（允许±10%误差）"
    else
        echo "❌ 音视频不同步"
    fi
else
    echo "⚠️  $SHOT_ID 视频不存在，跳过合成"
fi

echo "=== 测试完成 ==="