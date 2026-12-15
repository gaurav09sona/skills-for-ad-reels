#!/bin/bash
# 快速渲染所有镜头（跳过音频）
# 用法: bash render_all_shots.sh <项目目录>

set -e

PROJECT_DIR="${1:-/data/20260411_测试视频}"
SCRIPTS_DIR="$HOME/.hermes/skills/video-gen/scripts"

if [ ! -f "${PROJECT_DIR}/script.json" ]; then
    echo "❌ 未找到 script.json"
    exit 1
fi

TOTAL_SHOTS=$(jq '.shots | length' "${PROJECT_DIR}/script.json")
echo "📽️ 总镜头数: $TOTAL_SHOTS"

mkdir -p "${PROJECT_DIR}/raw"

for (( i=0; i<TOTAL_SHOTS; i++ )); do
    SHOT_NUM=$((i+1))
    SHOT_ID="shot${SHOT_NUM}"
    OUTPUT_MP4="${PROJECT_DIR}/raw/${SHOT_ID}.mp4"

    if [ -f "$OUTPUT_MP4" ]; then
        echo "⏭️  $SHOT_ID 已存在，跳过"
        continue
    fi

    SHOT_DATA=$(jq ".shots[$i]" "${PROJECT_DIR}/script.json")
    VIDEO_PROMPT=$(echo "$SHOT_DATA" | jq -r '.video_prompt')
    SCENE_TYPE=$(echo "$SHOT_DATA" | jq -r '.scene_type // "ancient_palace"')
    DURATION=$(echo "$SHOT_DATA" | jq -r '.duration // 5')
    SEED=$((10000 + i * 137 + $(date +%s) % 10000))

    # I2V: 使用上一帧
    PREV_FRAME="${PROJECT_DIR}/frames/shot${i}_last.png"
    I2V_PARAM=""
    [ $i -gt 0 ] && [ -f "$PREV_FRAME" ] && I2V_PARAM="$PREV_FRAME"

    echo ""
    echo "════════════════════════════════════════"
    echo "📽️ 渲染 $SHOT_ID ($((i+1))/$TOTAL_SHOTS)"
    echo "   时长: ${DURATION}s"
    echo "   场景: $SCENE_TYPE"
    echo "════════════════════════════════════════"

    # 生成工作流
    if [ -n "$I2V_PARAM" ]; then
        node "${SCRIPTS_DIR}/workflow_generator.js" "$VIDEO_PROMPT" "$SEED" "$SHOT_ID" "$I2V_PARAM" "$DURATION" "$SCENE_TYPE" 2>/dev/null > "${PROJECT_DIR}/workflow/${SHOT_ID}.json"
    else
        node "${SCRIPTS_DIR}/workflow_generator.js" "$VIDEO_PROMPT" "$SEED" "$SHOT_ID" "" "$DURATION" "$SCENE_TYPE" 2>/dev/null > "${PROJECT_DIR}/workflow/${SHOT_ID}.json"
    fi

    # 提交渲染
    node "${SCRIPTS_DIR}/submit_workflow.js" "${PROJECT_DIR}/workflow/${SHOT_ID}.json" "$SHOT_ID" "high" "${PROJECT_DIR}/raw" 2>&1

    # 提取最后一帧用于下一个镜头的I2V
    if [ -f "$OUTPUT_MP4" ]; then
        mkdir -p "${PROJECT_DIR}/frames"
        ffmpeg -y -i "$OUTPUT_MP4" -vf "select='eq(n,0)'" -vframes 1 "${PROJECT_DIR}/frames/${SHOT_ID}_last.png" 2>/dev/null
        echo "✅ $SHOT_ID 完成"
    else
        echo "⚠️  $SHOT_ID 下载失败"
    fi
done

echo ""
echo "════════════════════════════════════════"
echo "✅ 所有镜头渲染完成！"
echo "════════════════════════════════════════"
echo ""

# 统计
COMPLETED=$(ls ${PROJECT_DIR}/raw/shot*.mp4 2>/dev/null | wc -l)
echo "已完成: $COMPLETED / $TOTAL_SHOTS"
ls -lh ${PROJECT_DIR}/raw/shot*.mp4 2>/dev/null | head -10