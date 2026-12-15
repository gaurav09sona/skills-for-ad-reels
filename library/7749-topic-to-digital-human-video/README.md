# Topic to Digital Human Video Skill

把一个具体话题推进为可发布的中文数字人口播视频：快速调研与事实核验、三版候选脚本、本地 Qwen3-TTS、ASR 检查、HeyGen 数字人首尾、真实来源 B-roll、Remotion 字幕/封面/片尾，以及最终 MP4 质检。

## 先看这一条

这个仓库不是“下载一个 `SKILL.md` 就能直接出片”。开始前必须准备本地 GPT Researcher 服务，并安装本仓库附带的快速调研扩展。未修改的 GPT Researcher 没有以下接口：

```text
POST /api/search/duckduckgo
POST /api/script/fast
POST /api/script/package
```

本仓库已经包含实现这些接口的 Python 文件和安装脚本，不需要再从作者电脑复制：

```text
gpt-researcher-extension/
├── install.py
├── server/
│   ├── fast_script.py
│   ├── script_package.py
│   └── topic_video_router.py
└── tests/
```

## 流程

```text
具体话题
→ GPT Researcher + DuckDuckGo 快速调研与事实核验
→ 根据证据生成最多 3 版口播脚本，再选择最终版本
→ Qwen3-TTS 本地生成语音和试听 MP3
→ 本地 ASR 检查
→ 人工确认脚本、声音、头像和 HeyGen 成本
→ HeyGen 只生成数字人开场与结尾
→ 中间插入真实新闻、报告和资料截图
→ Remotion 添加字幕、封面和关注片尾
→ 输出完整 MP4
```

调研结果分为 `verified`、`partial` 和 `not_verified`。核心事件无法核实时停止生成脚本；部分核实时必须把不确定性写进口播。

## 仓库包含什么

- Codex Skill 主流程、质量闸门和本地工具契约。
- GPT Researcher 的 DuckDuckGo 快速搜索接口。
- 一次 LLM 调用完成证据卡、角度和最多三版脚本的接口。
- 自动保存报告、来源、候选脚本、真实网页截图和 B-roll 时间计划的接口。
- GPT Researcher 扩展安装脚本与测试。
- 工作目录初始化和依赖检查脚本。

## 仓库不包含什么

- 你的声音样本、声音文字稿和数字人头像。
- HeyGen API Key 或任何 LLM Key。
- Qwen3-TTS 模型权重。
- 完整的 Qwen/HeyGen 驱动项目和 Remotion 工程。

后两项需要使用你自己的兼容实现。Skill 默认检查以下命令契约：

```text
Qwen project:
  scripts/generate_voiceover.py
  scripts/verify_transcript.py
  scripts/generate_heygen_preview.py

Remotion project:
  npm run check
  npm run render
  npm run validate
```

## 1. 安装 Skill

让 Codex 从这个仓库安装，或手动复制 Skill 文件：

```bash
git clone https://github.com/shzharris/topic-to-digital-human-video-skill.git
mkdir -p ~/.codex/skills/topic-to-digital-human-video
cp SKILL.md ~/.codex/skills/topic-to-digital-human-video/
cp -R agents references scripts ~/.codex/skills/topic-to-digital-human-video/
```

刷新 Codex Skill 列表或开启新会话后，使用：

```text
使用 $topic-to-digital-human-video 制作口播视频：
你的具体话题
```

## 2. 安装 GPT Researcher

安装 Python 3.11+、`uv`、FFmpeg、Node.js 和 npm，然后克隆 GPT Researcher：

```bash
git clone https://github.com/assafelovic/gpt-researcher.git
cd gpt-researcher
git checkout 5d84d2f5553e70a2765a8ff3a0d2672d60437ce8
uv sync
uv pip install -r backend/requirements.txt
```

第二条安装命令补齐后端启动时会导入、但根 `pyproject.toml` 当前没有完整声明的依赖。快速接口不使用 Tavily 搜索，也不需要配置 Tavily Key。

上面的 commit 是本扩展当前验证过的版本。更新到其他版本时，先运行安装脚本的 `--dry-run`。

## 3. 安装快速调研扩展

