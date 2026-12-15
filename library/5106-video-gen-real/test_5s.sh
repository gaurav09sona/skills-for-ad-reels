#!/bin/bash
# 5秒视频测试

set -e

PROJECT_DIR="/data/20260412_流程测试"
SCRIPT_FILE="$PROJECT_DIR/script_test_5s.json"
SKILL_DIR="$HOME/.hermes/skills/video-gen"
SCRIPTS_DIR="$SKILL_DIR/scripts"

echo "=== 5秒视频测试 ==="

# 创建5秒测试脚本
cat > "$SCRIPT_FILE" << 'EOF'
{
  "title": "5秒测试视频",
  "series": "测试系列",
  "episode": 0,
  "total_duration": 5,
  "total_shots": 1,
  "scene_type": "modern",
  "characters": ["测试人员"],
  "shots": [
    {
      "shot": 1,
      "duration": 5,
      "words": 20,
      "video_desc": "现代办公室，测试人员面对镜头",
      "video_prompt": "modern office, Chinese professional in his 30s, white shirt, speaking confidently to camera, medium shot, bright office lighting, cinematic",
      "negative_prompt": "nsfw, low quality, blurry, distorted face, extra limbs, bad anatomy, ugly, watermark, text, signature, logo, messy background, duplicate, mutilated, cropped, jpeg artifacts, unrealistic lighting, oversaturated, cartoon, anime, 3D render, CGI, exaggerated proportions, fantasy, neon",
      "audio_text": "这是一个五秒钟的测试视频。",
      "start_strength": 1.0,
      "scene_type": "modern"
    }
  ]
}
EOF

echo "✅ 测试脚本已创建"

# 准备目录
mkdir -p "$PROJECT_DIR/"{audio_5s,raw_5s,workflow_5s,aligned_5s,final_5s,frames_5s}

# 音频生成
echo "=== Step 1: 音频生成 ==="
VENV_EDGE_TTS="/home/USER/.hermes/hermes-agent/venv/bin/edge-tts"
VOICE="zh-CN-YunxiNeural"
NARRATION_TXT="$PROJECT_DIR/audio_5s/narration.txt"
FULL_AUDIO="$PROJECT_DIR/audio_5s/narration_enhanced.mp3"

# 提取旁白文本
jq -r '.shots[] | .audio_text + "。"' "$SCRIPT_FILE" > "$NARRATION_TXT"
echo "旁白文本已生成: $(wc -c < "$NARRATION_TXT") 字节"

echo "🎙️ 生成音频..."
$VENV_EDGE_TTS --voice "$VOICE" --file "$NARRATION_TXT" --rate "+6%" --volume "+12%" --pitch "+12Hz" --write-media "$PROJECT_DIR/audio_5s/narration_raw.mp3" 2>/dev/null

# 音频增强
ffmpeg -y -i "$PROJECT_DIR/audio_5s/narration_raw.mp3" \
    -af "highpass=f=80, equalizer=f=3000:t=q:w=2:g=3, equalizer=f=5000:t=q:w=2:g=2, acompressor=threshold=-20dB:ratio=4:attack=5:release=50, volume=14dB" \
    "$FULL_AUDIO" 2>/dev/null
echo "✅ 音频增强完成"

# 检查音频时长
AUDIO_DUR=$(ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 "$FULL_AUDIO")
echo "音频总时长: ${AUDIO_DUR}秒"

# 静音检测
echo "=== Step 2: 静音检测 ==="
SILENCE_LOG="$PROJECT_DIR/audio_5s/silence_log.txt"
ffmpeg -i "$FULL_AUDIO" -af silencedetect=noise=-30dB:d=0.25 -f null - 2>&1 | \
    grep "silence_end" | awk -F'=' '{print $2}' | awk '{print $1}' > "$SILENCE_LOG" || true

SILENCE_COUNT=$(wc -l < "$SILENCE_LOG")
echo "检测到 $SILENCE_COUNT 个静音段"

# 构建切分点
CUT_POINTS=("0")
while IFS= read -r line; do
    CUT_POINTS+=("$line")
done < "$SILENCE_LOG"
CUT_POINTS+=("$AUDIO_DUR")

TIMINGS_FILE="$PROJECT_DIR/audio_5s/timings.json"
TOTAL_SHOTS=$(jq '.shots | length' "$SCRIPT_FILE")

