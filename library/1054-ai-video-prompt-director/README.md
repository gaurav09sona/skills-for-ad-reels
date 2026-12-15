# AI Video Prompt Director

[中文](#中文) · [English](#english)

一个面向 AI 视频生成的可复用 Codex Skill。它可以把创意、参考图片、角色设定、产品素材、UI 方案或已有提示词，整理成结构清晰、可直接使用的导演级视频提示词。

A reusable Codex skill that turns concepts, reference images, characters, products, UI ideas, or existing prompts into structured, production-oriented prompts for AI video generation.

---

## 中文

### 功能

- 锁定人物、产品或车型的身份、外观与关键视觉特征
- 提炼统一的视觉风格、配色、材质与世界观
- 设计前 2–3 秒的视觉钩子
- 按时间轴编排镜头、动作、场景变化和最终收束
- 补充运镜、剪辑、灯光、特效、UI、文字包装、音乐与音效
- 生成针对主体漂移、画面变形、廉价质感和随机文字的负面约束
- 在保留核心控制力的前提下压缩过长提示词
- 支持文生视频、图生视频、参考视频生成和视频编辑提示词

### 适用场景

- 角色展示、装备配置和游戏世界加载
- 女团 MV、时尚短片、音乐视觉和杂志拼贴风格
- 汽车、香水、科技产品和品牌发布短片
- UI 驱动的数字体验、官网视觉片和产品演示
- 电影感叙事、广告、社交媒体竖屏视频

### 适用模型

可用于 MiniMax / 海螺、Kling / 可灵、Runway、Veo、Sora，以及其他支持文本或参考图输入的视频生成模型。Skill 会优先遵循用户明确指定的平台、时长、比例和生成模式。

### 安装

克隆仓库：

```bash
git clone https://github.com/54singa/ai-video-prompt-director.git
```

复制 Skill 到 Codex Skills 目录：

```bash
cp -R ai-video-prompt-director/skills/ai-video-prompt-director ~/.codex/skills/
```

重新打开一个 Codex 任务后即可调用。

### 使用方法

直接调用 Skill：

```text
使用 $ai-video-prompt-director，根据这张参考图生成一个 15 秒、9:16 的 MiniMax 视频提示词。
```

优化已有提示词：

```text
使用 $ai-video-prompt-director 优化下面的提示词，保留主体外观和核心创意，补充时间轴、运镜、音乐和负面约束。
```

生成精简版：

```text
使用 $ai-video-prompt-director 把这段提示词压缩成适合图生视频的版本，只保留最高优先级约束和关键镜头。
```

### 输出结构

默认输出包括：

1. 创意定位
2. 可直接使用的视频生成提示词
3. 分秒时间轴和镜头设计
4. 音乐与声音设计
5. 针对性的负面约束
6. 必要时提供精简版

### 设计原则

- 主体永远优先于 UI、特效和背景
- 每个镜头只有一个主要动作
- 特效必须强化主体，而不是遮挡主体
- 镜头、环境、UI 和声音之间保持因果关系
- 提示词复杂度必须与视频时长匹配
- 精确长文字建议在后期合成，避免视频模型生成乱码

### 仓库结构

```text
skills/ai-video-prompt-director/
├── SKILL.md
├── agents/
│   └── openai.yaml
└── references/
    ├── prompt-blueprint.md
    ├── shot-and-effects-library.md
    └── style-recipes-and-templates.md
```

---

## English

### What it does

- Locks subject identity, geometry, color, materials, and signature details
- Builds a coherent visual direction instead of stacking unrelated adjectives
- Creates a strong visual hook for the opening 2–3 seconds
- Writes timecoded scenes with subject action, camera motion, environment response, effects, and sound cues
- Directs editing, lighting, UI, typography, music, and sound design
- Adds targeted negative constraints for identity drift, deformation, cheap rendering, and random text
- Compresses long prompts while preserving the highest-priority controls
- Supports text-to-video, image-to-video, reference-to-video, and video-editing workflows

### Installation

```bash
git clone https://github.com/54singa/ai-video-prompt-director.git
cp -R ai-video-prompt-director/skills/ai-video-prompt-director ~/.codex/skills/
```

Open a new Codex task and invoke the skill by name.

### Usage

```text
Use $ai-video-prompt-director to create a 15-second vertical MiniMax video prompt from this reference image. Preserve the subject exactly and include timecoded shots, camera direction, music, and negative constraints.
```

```text
Use $ai-video-prompt-director to rewrite this existing prompt into a concise image-to-video prompt while preserving its strongest visual ideas.
```

### Default output

1. Creative positioning
2. Ready-to-paste generation prompt
3. Timecoded shot direction
4. Music and sound direction
5. Targeted negative constraints
6. A compact version when useful

### Core principles

- The hero subject comes before UI, effects, and scenery
- Each shot has one dominant action
- Effects reveal or amplify the subject instead of hiding it
- Camera, environment, graphics, and sound remain causally connected
- Prompt complexity matches the available duration
- Exact long-form typography is better added in post-production

---

## Notes

AI video models differ in prompt length, reference fidelity, text rendering, and audio support. Treat the generated prompt as a strong production blueprint and adjust duration or complexity for the target model when necessary.

Contributions and practical examples are welcome.
