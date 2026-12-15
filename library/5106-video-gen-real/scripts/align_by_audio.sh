#!/bin/bash
# 方案B：先生成连续音频，再根据音频时间点对齐视频镜头
# 用法: bash align_by_audio.sh <项目目录>

set -e

PROJECT_DIR="${1:?需要项目目录}"
VENV_EDGE_TTS="/home/USER/.hermes/hermes-agent/venv/bin/edge-tts"
VOICE="zh-CN-YunxiNeural"
AUDIO_DIR="${PROJECT_DIR}/audio"
RAW_DIR="${PROJECT_DIR}/raw"
FINAL_DIR="${PROJECT_DIR}/final"
ALIGNED_DIR="${PROJECT_DIR}/aligned"

mkdir -p "$AUDIO_DIR" "$ALIGNED_DIR"

echo "=== Step 1: 生成整段连续音频 ==="

# 合并所有旁白为一段连续文本（用句号+空行分隔，edge-tts 会自然停顿）
NARRATION_TXT="${AUDIO_DIR}/narration_full.txt"
jq -r '.shots[].audio_text' "${PROJECT_DIR}/script.json" | \
    awk '{printf "%s。", $0}' | sed 's/。$/。\n/' > "$NARRATION_TXT"

FULL_AUDIO="${AUDIO_DIR}/narration_full.mp3"

if [ ! -f "$FULL_AUDIO" ]; then
    $VENV_EDGE_TTS --voice "$VOICE" --file "$NARRATION_TXT" --rate "+6%" --volume "+12%" --pitch "+12Hz" --write-media "$FULL_AUDIO" 2>/dev/null
    echo "✅ 生成连续音频"
else
    echo "⏭️  连续音频已存在"
fi

FULL_DUR=$(ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 "$FULL_AUDIO")
echo "音频总时长: ${FULL_DUR}s"

echo ""
echo "=== Step 2: 用静音检测定位每句话的起止时间 ==="

# 用 ffmpeg silencedetect 找静音段（句子间的停顿）
SILENCE_LOG="${AUDIO_DIR}/silence_log.txt"
ffmpeg -i "$FULL_AUDIO" -af silencedetect=noise=-30dB:d=0.3 -f null - 2>&1 | \
    grep "silence_" > "$SILENCE_LOG" || true

echo "静音检测完成"

echo ""
echo "=== Step 3: 根据静音边界切分音频 ==="

# 读取静音检测结果，计算每段的起止时间
TOTAL_SHOTS=$(jq '.shots | length' "${PROJECT_DIR}/script.json")
CONCAT_LIST="${FINAL_DIR}/concat_aligned.txt"
> "$CONCAT_LIST"

# 解析静音段的结束时间 = 每句话的开始时间
SILENCE_ENDS=$(grep "silence_end" "$SILENCE_LOG" | awk -F'=' '{print $2}' | awk '{print $1}')

# 切分点：每个静音段结束的位置就是下一句的开始
# 第一句从0开始
START=0
SHOT_NUM=1

# 把静音结束时间作为切分点
CUT_POINTS=()
while IFS= read -r line; do
    CUT_POINTS+=("$line")
done <<< "$SILENCE_ENDS"

# 最后的切分点是音频结尾
CUT_POINTS+=("$FULL_DUR")

echo "切分点数量: ${#CUT_POINTS[@]}"
echo "镜头数量: $TOTAL_SHOTS"

# 如果切分点和镜头数不匹配，按镜头平均分配
if [ "${#CUT_POINTS[@]}" -lt "$TOTAL_SHOTS" ]; then
    echo "⚠️  切分点少于镜头数，按音频时长平均分配"
    DUR_PER_SHOT=$(echo "scale=3; $FULL_DUR / $TOTAL_SHOTS" | bc)
    CUT_POINTS=()
    for (( i=0; i<=TOTAL_SHOTS; i++ )); do
        CUT_POINT=$(echo "scale=3; $i * $DUR_PER_SHOT" | bc)
        CUT_POINTS+=("$CUT_POINT")
    done
fi

for (( i=0; i<TOTAL_SHOTS; i++ )); do
    SHOT_NUM=$((i+1))
    SHOT_ID="shot${SHOT_NUM}"
    VIDEO_FILE="${RAW_DIR}/${SHOT_ID}.mp4"
    ALIGNED_FILE="${ALIGNED_DIR}/${SHOT_ID}.mp4"
    AUDIO_SEGMENT="${AUDIO_DIR}/${SHOT_ID}_seg.mp3"

    if [ ! -f "$VIDEO_FILE" ]; then
        echo "⚠️  $SHOT_ID 视频不存在，跳过"
        continue
    fi

    START="${CUT_POINTS[$i]}"
    END="${CUT_POINTS[$((i+1))]}"
    DURATION=$(echo "$END - $START" | bc)

    # 跳过已存在的
    if [ -f "$ALIGNED_FILE" ]; then
        echo "⏭️  $SHOT_ID 已对齐"
        echo "file '../aligned/${SHOT_ID}.mp4'" >> "$CONCAT_LIST"
        continue
    fi

    echo -n "🎬 $SHOT_ID (${START}s → ${END}s, ${DURATION}s): "

    # 从整段音频切出该镜头的音频片段
    ffmpeg -y -i "$FULL_AUDIO" -ss "$START" -t "$DURATION" \
        -c copy "$AUDIO_SEGMENT" 2>/dev/null

    # 合成：视频 + 对应音频片段
    ffmpeg -y -i "$VIDEO_FILE" -i "$AUDIO_SEGMENT" \
        -c:v libx264 -c:a aac \
        -map 0:v:0 -map 1:a:0 \
        -shortest \
        "$ALIGNED_FILE" 2>/dev/null

    echo "✅"
    echo "file '../aligned/${SHOT_ID}.mp4'" >> "$CONCAT_LIST"
done

echo ""
echo "=== Step 4: 合并最终视频 ==="
FINAL_OUTPUT="${FINAL_DIR}/final_with_audio.mp4"

ffmpeg -y -f concat -safe 0 -i "$CONCAT_LIST" \
    -c:v libx264 -crf 19 -preset medium \
    -c:a aac -b:a 192k \
    -movflags +faststart \
    "$FINAL_OUTPUT" 2>/dev/null

TOTAL_DUR=$(ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 "$FINAL_OUTPUT")
TOTAL_SIZE=$(ls -lh "$FINAL_OUTPUT" | awk '{print $5}')

echo "✅ 完成！"
echo "   时长: ${TOTAL_DUR}秒"
echo "   大小: ${TOTAL_SIZE}"
echo "   路径: $FINAL_OUTPUT"
