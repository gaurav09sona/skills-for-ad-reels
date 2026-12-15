# 输出模板库

Use this file when the user wants a concrete deliverable. Keep outputs shootable, formatted, and production-minded.

## 1. Script Diagnosis

```markdown
**一句话导演判断**
这个故事表面是[事件]，真正是[社会压力/情感命题]。

**当前短板**
| Dimension | Problem | Fix |
| --- | --- | --- |
| Conflict |  |  |
| Visual identity |  |  |
| Ritual/order |  |  |
| Character agency |  |  |
| Object motif |  |  |
| Ending image |  |  |

**建议采用的风格引擎**
- Primary:
- Secondary:
- Why:

**改写原则**
1.
2.
3.
```

## 2. Director Treatment

```markdown
# 导演阐述

## 一句话影像命题

## 故事真正的矛盾
- Visible conflict:
- Hidden order:
- Moral question:

## 视觉系统
| Element | Choice | Story function |
| --- | --- | --- |
| Color |  |  |
| Space |  |  |
| Object |  |  |
| Crowd pattern |  |  |
| Light |  |  |
| Sound |  |  |

## 人物调度
- Protagonist:
- Controller:
- Witness:
- Crowd:

## 影像节奏
1. Establish ritual
2. Repeat pressure
3. Wrong gesture
4. Public silence
5. Image reversal

## 9:16竖屏处理
- First frame:
- Subject placement:
- Object close-ups:
- Subtitle safety:
- Cliffhanger frame:
```

## 3. Full Short-Drama Script

```markdown
# [Title]

## Basic Info
- Format:
- Duration:
- Location:
- Cast:
- Primary style engine:
- Visual motif:

## Beat Map
| Beat | Time | Function | Image |
| --- | --- | --- | --- |

## Script

### Scene 1. [INT/EXT. Location - Time]

**Visual rule:**  
**Sound:**  
**Blocking:**  

Action:

Dialogue:

Performance:

Turn image:

## Ending Image

## Production Notes
```

## 4. Shot List

```markdown
| Shot | Time | Frame | Camera | Blocking | Action | Sound | Subtitle | Purpose |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 0-3s | CU/Wide/etc | static/push/track |  |  |  |  | hook |
```

Rules:

- Shot 1 must contain conflict.
- Every 10-15 seconds needs escalation.
- Use at least 3 object close-ups in a 60-90s episode.
- Include one silence beat before the main reveal.

## 5. Visual Motif Table

```markdown
| Motif | First appearance | Repetition | Broken form | Final meaning |
| --- | --- | --- | --- | --- |
| Color |  |  |  |  |
| Object |  |  |  |  |
| Sound |  |  |  |  |
| Gesture |  |  |  |  |
| Space |  |  |  |  |
```

## 6. Character Pressure Map

```markdown
| Character | Wants | Is trapped by | Public mask | Private action | Visual position |
| --- | --- | --- | --- | --- | --- |
```

Visual position examples:

- center controller;
- edge observer;
- lower frame supplicant;
- behind glass witness;
- empty chair/absent figure;
- ringed by crowd.

## 7. Rewrite Existing Scene

```markdown
**原场景的问题**

**改写目标**

**保留**
- 

**删除**
- 

**新增**
- Ritual:
- Object:
- Color:
- Sound:
- Public pressure:

**改写后场景**
[script]

**为什么这样改**
```

## 8. Keyframe Prompt Sheet

```markdown
## Frame 1: Hook
- Purpose:
- Prompt:
- Negative:

## Frame 2: Ritual Pressure
- Purpose:
- Prompt:
- Negative:

## Frame 3: Object Evidence
- Purpose:
- Prompt:
- Negative:

## Frame 4: Public Reversal
- Purpose:
- Prompt:
- Negative:

## Frame 5: Cliffhanger
- Purpose:
- Prompt:
- Negative:
```

Base prompt:

```text
original Chinese vertical short-drama keyframe, inspired by high-level Zhang Yimou/Fifth Generation cinematic principles without copying any film, [location], [dominant color], [symbolic object], [blocking pattern], [emotional pressure], cinematic lighting, restrained performance, strong composition, vertical 9:16
```

