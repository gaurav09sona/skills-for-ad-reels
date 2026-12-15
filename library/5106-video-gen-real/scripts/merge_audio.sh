#!/bin/bash
# 合并视频和音频（带同步处理）

set -e

VIDEO_FILE="${1:?需要视频文件}"
AUDIO_FILE="${2:?需要音频文件}"
OUTPUT_FILE="${3:-final_with_audio.mp4}"
STRATEGY="${4:-trim}"  # trim, extend, loop

echo "=== 合并视频和音频 ==="
echo "视频: $VIDEO_FILE"
echo "音频: $AUDIO_FILE"
echo "输出: $OUTPUT_FILE"
echo "策略: $STRATEGY"

# 获取时长
VIDEO_DUR=$(ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 "$VIDEO_FILE")
AUDIO_DUR=$(ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 "$AUDIO_FILE")

echo "视频时长: ${VIDEO_DUR}秒"
echo "音频时长: ${AUDIO_DUR}秒"

# 计算差异
DIFF=$(echo "$AUDIO_DUR - $VIDEO_DUR" | bc)
echo "差异: ${DIFF}秒"

# 根据策略处理
if (( $(echo "$DIFF < 0" | bc -l) )); then
    # 音频短于视频
    echo "⚠️ 音频比视频短 ${DIFF#-} 秒"
    
    case $STRATEGY in
        trim)
            echo "策略: 视频末尾加静音"
            ffmpeg -i "$VIDEO_FILE" -i "$AUDIO_FILE" \
                -c:v copy -c:a aac \
                -map 0:v:0 -map 1:a:0 \
                -shortest \
                "$OUTPUT_FILE" -y
            ;;
        extend)
            echo "策略: 重复音频最后一段"
            # 计算需要循环的次数
            LOOP_COUNT=$(echo "($VIDEO_DUR / $AUDIO_DUR) + 1" | bc)
            ffmpeg -stream_loop $LOOP_COUNT -i "$AUDIO_FILE" \
                -i "$VIDEO_FILE" \
                -c:v copy -c:a aac \
                -map 1:v:0 -map 0:a:0 \
                -shortest \
                "$OUTPUT_FILE" -y
            ;;
        loop)
            echo "策略: 循环音频"
            ffmpeg -stream_loop -1 -i "$AUDIO_FILE" \
                -i "$VIDEO_FILE" \
                -c:v copy -c:a aac \
                -map 1:v:0 -map 0:a:0 \
                -shortest \
                "$OUTPUT_FILE" -y
            ;;
    esac
    
elif (( $(echo "$DIFF > 1" | bc -l) )); then
    # 音频长于视频超过1秒
    echo "⚠️ 音频比视频长 ${DIFF} 秒"
    
    case $STRATEGY in
        trim)
            echo "策略: 裁剪音频"
            ffmpeg -i "$VIDEO_FILE" -i "$AUDIO_FILE" \
                -c:v copy -c:a aac \
                -map 0:v:0 -map 1:a:0 \
                -t "$VIDEO_DUR" \
                "$OUTPUT_FILE" -y
            ;;
        extend)
            echo "策略: 视频末尾定格"
            # 在视频末尾添加定格帧
            ffmpeg -i "$VIDEO_FILE" \
                -filter_complex "[0:v]tpad=stop_mode=clone:stop_duration=${DIFF}[v]" \
                -i "$AUDIO_FILE" \
                -map "[v]" -map 1:a \
                -c:v libx264 -c:a aac \
                -shortest \
                "$OUTPUT_FILE" -y
            ;;
        loop)
            echo "策略: 裁剪音频（同trim）"
            ffmpeg -i "$VIDEO_FILE" -i "$AUDIO_FILE" \
                -c:v copy -c:a aac \
                -map 0:v:0 -map 1:a:0 \
                -t "$VIDEO_DUR" \
                "$OUTPUT_FILE" -y
            ;;
    esac
    
else
    # 差异在1秒以内，直接合并
    echo "✅ 时长匹配（差异 ${DIFF} 秒），直接合并"
    ffmpeg -i "$VIDEO_FILE" -i "$AUDIO_FILE" \
        -c:v copy -c:a aac \
        -map 0:v:0 -map 1:a:0 \
        "$OUTPUT_FILE" -y
fi

echo ""
echo "=== 合并完成 ==="
ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 "$OUTPUT_FILE"
ls -lh "$OUTPUT_FILE"
