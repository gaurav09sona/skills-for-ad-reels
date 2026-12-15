#!/usr/bin/env python3
"""
Video Generator for Celebrity Cosmetics Shorts

숏폼 영상 자동 생성 스크립트
- 스크립트 파일을 파싱하여 자막 추출
- 이미지와 BGM을 결합하여 영상 생성
- TikTok/릴스 규격 (1080x1920, 9:16)

Requirements:
    pip install moviepy pillow numpy

Usage:
    python video_generator.py --script script.md --output output.mp4
"""

import argparse
import json
import os
import re
from pathlib import Path
from typing import Dict, List, Optional, Tuple

try:
    from moviepy.editor import (
        ImageClip,
        TextClip,
        CompositeVideoClip,
        AudioFileClip,
        concatenate_videoclips,
        ColorClip
    )
    MOVIEPY_AVAILABLE = True
except ImportError:
    MOVIEPY_AVAILABLE = False
    print("Warning: moviepy not installed. Run: pip install moviepy")

try:
    from PIL import Image, ImageDraw, ImageFont
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False
    print("Warning: Pillow not installed. Run: pip install pillow")


# 기본 설정
DEFAULT_CONFIG = {
    "resolution": (1080, 1920),  # 9:16 세로 영상
    "fps": 30,
    "duration": 60,  # 최대 60초
    "background_color": (20, 20, 20),  # 다크 배경
    "font_size": 48,
    "font_color": "white",
    "stroke_color": "black",
    "stroke_width": 2,
}


def parse_script(script_path: str) -> Dict:
    """
    마크다운 스크립트 파일을 파싱하여 구조화된 데이터 반환

    Args:
        script_path: 스크립트 파일 경로

    Returns:
        파싱된 스크립트 데이터
    """
    with open(script_path, 'r', encoding='utf-8') as f:
        content = f.read()

    sections = []
    current_section = None

    # 섹션별 파싱
    lines = content.split('\n')
    for line in lines:
        # 타임코드가 있는 섹션 헤더 찾기
        time_match = re.search(r'\((\d+):(\d+)-(\d+):(\d+)\)', line)
        if time_match:
            if current_section:
                sections.append(current_section)

            start_min, start_sec = int(time_match.group(1)), int(time_match.group(2))
            end_min, end_sec = int(time_match.group(3)), int(time_match.group(4))

            current_section = {
                "title": line.split('(')[0].strip().replace('#', '').strip(),
                "start_time": start_min * 60 + start_sec,
                "end_time": end_min * 60 + end_sec,
                "script": "",
                "screen": ""
            }

        # 대본 추출
        elif current_section and line.startswith('>'):
            current_section["script"] += line.replace('>', '').strip() + ' '

    if current_section:
        sections.append(current_section)

    return {
        "title": extract_title(content),
        "sections": sections
    }


def extract_title(content: str) -> str:
    """첫 번째 H1 헤더를 제목으로 추출"""
    match = re.search(r'^# (.+)$', content, re.MULTILINE)
    return match.group(1) if match else "Untitled Video"


def create_text_image(
    text: str,
    size: Tuple[int, int],
    font_path: Optional[str] = None,
    font_size: int = 48,
    color: str = "white",
    background: Optional[Tuple[int, int, int]] = None
) -> Image.Image:
    """
    텍스트가 포함된 이미지 생성 (PIL 사용)

    Args:
        text: 표시할 텍스트
        size: 이미지 크기 (width, height)
        font_path: 폰트 파일 경로
        font_size: 폰트 크기
        color: 텍스트 색상
        background: 배경 색상 (None이면 투명)

    Returns:
        생성된 PIL Image
    """
    if not PIL_AVAILABLE:
        raise RuntimeError("Pillow is required for text image generation")

    # 배경 이미지 생성
    if background:
        img = Image.new('RGB', size, background)
    else:
        img = Image.new('RGBA', size, (0, 0, 0, 0))

    draw = ImageDraw.Draw(img)

    # 폰트 로드
    try:
        if font_path and os.path.exists(font_path):
            font = ImageFont.truetype(font_path, font_size)
        else:
            # 시스템 기본 폰트 사용
            font = ImageFont.load_default()
    except Exception:
        font = ImageFont.load_default()

    # 텍스트 중앙 정렬
    bbox = draw.textbbox((0, 0), text, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]
    x = (size[0] - text_width) // 2
    y = (size[1] - text_height) // 2

    # 텍스트 그리기 (외곽선 효과)
    outline_color = "black"
    for dx in [-2, 0, 2]:
        for dy in [-2, 0, 2]:
            if dx != 0 or dy != 0:
                draw.text((x + dx, y + dy), text, font=font, fill=outline_color)

    draw.text((x, y), text, font=font, fill=color)

    return img