Negative:

```text
no direct recreation of any existing film scene, no tourist costume cliches, no random lanterns, no overacting, no fantasy unless requested, no unreadable tiny faces, no text artifacts
```

## 8A. Illustrated Storyboard Sheet

Use when the user asks for "分镜图那种", "故事版", or provides a storyboard-table reference image.

```markdown
# 分镜故事版

Format: 720x1280 / vertical 9:16
Style mode: colored cinematic keyframe board by default
Hard rule: final storyboard must embed actual colored PNG images. Black-and-white wireframes are blocking aids only.

| 镜号 | 分镜图 | 景别 | 运镜 | 情绪/动作 | 台词 | 音效 | 时长 | 张艺谋式功能 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| S001 | ![](panels_png/S001.png) | 全景/建立镜头 | 固定镜头, 轻微前推 | [人物在仪式空间中被压迫] | - | [环境声] | 2s | 建立权力空间 |
| S002 | ![](panels_png/S002.png) | 近景/道具 | 切入 | [关键物件暴露矛盾] | - | [物件声] | 2s | 物件作为判决 |
```

Also deliver:

- `02_分镜图Prompt_逐镜.md`
- `04_分镜表_故事版.md`
- `04_分镜表_故事版_兼容版.md`
- `04_分镜表_故事版.html`
- `panels_png/S001.png...`
- `sheets/story_sheet_01.png`
- `video_grids/U01_3x3_无文字参考图.png`

## 9. Seedance / Video Prompt Unit

```markdown
## Unit [number]
- Duration:
- Start frame:
- End frame:
- Motion:
- Camera:
- Performance:
- Sound:
- Continuity:

Prompt:
[one paragraph]
```

Motion verbs:

- slow push-in as pressure closes;
- hand places object in center;
- crowd shifts from protagonist to culprit;
- character steps out of symmetrical line;
- curtain/door opens to reveal witness;
- sound cuts to silence as face holds still.

## 10. Quality Report

```markdown
**风格完整度**
- Color:
- Ritual:
- Object:
- Crowd:
- Space:
- Sound:
- Ending image:

**可拍性**
- Locations:
- Cast count:
- Props:
- Risk:
- Low-budget substitutions:

**合规/边界**
- No impersonation:
- No direct scene copying:
- No exploitative representation:

**下一步**
```

## 11. Seven-Part Pipeline Templates

Use these when the user wants the revised full pipeline.

### 11A. `docs/01_剧本与流程清单.md`

```markdown
# 01_剧本与流程清单

## 项目信息
- 项目名:
- 类型:
- 规格:
- 目标平台:
- 视觉方向:

## 一句话导演判断

## 风格引擎
- 主引擎:
- 副引擎:

## 剧本正文

### 场次/集数
- 场景:
- 时间:
- 人物:
- 视觉规则:
- 声音:

动作:

台词:

转折图像:

## 人物设定图清单
| 角色 | 面部特写 | 面部三视图 | 全身三视图 | 表情/动作补充 | 关键道具 |
| --- | --- | --- | --- | --- | --- |

## 场景设定图清单
| 场景 | 正向 | 反打 | 全景 | 俯视图 | 9宫格 | 色彩/光线 |
| --- | --- | --- | --- | --- | --- | --- |

## 流程状态
| 部分 | 状态 | 输出 | 备注 |
| --- | --- | --- | --- |
| 1. 剧本 + 流程清单 | done | docs/01_剧本与流程清单.md |  |
| 2. 镜头表与单元切分 | pending | docs/02_镜头表与单元切分.md |  |
| 3. 站位图 | pending | blocking/03_站位图.md |  |
| 4. 分镜表/故事版/九宫格 | pending | storyboards/04_分镜表_故事版.md |  |
| 5. Seedance Prompt 逐单元 | pending | docs/05_Seedance_Prompt_逐单元.md |  |
| 6. 即梦 CLI 生成视频 | optional_waiting | videos/ | 需询问 |
| 7. 自动剪辑 | optional_waiting | edit/ | 需询问 |
```

