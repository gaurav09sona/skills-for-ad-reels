# Seedance 2.0 / 2.5 Reverse Prompt Guide

Use this reference when the target model is Seedance 2.0 or Seedance 2.5 (即梦 / Doubao / Volcano Engine). It converts the reverse-engineered shot analysis into Seedance-native prompts: multimodal @reference syntax, timestamped stages, and bracketed audio notation.

Seedance prompts describe how the subject AND the camera evolve over the whole duration — a shot brief, not a still frame. Do not copy the source video's identity, brands, dialogue, or story; rewrite everything as original visual grammar.

## Model Differences At A Glance

| Capability | Seedance 2.0 | Seedance 2.5 |
|---|---|---|
| Max single-shot duration | 4–15 s | up to 30 s one-take |
| Multimodal references | ≤12 files: ≤9 images, ≤3 videos (2–15 s), ≤3 audio | ≤50: 30 images + 10 videos + 10 audio; 3D white models |
| Native resolution | — | native 1080p (up to 4K image refs) |
| Audio | generated, guided by text | native audio-video sync, 10+ languages, pure-audio refs for beat/lip-sync |
| Editing | edit/extend | in-clip patch editing (instruction, reference-image, add/remove subject, audio edit), forward/backward extend |

2.0 rejects realistic real-person face references (auto-blocked). Complexity must match duration: do not cram multiple scenes into 4–5 s.

## Reverse-Engineering Procedure (Seedance-Specific)

1. Run the normal quick or professional analysis (seven elements / 18-dimension timeline) as in the main template.
2. Map each shot to a Seedance prompt using the structure below.
3. Decide which elements would need @references (character look, scene, camera move, audio, style) and write reference placeholders with their roles and exclusions.
4. Segment the duration into stages with end states for continuity.
5. Write audio with the bracket notation.
6. Add the consistency/constraint block and the originality boundary.

## Prompt Structure Formula

> [主体/人物设定] → [场景/环境] → [动作/运动描述] → [运镜语言] → [分时段描述] → [转场/特效] → [音频/音效设计] → [风格/氛围]

2.5 six-element skeleton (in order; omit unused lines, keep 主体与动作):

1. 主体与动作 (required): who/what does what over the duration
2. 场景与环境
3. 视觉风格
4. 镜头运动或剪辑
5. 音频

## @Reference Syntax

- Notation: `@图片1` / `@视频1` / `@音频1` (numbered by upload order; English UI: @Image 1, @Video 1, @Audio 1).
- Every reference must state its PURPOSE: 首帧/尾帧、人物形象、场景背景、运镜、动作编排、特效转场、节奏节拍、旁白音色、BGM、音效、服装、产品外观、字体. Never write bare “参考@视频1”.
- State EXCLUSIONS: “@图片1 定义陶艺师的面部特征、发型与深绿围裙。不要使用图片中的背景。” Otherwise backgrounds and bystanders get inherited.
- One reference binds to ONE subject. Do not group (“@图片1到4 分别定义四个角色”).
- Multiple angles of the same object must be declared: “这四张图像共同定义同一盏折叠台灯”.
- If a reference video already carries the motion, state only which properties to inherit; do not re-describe the action in text.
- Group references by type (角色 / 道具 / 场景) and set priority: 核心角色 → 关键产品/道具 → 场景 → 整体风格.
- Uploaded but un-referenced assets are a common failure: every upload must be @-mentioned.

For reverse-engineering, map the source's real identity to placeholder references: 原视频主角 → “@图片1（人物形象参考，用户提供或另行生成）”, original BGM → “@音频1（节奏参考）”. Never instruct the model to reproduce a real person's face or a copyrighted track.

## Timestamp / Stage Syntax

- Time intervals: “0–3 秒：…；3–7 秒：…；7–10 秒：…” — intervals must be contiguous, non-overlapping, and treated as a time budget, not hard cut points.
- Precise time points: “在第 5 秒，镜头向左快速摇镜并完成转场”.
- Relative time: “角色按下按钮三秒后，灯光熄灭”.
- Each stage: one primary change + explicit End state (结束状态) so the next stage continues from it.
- One second cannot hold three actions. 30 s long-form pattern:

```
[生成目标] 一句话说明整段视频要完成什么
[阶段1] 初始状态 → 主要事件 → 结束状态
[阶段2] 承接上一阶段 → 主要事件 → 结束状态
（依时长增加阶段）
[保持一致性] 角色、服装、道具归属、空间朝向全片不变
```

- 8 s and longer: segment by time ranges. 10 s ≈ three stages; add a closing/hold stage for 15 s+.
- Editing/extend workflows: aspect ratio is inherited from the source video; first/last frame images must share the same aspect ratio or the tail frame is stretched.
- 2.5 edit prompt structure: `[Edit Goal]`（指明唯一母版 @视频1 与时间范围）→ `[Source Video Role]` → `[Edit Scope]` → `[Content to Preserve]`; a replaced subject inherits the original's timeline.

## Audio Syntax (2.5 bracket notation; also improves 2.0)

| Content | Bracket | Example |
|---|---|---|
| 音乐 | ( ) | (轻柔有节奏的钢琴背景音乐) |
| 音效 | < > | <远处传来一声钟响> |
| 对白 | { } | {你好，欢迎回来。} |
| 字幕 | 【 】 | 【第一章：出发】 |

- Non-Chinese dialogue: declare 语言 → 地区口音 → 表达风格 → 说话人 → 台词 (“地道的洛杉矶英语”, not just “英语”).
- Specify BGM style, concrete sound effects, and beat alignment: “脚步声、呼吸声、衣料摩擦声清晰并与节拍贴合”.
- Beat-synced edits: “图片按参考视频关键帧位置和整体节奏卡点”.
- Keep audio edits and picture edits as separate instructions (speaker, voice type, what changes, what is preserved).

## Camera Language Vocabulary

- Basic: 推、拉、左右摇、上下摇、跟随、环绕、一镜到底（写明“全程不要切镜头”）.
- Advanced: 希区柯克变焦、鱼眼、低角度仰拍、俯拍鸟瞰、第一人称主观视角、快速摇镜、机械臂跟随.
- Shot sizes: 极致特写 → 面部特写 → 中近景 → 中景 → 全景 → 远景/建立镜头.
- Avoid conflicting commands (e.g. “固定镜头” + “环绕镜头” in one stage).

## Output Shape (add after the standard quick/professional output)

```markdown
Seedance 成品提示词（目标模型：Seedance 2.0 / 2.5）

参考素材清单
- @图片1：（角色/道具/场景/风格 —— 用途 + 排除项）
- @视频1：（运镜/节奏/动作 —— 只声明继承属性）
- @音频1：（BGM/音色/节拍）

生成设置（不写进提示词正文）
- 模式：文生视频 / 图生视频 / 首尾帧 / 视频编辑 / 延长
- 时长：X 秒；比例：X:X；分辨率：

提示词正文
[主体与动作] …
[场景与环境] …
[视觉风格] …
[镜头运动] …
[分时段] 0–X 秒：…（结束状态：…）；X–Y 秒：…
[音频] (BGM) <音效> {对白}
[保持一致性] …

约束与防崩
…

原创化边界
只学习镜头逻辑和视觉方法；真实人物、品牌、台词、音乐一律替换为占位参考或原创描述。
```

## Common Mistakes To Avoid In Reverse Output

- Describing a still first frame instead of motion across the duration.
- Vague camera language (“电影感” carries no information).
- Cramming the whole sequence into one prompt without stages.
- Unlabeled or lump-labeled references; missing exclusions.
- Complexity exceeding the chosen duration.