def generate_video(
    script_data: Dict,
    assets_path: str,
    output_path: str,
    config: Dict = None
) -> bool:
    """
    스크립트 데이터를 기반으로 영상 생성

    Args:
        script_data: 파싱된 스크립트 데이터
        assets_path: 에셋 폴더 경로
        output_path: 출력 파일 경로
        config: 영상 설정

    Returns:
        성공 여부
    """
    if not MOVIEPY_AVAILABLE:
        print("Error: moviepy is required for video generation")
        print("Install with: pip install moviepy")
        return False

    config = config or DEFAULT_CONFIG
    width, height = config["resolution"]
    fps = config["fps"]

    clips = []

    for section in script_data["sections"]:
        duration = section["end_time"] - section["start_time"]

        # 배경 클립 생성
        bg_clip = ColorClip(
            size=(width, height),
            color=config["background_color"],
            duration=duration
        )

        # 텍스트 클립 생성 (자막)
        if section["script"]:
            try:
                txt_clip = TextClip(
                    section["script"].strip(),
                    fontsize=config["font_size"],
                    color=config["font_color"],
                    stroke_color=config["stroke_color"],
                    stroke_width=config["stroke_width"],
                    size=(width - 100, None),
                    method='caption'
                ).set_position(('center', 0.85), relative=True).set_duration(duration)

                clip = CompositeVideoClip([bg_clip, txt_clip])
            except Exception as e:
                print(f"Warning: Could not create text clip: {e}")
                clip = bg_clip
        else:
            clip = bg_clip

        clips.append(clip)

    # 클립 연결
    if clips:
        final_video = concatenate_videoclips(clips, method="compose")

        # BGM 추가
        bgm_path = os.path.join(assets_path, "audio", "bgm.mp3")
        if os.path.exists(bgm_path):
            try:
                audio = AudioFileClip(bgm_path).subclip(0, final_video.duration)
                audio = audio.volumex(0.3)  # 볼륨 30%
                final_video = final_video.set_audio(audio)
            except Exception as e:
                print(f"Warning: Could not add audio: {e}")

        # 출력 폴더 생성
        os.makedirs(os.path.dirname(output_path) or '.', exist_ok=True)

        # 영상 저장
        final_video.write_videofile(
            output_path,
            fps=fps,
            codec='libx264',
            audio_codec='aac',
            threads=4,
            preset='medium'
        )

        return True

    return False


def generate_edit_instructions(script_data: Dict, output_path: str) -> None:
    """
    영상 생성이 불가능한 경우 편집 지시서 생성

    Args:
        script_data: 파싱된 스크립트 데이터
        output_path: 출력 파일 경로
    """
    instructions = f"""# 영상 편집 지시서
## {script_data['title']}

생성 일시: {__import__('datetime').datetime.now().strftime('%Y-%m-%d %H:%M')}

---

## 영상 스펙
- 해상도: 1080 x 1920 (9:16)
- 프레임레이트: 30fps
- 최대 길이: 60초
- 형식: MP4 (H.264)

---

## 컷별 편집 지시

"""
    for i, section in enumerate(script_data["sections"], 1):
        duration = section["end_time"] - section["start_time"]
        instructions += f"""### 컷 {i}: {section['title']}
- **시간**: {section['start_time']}초 ~ {section['end_time']}초 ({duration}초)
- **자막**: {section['script'].strip() if section['script'] else '없음'}
- **화면**: [이미지/영상 배치]

---

"""

    instructions += """## 자막 스타일
- 폰트: Pretendard Bold (또는 유사 고딕체)
- 크기: 48px
- 색상: 흰색
- 외곽선: 검정 2px
- 위치: 하단 15% 지점

## BGM
- 저작권 프리 BGM 사용
- 볼륨: 30% (목소리 있을 경우)

## 체크리스트
- [ ] 모든 컷 편집 완료
- [ ] 자막 오타 검수
- [ ] BGM 싱크 확인
- [ ] 총 길이 60초 이내 확인
- [ ] 최종 렌더링 품질 확인
"""

    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(instructions)

    print(f"Edit instructions saved to: {output_path}")


def main():
    parser = argparse.ArgumentParser(
        description="Generate short-form video from script"
    )
    parser.add_argument(
        "--script", "-s",
        required=True,
        help="Path to script markdown file"
    )
    parser.add_argument(
        "--assets", "-a",
        default="assets/",
        help="Path to assets folder (default: assets/)"
    )
    parser.add_argument(
        "--output", "-o",
        default="output/video.mp4",
        help="Output video path (default: output/video.mp4)"
    )
    parser.add_argument(
        "--resolution", "-r",
        default="1080x1920",
        help="Video resolution (default: 1080x1920)"
    )
    parser.add_argument(
        "--fps", "-f",
        type=int,
        default=30,
        help="Frames per second (default: 30)"
    )
    parser.add_argument(
        "--preview", "-p",
        action="store_true",
        help="Generate low-res preview"
    )
    parser.add_argument(
        "--instructions-only", "-i",
        action="store_true",
        help="Generate edit instructions only (no video)"
    )

    args = parser.parse_args()

    # 스크립트 파싱
    print(f"Parsing script: {args.script}")
    script_data = parse_script(args.script)
    print(f"Title: {script_data['title']}")
    print(f"Sections: {len(script_data['sections'])}")

    # 편집 지시서만 생성
    if args.instructions_only or not MOVIEPY_AVAILABLE:
        instructions_path = args.output.replace('.mp4', '_instructions.md')
        generate_edit_instructions(script_data, instructions_path)
        return

    # 설정 구성
    resolution = tuple(map(int, args.resolution.split('x')))
    if args.preview:
        resolution = (resolution[0] // 2, resolution[1] // 2)

    config = {
        **DEFAULT_CONFIG,
        "resolution": resolution,
        "fps": args.fps
    }

    # 영상 생성
    print(f"Generating video: {args.output}")
    success = generate_video(
        script_data,
        args.assets,
        args.output,
        config
    )

    if success:
        print(f"Video saved to: {args.output}")
    else:
        print("Video generation failed. Generating edit instructions instead.")
        instructions_path = args.output.replace('.mp4', '_instructions.md')
        generate_edit_instructions(script_data, instructions_path)


if __name__ == "__main__":
    main()
