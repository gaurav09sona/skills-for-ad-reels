import asyncio
import json
import subprocess
from pathlib import Path

import edge_tts

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "public" / "audio-skill-guide"
TIMING = ROOT / "src" / "data" / "skillGuideDurations.json"
VOICE = "zh-CN-XiaoyiNeural"
RATE = "+8%"
PITCH = "+8Hz"

LINES = [
    "你的第一句开场白，要点出主题和钩子。",
    "紧接着给出一个让观众继续看下去的反常识或问题。",
    "最后把视频要回答的核心问题亮出来。",
    "第一个章节的标题句。",
    "把输入和处理讲清楚。",
    "把输出讲清楚，并给出可复用的结论。",
    "总结一句话，把核心结论重复一次。",
    "用一句有节奏的话收尾，呼应开场。",
]

def probe_duration(path: Path) -> float:
    result = subprocess.run([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(path)
    ], check=True, capture_output=True, text=True)
    return round(float(result.stdout.strip()) + 0.28, 3)

async def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    durations = []
    for index, text in enumerate(LINES, start=1):
        path = OUT / f"beat-{index:02d}.mp3"
        await edge_tts.Communicate(text, VOICE, rate=RATE, pitch=PITCH).save(str(path))
        duration = probe_duration(path)
        durations.append(duration)
        print(f"{index:02d} {duration:6.2f}s {text}")
    TIMING.write_text(json.dumps(durations, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"total: {sum(durations):.2f}s")

if __name__ == "__main__":
    asyncio.run(main())
