---
name: exp_video
description: 端到端 AI 解说视频流水线——从选题调研、数据驱动的剧本、风格锁定（style-lock）关键帧生成、TTS 旁白，到 Remotion 程序化组装与分层渲染成片。当用户想基于一个话题制作解说视频、科普动画、Vox 风 motion graphics、动态图形视频（横屏或短视频），或要求把脚本/文章做成带动画图表的解说片时使用。支持扁平社论、复古拼贴等插画风，强调真实数据必须代码渲染、AI 只负责美术层。
---

# Explainer Video 流水线

## 核心原则（不可违反）

1. **真实数据绝不交给生成模型**——数字、图表、排名一律用 Remotion 代码渲染；AI 图像/视频只负责美术层。风格化示意图必须在画面标注"示意图"。
2. **Style-lock**：一张风格基准图 + 逐字锁定的风格块 + 每个镜头只换动作块。风格块确定后逐字复制，不得改写。
3. **克制的动感**：禁止花哨运镜与快速剪辑；一个镜头只讲一个动作；微观小字排版交给后期，不让模型生成文字。
4. **阶段门**：剧本 → 用户确认 → 导演分镜 → 用户确认 → 风格基准帧 → 用户确认 → 批量生成 → 组装成片。不要在用户确认前跳步。

## 六阶段流程

### 1. 选题与调研

- 时间敏感话题（市场、科技、时事）必须先用搜索工具核实当前事实，不得凭记忆写数据。
- 每条关键数据记录：数值、来源、日期、置信度（⚠️ = 二级引述，发布前须核对原文）。
- 交付：5–15 条可用事实清单，供剧本引用。

### 2. 剧本

- 按 `references/script-guide.md` 的叙事弧线与分镜表格式写作：每镜头含旁白、画面描述、动作块、Remotion 图表数据、数据来源。
- 旁白按约 230 字/分钟估算时长；总时长通常 30 秒（无旁白文字卡版）或 2–3 分钟（旁白版）。
- 剧本文件存工作区，**等用户确认**。

### 2b. 导演分镜

- 按 `references/director-guide.md` 执行：蒸馏国际大导演镜头语言（Ken Burns 静照运镜为默认基线，Wes Anderson 对称平面构图与拼贴风契合）；将审定剧本拆为章节，逐镜头填写镜头设计卡（景别/构图手法/动作块/图层拆分清单）；**镜头设计卡全表经用户确认后**才进入出图；出图后逐镜头做场景分层拆分（人物/物品/环境/背景四层独立渲染 + SAM 合成），数据层始终走 Remotion。

### 3. 风格锁定与关键帧

- 本地 ComfyUI 分层出图（首选）：按 `references/local-comfyui-pipeline.md` 执行——Qwen-Image-2512 本地生成背景/环境/人物/物品四层，SAM 抠图合成；角色一致性用固定描述块 + Edit-2511 参考编辑。
- **多元素镜头设计**：按 `references/scene-design.md` 把设计卡转成元素清单与 `shot_layout.json`（布局唯一事实源），批量出图与合成用 `scripts/shot_batch.py` 驱动，不逐张手动。
- 按 `references/style-lock.md` 执行：确定风格块（或采用用户提供的参考图）、生成 1 张测试关键帧给用户确认、再批量生成全部镜头。
- 图像插件的用法、参数规格与全部坑（安全策略措辞、签名 URL 过期、AI生成水印）见 `references/style-lock.md`。

### 4. 旁白（可跳过）

- **固定音色**：用 `scripts/tts_clone.py` 生成，本地 IndexTTS-2 零样本克隆用户参考音色 `assets/spk_prompt.wav`（单段 `--text/--output`；批量 `--segments segs.json --out-dir dir/`，segs.json 为 `[{"name","text"}]`）。**必须用 IndexTTS-2 仓库的 venv 解释器运行**（默认 `C:\Users\mfker\Desktop\githubs\index-tts\.venv\Scripts\python.exe`，可用环境变量 `INDEXTTS_REPO` 覆盖仓库路径）。本地推理失败直接报错，无供应商回退。
- 参考音色缺失时先报告用户索取样本，不要静默退回其他 voice；数字改写为中文读法（如"百分之二点七"）。
- **流程纪律与文本处理规则见 `references/tts-rules.md`**，要点：剧本审定后才合成；双文本制（`reviewed_narration` 供字幕、`tts_narration` 喂 TTS，严格分离）；技术词保护（AI→A I、API→A P I 等）；多音字按语境定音；一视频一音色、失败块同音色重跑、禁止自动换引擎/音色；环境/依赖错误直接报告不重试；口播禁用路线图短语、5 秒内进正题。
- 生成后必跑 `scripts/media_probe.py` 实测时长——时间轴以实测为准，不用估算值；时长读不出的分块记为失败块并重跑。

