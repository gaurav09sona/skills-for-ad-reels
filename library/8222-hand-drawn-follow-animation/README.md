# Hand-Drawn Follow Animation

把中文口播和一张可选的风格参考图，转换成“真实手持笔尖跟随画面生成”的手绘动画。

它不使用视频生成模型：**Codex ImageGen 负责原创场景静帧，Python 渲染器负责路径规划、像素显色、手部运动与质量验证。** 同一套确定性运动系统可以适配线稿、海报插画、黏土 3D 等不同视觉风格。

[中文 Skill 规则](SKILL.zh-CN.md) · [English Skill Rules](SKILL.md) · [MIT License](LICENSE)

## 成品演示

<table>
  <tr>
    <td align="center"><img src="docs/demos/editorial-character.webp" width="100%" alt="编辑式线稿手绘跟随动画"></td>
    <td align="center"><img src="docs/demos/retro-poster.webp" width="100%" alt="复古海报插画手绘跟随动画"></td>
    <td align="center"><img src="docs/demos/clay-3d.webp" width="100%" alt="3D 黏土风手绘跟随动画"></td>
  </tr>
  <tr>
    <td align="center"><strong>编辑式线稿</strong></td>
    <td align="center"><strong>复古海报插画</strong></td>
    <td align="center"><strong>3D 黏土风</strong></td>
  </tr>
</table>

## 解决什么问题

- **笔尖准确跟随**：使用手部素材中记录的实体笔尖锚点，而不是让手掌或手指近似跟随路径。
- **画面不会远程出现**：每个动画像素绑定附近真实路径种子，只有笔尖抵达后才显色。
- **对象不会画一半跳走**：可以声明有序 `object_regions`，先完成头发、人物或道具，再进入下一个对象。
- **文字按人类习惯书写**：多行从上到下，英文、数字和公式从左到右；一个书写组完成后才抬笔。
- **参考风格可扩展**：参考图只提供媒介、线条、配色、纹理和形状语言；场景内容与构图由 ImageGen 重新设计。
- **配音与画面共用时间轴**：Microsoft Edge TTS 的 WordBoundary 和真实音频长度驱动场景、字幕与最终时长。
- **结果可验证**：每场输出路径预览、阶段图、route JSON 和机器可读报告，而不只检查“是否成功编码”。

## 原理

```mermaid
flowchart LR
    A[中文口播与参考图] --> B[分镜与 style_profile]
    B --> C[Codex ImageGen 原创静帧]
    C --> D[背景、轮廓与彩色内容检测]
    D --> E[Zhang-Suen 中心线细化]
    E --> F[连通组件与深度优先遍历]
    F --> G[最近路径种子与像素级显色时间]
    G --> H[实体笔尖锚点跟随]
    H --> I[Edge TTS、字幕与 FFmpeg 合成]
    I --> J[MP4 与 QA 报告]
```

路径计算完全由确定性的 Python 渲染器完成：

1. 从静帧边缘估算背景，分别提取深色轮廓和非背景彩色内容。
2. 把画面映射到较小的规划网格，用 Zhang-Suen 算法把粗轮廓压缩成单格中心线。
3. 找到相连组件，并用包含回溯的深度优先遍历生成完整笔迹顺序。
4. 把每个像素分配给几何上最近的真实路径种子，得到像素级揭示时间。
5. 手部素材的 `tip_anchor` 始终落在当前路径点；画面和手共享同一条路径时钟。
6. QA 会拒绝远距离显色、超过 0.2 帧的时间滞后、网格方块、对象顺序错误和手未离场的末帧。

![从路径规划到无手完整定格的阶段图](assets/motion-stages.jpg)

## 技术栈

| 模块 | 用途 |
| --- | --- |
| Codex ImageGen | 生成原创场景静帧并适配抽象参考风格 |
| Python + Pillow | 图像载入、遮罩、手部合成、逐帧渲染 |
| NumPy | 背景距离、网格、中心线、路径与像素时间计算 |
| Zhang-Suen thinning + DFS | 中心线细化、连通组件与完整笔迹规划 |
| Microsoft Edge TTS | 中文配音、WordBoundary 时间戳与性别匹配选声 |
| FFmpeg / imageio-ffmpeg | 场景编码、音频合并与字幕烧录 |

