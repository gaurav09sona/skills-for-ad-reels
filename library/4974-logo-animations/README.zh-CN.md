<div align="center">

<img src="logo.png" alt="LogoAnimations" width="140"/>

# LogoAnimations

**31 种确定性 Logo 动画 → GIF + MP4。**
纯 Python + FFmpeg，完全离线，每次渲染逐帧一致。

[English](README.md) | 简体中文

![License](https://img.shields.io/badge/license-MIT-green)
![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![FFmpeg](https://img.shields.io/badge/ffmpeg-required-orange)
![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen)

</div>

## 特点

- **确定性**——固定随机种子，相同输入与参数永远得到逐像素一致的动画。适合 CI、资产再生成与智能体工作流。
- **离线本地**——无云端、无账号、不上传，Logo 不离开你的电脑。
- **智能体友好**——以 [Skill](#配合-ai-智能体使用) 形式接入 Claude Code、Codex 与 Cursor：描述你要的动效，直接拿到经过校验的 GIF/MP4。
- **即拿即用**——GIF 保留透明区域；MP4 自动采用 Logo 自身的背景色，播放时无缝融合。

## LogoAI 参考预设

项目覆盖 [LogoAI 动态 Logo 页面](https://www.logoai.com/design/animated-logo)
目前展示的 16 个预设名称。10 个基础预设对齐动作方向与节奏；6 个标为 AI
的效果由 Pillow/NumPy 在本地确定性近似，无 API Key、无上传、无生成费用。

| LogoAI 名称 | 本地效果 | 实现方式 |
|---|---|---|
| Fade In / Zoom-Pop / Slide Up | `fade-in` / `pop-in` / `slide-in` | 本地动效 |
| Rotate In / Bounce / Wipe | `rotate-in` / `bounce` / `wipe-reveal` | 本地动效 |
| Pulse / Swing In / Blur In / Roll In | `pulse` / `swing-in` / `blur-in` / `roll-in` | 本地动效 |
| Liquid Morph / 3D Extrude / Glitch In | `liquid-morph` / `extrude-3d` / `glitch-in` | 本地近似 |
| Shatter In / Holographic Foil / 3D Flip | `shatter-in` / `holographic-foil` / `flip-3d` | 本地近似 |

LogoAI 仅作为预设命名和动作方向的参考；本开源项目不包含 LogoAI 的代码、
模型或素材，与 LogoAI 无从属关系。

## 效果预览

### 赛博电影特效包

| | | |
|---|---|---|
| ![energy-scan](skills/logo-animations/assets/previews/energy-scan.gif) | ![particle-assemble](skills/logo-animations/assets/previews/particle-assemble.gif) | ![electric-arc](skills/logo-animations/assets/previews/electric-arc.gif) |
| *energy-scan · 能量扫描* | *particle-assemble · 粒子聚合* | *electric-arc · 电弧环绕* |
| ![portal-reveal](skills/logo-animations/assets/previews/portal-reveal.gif) | ![laser-slice](skills/logo-animations/assets/previews/laser-slice.gif) | ![digital-dissolve](skills/logo-animations/assets/previews/digital-dissolve.gif) |
| *portal-reveal · 传送门显现* | *laser-slice · 激光切片* | *digital-dissolve · 数字溶解* |

### 入场类 —— 播放一次后定格

| | | |
|---|---|---|
| ![fade-in](skills/logo-animations/assets/previews/fade-in.gif) | ![zoom-in](skills/logo-animations/assets/previews/zoom-in.gif) | ![pop-in](skills/logo-animations/assets/previews/pop-in.gif) |
| *fade-in · 淡入* | *zoom-in · 缩放进入* | *pop-in · 弹性弹出* |
| ![blur-in](skills/logo-animations/assets/previews/blur-in.gif) | ![slide-in](skills/logo-animations/assets/previews/slide-in.gif) | ![wipe-reveal](skills/logo-animations/assets/previews/wipe-reveal.gif) |
| *blur-in · 模糊聚焦* | *slide-in · 弹性滑入* | *wipe-reveal · 光边擦除* |
| ![glitch-in](skills/logo-animations/assets/previews/glitch-in.gif) | ![shatter-in](skills/logo-animations/assets/previews/shatter-in.gif) | ![liquid-morph](skills/logo-animations/assets/previews/liquid-morph.gif) |
| *glitch-in · 故障闪入* | *shatter-in · 碎片聚合* | *liquid-morph · 液体融合* |
| ![rotate-in](skills/logo-animations/assets/previews/rotate-in.gif) | ![swing-in](skills/logo-animations/assets/previews/swing-in.gif) | ![roll-in](skills/logo-animations/assets/previews/roll-in.gif) |
| *rotate-in · 旋转进入* | *swing-in · 摆动进入* | *roll-in · 滚动进入* |
| ![extrude-3d](skills/logo-animations/assets/previews/extrude-3d.gif) | | |
| *extrude-3d · 3D 挤出* | | |

### 循环类 —— 无缝循环

| | | |
|---|---|---|
| ![neon-glow](skills/logo-animations/assets/previews/neon-glow.gif) | ![shimmer](skills/logo-animations/assets/previews/shimmer.gif) | ![pulse](skills/logo-animations/assets/previews/pulse.gif) |
| *neon-glow · 霓虹呼吸* | *shimmer · 光泽扫过* | *pulse · 脉冲* |
| ![shake](skills/logo-animations/assets/previews/shake.gif) | ![float](skills/logo-animations/assets/previews/float.gif) | ![spin](skills/logo-animations/assets/previews/spin.gif) |
| *shake · 抖动* | *float · 悬浮* | *spin · 旋转* |
| ![swing](skills/logo-animations/assets/previews/swing.gif) | ![orbit](skills/logo-animations/assets/previews/orbit.gif) | ![ripple](skills/logo-animations/assets/previews/ripple.gif) |
| *swing · 摇摆* | *orbit · 环绕光轨* | *ripple · 涟漪扩散* |
| ![holographic-foil](skills/logo-animations/assets/previews/holographic-foil.gif) | | |
| *holographic-foil · 全息箔* | | |

### 双模式 —— 默认入场，`--loop` 进入循环

| | |
|---|---|
| ![bounce](skills/logo-animations/assets/previews/bounce.gif) | ![flip-3d](skills/logo-animations/assets/previews/flip-3d.gif) |
| *bounce · 弹跳* | *flip-3d · 3D 翻转* |

## 快速开始

环境要求：**Python ≥ 3.10**（含 Pillow 与 NumPy）以及 **FFmpeg**（含 FFprobe）。

```bash
# 依赖检查
python3 -m pip install -r requirements.txt
python3 -c "import PIL, numpy; print('依赖正常')"
ffmpeg -version

# 渲染第一个动画
git clone https://github.com/<owner>/LogoAnimations && cd LogoAnimations
python3 skills/logo-animations/scripts/logo_animate.py \
  examples/logo.png /tmp/demo --effect neon-glow
# → /tmp/demo.gif 与 /tmp/demo.mp4
```

## 命令行参数

```
logo_animate.py <source> <output_base> [flags]
```

| 参数 | 默认值 | 说明 |
|---|---|---|
| `source` | 必填 | 方形 PNG / JPG / JPEG / WEBP（非方形会被拒绝，绝不静默拉伸） |
| `output_base` | 必填 | **不含扩展名**的输出基础路径；写入 `<base>.gif` 与 `<base>.mp4` |
| `--effect` | 必填 | 31 种效果之一 |
| `--size` | `720` | 输出边长，正偶数（yuv420p 要求） |
| `--fps` | `30` | 帧率 |
| `--seconds` | `3.0` | 时长；入场类动画在前约 73% 时间播放，其余定格 |
| `--background` | `auto` | MP4 背景：`auto` / `black` / `white` / `#RRGGBB` |
| `--loop` | 关 | 双模式效果按可循环时序渲染 |
| `--gif-only` | 关 | 跳过 MP4 |
| `--force` | 关 | 覆盖已有 GIF/MP4 输出 |
| `--list-effects` | — | 列出全部效果与类别 |

每次执行都会用 FFprobe（编码、尺寸、帧数、时长）加完整解码自检，全部通过才以退出码 0 结束。

## 配合 AI 智能体使用

本仓库按标准 Skill 包结构组织：

**Claude Code**

```bash
# 方式一：作为个人技能安装
npx skills add <owner>/LogoAnimations
# 方式二：手动复制
cp -r skills/logo-animations ~/.claude/skills/
```

然后直接说："用 logo-animations 给这个 logo 加一个霓虹呼吸动画"。

**Codex**——在仓库内打开工作区即可：`AGENTS.md` 自动生效，`skills/logo-animations/agents/openai.yaml` 注册技能卡片。

**Cursor**——`AGENTS.md` 自动读取；当你提出 Logo 动画需求时，`.cursor/rules/logo-animations.mdc` 会自动激活。

## 项目结构

```
LogoAnimations/
├── README.md / README.zh-CN.md     # 本文件（英文 / 中文）
├── AGENTS.md                       # Codex / Cursor 入口
├── SKILL.md                        # 指向 skills/ 的兼容指针
├── requirements.txt                # Python 运行依赖
├── .github/workflows/ci.yml        # Python + FFmpeg 契约测试
├── docs/architecture.md            # 渲染器与效果契约
├── .cursor/rules/logo-animations.mdc
├── logo.png                        # 项目 Logo
├── examples/logo.png               # 快速上手示例输入
└── skills/logo-animations/
    ├── SKILL.md                    # 主技能文件
    ├── agents/openai.yaml          # Codex 技能卡片
    ├── scripts/
    │   ├── logo_animate.py         # 统一 CLI 入口
    │   ├── core.py                 # 共享管线（缓动、编码、校验）
    │   ├── effects/                # 31 个独立效果模块
    │   └── generate_previews.py    # 重新生成预览 GIF
    ├── references/effects.md       # 效果目录参考
    ├── tests/                      # 契约测试（unittest）
    └── assets/previews/            # 预览 GIF
```

## 参与贡献

欢迎新增效果！一个效果就是 `skills/logo-animations/scripts/effects/` 下的一个模块：继承 `core.Effect`（设置 `name`、`name_zh`、`category`），实现 `render(staged, t, ...)`，用 `@register` 注册即可。契约测试（在 `skills/logo-animations/` 下运行 `python3 -m unittest discover tests`）会把关：入场类必须末帧定格、循环类必须无缝、输出必须通过 FFprobe 校验。提交 PR 时请附上用 `examples/logo.png` 渲染的预览 GIF。

组件边界和效果契约见 [docs/architecture.md](docs/architecture.md)。

## 许可证

[MIT](LICENSE) © 2026 Josh.Lu
