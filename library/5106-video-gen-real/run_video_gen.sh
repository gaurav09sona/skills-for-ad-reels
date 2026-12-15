#!/bin/bash
# 视频生成流水线 - 音频先行版
# 用法: bash run_video_gen.sh <项目名> <主题>

set -e

PROJECT_NAME=$1
TOPIC=$2
DATE=$(date +%Y%m%d)

SKILL_DIR="$HOME/.hermes/skills/video-gen"
SCRIPTS_DIR="${SKILL_DIR}/scripts"
PROJECT_DIR="/data/${DATE}_${PROJECT_NAME}"

# --- SSH 远程配置 ---
REMOTE_HOST="YOUR_SSH_USER@YOUR_COMFYUI_HOST"
REMOTE_PASS="YOUR_PASSWORD"
SSH_CMD="sshpass -p '${REMOTE_PASS}' ssh -o StrictHostKeyChecking=no ${REMOTE_HOST}"
SCP_CMD="sshpass -p '${REMOTE_PASS}' scp -o StrictHostKeyChecking=no"

# ==========================================
# Step 0: 环境检查
# ==========================================
echo "=== Step 0: 环境预检 ==="
bash "${SCRIPTS_DIR}/env_check.sh" || exit 1

mkdir -p "${PROJECT_DIR}/"{raw,final,frames,workflow,audio,aligned}

if [ ! -f "${PROJECT_DIR}/script.json" ]; then
    echo "❌ 未找到 script.json，请先生成剧本"
    exit 1
fi

# 提示词校验
echo ""
echo "=== Step 0.5: 提示词校验 ==="
bash "${SCRIPTS_DIR}/validate_prompts.sh" "${PROJECT_DIR}/script.json" || exit 1

TOTAL_SHOTS=$(jq '.shots | length' "${PROJECT_DIR}/script.json")
VENV_EDGE_TTS="/home/USER/.hermes/hermes-agent/venv/bin/edge-tts"
VOICE="zh-CN-YunxiNeural"

# ==========================================
# Step 1: 生成连续音频
# ==========================================
echo ""
echo "=== Step 1: 生成连续音频 ==="

NARRATION_TXT="${PROJECT_DIR}/audio/narration.txt"
FULL_AUDIO="${PROJECT_DIR}/audio/narration_enhanced.mp3"

# 提取旁白文本（用句号分隔每句话，edge-tts 会自然停顿）
jq -r '.shots[] | .audio_text + "。"' "${PROJECT_DIR}/script.json" > "$NARRATION_TXT"

if [ ! -f "$FULL_AUDIO" ]; then
    echo "🎙️ 生成中..."
    $VENV_EDGE_TTS --voice "$VOICE" --file "$NARRATION_TXT" --rate "+6%" --volume "+12%" --pitch "+12Hz" --write-media "${PROJECT_DIR}/audio/narration_raw.mp3" 2>/dev/null

    # 音频增强
    ffmpeg -y -i "${PROJECT_DIR}/audio/narration_raw.mp3" \
        -af "highpass=f=80, equalizer=f=3000:t=q:w=2:g=3, equalizer=f=5000:t=q:w=2:g=2, acompressor=threshold=-20dB:ratio=4:attack=5:release=50, volume=14dB" \
        "$FULL_AUDIO" 2>/dev/null
    echo "✅ 音频增强完成"
else
    echo "⏭️  音频已存在"
fi

FULL_DUR=$(ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 "$FULL_AUDIO")
echo "音频总时长: ${FULL_DUR}秒"

# ==========================================
# Step 2: 静音检测，获取每个镜头的音频实际时长
# ==========================================
echo ""
echo "=== Step 2: 检测镜头时长（来自音频） ==="

SILENCE_LOG="${PROJECT_DIR}/audio/silence_log.txt"
ffmpeg -i "$FULL_AUDIO" -af silencedetect=noise=-30dB:d=0.25 -f null - 2>&1 | \
    grep "silence_end" | awk -F'=' '{print $2}' | awk '{print $1}' > "$SILENCE_LOG"

SILENCE_COUNT=$(wc -l < "$SILENCE_LOG")
echo "检测到 $SILENCE_COUNT 个静音段"

