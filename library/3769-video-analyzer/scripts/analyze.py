#!/usr/bin/env python3
"""
Video Analyzer - 转录 + 分镜 + 关键帧提取
用法：
  python3 analyze.py --check
  python3 analyze.py --video /path/to/video.mp4 --output analysis/

输出：
  - transcript.json  — Whisper 转录结果
  - shots.json       — 分镜数据（含关键帧路径）
  - shots/*.jpg      — 关键帧截图
"""
import argparse
import importlib.util
import json
import shutil
import subprocess
import sys
from pathlib import Path


SUPPORTED_EXTENSIONS = {".mp4", ".mov", ".avi", ".mkv", ".webm", ".m4v"}
PROJECT_ROOT = Path(__file__).resolve().parents[1]
REQUIREMENTS_FILE = PROJECT_ROOT / "requirements.txt"


def fail(message):
    """Print a friendly error and exit before the expensive processing starts."""
    print(f"❌ {message}", file=sys.stderr)
    sys.exit(1)


def check_environment():
    """检查运行所需的命令和 Python 包"""
    missing_commands = [cmd for cmd in ("ffmpeg", "ffprobe") if shutil.which(cmd) is None]
    if missing_commands:
        fail(
            "缺少命令: "
            + ", ".join(missing_commands)
            + "\n   macOS 安装: brew install ffmpeg\n   Ubuntu/Debian 安装: sudo apt-get install ffmpeg"
        )

    if importlib.util.find_spec("whisper") is None:
        fail(f"缺少 Python 包: openai-whisper\n   安装: python3 -m pip install -r {REQUIREMENTS_FILE}")


def check_dependencies(video_path, output_dir):
    """检查运行所需的命令、Python 包、输入文件和输出目录"""
    print("🔎 检查依赖和输入...\n", flush=True)

    check_environment()

    video = Path(video_path).expanduser()
    if not video.exists():
        fail(f"视频文件不存在: {video}")
    if not video.is_file():
        fail(f"视频路径不是文件: {video}")
    if video.suffix.lower() not in SUPPORTED_EXTENSIONS:
        print(f"⚠️  未识别的视频扩展名: {video.suffix or '(无扩展名)'}")
        print("   将继续尝试处理；推荐格式: MP4/MOV/AVI/MKV/WEBM/M4V\n")

    output = Path(output_dir).expanduser()
    try:
        output.mkdir(parents=True, exist_ok=True)
        test_file = output / ".write_test"
        test_file.write_text("", encoding="utf-8")
        test_file.unlink()
    except OSError as exc:
        fail(f"输出目录不可写: {output}\n   原因: {exc}")

    print("✅ 依赖检查通过\n")
    return video, output