if [ "${#CUT_POINTS[@]}" -ne $((TOTAL_SHOTS + 1)) ]; then
    echo "⚠️  静音段($SILENCE_COUNT)与镜头数($TOTAL_SHOTS)不匹配，按字符比例分配"
    
    jq -r '.shots[].audio_text | length' "$SCRIPT_FILE" > /tmp/char_counts_5s.txt
    TOTAL_CHARS=$(awk '{s+=$1} END{print s}' /tmp/char_counts_5s.txt)
    
    DUR_SO_FAR=0
    TIMINGS="["
    for (( i=0; i<TOTAL_SHOTS; i++ )); do
        CHARS=$(sed -n "$((i+1))p" /tmp/char_counts_5s.txt)
        SHOT_DUR=$(echo "scale=3; $AUDIO_DUR * $CHARS / $TOTAL_CHARS" | bc)
        END=$(echo "scale=3; $DUR_SO_FAR + $SHOT_DUR" | bc)
        [ $i -gt 0 ] && TIMINGS+=","
        TIMINGS+="{\"shot\":$((i+1)),\"start\":$DUR_SO_FAR,\"end\":$END,\"duration\":$SHOT_DUR}"
        DUR_SO_FAR=$END
    done
    TIMINGS+="]"
else
    echo "✅ 静音段与镜头数匹配"
    
    TIMINGS="["
    for (( i=0; i<TOTAL_SHOTS; i++ )); do
        START="${CUT_POINTS[$i]}"
        END="${CUT_POINTS[$((i+1))]}"
        DUR=$(echo "scale=3; $END - $START" | bc)
        [ $i -gt 0 ] && TIMINGS+=","
        TIMINGS+="{\"shot\":$((i+1)),\"start\":$START,\"end\":$END,\"duration\":$DUR}"
    done
    TIMINGS+="]"
fi

echo "$TIMINGS" | jq '.' > "$TIMINGS_FILE"
echo "时长配置已保存到 $TIMINGS_FILE"

# 显示时长配置
echo "镜头时长配置:"
jq -r '.[] | "[Shot \(.shot)] \(.duration)s"' "$TIMINGS_FILE"

# 视频渲染
echo "=== Step 3: 视频渲染 ==="
SHOT_ID="shot1"
OUTPUT_MP4="$PROJECT_DIR/raw_5s/${SHOT_ID}.mp4"
WORKFLOW_JSON="$PROJECT_DIR/workflow_5s/${SHOT_ID}.json"

if [ -f "$OUTPUT_MP4" ]; then
    echo "⏭️  $SHOT_ID 已存在"
else
    SHOT_DUR=$(jq -r ".[0].duration" "$TIMINGS_FILE")
    SHOT_DATA=$(jq ".shots[0]" "$SCRIPT_FILE")
    VIDEO_PROMPT=$(echo "$SHOT_DATA" | jq -r '.video_prompt')
    SEED=$((10000 + $(date +%s) % 10000))
    
    echo "📽️ $SHOT_ID (${SHOT_DUR}s)"
    
    # 生成工作流
    node "$SCRIPTS_DIR/workflow_generator.js" "$VIDEO_PROMPT" "$SEED" "$SHOT_ID" "" "$SHOT_DUR" 2>/dev/null > "$WORKFLOW_JSON"
    
    # 检查工作流中的 num_frames
    NUM_FRAMES=$(grep "num_frames" "$WORKFLOW_JSON" | grep -o '[0-9]*')
    echo "工作流 num_frames: $NUM_FRAMES"
    
    # 提交渲染
    echo "提交工作流到 ComfyUI..."
    timeout 300 node "$SCRIPTS_DIR/submit_workflow.js" "$WORKFLOW_JSON" "$SHOT_ID" "high" 2>&1
    
    if [ -f "$OUTPUT_MP4" ]; then
        echo "✅ $SHOT_ID 视频生成成功"
    else
        echo "❌ $SHOT_ID 视频生成失败"
    fi
fi

# 音视频合成
echo "=== Step 4: 音视频合成 ==="
VIDEO_FILE="$PROJECT_DIR/raw_5s/${SHOT_ID}.mp4"
ALIGNED_FILE="$PROJECT_DIR/aligned_5s/${SHOT_ID}.mp4"
AUDIO_SEG="$PROJECT_DIR/audio_5s/${SHOT_ID}_seg.mp3"

if [ -f "$VIDEO_FILE" ]; then
    START=$(jq -r ".[0].start" "$TIMINGS_FILE")
    DUR=$(jq -r ".[0].duration" "$TIMINGS_FILE")
    
    # 切分音频
    ffmpeg -y -i "$FULL_AUDIO" -ss "$START" -t "$DUR" -c copy "$AUDIO_SEG" 2>/dev/null
    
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
else
    echo "⚠️  $SHOT_ID 视频不存在，跳过合成"
fi

echo "=== 测试完成 ==="