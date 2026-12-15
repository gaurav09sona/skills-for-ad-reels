#!/bin/bash
# 简化流程测试脚本 - 只测试一个镜头

set -e

PROJECT_DIR="/data/20260412_流程测试"
SCRIPT_FILE="$PROJECT_DIR/script_test.json"
SKILL_DIR="$HOME/.hermes/skills/video-gen"
SCRIPTS_DIR="$SKILL_DIR/scripts"

echo "=== 简化流程测试 ==="

# 1. 准备目录
mkdir -p "$PROJECT_DIR/"{audio,raw,workflow,aligned,final,frames}

# 2. 音频生成
echo "=== Step 1: 音频生成 ==="
VENV_EDGE_TTS="/home/USER/.hermes/hermes-agent/venv/bin/edge-tts"
VOICE="zh-CN-YunxiNeural"
NARRATION_TXT="$PROJECT_DIR/audio/narration.txt"
FULL_AUDIO="$PROJECT_DIR/audio/narration_enhanced.mp3"

# 提取旁白文本
jq -r '.shots[] | .audio_text + "。"' "$SCRIPT_FILE" > "$NARRATION_TXT"
echo "旁白文本已生成: $(wc -c < "$NARRATION_TXT") 字节"

if [ ! -f "$FULL_AUDIO" ]; then
    echo "🎙️ 生成音频..."
    $VENV_EDGE_TTS --voice "$VOICE" --file "$NARRATION_TXT" --rate "+6%" --volume "+12%" --pitch "+12Hz" --write-media "$PROJECT_DIR/audio/narration_raw.mp3" 2>/dev/null
    
    # 音频增强
    ffmpeg -y -i "$PROJECT_DIR/audio/narration_raw.mp3" \
        -af "highpass=f=80, equalizer=f=3000:t=q:w=2:g=3, equalizer=f=5000:t=q:w=2:g=2, acompressor=threshold=-20dB:ratio=4:attack=5:release=50, volume=14dB" \
        "$FULL_AUDIO" 2>/dev/null
    echo "✅ 音频增强完成"
else
    echo "⏭️  音频已存在"
fi

# 检查音频时长
AUDIO_DUR=$(ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 "$FULL_AUDIO")
echo "音频总时长: ${AUDIO_DUR}秒"

# 3. 静音检测
echo "=== Step 2: 静音检测 ==="
SILENCE_LOG="$PROJECT_DIR/audio/silence_log.txt"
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

TIMINGS_FILE="$PROJECT_DIR/audio/timings.json"
TOTAL_SHOTS=$(jq '.shots | length' "$SCRIPT_FILE")

if [ "${#CUT_POINTS[@]}" -ne $((TOTAL_SHOTS + 1)) ]; then
    echo "⚠️  静音段($SILENCE_COUNT)与镜头数($TOTAL_SHOTS)不匹配，按字符比例分配"
    
    jq -r '.shots[].audio_text | length' "$SCRIPT_FILE" > /tmp/char_counts.txt
    TOTAL_CHARS=$(awk '{s+=$1} END{print s}' /tmp/char_counts.txt)
    
    DUR_SO_FAR=0
    TIMINGS="["
    for (( i=0; i<TOTAL_SHOTS; i++ )); do
        CHARS=$(sed -n "$((i+1))p" /tmp/char_counts.txt)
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

