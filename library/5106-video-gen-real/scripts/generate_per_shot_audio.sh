#!/bin/bash
# 逐镜头生成音频并合并视频+音频
# 用法: bash generate_per_shot_audio.sh <项目目录>

set -e

PROJECT_DIR="${1:?需要项目目录}"
VENV_EDGE_TTS="/home/USER/.hermes/hermes-agent/venv/bin/edge-tts"
VOICE="zh-CN-YunxiNeural"
AUDIO_DIR="${PROJECT_DIR}/audio"
RAW_DIR="${PROJECT_DIR}/raw"
FINAL_DIR="${PROJECT_DIR}/final"
ALIGNED_DIR="${PROJECT_DIR}/aligned"

mkdir -p "$AUDIO_DIR" "$ALIGNED_DIR"

echo "=== 逐镜头生成音频 ==="

TOTAL_SHOTS=$(jq '.shots | length' "${PROJECT_DIR}/script.json")
echo "共 $TOTAL_SHOTS 个镜头"

# Step 1: 为每个镜头生成独立音频
for (( i=0; i<TOTAL_SHOTS; i++ )); do
    SHOT_NUM=$((i+1))
    SHOT_ID="shot${SHOT_NUM}"
    AUDIO_TXT="${AUDIO_DIR}/${SHOT_ID}.txt"
    AUDIO_MP3="${AUDIO_DIR}/${SHOT_ID}.mp3"
    
    # 提取该镜头的旁白文本
    jq -r ".shots[$i].audio_text" "${PROJECT_DIR}/script.json" > "$AUDIO_TXT"
    
    # 跳过已存在的
    if [ -f "$AUDIO_MP3" ]; then
        echo "⏭️  $SHOT_ID 音频已存在"
        continue
    fi
    
    echo -n "🎙️ $SHOT_ID: "
    $VENV_EDGE_TTS --voice "$VOICE" --file "$AUDIO_TXT" --rate "+6%" --volume "+12%" --pitch "+12Hz" --write-media "$AUDIO_MP3" 2>/dev/null
    
    DUR=$(ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 "$AUDIO_MP3" 2>/dev/null)
    echo "✅ ${DUR}s"
done

# Step 2: 对齐每个镜头的视频和音频
echo ""
echo "=== 对齐视频和音频 ==="

CONCAT_LIST="${FINAL_DIR}/concat_aligned.txt"
> "$CONCAT_LIST"

for (( i=0; i<TOTAL_SHOTS; i++ )); do
    SHOT_NUM=$((i+1))
    SHOT_ID="shot${SHOT_NUM}"
    VIDEO_FILE="${RAW_DIR}/${SHOT_ID}.mp4"
    AUDIO_FILE="${AUDIO_DIR}/${SHOT_ID}.mp3"
    ALIGNED_FILE="${ALIGNED_DIR}/${SHOT_ID}.mp4"
    
    # 跳过已存在的
    if [ -f "$ALIGNED_FILE" ]; then
        echo "⏭️  $SHOT_ID 已对齐"
        echo "file '../aligned/${SHOT_ID}.mp4'" >> "$CONCAT_LIST"
        continue
    fi
    
    if [ ! -f "$VIDEO_FILE" ]; then
        echo "⚠️  $SHOT_ID 视频不存在，跳过"
        continue
    fi
    
    if [ ! -f "$AUDIO_FILE" ]; then
        echo "⚠️  $SHOT_ID 音频不存在，跳过"
        continue
    fi
    
    # 获取音频时长
    AUDIO_DUR=$(ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 "$AUDIO_FILE" 2>/dev/null)
    VIDEO_DUR=$(ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 "$VIDEO_FILE" 2>/dev/null)
    
    echo -n "🎬 $SHOT_ID (视频:${VIDEO_DUR}s → 音频:${AUDIO_DUR}s): "
    
    # 用音频时长来裁剪/延长视频
    # 如果音频比视频长：视频循环/定格
    # 如果音频比视频短：裁剪视频到音频长度
    ffmpeg -y -i "$VIDEO_FILE" -i "$AUDIO_FILE" \
        -c:v libx264 -c:a aac \
        -map 0:v:0 -map 1:a:0 \
        -t "$AUDIO_DUR" \
        -shortest \
        "$ALIGNED_FILE" 2>/dev/null
    
    echo "✅"
    echo "file '../aligned/${SHOT_ID}.mp4'" >> "$CONCAT_LIST"
done

# Step 3: 合并所有对齐后的镜头
echo ""
echo "=== 合并最终视频 ==="
FINAL_OUTPUT="${FINAL_DIR}/final_with_audio.mp4"

ffmpeg -y -f concat -safe 0 -i "$CONCAT_LIST" \
    -c:v libx264 -crf 19 -preset medium \
    -c:a aac -b:a 192k \
    -movflags +faststart \
    "$FINAL_OUTPUT" 2>/dev/null

TOTAL_DUR=$(ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 "$FINAL_OUTPUT" 2>/dev/null)
TOTAL_SIZE=$(ls -lh "$FINAL_OUTPUT" | awk '{print $5}')

echo "✅ 完成！"
echo "   时长: ${TOTAL_DUR}秒"
echo "   大小: ${TOTAL_SIZE}"
echo "   路径: $FINAL_OUTPUT"