回到本仓库目录执行：

```bash
python3 gpt-researcher-extension/install.py \
  --target /absolute/path/to/gpt-researcher \
  --with-tests
```

安装脚本会：

1. 复制 `fast_script.py`、`script_package.py` 和独立 FastAPI Router。
2. 在 GPT Researcher 的 `backend/server/app.py` 中注册 Router。
3. 使用标记保证重复执行不会重复注册接口。
4. 可选复制扩展测试。
5. 检测并修复当前已验证 GPT Researcher commit 中 `query_processing.py` 的延迟 typing import 问题。

先检查、不写文件：

```bash
python3 gpt-researcher-extension/install.py \
  --target /absolute/path/to/gpt-researcher \
  --dry-run
```

安装 Chromium，用于截取真实来源页面：

```bash
cd /absolute/path/to/gpt-researcher
uv run playwright install chromium
```

## 4. 配置 LLM

在 GPT Researcher 的 `.env` 中配置。使用 OpenAI 或兼容中转站时：

```env
OPENAI_API_KEY=your_key
OPENAI_BASE_URL=https://your-gateway.example/v1
FAST_LLM=openai:your_model
FAST_SCRIPT_LLM=openai:your_model
FAST_SCRIPT_TIMEOUT_SECONDS=240
FAST_SCRIPT_TOKEN_LIMIT=5000
```

`FAST_SCRIPT_LLM` 是可选覆盖项；未设置时沿用 GPT Researcher 的 `FAST_LLM`。DuckDuckGo 快速接口不需要 Tavily Key。

不要提交 `.env`。

## 5. 启动并验证研究服务

```bash
cd /absolute/path/to/gpt-researcher
uv run python backend/run_server.py
```

检查 OpenAPI：

```bash
curl --fail http://127.0.0.1:8000/openapi.json | grep /api/script/package
```

调用完整脚本包接口：

```bash
curl --fail-with-body --max-time 240 \
  -H 'Content-Type: application/json' \
  -d '{
    "topic": "韩国最近股灾为什么这么严重",
    "hypotheses": [],
    "audience": "普通中文用户",
    "duration_seconds": 60,
    "script_count": 3,
    "max_sources": 15,
    "include_visuals": true,
    "visual_count": 6,
    "screenshot_timeout_seconds": 20
  }' \
  http://127.0.0.1:8000/api/script/package
```

输出默认保存在 GPT Researcher 的 `outputs/script-packages/`，包括 `report.json`、`report.md`、候选脚本、来源、视觉计划和截图。

## 6. 配置本地视频栈

```bash
export TOPIC_VIDEO_WORKSPACE=/absolute/path/to/workspace
export GPT_RESEARCHER_DIR=/absolute/path/to/gpt-researcher
export QWEN_TTS_PROJECT_DIR=/absolute/path/to/qwen3-tts-pilot
export REMOTION_CAPTION_PROJECT_DIR=/absolute/path/to/caption-pipeline
export TOPIC_VIDEO_VOICE_REFERENCE=/absolute/path/to/reference.wav
export TOPIC_VIDEO_VOICE_TRANSCRIPT=/absolute/path/to/reference.txt
export TOPIC_VIDEO_PRESENTER_IMAGE=/absolute/path/to/presenter.png
```

运行只读检查：

```bash
python3 scripts/check_stack.py
```

只有 `prerequisite.state` 为 `ready` 时，Skill 才会进入调研和视频生产。

## 成本与隐私规则

- Qwen3-TTS 和 ASR 在本地运行。
- 本人参考录音只在本地使用，不能上传 HeyGen。
- HeyGen 只接收生成后的开场/结尾语音。
- 每个新 HeyGen 任务必须人工确认预计秒数和成本。
- 字幕、封面、截图或片尾修改只重跑 Remotion，不重复支付 HeyGen。
- 中间 B-roll 使用真实来源截图，不能用 AI 图片伪装新闻现场或官方资料。

## 当前状态

这是从真实口播生产中整理出来的首个公开版本。GPT Researcher 快速扩展和 Skill 工作流已包含测试；完整视频栈仍依赖你自己的 Qwen、HeyGen 和 Remotion 兼容工程。
