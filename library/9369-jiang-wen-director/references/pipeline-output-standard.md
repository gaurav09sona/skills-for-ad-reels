# Director Style Storyboard Pipeline 输出规范

Use this file when the user wants a complete text + image production chain: script, flow checklist, character images, scene images, shot/unit split, blocking diagrams, storyboard table/storyboard board/九宫格, Seedance prompts, optional Jimeng CLI video generation, and optional auto-editing.

## 一句话总结

新版 Director Style Storyboard Pipeline 适合把“短剧创意/剧本 + 张艺谋启发导演风格”推进成一套从剧本文档、人物/场景图、镜头单元、站位图、分镜故事版、Seedance prompt，到可选视频生成与自动剪辑的完整生产链。

## 总流程

| 部分 | 默认/可选 | 输出 |
| --- | --- | --- |
| 第一部分：剧本 + 流程清单 | 默认 | `00_流程清单.md`, `docs/01_剧本与流程清单.md`, 人设图清单, 场景图清单 |
| 第二部分：镜头表与单元切分 | 默认 | `docs/02_镜头表与单元切分.md` |
| 第三部分：站位图 | 默认 | `blocking/03_站位图.md`, blocking diagrams |
| 第四部分：分镜表 | 默认 | `storyboards/04_分镜表_故事版.md`, 彩色故事版大图, 严格 3x3 彩色九宫格, storyboard panels |
| 第五部分：Seedance Prompt 逐单元 | 默认 | `docs/05_Seedance_Prompt_逐单元.md` |
| 第六部分：即梦 CLI 生成视频 | 询问后执行 | `videos/manifest.json`, `videos/seedance_commands.sh`, `videos/raw_clips/` |
| 第七部分：自动剪辑 | 询问后执行 | `edit/edit_manifest.json`, `edit/subtitles.srt`, `edit/autocut_commands.sh`, `edit/final_vertical.mp4` |

Hard rule:

- 第 1-5 部分是图文与 prompt 生产链，默认可以执行。
- 第 6、7 部分涉及外部账号、CLI、算力、文件生成和可能的成本，必须先询问用户是否需要。

## 默认目录结构

```text
storyboard_pipeline/{项目名}/
├── 00_流程清单.md
├── manifests/
│   ├── project_manifest.json
│   ├── assets_manifest.json
│   ├── storyboard_manifest.json
│   └── model_adapter_manifest.json
├── docs/
│   ├── 01_剧本与流程清单.md
│   ├── 02_镜头表与单元切分.md
│   └── 05_Seedance_Prompt_逐单元.md
├── adapters/
│   ├── codex/
│   │   └── README.md
│   ├── claude-code/
│   │   └── CLAUDE.md
│   ├── minimax/
│   │   ├── image_prompts.md
│   │   └── video_prompts.json
│   ├── kimi/
│   │   └── context_bundle.md
│   ├── glm/
│   │   ├── image_prompts.md
│   │   └── vision_review.md
│   ├── qwen/
│   │   └── context_bundle.md
│   ├── gemini/
│   │   └── vision_review.md
│   ├── doubao-jimeng/
│   │   └── seedance_units.json
│   ├── kling/
│   │   └── video_units.json
│   ├── runway/
│   │   └── video_units.json
│   ├── pika/
│   │   └── video_units.json
│   ├── midjourney/
│   │   └── image_prompts.md
│   ├── comfyui/
│   │   └── workflow_inputs.json
│   ├── replicate/
│   │   └── prediction_inputs.json
│   ├── generic-openai-compatible/
│   │   └── chat_messages.json
│   ├── generic-image-model/
│   │   └── prompts.md
│   └── generic-video-model/
│       └── video_units.json
├── characters/
│   ├── {角色名}_面部特写.png
│   ├── {角色名}_面部三视图.png
│   ├── {角色名}_全身三视图.png
│   └── 角色设定说明.md
├── scenes/
│   ├── {场景名}_正向.png
│   ├── {场景名}_反打.png
│   ├── {场景名}_全景.png
│   ├── {场景名}_俯视图.png
│   ├── {场景名}_9宫格设定图.png
│   └── 场景设定说明.md
├── blocking/
│   ├── 03_站位图.md
│   ├── U01_站位图.png
│   └── U02_站位图.png
├── storyboards/
│   ├── 04_分镜表_故事版.md
│   ├── 04_分镜表_故事版_兼容版.md
│   ├── 04_分镜表_故事版.html
│   ├── panels/
│   │   ├── S001.png
│   │   └── S002.png
│   ├── panels_png/
│   │   ├── S001.png
│   │   └── S002.png
│   └── sheets/
│       ├── 分镜故事版_01.html
│       └── 分镜故事版_01.png
├── video_grids/
│   ├── U01_2x2_无文字参考图.png
│   └── U01_3x3_无文字参考图.png
├── videos/
│   ├── jimeng_cli_config.md
│   ├── manifest.json
│   ├── seedance_commands.sh
│   └── raw_clips/
├── edit/
│   ├── edit_manifest.json
│   ├── timeline.csv
│   ├── subtitles.srt
│   ├── autocut_commands.sh
│   ├── final_vertical.mp4
│   └── QC_report.md
└── 99_执行状态.md
```