# 构建切分点
CUT_POINTS=("0")
while IFS= read -r line; do
    CUT_POINTS+=("$line")
done < "$SILENCE_LOG"
CUT_POINTS+=("$FULL_DUR")

TIMINGS_FILE="${PROJECT_DIR}/audio/timings.json"

if [ "${#CUT_POINTS[@]}" -ne $((TOTAL_SHOTS + 1)) ]; then
    echo "⚠️  静音段($SILENCE_COUNT)与镜头数($TOTAL_SHOTS)不匹配，按字符比例分配"

    jq -r '.shots[].audio_text | length' "${PROJECT_DIR}/script.json" > /tmp/char_counts.txt
    TOTAL_CHARS=$(awk '{s+=$1} END{print s}' /tmp/char_counts.txt)

    DUR_SO_FAR=0
    TIMINGS="["
    for (( i=0; i<TOTAL_SHOTS; i++ )); do
        CHARS=$(sed -n "$((i+1))p" /tmp/char_counts.txt)
        SHOT_DUR=$(echo "scale=3; $FULL_DUR * $CHARS / $TOTAL_CHARS" | bc)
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
echo "时长配置已保存"

# ==========================================
# Step 3: 渲染分镜（帧数匹配音频时长）
# ==========================================
echo ""
echo "=== Step 3: 渲染分镜 ==="

for (( i=0; i<TOTAL_SHOTS; i++ )); do
    SHOT_NUM=$((i+1))
    SHOT_ID="shot${SHOT_NUM}"
    OUTPUT_MP4="${PROJECT_DIR}/raw/${SHOT_ID}.mp4"

    if [ -f "$OUTPUT_MP4" ]; then
        echo "⏭️  $SHOT_ID 已存在"
        continue
    fi

    SHOT_DUR=$(jq -r ".[$i].duration" "$TIMINGS_FILE")
    SHOT_DATA=$(jq ".shots[$i]" "${PROJECT_DIR}/script.json")
    VIDEO_PROMPT=$(echo "$SHOT_DATA" | jq -r '.video_prompt')
    SEED=$((10000 + i * 137 + $(date +%s) % 10000))

    # I2V
    PREV_FRAME="${PROJECT_DIR}/frames/shot${i}_last.png"
    I2V_PARAM=""
    [ $i -gt 0 ] && [ -f "$PREV_FRAME" ] && I2V_PARAM="$PREV_FRAME"

    echo "📽️ $SHOT_ID (${SHOT_DUR}s)"

    # 生成工作流
    if [ -n "$I2V_PARAM" ]; then
        node "${SCRIPTS_DIR}/workflow_generator.js" "$VIDEO_PROMPT" "$SEED" "$SHOT_ID" "$I2V_PARAM" "$SHOT_DUR" 2>/dev/null > "${PROJECT_DIR}/workflow/${SHOT_ID}.json"
    else
        node "${SCRIPTS_DIR}/workflow_generator.js" "$VIDEO_PROMPT" "$SEED" "$SHOT_ID" "" "$SHOT_DUR" 2>/dev/null > "${PROJECT_DIR}/workflow/${SHOT_ID}.json"
    fi

    # 提交渲染
    node "${SCRIPTS_DIR}/submit_workflow.js" "${PROJECT_DIR}/workflow/${SHOT_ID}.json" "$SHOT_ID" "high" 2>&1

    # 下载
    sleep 2
    HISTORY=$(curl -s "http://YOUR_COMFYUI_HOST:8188/history" 2>/dev/null)
    VIDEO_FILENAME=$(echo "$HISTORY" | jq -r "[to_entries[] | .value.outputs // {} | to_entries[] | .value.gifs[]?.filename // empty] | map(select(startswith(\"${SHOT_ID}_\"))) | last // empty" 2>/dev/null)

    if [ -n "$VIDEO_FILENAME" ] && [ "$VIDEO_FILENAME" != "null" ]; then
        curl -s -o "$OUTPUT_MP4" "http://YOUR_COMFYUI_HOST:8188/view?filename=${VIDEO_FILENAME}&type=output&subfolder=&format=video/h264-mp4" 2>/dev/null
        ffmpeg -y -i "$OUTPUT_MP4" -vf "select='eq(n,0)'" -vframes 1 "${PROJECT_DIR}/frames/${SHOT_ID}_last.png" 2>/dev/null
        echo "✅ $SHOT_ID 完成"
    else
        echo "⚠️  $SHOT_ID 下载失败"
    fi
