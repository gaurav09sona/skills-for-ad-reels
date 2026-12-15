import asyncio
import json
import subprocess
from pathlib import Path

import edge_tts

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "public" / "audio-novel"
TIMING = ROOT / "src" / "data" / "novelDurations.json"
VOICE = "zh-CN-XiaoyiNeural"
RATE = "+8%"
PITCH = "+8Hz"

LINES = [
    "用 Codex 写小说，这六个 Skill 你必须知道。",
    "第一个，选题拆书用 oh-story。",
    "它先帮你扫各平台热榜，找到当下热门的题材和切入点。",
    "然后把爆款拆开来看，结构怎么排，爽点和钩子怎么放。",
    "拆完直接沉淀成你自己的模块库，一个 Skill 搞定开书前的所有准备。",
    "第二个，搭大纲，把小说创作当软件工程来做。",
    "从需求到架构、编码、测试、集成、维护和迭代，拆成七个模块。",
    "从选题、大纲、写作，到审查、润色和完稿校验。",
    "每个环节都有独立的 Skill 接管。",
    "中途断了随时恢复，先定位中断处，再接上继续写。",
    "节奏像弹簧一样，铺垫、蓄力、爽点、回落，张弛有度。",
    "超百万字、三百二十章的《古物记》，全程没有崩设定。",
    "第三个，写正文防吃书，用 Webnovel-Writer。",
    "它内置 RAG 记忆库，把世界观、主角人设和所有伏笔埋线都记住。",
    "写新章节时自动检索，并把相关设定注入上下文。",
    "连武力值溢出、时间线冲突这类硬伤，也能自动校验修复。",
    "解决两百万字量级连载里最头疼的吃书失忆问题。",
    "第四个是 InkOS，它入选了 Kimi 首批开源合作伙伴。",
    "从长篇连载、独立短篇、剧本到互动影游，都能放进同一套工作台。",
    "多个 Agent 各司其职，角色、伏笔、时间线分别核查。",
    "防止角色 OOC，也防止前后设定打架。",
    "已经写了一半的书，也能直接导入继续写。",
    "第五个，用 Humanizer-zh 去掉 AI 味。",
    "它基于维基百科《AI 写作特征指南》。",
    "可以精准识别二十四种确定性的 AI 痕迹模式。",
    "覆盖内容、语法、风格和交流四大类。",
    "它不是整段乱改，而是点对点替换机器表达。",
    "让文字更自然，也能大大提高过审概率。",
    "第六个，新手零门槛玩书，用 chinese-novelist。",
    "你只需要告诉它想写什么题材、什么主角、什么核心冲突。",
    "它就能自动开始写。",
    "每章控制在三千到五千字，写完自动检查。",
    "前后不连贯、字数不够，都不会直接放过。",
    "不达标就直接重写，达标才通过。",
    "你的创作偏好它也会记住。",
    "下一次会接着上次的风格继续。",
    "这六个 Skill，覆盖了从选题到完稿的完整流程。",
    "AI 能帮你提效，但最后的筛选和判断仍然在你手里。",
    "真正没有人能替代的，是你的视角和世界观。",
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