# 4. 视频渲染
echo "=== Step 3: 视频渲染 ==="
for (( i=0; i<TOTAL_SHOTS; i++ )); do
    SHOT_NUM=$((i+1))
    SHOT_ID="shot${SHOT_NUM}"
    OUTPUT_MP4="$PROJECT_DIR/raw/${SHOT_ID}.mp4"
    
    if [ -f "$OUTPUT_MP4" ]; then
        echo "⏭️  $SHOT_ID 已存在"
        continue
    fi
    
    SHOT_DUR=$(jq -r ".[$i].duration" "$TIMINGS_FILE")
    SHOT_DATA=$(jq ".shots[$i]" "$SCRIPT_FILE")
    VIDEO_PROMPT=$(echo "$SHOT_DATA" | jq -r '.video_prompt')
    SEED=$((10000 + i * 137 + $(date +%s) % 10000))
    
    echo "📽️ $SHOT_ID (${SHOT_DUR}s)"
    
    # 生成工作流
    node "$SCRIPTS_DIR/workflow_generator.js" "$VIDEO_PROMPT" "$SEED" "$SHOT_ID" "" "$SHOT_DUR" 2>/dev/null > "$PROJECT_DIR/workflow/${SHOT_ID}.json"
    
    # 提交渲染
    echo "提交工作流到 ComfyUI..."
    node "$SCRIPTS_DIR/submit_workflow.js" "$PROJECT_DIR/workflow/${SHOT_ID}.json" "$SHOT_ID" "high" 2>&1
    
    if [ -f "$OUTPUT_MP4" ]; then
        echo "✅ $SHOT_ID 视频生成成功"
    else
        echo "❌ $SHOT_ID 视频生成失败"
    fi
done

# 5. 音视频合成
echo "=== Step 4: 音视频合成 ==="
CONCAT_LIST="$PROJECT_DIR/final/concat_aligned.txt"
> "$CONCAT_LIST"

for (( i=0; i<TOTAL_SHOTS; i++ )); do
    SHOT_NUM=$((i+1))
    SHOT_ID="shot${SHOT_NUM}"
    VIDEO_FILE="$PROJECT_DIR/raw/${SHOT_ID}.mp4"
    ALIGNED_FILE="$PROJECT_DIR/aligned/${SHOT_ID}.mp4"
    AUDIO_SEG="$PROJECT_DIR/audio/${SHOT_ID}_seg.mp3"
    
    if [ -f "$ALIGNED_FILE" ]; then
        echo "file '../aligned/${SHOT_ID}.mp4'" >> "$CONCAT_LIST"
        continue
    fi
    
    if [ ! -f "$VIDEO_FILE" ]; then
        echo "⚠️  $SHOT_ID 视频不存在"
        continue
    fi
    
    START=$(jq -r ".[$i].start" "$TIMINGS_FILE")
    DUR=$(jq -r ".[$i].duration" "$TIMINGS_FILE")
    
    # 切分音频
    ffmpeg -y -i "$FULL_AUDIO" -ss "$START" -t "$DUR" -c copy "$AUDIO_SEG" 2>/dev/null
    
    # 合成视频
    ffmpeg -y -i "$VIDEO_FILE" -i "$AUDIO_SEG" \
        -c:v libx264 -c:a aac \
        -map 0:v:0 -map 1:a:0 \
        -shortest \
        "$ALIGNED_FILE" 2>/dev/null
    
    echo "✅ $SHOT_ID 合成完成"
    echo "file '../aligned/${SHOT_ID}.mp4'" >> "$CONCAT_LIST"
done

# 6. 合并最终视频
echo "=== Step 5: 合并最终视频 ==="
FINAL_OUTPUT="$PROJECT_DIR/final/final_with_audio.mp4"
if [ -f "$CONCAT_LIST" ]; then
    ffmpeg -y -f concat -safe 0 -i "$CONCAT_LIST" \
        -c:v libx264 -crf 19 -preset medium \
        -c:a aac -b:a 192k \
        -movflags +faststart \
        "$FINAL_OUTPUT" 2>/dev/null
    
    if [ -f "$FINAL_OUTPUT" ]; then
        FINAL_DUR=$(ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 "$FINAL_OUTPUT")
        FINAL_SIZE=$(ls -lh "$FINAL_OUTPUT" | awk '{print $5}')
        echo "✅ 最终视频生成成功"
        echo "   时长: ${FINAL_DUR}秒"
        echo "   大小: ${FINAL_SIZE}"
        echo "   路径: $FINAL_OUTPUT"
    else
        echo "❌ 最终视频生成失败"
    fi
else
    echo "❌ 合并列表不存在"
fi

echo "=== 测试完成 ==="