done

# ==========================================
# Step 4: 音视频合成
# ==========================================
echo ""
echo "=== Step 4: 音视频合成 ==="

CONCAT_LIST="${PROJECT_DIR}/final/concat_aligned.txt"
> "$CONCAT_LIST"

for (( i=0; i<TOTAL_SHOTS; i++ )); do
    SHOT_NUM=$((i+1))
    SHOT_ID="shot${SHOT_NUM}"
    VIDEO_FILE="${PROJECT_DIR}/raw/${SHOT_ID}.mp4"
    ALIGNED_FILE="${PROJECT_DIR}/aligned/${SHOT_ID}.mp4"
    AUDIO_SEG="${PROJECT_DIR}/audio/${SHOT_ID}_seg.mp3"

    if [ -f "$ALIGNED_FILE" ]; then
        echo "file '../aligned/${SHOT_ID}.mp4'" >> "$CONCAT_LIST"
        continue
    fi

    [ ! -f "$VIDEO_FILE" ] && echo "⚠️  $SHOT_ID 视频不存在" && continue

    START=$(jq -r ".[$i].start" "$TIMINGS_FILE")
    DUR=$(jq -r ".[$i].duration" "$TIMINGS_FILE")

    ffmpeg -y -i "$FULL_AUDIO" -ss "$START" -t "$DUR" -c copy "$AUDIO_SEG" 2>/dev/null
    ffmpeg -y -i "$VIDEO_FILE" -i "$AUDIO_SEG" -c:v libx264 -c:a aac -map 0:v:0 -map 1:a:0 "$ALIGNED_FILE" 2>/dev/null

    echo "✅ $SHOT_ID 合成完成"
    echo "file '../aligned/${SHOT_ID}.mp4'" >> "$CONCAT_LIST"
done

FINAL_OUTPUT="${PROJECT_DIR}/final/final_with_audio.mp4"
ffmpeg -y -f concat -safe 0 -i "$CONCAT_LIST" -c copy "$FINAL_OUTPUT" 2>/dev/null

TOTAL_DUR=$(ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 "$FINAL_OUTPUT")
echo "✅ 合并完成: ${TOTAL_DUR}秒, $FINAL_OUTPUT"

# ==========================================
# Step 5: AI 超分 (远程)
# ==========================================
echo ""
echo "=== Step 5: AI 超分 ==="

$SCP_CMD "$FINAL_OUTPUT" "${REMOTE_HOST}:/tmp/input_video.mp4" 2>/dev/null
$SCP_CMD "${SCRIPTS_DIR}/upscale_video.py" "${REMOTE_HOST}:/tmp/upscale_video.py" 2>/dev/null
$SSH_CMD "echo '${REMOTE_PASS}' | sudo -S nohup /path/to/ComfyUI/venv/bin/python3 /tmp/upscale_video.py /tmp/input_video.mp4 /tmp/output_upscaled.mp4 > /tmp/upscale.log 2>&1 &" 2>/dev/null

echo "⏳ 超分已提交，完成后通知（远程文件等审核后再清理）"

# ==========================================
# Step 6: 清理本机中间产物
# ==========================================
echo ""
echo "=== Step 6: 清理本机中间产物 ==="

rm -rf "${PROJECT_DIR}/workflow"
rm -rf "${PROJECT_DIR}/aligned"
rm -rf "${PROJECT_DIR}/frames"
cd "${PROJECT_DIR}/audio" 2>/dev/null && rm -f shot*.txt shot*_seg.mp3 silence.mp3 narration_raw.mp3 2>/dev/null
echo "🗑️  本机中间产物已清理"

echo ""
echo "✅ 全部完成!"
echo "   成品: ${PROJECT_DIR}/final/final_with_audio.mp4"
echo "   超分: 远程处理中，完成后飞书通知"
