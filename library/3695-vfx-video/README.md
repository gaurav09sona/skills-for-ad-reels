# vfx-video · 特效视频 & 网页动画生成

[![License: Apache 2.0](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB.svg)](https://www.python.org/)
[![Cursor Skill](https://img.shields.io/badge/Cursor-Agent_Skill-000000.svg)](https://docs.cursor.com/)

把一句话需求变成**特效视频 (MP4)** 或**网页展示动画 (HTML)**。

核心理念：**先用 Python 算，再做动画**；一切按 **After Effects 实现原理**（图层 / 关键帧 / 缓动 / 合成 / 特效栈 / 运动模糊）组织。自带纯 Python 合成引擎 **vfxkit**（`numpy + scipy + Pillow + ffmpeg`）。

> A pure-Python, After-Effects-style compositing engine + a Cursor Agent Skill for turning prompts into special-effects videos (MP4) and self-contained HTML canvas animations. Physics/math simulations are solved with SciPy first, then sampled and rendered frame by frame.

---

## ✨ 示例 Showcase

**逐字文字动画 · Kinetic Typography** — 仅 **8 行配方**：丰富背景 + 逐字弹入 + 粒子爆发 + 贴合文字的金属扫光 + 标语 + 电影调色。

![Kinetic typography demo](examples/gorden_title/preview.gif)

▶ 完整 1080p 成片：[`examples/gorden_title/out.mp4`](examples/gorden_title/out.mp4) · 源码：[`examples/gorden_title/render.py`](examples/gorden_title/render.py)

---

## 🚀 快速上手 Quick Start

### 1. 安装依赖

```bash
git clone https://github.com/GordenSun/Gorden-vfx-video.git
cd Gorden-vfx-video

# 一键安装（创建 venv + 装 numpy/scipy/Pillow + 检查 ffmpeg）
bash scripts/setup.sh

# 或手动安装
pip install -r requirements.txt
# ffmpeg 是系统依赖：  macOS: brew install ffmpeg   ·   Ubuntu: sudo apt install ffmpeg
```

### 2. 渲染一个示例

```bash
# 渲染 Gorden 文字动画 -> out.mp4
python3 scripts/render.py examples/gorden_title/render.py out.mp4

# 先出一张静帧亲眼看布局（快）
python3 scripts/render.py examples/gorden_title/render.py --still 2.6 --out preview.png
```

### 3. 写你自己的 30 秒视频

任意 `.py` 文件只要定义 `build() -> vk.Composition` 就能被渲染。配方优先，几行成片：

```python
import vfxkit as vk
from vfxkit import palettes, recipes as rx

W, H, FPS, DUR = 1920, 1080, 30, 8.0

def build() -> vk.Composition:
    pal = palettes.get("aurora")                       # 8 套配色任选
    comp = vk.Composition(W, H, fps=FPS, duration=DUR, bg=pal.bg_gradient(W, H))

    rx.rich_background(comp, "aurora")                  # 光斑 + 变色光束 + 闪烁粒子
    txt = rx.kinetic_text(comp, "Hello", palette="aurora", size=300)  # 逐字弹入
    rx.particle_burst(comp, t0=txt["settle"] - 0.05)   # 落定时粒子爆发
    rx.text_shine(comp, txt, t0=txt["settle"] + 0.15)  # 贴合文字的金属扫光
    rx.tagline(comp, "MADE WITH VFXKIT")               # 副标题
    rx.cinematic_grade(comp)                            # 电影调色：辉光+色差+暗角+颗粒
    return comp
```

```bash
python3 scripts/render.py myvideo.py out.mp4 --preset slow --crf 18
```

---

## 🧩 作为 Cursor Agent Skill 使用

本仓库本身就是一个 [Cursor Agent Skill](https://docs.cursor.com/)。把整个目录放到 Cursor 的 skills 目录即可被自动识别：

```bash
# 方式 A：克隆进 skills 目录
git clone https://github.com/GordenSun/Gorden-vfx-video.git ~/.cursor/skills/vfx-video

# 方式 B：放在项目里，建软链接让 Cursor 自动发现
git clone https://github.com/GordenSun/Gorden-vfx-video.git ./vfx-video
ln -s ../../vfx-video .cursor/skills/vfx-video
```

之后在 Cursor 里直接说「做一个 XXX 的特效视频」「把这张图做成带动画的视频」「做个双摆动画」，Agent 会读 `SKILL.md` 按阶段流程产出。入口文档见 [`SKILL.md`](SKILL.md)。

---

## 🎬 能做什么 Features

- **文字 / 形状动画**：逐字弹入、渐变描边、辉光、贴合文字的金属扫光 (light sweep)。
- **图片 → 特效视频**：Ken Burns 推拉、漏光、粒子、电影调色、2.5D 视差。
- **物理 / 数学模拟**：先用 `scipy` 解微分方程算轨迹，再逐帧采样绘制——双摆、N 体引力、Lorenz、抛体、振动弦、傅里叶。
- **网页展示动画**：自包含 HTML5 Canvas，DPR 自适应，可加交互滑块（实时 RK4 积分）。
- **AE 风格管线**：Layer / Keyframe / Easing（含 spring 弹簧物理）/ Composite / 特效栈 / 运动模糊。
- **抗锯齿**：ShapeLayer 默认 SSAA 超采样，斜线曲线无锯齿。
- **确定性渲染**：所有随机都吃固定 `seed`，可复现。

## 🛠 高层配方 Recipes（地板，不是天花板）

一行调用产出"高级感"，弱模型也能稳定出活：

| 类别 | 配方 |
|---|---|
| 背景 | `rich_background`（光斑/变色光束/闪烁粒子） |
| 文字 | `kinetic_text`、`text_shine`、`tagline` |
| 图片 | `ken_burns`、`light_sweep` |
| 物理 | `trail`（物理拖尾） |
| 转场 | `transition`（fade/flash/wipe/iris/pixel_dissolve/glitch） |
| 进阶 | `flip_in`（真透视 3D 翻转）、`equalizer`（音频律动条）、`particle_burst` |
| 调色 | `cinematic_grade`（辉光+色差+暗角+颗粒） |

> **配方没有的效果，掉到底层图元自定义即可**：`ShapeLayer(draw_fn)` 任意逐帧绘制、任意 `img→img` numpy 像素特效、`scipy` 自写物理、任意缓动函数。能力上限 = "凡是你能用代码算出每一帧像素的，就能做"。完整自定义见 [`references/extend.md`](references/extend.md)。

## ✅ 自动质检 Automated Checker

无需肉眼看图，静态 + 采样自动检测出画 / 空帧 / 低对比 / 文字重叠，并给可执行建议：

```bash
python3 scripts/check_comp.py myvideo.py
```

---

## 📁 项目结构 Layout

```
vfx-video/
├── SKILL.md                  # Cursor Skill 入口文档（阶段化工作流）
├── vfxkit/                   # 纯 Python 合成引擎
│   ├── recipes.py            #   高层配方（最常用）
│   ├── palettes.py           #   8 套命名调色板
│   ├── easing.py keyframe.py layer.py effects.py comp.py shapes.py physics.py
├── templates/                # 起手模板：comp / image / web / storyboard
├── scripts/                  # setup.sh · check_env.py · render.py · check_comp.py · selftest.py
├── references/               # 深入文档：recipes / extend / ae-principles / vfxkit-guide / physics / image / web / manim
└── examples/                 # 端到端可渲染范例（含成片与预览图）
```

详细 API、缓动表、特效表与排错见 [`references/vfxkit-guide.md`](references/vfxkit-guide.md)；场景速查见 [`references/recipes.md`](references/recipes.md)。

## 📦 依赖 Requirements

- Python ≥ 3.9
- `numpy` · `scipy` · `Pillow`（`pip install -r requirements.txt`）
- `ffmpeg`（系统依赖，编码 MP4 用）
- `manim`（**可选**，仅 LaTeX 矢量公式排版时需要）

## 🙏 致谢 Acknowledgements

参考实现：[ManimCommunity/manim](https://github.com/ManimCommunity/manim)（本 skill 中 Manim 为可选项，仅用于 LaTeX 矢量公式）。

## 📄 许可证 License

[Apache License 2.0](LICENSE) © 2026 GordenSun