### 4b. 配乐（BGM）

- **固定曲目**：默认使用用户指定 BGM `assets/bgm_user.mp3`（155s）；用户当次另给文件时以新文件为准，音频插件生成配乐仅作无 BGM 时的兜底。
- **混音规则**：BGM 音量 0.12 避让口播（无口播版 0.25）；BGM 长于成片则从头播放截断、不循环，短于成片则循环铺满；结尾 1 秒淡出。
- 旁白在场景开始后 0.3–0.4s 进入，场景时长 = 旁白实测 + 1.5s。

### 5. Remotion 组装

- 以 `assets/remotion-template/` 为起点（含撕纸卡 TornCard、分层场景 LayeredScene、水印胶带 WatermarkTape、字幕条 Subtitle 等组件与两个成片实例），按 `references/remotion-guide.md` 组装。
- 每个场景：背景缓推（≤1.02）+ 元素定格弹入（steps()，间隔 8–10 帧）+ 图表/文字卡层 + 字幕层（`subtitles.json`，与 `reviewed_narration` 逐字一致）。
- LayeredScene 按镜头目录的 `shot_layout.json` 摆放 `*_cut.png` 元素层，验收抽帧须与 `composite.png` 一致。
- 场景时长 = 旁白实测时长 + 1.5s（0.3s 前置 + 1.2s 尾部）；无旁白版通常 5s/场景。
- Windows 环境的 npm/渲染命令见 `references/remotion-guide.md`（npm 不在 PATH 是常态）。

### 6. 验收与交付

- 验收清单见 `references/remotion-guide.md`：先渲 0–150 帧预览、每场景抽帧目检（水印遮盖、文字溢出、违禁元素）、确认时长与音轨、再全量渲染。
- 交付：母版 mp4 + CRF23 紧凑版 + 工程预览方式；如实报告失败品与妥协点。

## 资源索引

| 资源 | 何时读取 |
|---|---|
| `references/local-comfyui-pipeline.md` | 本地出图前：ComfyUI/Qwen-Image-2512 环境清单、API 规范、四层分层策略、角色一致性三防线、已知坑 |
| `references/director-guide.md` | 拆分章节与设计镜头前：导演手法蒸馏、章节拆分规则、镜头设计卡模板、分层拆分衔接 |
| `references/scene-design.md` | 设计多元素镜头画面前：元素清单拆分、布局与入场编舞、资产规格、shot_layout.json 契约、Remotion 交接 |
| `references/script-guide.md` | 写剧本前：叙事弧线、分镜表格式、数据标注规范、去 AI 味底线 |
| `references/style-lock.md` | 生成任何图像前：风格块写法、动作块库、图像插件规格与坑 |
| `references/remotion-guide.md` | 组装视频前：模板结构、分层动画规范、字幕流程、Windows 命令、验收清单 |
| `references/collage-rules/` | 写 Remotion 动画前:撕纸拼贴动画完整规则库(运动/视觉/色彩/原理/图表/工程六章 + 总纲) |
| `references/tts-rules.md` | 生成口播前：流程纪律（审定后合成、失败块重跑）、双文本制、发音改写、禁用短语 |
| `scripts/comfy_qwen_layer.py` | 本地单层出图时：提交 Qwen-Image-2512 工作流到 ComfyUI 并取回结果（见阶段 3） |
| `scripts/shot_batch.py` | 批量出图时：读 shots.json 逐镜头逐层出图并自动 SAM 合成（可断点续跑，见阶段 3） |
| `scripts/composite_shot.py` | 单镜头合成/返修时：SAM 抠图 + 按 shot_layout.json 合成预览（见阶段 3） |
| `scripts/media_probe.py` | 拿到音频/视频后：实测时长与音轨（`python3 scripts/media_probe.py <文件...>`） |
| `scripts/tts_clone.py` | 生成口播时：本地 IndexTTS-2 克隆 `assets/spk_prompt.wav` 音色的专用 TTS（见阶段 4） |
| `assets/spk_prompt.wav` | 用户认可的参考音色样本（18s 纯净语音），tts_clone.py 默认读取，不得替换 |
| `assets/reference_voice.mp3` | 历史参考音色长样本（旧网关方案遗留，仅存档，不再被脚本读取） |
| `assets/bgm_user.mp3` | 用户指定的默认背景音乐（155s），混音规则见阶段 4b |
| `assets/remotion-template/` | 开始组装时：复制到新工程目录后改名改编 |