### 11B. `docs/02_镜头表与单元切分.md`

```markdown
# 02_镜头表与单元切分

| 单元 | 镜号 | 时长 | 画面钩子 | 景别/机位 | 运镜 | 动作/调度 | 台词/字幕 | 音效 | 张艺谋式功能 | Seedance备注 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
```

### 11C. `blocking/03_站位图.md`

```markdown
# 03_站位图

## U01
- 场景:
- 摄影轴线:
- 权力中心:
- 主角位置:
- 控制者位置:
- 见证者/群像:
- 关键道具:
- 入口/出口:
- 动线:

~~~text
[俯视示意图，用 ASCII 或 Mermaid；必要时另生成 PNG]
~~~

Prompt:
top-view blocking diagram for an original Chinese vertical short drama scene, clear room geometry, camera axis, character positions, movement arrows, symbolic object position, no text labels inside generated image
```

### 11D. `storyboards/04_分镜表_故事版.md`

```markdown
# 04_分镜表_故事版

要求：
- 必须嵌入实际彩色 PNG 图片。
- 不能只有文字、prompt、SVG 或线框图。
- 九宫格必须严格 3x3，9 个等尺寸彩色关键帧，无文字无编号。

| 镜号 | 分镜图 | 景别 | 运镜 | 情绪/动作 | 台词 | 音效 | 时长 | 张艺谋式功能 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| S001 | ![](panels_png/S001.png) |  |  |  |  |  |  |  |

## 严格 3x3 九宫格视频参考
| 单元 | 参考图 | 用途 | 备注 |
| --- | --- | --- | --- |
| U01 | ![](../video_grids/U01_3x3_无文字参考图.png) | 视频运动参考 | 3 行 × 3 列，9 个等尺寸彩色关键帧，无文字无编号 |
```

### 11E. `docs/05_Seedance_Prompt_逐单元.md`

```markdown
# 05_Seedance_Prompt_逐单元

## U01
- 来源镜头:
- 时长:
- 起始帧:
- 结束帧:
- 人物参考:
- 场景参考:
- 站位图参考:
- 九宫格参考:
- 动作:
- 运镜:
- 表演:
- 声音:
- 连续性约束:
- Negative:

Prompt:
[Seedance-ready prompt]

---

第 1-5 部分已完成。是否需要继续第 6 部分：接入即梦 CLI 批量生成视频？
如果需要，请提供 CLI 命令格式、输出目录、并发限制和是否已登录。
```

### 11F. `manifests/` and `adapters/`

```markdown
# 跨模型适配输出

必须生成：

- manifests/project_manifest.json
- manifests/assets_manifest.json
- manifests/storyboard_manifest.json
- manifests/model_adapter_manifest.json
- adapters/codex/README.md
- adapters/claude-code/CLAUDE.md
- adapters/minimax/image_prompts.md
- adapters/minimax/video_prompts.json
- adapters/kimi/context_bundle.md
- adapters/glm/image_prompts.md
- adapters/glm/vision_review.md
- adapters/qwen/context_bundle.md
- adapters/gemini/vision_review.md
- adapters/doubao-jimeng/seedance_units.json
- adapters/kling/video_units.json
- adapters/runway/video_units.json
- adapters/pika/video_units.json
- adapters/midjourney/image_prompts.md
- adapters/comfyui/workflow_inputs.json
- adapters/replicate/prediction_inputs.json
- adapters/generic-openai-compatible/chat_messages.json
- adapters/generic-image-model/prompts.md
- adapters/generic-video-model/video_units.json
- adapters/{new_provider}/capabilities.json
- adapters/{new_provider}/prompts.md
- adapters/{new_provider}/execution_notes.md

所有 provider-specific 文件只写该平台需要的输入格式，不写假 token、假 endpoint、假模型名。
新模型一律先写 capabilities，再决定它是负责写剧本、出图、出视频、看图质检还是执行自动化。
```
