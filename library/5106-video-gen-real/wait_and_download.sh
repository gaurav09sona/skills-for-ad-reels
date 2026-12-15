#!/bin/bash
# 等待 ComfyUI 任务完成并下载视频

PROMPT_ID="89c104b6-f445-4242-a6e8-07cbd51f8301"
SHOT_NAME="shot1"
DOWNLOAD_DIR="/data/20260412_流程测试/raw"

echo "等待任务完成: $PROMPT_ID"

# 等待任务完成
while true; do
    STATUS=$(curl -s "http://YOUR_COMFYUI_HOST:8188/history/$PROMPT_ID" | jq -r '.[].status.status_str // "unknown"')
    echo "当前状态: $STATUS"
    
    if [ "$STATUS" = "success" ]; then
        echo "✅ 任务完成"
        break
    elif [ "$STATUS" = "error" ]; then
        echo "❌ 任务失败"
        exit 1
    elif [ "$STATUS" = "unknown" ]; then
        echo "⏳ 任务仍在运行..."
    fi
    
    sleep 10
done

# 获取输出文件名
echo "获取输出文件..."
OUTPUT_FILE=$(curl -s "http://YOUR_COMFYUI_HOST:8188/history/$PROMPT_ID" | jq -r '.[].outputs."27".gifs[0].filename // empty')

if [ -z "$OUTPUT_FILE" ]; then
    echo "❌ 无法获取输出文件名"
    # 尝试查找最新文件
    OUTPUT_FILE=$(sshpass -p 'YOUR_PASSWORD' ssh YOUR_SSH_USER@YOUR_COMFYUI_HOST "ls -1t /path/to/ComfyUI/output/shot1*.mp4 2>/dev/null | head -1" 2>/dev/null | xargs basename)
    if [ -n "$OUTPUT_FILE" ]; then
        echo "找到最新文件: $OUTPUT_FILE"
    else
        echo "❌ 无法找到输出文件"
        exit 1
    fi
fi

echo "输出文件: $OUTPUT_FILE"

# 下载文件
REMOTE_PATH="/path/to/ComfyUI/output/$OUTPUT_FILE"
LOCAL_PATH="$DOWNLOAD_DIR/$SHOT_NAME.mp4"

echo "下载: $REMOTE_PATH -> $LOCAL_PATH"
sshpass -p 'YOUR_PASSWORD' scp -o StrictHostKeyChecking=no YOUR_SSH_USER@YOUR_COMFYUI_HOST:"$REMOTE_PATH" "$LOCAL_PATH" 2>/dev/null

if [ -f "$LOCAL_PATH" ]; then
    SIZE=$(ls -lh "$LOCAL_PATH" | awk '{print $5}')
    DUR=$(ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 "$LOCAL_PATH")
    echo "✅ 下载成功"
    echo "   文件: $LOCAL_PATH"
    echo "   大小: $SIZE"
    echo "   时长: ${DUR}秒"
else
    echo "❌ 下载失败"
    exit 1
fi