Adjust exact file names for the project. Keep the seven-part logic stable.

## 跨模型适配

Read `references/model-provider-compatibility.md` when the user asks to support Codex, Claude Code, MiniMax, Kimi, GLM, OpenAI, Gemini, Qwen, Doubao/即梦, Kling, Runway, Pika, Midjourney, ComfyUI, Replicate, or "市面所有模型".

Required cross-model outputs:

- `manifests/project_manifest.json`: project metadata, stages, files, status.
- `manifests/assets_manifest.json`: all images/videos/audio/subtitles with absolute and relative paths.
- `manifests/storyboard_manifest.json`: shot/unit mapping, panel images, grid images, prompt ids.
- `manifests/model_adapter_manifest.json`: provider capability map and which adapter file to use.
- `adapters/{provider}/`: provider-specific prompt or instruction bundle.
- `adapters/{provider}/capabilities.json`: required for any new, unknown, or user-specified provider.

Rules:

- Keep core creative content in neutral Markdown/JSON first.
- Keep provider-specific syntax in adapters only.
- Do not invent API flags, model ids, auth tokens, endpoints, pricing, or upload URLs.
- If a provider requires remote-uploaded images, list files to upload and ask the user for the upload method or API credentials.
- If a model cannot generate images/videos, use it for planning, review, rewriting, prompt expansion, or QC instead.
- Treat "适配所有模型" as "deliver a stable adapter contract plus known provider adapters"; never claim a model was executed unless the tool/API actually ran.

## 第一部分：剧本 + 流程清单

Write:

- `00_流程清单.md`
- `docs/01_剧本与流程清单.md`

Must include:

- title, format, target duration, episode/scene count;
- one-sentence director judgment;
- Zhang-inspired style engine;
- character list and dramatic pressure map;
- location list;
- normalized script;
- image hooks and cliffhangers;
- visual motif table;
- required character image checklist;
- required scene image checklist;
- current pipeline status.

Character image checklist:

| 类型 | 说明 |
| --- | --- |
| 面部特写 | identity lock, age impression, expression |
| 面部三视图 | front/side/three-quarter continuity |
| 全身三视图 | costume silhouette, body type, key prop |
| 表情/动作补充 | optional, only when performance continuity matters |

Scene image checklist:

| 类型 | 说明 |
| --- | --- |
| 正向 | main shooting direction |
| 反打 | reverse angle for dialogue/action continuity |
| 全景 | spatial overview and crowd positions |
| 俯视图 | camera axis, blocking, entrances/exits |
| 9宫格设定图 | visual exploration, no text inside generated image |

Quality bar:

- 剧本要可拍，不只写故事梗概。
- 流程清单必须明确哪些图要生成，哪些图待用户确认。
- 角色和场景资产必须在第一部分就列入生产计划。

## 第二部分：镜头表与单元切分

Write `docs/02_镜头表与单元切分.md`.

Must include:

| 字段 | 说明 |
| --- | --- |
| 单元号 | U01, U02... 默认 10-15 秒 |
| 镜号 | S001, S002... |
| 时长 | 秒 |
| 画面钩子 | 本单元第一眼看什么 |
| 景别/机位 | 全景、中景、近景、特写、俯拍、过肩等 |
| 运镜 | 固定、缓慢前推、横移、跟拍、手持、切入 |
| 动作/调度 | 人物站位变化、物件换手、群像反应 |
| 台词/字幕 | 适合短剧字幕长度 |
| 音效 | 盖章、雨声、碗裂、鼓声骤停等 |
| 张艺谋式功能 | 色彩、仪式、物件、空间、群像 |
| Seedance 备注 | 该镜是否适合并入某个 15 秒 prompt |

Quality bar:

