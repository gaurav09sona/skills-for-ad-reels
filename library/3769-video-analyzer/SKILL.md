---
name: video-analyzer
description: 视频深度分析工具：Whisper 转录 + 按台词自动分镜 + 关键帧提取；如果当前 Agent 具备读图能力，可继续做画面理解并输出结构化视频分析报告。
triggers: ["视频分析", "分析视频", "爆款分析", "video analysis", "视频理解", "分镜分析", "视频转录", "提取分镜"]
version: 2.0.0
---

# Video Analyzer - 视频深度分析工具

## 核心能力

自动转录 + 按台词分镜 + 关键帧提取；在支持读图的 Agent 中继续做画面理解和结构化报告。

- **输入**：任意视频文件（MP4/MOV/AVI）
- **脚本输出**：转录 JSON、分镜 JSON、关键帧截图
- **可选输出**：如果当前 Agent 能读取图片，则生成结构化分析报告（JSON + Markdown）

## 依赖

基础转录、分镜和关键帧提取不需要 API Key。只有在当前 Agent 不能读图、但用户想使用通义千问视觉模型分析关键帧时，才需要用户提供阿里云百炼 API Key：

```bash
export DASHSCOPE_API_KEY="用户自己的百炼 API Key"
```

不要把 API Key 写入代码或报告正文。

```bash
python3 -m pip install -r /Users/duu/.claude/skills/video-analyzer/requirements.txt
brew install ffmpeg
```

---

## 执行流程

严格按以下步骤执行，不要跳过。

### Step 1: 运行脚本提取数据

先检查依赖是否安装完整：

```bash
python3 /Users/duu/.claude/skills/video-analyzer/scripts/analyze.py --check
```

检查通过后，用 Bash 工具运行脚本，完成转录 + 分镜 + 关键帧提取：

```bash
python3 /Users/duu/.claude/skills/video-analyzer/scripts/analyze.py \
  --video <视频文件路径> \
  --output <输出目录>
```

脚本会输出：
- `transcript.json` — Whisper 转录结果（逐字稿 + 时间戳）
- `shots.json` — 分镜数据（每个镜头的时间范围、文本、关键帧路径）
- `shots/*.jpg` — 每个镜头的关键帧截图

### Step 2: 读取分镜数据

用 Read 工具读取 `<输出目录>/shots.json`，获取：
- `video_info`：视频基本信息（时长、分辨率、帧率）
- `shots`：分镜列表，每项包含 id、start、end、duration、text、keyframe 路径

### Step 3: 判断当前 Agent 是否能读图

视觉分析不由脚本完成。脚本只生成关键帧图片；后续是否能分析画面，取决于当前 Agent 或外部模型是否支持读取图片。

- 如果当前 Agent 可以读取本地图片：继续 Step 4，逐张分析关键帧。
- 如果当前 Agent 不能读取图片：不要编造画面分析。只输出转录、分镜、关键帧路径，并说明需要接入支持图片理解的模型或人工查看截图。

### Step 4A: Agent 可读图时的视觉分析

对 `shots` 中的每个镜头，用 Read 工具读取其 `keyframe` 路径（jpg 图片）。

对每张关键帧，分析以下维度：

1. **画面内容**：主体是什么（人物/物品/场景）
2. **视觉元素**：颜色、构图、氛围
3. **文字信息**：画面中的字幕、标题（如有）
4. **情感基调**：积极/消极/中性
5. **画面质量**：清晰度评分 (0-10)
6. **关键词**：2-5 个关键词

如果镜头数量较多（>5），可以用 Agent 工具并行分析多张图片以加快速度。

### Step 4B: Agent 不可读图时的降级输出

如果当前 Agent 不能读取图片，只生成文本和分镜侧结果：

- 保留 `transcript.json`
- 保留 `shots.json`
- 保留 `shots/*.jpg`
- 可以基于台词生成文本分析摘要
- 不生成或不填充 `visual_analysis` 字段

这种模式下不能声称完成了画面内容、画面质量、画面文字识别等视觉分析。

可选备选项：如果用户配置了阿里云百炼 API Key，可以使用通义千问视觉模型分析关键帧。

```bash
export DASHSCOPE_API_KEY="你的百炼 API Key"
python3 /Users/duu/.claude/skills/video-analyzer/scripts/analyze_frames_qwen.py \
  --shots <输出目录>/shots.json \
  --output <输出目录>/visual_analysis.qwen.json
```

默认模型是 `qwen-vl-plus`，可用 `--model` 改成其他通义千问视觉模型，例如 `qwen-vl-max`。该步骤会把关键帧图片发送给阿里云百炼 DashScope API，必须提醒用户注意隐私和调用成本。

### Step 5: 生成分析报告

如果完成了视觉分析，整合转录文本 + 视觉分析结果，用 Write 工具生成两个文件：

#### 5a. `analysis.json`

```json
{
  "video_info": { "file": "xxx.mp4", "duration": 30, "resolution": "1080x1920", "fps": 30 },
  "transcript": { "text": "完整文本", "segments_count": 12 },
  "shots": [
    {
      "id": 1,
      "start": 0.0,
      "end": 2.5,
      "duration": 2.5,
      "text": "对应语音文本",
      "keyframe": "shots/shot_001.jpg",
      "visual_analysis": {
        "content": "画面主体描述",
        "visual_elements": {
          "colors": ["蓝天", "金色建筑"],
          "composition": "对称构图",
          "atmosphere": "壮观"
        },
        "text_in_frame": "画面中的文字",
        "sentiment": "积极",
        "quality_score": 8.5,
        "keywords": ["建筑", "旅游"]
      }
    }
  ],
  "summary": {
    "total_shots": 12,
    "avg_shot_duration": 2.5,
    "avg_quality_score": 8.2,
    "main_themes": ["旅游", "攻略"]
  }
}
```

#### 5b. `analysis.md`

生成 Markdown 报告，包含：
- 基本信息表格（时长、分辨率、分镜数、平均镜头时长）
- 完整转录文本
- 每个镜头的详情（时间、文本、画面分析、截图引用）
- 总结（主题关键词、内容特点、爆款要素分析）

如果没有视觉分析能力，则报告中必须明确标注“视觉分析未执行”，并只输出基于台词和时间轴的分析。

---

## 使用场景

### 爆款视频分析
分析抖音/小红书爆款视频的内容结构，提取爆款公式（节奏、时长、Hook 设计）。

### 内容审核
检测视频中的违规内容（敏感文字、不当画面）。

### 视频索引
为视频建立可搜索的关键词索引。
