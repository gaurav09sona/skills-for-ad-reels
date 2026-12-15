#!/bin/bash
# 简单的自动流水线脚本
# 使用系统crontab执行，更可靠

PROJECT_DIR="$1"
TOTAL_SHOTS="$2"

if [ -z "$PROJECT_DIR" ] || [ -z "$TOTAL_SHOTS" ]; then
    echo "用法: $0 <项目目录> <总镜头数>"
    exit 1
fi

LOG_FILE="$PROJECT_DIR/auto_pipeline.log"
STATUS_FILE="$PROJECT_DIR/pipeline_status.txt"

# 记录日志
log_message() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] $1" >> "$LOG_FILE"
    echo "$1"
}

# 检查状态
check_status() {
    if [ -f "$STATUS_FILE" ]; then
        cat "$STATUS_FILE"
    else
        echo "init"
    fi
}

# 更新状态
update_status() {
    echo "$1" > "$STATUS_FILE"
    log_message "状态更新: $1"
}

# 主流程
main() {
    log_message "=== 自动流水线检查 ==="
    log_message "项目目录: $PROJECT_DIR"
    log_message "总镜头数: $TOTAL_SHOTS"
    
    # 获取当前状态
    current_status=$(check_status)
    log_message "当前状态: $current_status"
    
    case "$current_status" in
        "init")
            # 检查文案是否已生成
            if [ -f "$PROJECT_DIR/narration.txt" ]; then
                update_status "script_generated"
                log_message "✅ 文案已生成"
            else
                log_message "❌ 文案未生成"
            fi
            ;;
            
        "script_generated")
            # 检查音频是否已生成
            if [ -f "$PROJECT_DIR/audio/narration_enhanced.mp3" ]; then
                update_status "audio_generated"
                log_message "✅ 音频已生成"
            else
                log_message "❌ 音频未生成"
            fi
            ;;
            
        "audio_generated")
            # 检查工作流是否已生成
            workflow_count=$(ls "$PROJECT_DIR/workflow/"*.json 2>/dev/null | wc -l)
            if [ "$workflow_count" -eq "$TOTAL_SHOTS" ]; then
                update_status "workflows_generated"
                log_message "✅ 工作流已生成 ($workflow_count/$TOTAL_SHOTS)"
            else
                log_message "❌ 工作流未生成 ($workflow_count/$TOTAL_SHOTS)"
            fi
            ;;
            
        "workflows_generated")
            # 检查是否已提交到ComfyUI
            if [ -f "$PROJECT_DIR/prompt_mapping.json" ]; then
                submitted_count=$(python3 -c "import json; data=json.load(open('$PROJECT_DIR/prompt_mapping.json')); print(len(data))")
                if [ "$submitted_count" -eq "$TOTAL_SHOTS" ]; then
                    update_status "comfyui_submitted"
                    log_message "✅ 已提交到ComfyUI ($submitted_count/$TOTAL_SHOTS)"
                else
                    log_message "❌ 提交不完整 ($submitted_count/$TOTAL_SHOTS)"
                fi
            else
                log_message "❌ 未提交到ComfyUI"
            fi
            ;;
            
        "comfyui_submitted")
            # 检查视频是否已渲染
            raw_count=$(ls "$PROJECT_DIR/raw/"*.mp4 2>/dev/null | wc -l)
            if [ "$raw_count" -eq "$TOTAL_SHOTS" ]; then
                update_status "videos_rendered"
                log_message "✅ 视频已渲染完成 ($raw_count/$TOTAL_SHOTS)"
            else
                log_message "⏳ 视频渲染中 ($raw_count/$TOTAL_SHOTS)"
                
                # 尝试从ComfyUI下载视频
                log_message "  尝试从ComfyUI下载视频..."
                
                # 检查prompt_mapping.json是否存在
                if [ -f "$PROJECT_DIR/prompt_mapping.json" ]; then
                    # 使用Python脚本下载视频
                    python3 "$HOME/.hermes/skills/video-gen-real/scripts/download_videos.py" "$PROJECT_DIR"
                    
                    # 检查下载结果
                    if [ $? -eq 0 ]; then
                        raw_count=$(ls "$PROJECT_DIR/raw/"*.mp4 2>/dev/null | wc -l)
                        if [ "$raw_count" -eq "$TOTAL_SHOTS" ]; then
                            update_status "videos_rendered"
                            log_message "✅ 视频已渲染完成 ($raw_count/$TOTAL_SHOTS)"
                        fi
                    fi
                fi
            fi
            ;;
            
        "videos_rendered")
            # 检查视频是否已下载
            raw_count=$(ls "$PROJECT_DIR/raw/"*.mp4 2>/dev/null | wc -l)
            if [ "$raw_count" -eq "$TOTAL_SHOTS" ]; then
                update_status "videos_downloaded"
                log_message "✅ 视频已下载完成"
            else
                log_message "❌ 视频下载不完整 ($raw_count/$TOTAL_SHOTS)"
            fi
            ;;
            
        "videos_downloaded")
            # 检查音视频是否已合并
            if [ -f "$PROJECT_DIR/final/final_with_audio.mp4" ]; then
                update_status "audio_video_merged"
                log_message "✅ 音视频已合并"
            else
                # 执行音视频合并
                log_message "⏳ 开始执行音视频合并..."
                
                # 1. 创建视频concat列表
                concat_list="$PROJECT_DIR/concat_video.txt"
                > "$concat_list"
                for i in $(seq 1 $TOTAL_SHOTS); do
                    shot_file="$PROJECT_DIR/raw/shot${i}.mp4"
                    if [ -f "$shot_file" ]; then
                        echo "file '$shot_file'" >> "$concat_list"
                    fi
                done
                
                # 2. 拼接视频（无音频）
                video_only="$PROJECT_DIR/final/video_only.mp4"
                /usr/local/bin/ffmpeg -y -f concat -safe 0 -i "$concat_list" -an -c:v libx264 -preset fast -crf 18 -pix_fmt yuv420p "$video_only"
                
                if [ $? -eq 0 ]; then
                    log_message "  ✅ 视频拼接成功"
                else
                    log_message "  ❌ 视频拼接失败"
                    # 不退出，继续尝试
                fi
                
                # 3. 合并音视频
                final_with_audio="$PROJECT_DIR/final/final_with_audio.mp4"
                audio_file="$PROJECT_DIR/audio/narration_enhanced.mp3"
                
                # 获取音频时长
                audio_duration=$(/usr/local/bin/ffprobe -v quiet -show_entries format=duration -of csv=p=0 "$audio_file" 2>/dev/null)
                if [ -z "$audio_duration" ]; then
                    audio_duration=10.0
                fi
                
                # 合并音视频
                /usr/local/bin/ffmpeg -y -i "$video_only" -i "$audio_file" \
                    -c:v libx264 -preset fast -crf 18 -pix_fmt yuv420p \
                    -c:a aac -b:a 192k \
                    -map 0:v -map 1:a \
                    -t "$audio_duration" \
                    "$final_with_audio"
                
                if [ $? -eq 0 ]; then
                    log_message "  ✅ 音视频合并成功"
                    update_status "audio_video_merged"
                else
                    log_message "  ❌ 音视频合并失败"
                    # 不退出，继续尝试
                fi
            fi
            ;;
            
        "audio_video_merged")
            # 检查AI超分是否完成（可选）
            if [ -f "$PROJECT_DIR/final/final_1080p.mp4" ]; then
                update_status "completed"
                log_message "🎉 视频生成任务完成！"
            else
                # 如果不需要超分，直接标记为完成
                update_status "completed"
                log_message "🎉 视频生成任务完成！（跳过超分）"
            fi
            ;;
            
        "completed")
            log_message "✅ 任务已完成"
            ;;
            
        *)
            log_message "❌ 未知状态: $current_status"
            update_status "init"
            ;;
    esac
    
    log_message "=== 检查完成 ==="
}

# 执行主流程
main "$@"