- 每个单元只能有一个核心动作和一个核心镜头策略。
- 每 10-15 秒必须有升级点。
- 单元边界要方便后续视频生成和剪辑。

## 第三部分：站位图

Write `blocking/03_站位图.md`; generate or prompt one blocking diagram per key unit/scene.

Must define:

- camera axis;
- protagonist position;
- controller/authority position;
- witness/crowd position;
- entrances and exits;
- main prop location;
- light direction;
- movement arrows;
- power center and how it changes.

Recommended diagram forms:

- top-view floor plan;
- doorway/window frame diagram;
- banquet table diagram;
- corridor/stairwell diagram;
- office/window-counter diagram.

Quality bar:

- 站位图是导演调度工具，不是美术氛围图。
- Must answer: who controls the center, who is blocked, who moves first, where the object travels.

## 第四部分：分镜表（含故事版或九宫格）

Write `storyboards/04_分镜表_故事版.md`.

Must include:

| 镜号 | 分镜图 | 景别 | 运镜 | 情绪/动作 | 台词 | 音效 | 时长 | 张艺谋式功能 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |

Storyboard image requirements:

- Final storyboard panels must be polished colored cinematic keyframes by default.
- Black-and-white sketches are allowed only for blocking/站位图 or temporary rough drafts.
- Must include actual image files. Text placeholders alone are not acceptable.
- Default final display format is PNG in `storyboards/panels_png/`.
- SVG may be generated as editable source in `storyboards/panels/`, but it cannot be the only image output.
- No text, watermark, subtitles, shot numbers, or labels inside generated panels.
- Text lives in Markdown/HTML table, not inside the AI image.
- Keep 6-8 shots per page for story sheet.
- Also create a colored story sheet PNG such as `storyboards/sheets/story_sheet_01.png` when the user wants a story board like the provided reference.

Cross-agent compatibility requirements:

- `storyboards/04_分镜表_故事版.md`: relative PNG links, e.g. `![S001](panels_png/S001.png)`.
- `storyboards/04_分镜表_故事版_兼容版.md`: absolute PNG links for desktop/chat surfaces that cannot resolve relative paths.
- `storyboards/04_分镜表_故事版.html`: browser/desktop preview using relative PNG links.
- Use `references/agent-platform-compatibility.md` when targeting Claude Code, OpenClaw, Hermes Desktop, Codex Desktop, or similar local agents.

Grid requirements:

- When the user says 九宫格, create a strict 3x3 color keyframe grid by default.
- Strict 3x3 means exactly 3 rows × 3 columns, 9 equal-size tiles, clean gutters, no text, no numbering, no watermark.
- 2x2 is allowed only when the user explicitly asks for 2x2 or the unit has only four major beats.
- Grid images go in `video_grids/`.

Quality bar:

- The table must be readable without opening image prompts.
- The storyboard panels must make blocking, object, and emotion clear.
- 九宫格 is a video reference aid, not a replacement for the shot table, and it must be a real colored PNG image.

## 第五部分：Seedance Prompt 逐单元

Write `docs/05_Seedance_Prompt_逐单元.md`.

Each unit must include:

- unit number;
- source shots;
- duration;
- start frame and end frame reference;
- character references;
- scene references;
- blocking reference;
- video grid reference if available;
- motion design;
- camera movement;
- performance;
- sound;
- continuity constraints;
- negative prompt;
- exact Seedance-ready prompt.

Quality bar:

- Prompts must be grounded in the established script, character images, scene images, blocking, and storyboard table.
- No new costume, face, location, color rule, or camera axis unless documented.
- Prompts should be 10-15 seconds by default.

After this file, ask:

```text
第 1-5 部分已完成。是否需要继续第 6 部分：接入即梦 CLI 批量生成视频？如果需要，请提供 CLI 命令格式、输出目录、并发限制和是否已登录。
```

## 第六部分：即梦 CLI 生成视频（询问后）

Only run or prepare commands after user confirmation.

Read `references/video-generation-and-editing.md`.

Create:

- `videos/jimeng_cli_config.md`
- `videos/manifest.json`
- `videos/seedance_commands.sh`
- `videos/raw_clips/`

If CLI syntax is unknown, do not invent it. Ask the user for the command pattern.

## 第七部分：自动剪辑（询问后）

Only run or prepare editing after user confirmation.

Read `references/video-generation-and-editing.md`.

Create:

- `edit/edit_manifest.json`
- `edit/timeline.csv`
- `edit/subtitles.srt`
- `edit/music_cues.md`
- `edit/autocut_commands.sh`
- `edit/final_vertical.mp4`
- `edit/QC_report.md`