## 安装

把仓库克隆到 Codex 的 skills 目录：

```bash
git clone https://github.com/sunxiayi/hand-drawn-follow-animation.git \
  "${CODEX_HOME:-$HOME/.codex}/skills/hand-drawn-follow-animation"
```

检查运行环境：

```bash
WHITEBOARD_SKILL_DIR="${CODEX_HOME:-$HOME/.codex}/skills/hand-drawn-follow-animation"
python3 "$WHITEBOARD_SKILL_DIR/scripts/check_env.py"
```

缺少依赖时，在项目目录创建本地环境：

```bash
python3 -m venv .whiteboard-venv
.whiteboard-venv/bin/python -m pip install Pillow numpy edge-tts imageio-ffmpeg
```

## 在 Codex 中使用

直接描述口播、画幅、主角性别和期望风格，例如：

```text
使用 $hand-drawn-follow-animation 把下面的中文口播制作成 16:9 手绘跟随动画。
参考附图的媒介、线条和配色，但重新设计人物、道具与构图。
主角是男生，配音性别与主角一致。
```

Codex 会先展示精简分镜，再生成场景素材、建立权威 TTS 时间轴、渲染动画并检查证据。

## 命令行流程

### 1. 创建项目骨架

```bash
python3 "$WHITEBOARD_SKILL_DIR/scripts/whiteboard_renderer.py" create-project \
  --input /absolute/path/narration.txt \
  --output /absolute/path/storyboard.json \
  --narrator-gender male \
  --style-reference /absolute/path/reference.png
```

没有参考图时删除 `--style-reference`。随后完善 `storyboard.json`，并由 Codex ImageGen 为每个场景生成批准后的静帧。

### 2. 合成权威 TTS 时间轴

```bash
python3 "$WHITEBOARD_SKILL_DIR/scripts/edge_tts_pipeline.py" synthesize \
  /absolute/path/storyboard.json
```

### 3. 渲染无声母版

```bash
python3 "$WHITEBOARD_SKILL_DIR/scripts/whiteboard_renderer.py" render \
  /absolute/path/storyboard.json \
  --output-dir /absolute/path/output
```

### 4. 合成配音与字幕

```bash
python3 "$WHITEBOARD_SKILL_DIR/scripts/edge_tts_pipeline.py" finish \
  /absolute/path/storyboard.json \
  --video /absolute/path/output/whiteboard-video.mp4 \
  --output /absolute/path/output/whiteboard-video-tts-subtitles.mp4
```

## 主要输出

- `whiteboard-video.mp4`：无声手绘母版。
- `whiteboard-video-tts-subtitles.mp4`：带中文配音与烧录字幕的成片。
- `audio/narration.m4a`：合并后的 TTS 音轨。
- `audio/narration.srt`：Edge WordBoundary 驱动的时间戳字幕。
- `evidence/*-path.jpg`：路径与字幕安全区预览。
- `evidence/*-stages.jpg`：绘制阶段证据。
- `evidence/*-route.json`：组件、分组与完整路径顺序。
- `render-report.json`、`final-report.json`：机器可读验收报告。

## 关键质量门

成片至少需要满足：

- `reveal_sync.mode == "nib-locked"`
- `max_seed_distance_px <= limit_px`
- `max_temporal_lag_frames <= 0.2`
- 字幕安全区没有画面内容或笔尖路径
- 头发、对象和书写组按声明顺序完整完成
- 每场结尾至少保留 0.8 秒无手完整定格
- 最终 MP4 的分辨率、帧率、音轨、字幕和 TTS 时长一致

完整字段与验收规则见 [项目 Schema](references/zh-CN/project-schema.md) 和 [渲染与质量验收](references/zh-CN/rendering-and-qa.md)。

## License

[MIT](LICENSE)