def get_video_info(video_path):
    """获取视频基本信息"""
    cmd = [
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration:stream=width,height,r_frame_rate",
        "-of", "json",
        video_path
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        fail(f"ffprobe 无法读取视频信息: {video_path}\n   {result.stderr.strip()}")
    data = json.loads(result.stdout)

    duration = float(data['format']['duration'])
    try:
        video_stream = next(s for s in data['streams'] if 'width' in s)
    except StopIteration:
        fail(f"没有在文件中找到视频流: {video_path}")
    width = video_stream['width']
    height = video_stream['height']

    fps_str = video_stream['r_frame_rate']
    fps_num, fps_den = map(int, fps_str.split('/'))
    fps = fps_num / fps_den

    return {
        "file": Path(video_path).name,
        "duration": round(duration, 2),
        "resolution": f"{width}x{height}",
        "fps": round(fps, 2)
    }


def transcribe_video(video_path):
    """Whisper 语音转录"""
    import whisper

    print("🎤 Step 1: Whisper 转录\n")
    model = whisper.load_model("base")
    result = model.transcribe(str(video_path), language="zh", word_timestamps=True)
    print(f"✅ 转录完成: {len(result['segments'])} 个语音片段\n")
    return {
        "text": result['text'],
        "segments": result['segments']
    }


def auto_segment_shots(transcript, min_duration=1.0):
    """基于 Whisper segments 自动分镜"""
    print("🎬 Step 2: 自动分镜\n")
    shots = []
    for i, segment in enumerate(transcript['segments'], 1):
        duration = segment['end'] - segment['start']
        if duration < min_duration:
            continue
        shots.append({
            "id": i,
            "start": segment['start'],
            "end": segment['end'],
            "duration": round(duration, 2),
            "text": segment['text']
        })
    print(f"✅ 分镜完成: {len(shots)} 个镜头\n")
    return shots


def extract_keyframes(video_path, shots, output_dir):
    """提取每个镜头的关键帧"""
    print("📸 Step 3: 提取关键帧\n")
    shots_dir = Path(output_dir) / "shots"
    shots_dir.mkdir(parents=True, exist_ok=True)

    for shot in shots:
        mid_timestamp = (shot['start'] + shot['end']) / 2
        output_file = shots_dir / f"shot_{shot['id']:03d}.jpg"
        cmd = [
            "ffmpeg", "-ss", str(mid_timestamp),
            "-i", video_path,
            "-vframes", "1",
            "-q:v", "2",
            "-y", str(output_file)
        ]
        subprocess.run(cmd, check=True, capture_output=True)
        shot['keyframe'] = str(output_file)
        print(f"  [{shot['id']}/{len(shots)}] {shot['text'][:40]}...")

    print(f"\n✅ 关键帧提取完成\n")


def main():
    parser = argparse.ArgumentParser(description="Video Analyzer - 转录 + 分镜 + 关键帧提取")
    parser.add_argument("--check", action="store_true", help="只检查依赖是否安装，不分析视频")
    parser.add_argument("--video", help="视频文件路径")
    parser.add_argument("--output", default="analysis", help="输出目录")
    args = parser.parse_args()

    if args.check:
        print("🔎 检查依赖...\n", flush=True)
        check_environment()
        print("✅ 依赖检查通过，可以开始分析视频\n")
        return

    if not args.video:
        parser.error("请提供 --video <视频文件路径>，或使用 --check 只检查依赖")

    video_path, output_dir = check_dependencies(args.video, args.output)

    print("🦞 Video Analyzer 启动\n")
    print(f"📂 视频文件: {video_path}")
    print(f"📂 输出目录: {output_dir}\n")

    # Step 1: 视频信息
    print("📹 获取视频信息...")
    video_info = get_video_info(str(video_path))
    print(f"   时长: {video_info['duration']}秒")
    print(f"   分辨率: {video_info['resolution']}\n")

    # Step 2: Whisper 转录
    transcript = transcribe_video(video_path)

    # Step 3: 自动分镜
    shots = auto_segment_shots(transcript)

    # Step 4: 提取关键帧
    extract_keyframes(str(video_path), shots, str(output_dir))

    # 保存转录结果
    transcript_file = output_dir / "transcript.json"
    with open(transcript_file, "w", encoding="utf-8") as f:
        json.dump(transcript, f, ensure_ascii=False, indent=2)
    print(f"✅ 已保存: {transcript_file}")

    # 保存分镜数据（含关键帧路径）
    shots_data = {
        "video_info": video_info,
        "shots": shots
    }
    shots_file = output_dir / "shots.json"
    with open(shots_file, "w", encoding="utf-8") as f:
        json.dump(shots_data, f, ensure_ascii=False, indent=2)
    print(f"✅ 已保存: {shots_file}")

    print(f"\n{'='*60}")
    print(f"🎉 提取完成！")
    print(f"📂 输出目录: {output_dir}")
    print(f"   - transcript.json (转录结果)")
    print(f"   - shots.json (分镜数据)")
    print(f"   - shots/*.jpg (关键帧截图)")
    print(f"{'='*60}\n")


if __name__ == "__main__":
    main()