Default implementation:

- use `ffmpeg` for deterministic stitching, scaling, trimming, subtitles, audio mixing and loudness normalization;
- optionally use MoviePy/Python for complex timelines;
- optionally export to a user-specified editor format if the user provides that target.

Ask before editing:

```text
是否需要我继续自动剪辑？默认我会按 1080x1920、硬切、SRT 字幕、无配乐粗剪生成。如果你有音乐/旁白/音效素材，也可以一起给我。
```

## `00_流程清单.md` Template

```markdown
# 流程清单

| 部分 | 状态 | 输出 | 是否需要用户确认 | 备注 |
| --- | --- | --- | --- | --- |
| 1. 剧本 + 流程清单 | pending/in_progress/done | docs/01_剧本与流程清单.md | 否 | 包含人设图、场景图清单 |
| 2. 镜头表与单元切分 | pending/in_progress/done | docs/02_镜头表与单元切分.md | 否 | 默认 10-15 秒单元 |
| 3. 站位图 | pending/in_progress/done | blocking/03_站位图.md | 建议 | 确认人物、道具、机位轴线 |
| 4. 分镜表/故事版/九宫格 | pending/in_progress/done | storyboards/04_分镜表_故事版.md, video_grids/ | 建议 | 图像无文字 |
| 5. Seedance Prompt 逐单元 | pending/in_progress/done | docs/05_Seedance_Prompt_逐单元.md | 是 | 生成视频前确认 |
| 6. 即梦 CLI 生成视频 | optional_waiting/confirmed/done | videos/ | 必须 | 用户确认后执行 |
| 7. 自动剪辑 | optional_waiting/confirmed/done | edit/ | 必须 | 用户确认后执行 |
| 跨模型适配 | pending/in_progress/done | manifests/, adapters/ | 否 | Codex/Claude Code/MiniMax/Kimi/GLM/Qwen/Gemini/即梦/Kling/Runway/Pika/通用兼容 |
```

## Quality Standards

- 第一部分必须同时包含文字剧本和图片资产计划。
- 人设图必须保持身份、年龄感、服装轮廓和关键道具连续。
- 场景图必须体现空间结构、光线方向、色彩温度和摄影轴线。
- 镜头表与单元切分必须服务 10-15 秒视频生成。
- 站位图必须清楚表达镜头轴线、动线、道具和权力中心。
- 分镜表必须包含彩色故事版图和严格 3x3 九宫格参考内容。
- 分镜表不能只有文字或 prompt，占位路径不算完成；必须生成实际 PNG 图片并嵌入。
- 简陋线框图不算最终故事版，只能作为站位图/blocking 辅助。
- 为 Claude Code、OpenClaw、Hermes Desktop、Codex Desktop 兼容，必须输出 PNG + 标准 Markdown + 兼容 Markdown + HTML 预览。
- 为 Codex、Claude Code、MiniMax、Kimi、GLM、Qwen、Gemini、即梦/Seedance、Kling、Runway、Pika、Midjourney、ComfyUI、Replicate 等模型兼容，必须输出 manifests + adapters，不只给自然语言说明。
- 对未知或新增模型，必须输出 `adapters/{provider_slug}/capabilities.json`，至少标明 `text_in`、`image_in`、`image_out`、`video_out`、`audio_in`、`local_file_access`、`reference_images`、`first_last_frame`、`subject_reference`、`batch_mode`、`requires_remote_upload`。
- 视频宫格图不能出现镜号、字幕、角标、水印、标题或说明文字。
- 第 6、7 部分必须询问用户，不得默认生成或执行。

## Delivery Response Format

```markdown
**输出形式**
| 部分 | 输出 |
| --- | --- |
| 1. 剧本 + 流程清单 | docs/01_剧本与流程清单.md；人设图/场景图清单 |
| 2. 镜头表与单元切分 | docs/02_镜头表与单元切分.md |
| 3. 站位图 | blocking/03_站位图.md |
| 4. 分镜表/故事版/九宫格 | storyboards/04_分镜表_故事版.md；video_grids/ |
| 5. Seedance Prompt 逐单元 | docs/05_Seedance_Prompt_逐单元.md |
| 6. 即梦 CLI 生成视频 | 询问后执行 |
| 7. 自动剪辑 | 询问后执行 |

**当前状态**
- Done:
- Waiting:
- Next:
```

Keep chat compact; put full detail in files.
