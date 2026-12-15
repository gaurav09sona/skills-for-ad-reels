# Manim 个人风格指南

[![License: Apache 2.0](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](./LICENSE)
[![Language](https://img.shields.io/badge/Language-%E4%B8%AD%E6%96%87%20%7C%20English-green.svg)](#)

**[中文](#manim-个人风格指南) | [English](./README.md)**

一个全面的指南和工具包，用于使用 **Manim Community (ManimCE)** 创建 3Blue1Brown 风格的数学解说动画。

本项目结合了**以叙事为先的规划**和**ManimCE 实现最佳实践**，提供了从概念到生产就绪动画的结构化工作流程。

非常适合教育工作者、内容创作者和任何制作数学解说视频的人使用。

## 🎯 项目介绍

**Manim 个人风格**旨在帮助你通过以下方式创建引人入胜的数学可视化：

- **优先规划**：在编写代码前草拟详细的场景构成
- **最佳实践**：遵循 Manim 社区和 3Blue1Brown 风格的验证模式
- **可复用模式**：模板、示例和常见场景的规则文档
- **模块化工作流**：三阶段方法（理解 → 规划 → 实现）

## ⚡ 快速安装

使用单个命令将此 skills 工具包添加到你的项目：

```bash
npx skills add Ermaotie/manim-personal-style
```

这将把所有模板、示例、规则和参考资料导入到你的工作区中，让你可以立即访问：
- 📋 场景规划模板
- 📚 完整的规则文档
- 💡 可工作的代码示例
- 🎨 视觉技巧指南

**前置要求：**
- Node.js 14+（用于 `npx`）
- Manim Community 已安装（用于动画渲染）

---

## 📋 工作流程

### 第0阶段：理解需求
在规划前，收集关键要求：
- **观众**和**范围**（这是给谁看的？核心概念是什么？）
- **长度**和**交付格式**（mp4/gif、分辨率/质量）
- **风格**和**视觉隐喻**（动画、颜色、重复出现的主题）
- **解说**和**数学深度**（目标知识水平是什么？）
- **资源**和**约束**（时间线、渲染限制、品牌颜色）

### 第1阶段：草拟 `scenes.md`（代码前必需）
使用提供的模板创建全面的场景计划：
- 将视频分解为清晰的**场景**，包括目的、视觉效果和解说
- 定义**调色板**和**视觉语言**
- 概述**过渡**和重复出现的主题
- 包含**技术说明**以供实现参考

**输出**：在你的工作目录中生成 `scenes.md`（使用 `templates/scenes-template.md` 作为指导）

### 第1.5阶段：草拟 `scene_with_position.md`（代码前必需）
验证空间布局和帧内构成：
- 列举每个场景中的**所有物件**、其**大小**和**位置**
- 执行**边界检查**（确保物件适配屏幕范围内）
- 检查**重叠**并解决冲突
- 如果相关，记录 z 轴顺序（3D 场景）

**关键优势**：使用 `scene #` 和 `object_id` 对物件进行精准操控
- 在 `scene_with_position.md` 中精确记录每个物件的位置
- 在代码中，通过 `object_id` 快速定位和调整物件
- 示例：`scene 2, object_id: axis_x, position: (0, -3.5, 0)`

**输出**：在你的工作目录中生成 `scene_with_position.md`（使用 `templates/scene-with-position-template.md`）

### 第2阶段：审查并锁定计划
- 请求用户批准或编辑计划
- 验证总时长、风格和交付格式是否符合要求
- 在编码前确认实现方法

### 第3阶段：使用 ManimCE 最佳实践实现
- 使用 `from manim import *` 将场景转换为 ManimCE 代码
- 每个场景或逻辑分组优先使用单个 Python 文件
- 使用提供的模板（`templates/basic_scene.py`、`templates/camera_scene.py` 等）
- 遵循 `rules/` 目录中的规则
- 保持代码模块化，使用可复用的物件和清晰的时序

---

## 📁 项目结构

```
manim-personal-style/
├── README.md                     # 英文版（含中文快速导航）
├── README_ZH.md                  # 中文完整版本
├── SKILL.md                      # 完整工作流程指南和系统提示
├── examples/                     # 工作中的 ManimCE 代码示例
│   ├── basic_animations.py       # 形状创建、变换、分组
│   ├── graph_plotting.py         # 坐标轴、函数、参数曲线
│   ├── math_visualization.py     # 导数、积分、级数
│   ├── 3d_visualization.py       # 3D 形状、摄像机、投影
│   ├── updater_patterns.py       # 带更新器的动态物件
│   ├── lorenz_attractor.py       # 复杂动画示例
│   └── attention/                # 专门的动画示例
│       ├── scenes.py
│       └── helpers.py
├── rules/                        # ManimCE 最佳实践参考
│   ├── scenes.md                 # 场景结构和生命周期
│   ├── mobjects.md               # 物件（形状、文本、分组）
│   ├── animations.md             # 核心动画类型
│   ├── positioning.md            # 布局和对齐
│   ├── grouping.md               # 物件分组和组织
│   ├── text.md                   # 文本物件和样式
│   ├── latex.md                  # LaTeX 渲染和数学公式
│   ├── text-animations.md        # 文本特定的动画
│   ├── shapes.md                 # 常见形状
│   ├── lines.md                  # 线条类型和绘制
│   ├── axes.md                   # 坐标轴和坐标系
│   ├── graphing.md               # 绘图和函数图像
│   ├── 3d.md                     # 3D 场景和变换
│   ├── camera.md                 # 摄像机移动和控制
│   ├── timing.md                 # 时长和节奏
│   ├── updaters.md               # 使用更新器进行动态更新
│   ├── styling.md                # 颜色和视觉外观
│   ├── colors.md                 # 调色板和配色方案
│   ├── animation-groups.md       # 并行和顺序动画
│   ├── creation-animations.md    # 物件创建效果
│   ├── transform-animations.md   # 变换效果
│   ├── config.md                 # 配置和设置
│   └── cli.md                    # 命令行渲染
├── references/                   # 叙事和构成指南
│   ├── narrative-patterns.md     # 故事结构（悬念→调查→解决 等）
│   ├── visual-techniques.md      # 可视化技巧
│   └── scene-examples.md         # 示例 scenes.md 片段
└── templates/                    # 新项目的启动模板
    ├── scenes-template.md        # scenes.md 模板
    ├── scene-with-position-template.md  # 布局规划模板
    ├── basic_scene.py            # 标准 Scene 模板
    ├── camera_scene.py           # MovingCameraScene 模板
    └── threed_scene.py           # ThreeDScene 模板
```

---

## 🚀 快速开始

### 1. 明确需求
问自己（或与用户确认）：
- 核心数学概念是什么？
- 目标观众是谁？
- 视频应该多长？
- 什么颜色和风格适合这个话题？

### 2. 使用 `scenes.md` 进行规划
复制 `templates/scenes-template.md` 并填写：
```markdown
# 场景计划：[标题]

## 概述
[2-3 句描述]

## 视觉语言
- 颜色：[主色、辅助色、强调色]
- 主题：[视觉模式]
- 风格：[极简、详细等]

## 场景列表
1. **开场** (时长：5s)
   - 目的：吸引观众注意
   - 视觉：[描述物件/动画]
   - 解说：[旁白说什么]

2. **逐步构建** (时长：15s)
   - 目的：介绍关键概念
   - [继续...]

[包含所有场景、过渡、调色板、数学内容和实现说明]
```

### 3. 使用 `scene_with_position.md` 进行布局规划
复制 `templates/scene-with-position-template.md` 并为每个场景的每个物件指定位置。

**记住使用 `scene #` 和 `object_id`：**
```markdown
## Scene 1: 开场

| object_id | 类型 | 位置 | 大小 | 备注 |
|-----------|------|------|------|------|
| title_text | Text | (0, 3, 0) | font_size=48 | 标题，居中顶部 |
| circle_main | Circle | (0, 0, 0) | radius=1.5 | 主圆形，蓝色 |
| bg_rect | Rectangle | (0, 0, -1) | 16x9 | 背景，白色 |

**边界检查**: ✓ 所有物件在范围内
**重叠检查**: ✓ 无意外重叠
```

在代码中参考这些 ID：
```python
# 在 scene_with_position.md 中记录的位置
OBJECTS = {
    'title_text': {'pos': [0, 3, 0], 'size': 48},
    'circle_main': {'pos': [0, 0, 0], 'radius': 1.5},
}

title = Text("欢迎", font_size=OBJECTS['title_text']['size'])
title.move_to(OBJECTS['title_text']['pos'])
```

### 4. 实现场景
从 `templates/basic_scene.py` 开始，参考 `examples/` 中的模式：

```python
from manim import *

class MyScene(Scene):
    def construct(self):
        # 创建物件
        circle = Circle(radius=1, color=BLUE)
        text = Text("你好，Manim！", font_size=48)
        
        # 动画
        self.play(Create(circle))
        self.play(Write(text))
        self.wait(2)
```

运行命令：
```bash
manim -pql my_file.py MyScene        # 快速预览
manim -pqh my_file.py MyScene        # 高质量
manim -i my_file.py MyScene          # 交互式（类似 jupyter）
```

---

## 📚 关键资源

### 学习路径

**初学者：**
1. 阅读 `references/narrative-patterns.md` 了解故事结构
2. 学习 `examples/basic_animations.py` 的基础技巧
3. 查看 `rules/scenes.md` 和 `rules/mobjects.md`
4. 使用模板创建你的第一个 `scenes.md`

**中级创作者：**
1. 探索 `examples/graph_plotting.py` 和 `examples/3d_visualization.py`
2. 深入学习 `rules/positioning.md`、`rules/timing.md`、`rules/updaters.md`
3. 学习 `references/visual-techniques.md` 的构成技巧
4. 尝试 `templates/camera_scene.py` 和 `templates/threed_scene.py`

**高级动画师：**
1. 掌握 `rules/camera.md` 和 `rules/3d.md` 的复杂场景
2. 学习 `examples/updater_patterns.py` 和 `examples/lorenz_attractor.py`
3. 参考 `examples/attention/` 的专门模式
4. 使用 `rules/cli.md` 和 `rules/config.md` 优化渲染

### 常见任务

| 任务 | 参考资源 |
|------|---------|
| 创建基础形状 | `examples/basic_animations.py`, `rules/shapes.md` |
| 绘制图表和坐标轴 | `examples/graph_plotting.py`, `rules/axes.md`, `rules/graphing.md` |
| 编写 LaTeX 数学公式 | `rules/latex.md`, `rules/text.md` |
| 动画化文本 | `rules/text-animations.md` |
| 移动摄像机 | `rules/camera.md`, `templates/camera_scene.py` |
| 构建 3D 场景 | `rules/3d.md`, `examples/3d_visualization.py`, `templates/threed_scene.py` |
| 使用动态物件 | `rules/updaters.md`, `examples/updater_patterns.py` |
| 选择颜色 | `rules/colors.md`, `rules/styling.md` |
| 设置动画时序 | `rules/timing.md`, `rules/animation-groups.md` |

---

## 🎨 实战示例工作流

### 示例 1：解释数学导数
1. **第0阶段**：收集需求 - 高中学生、2分钟视频、带动画图表
2. **第1阶段**：创建 `scenes.md`：开场 → 切线概念 → 导数定义 → 实例
3. **第1.5阶段**：使用 `scene_with_position.md` 规划坐标轴、函数曲线、切线、标签的位置
   - 例如：`scene 2, object_id: tangent_line, position: (0, 0, 0)`
4. **第2阶段**：获得场景大纲的批准
5. **第3阶段**：使用 `templates/basic_scene.py` + `examples/graph_plotting.py` 模式实现

### 示例 2：三维复数可视化
1. **第0阶段**：数学爱好者、3分钟深度视频、色彩丰富详细
2. **第1阶段**：创建 `scenes.md`：介绍 → 2D 复平面 → 扩展到 3D → 3D 中的乘法
3. **第1.5阶段**：规划 3D 坐标和摄像机位置，使用 `scene_with_position.md`
4. **第2阶段**：批准叙事流程
5. **第3阶段**：使用 `templates/threed_scene.py` + `examples/3d_visualization.py` 实现

---

## 🔧 配置

所有 Manim Community 配置都在项目根目录的 `manim.cfg` 中：

```ini
[CLI]
quality = high_quality_1080p
preview = True
show_in_file_browser = False

[resolution_default]
pixel_height = 1080
pixel_width = 1920
frame_rate = 60
```

详见 `rules/config.md` 中的所有可用选项。

---

## 📖 Manim Community 资源

- **官方文档**：https://docs.manim.community/
- **安装指南**：https://docs.manim.community/en/stable/installation.html
- **示例库**：https://docs.manim.community/en/stable/examples.html
- **Discord 社区**：https://discord.gg/manimgl

---

## 💡 最佳实践总结

✅ **应该做：**
- 在编码前使用 `scenes.md` 进行规划
- 使用 `scene_with_position.md` 验证布局
- 每个场景或逻辑分组使用单个文件
- 保持动画时长在 6 秒以下每个场景（除非构建复杂性）
- 复用和变换物件而不是替换它们
- 对颜色、字体和时序使用常量
- 先用低质量测试渲染 (`-ql`)，然后提高质量
- **当物件重叠或超出视频边界时**，在 `scene_with_position.md` 中使用 **`scene #`** 和 **`object_id`** 进行精准定位
  - 例如：在 `scene_with_position.md` 中记录 `scene 2, object_id: axis_x, position: (0, -3.5, 0)`
  - 在代码中调整：`axis_x.move_to([0, -3.5, 0])` 或参考映射字典

❌ **不应该做：**
- 不规划直接编写代码
- 跳过布局验证
- 使用硬编码的魔法数字
- 在单个文件中创建 10+ 个场景
- 同时动画化太多物件而不分组
- 忘记在计划中包含解说说明
- 在最终版本前渲染最高质量的所有内容
- 留下重叠或超出边界的物件而不在 `scene_with_position.md` 中记录修复

---

## 📝 贡献

这个工具包设计为可持续发展。当你创建新示例或发现有用的模式时：
1. 将示例添加到 `examples/`
2. 在 `rules/` 中记录规则
3. 更新本 README 中的参考

---

## 📄 许可证

**Manim 个人风格指南**采用 **Apache License 2.0** 许可证。

- 📜 完整许可证文本：[LICENSE](./LICENSE)
- ✅ 你可以自由使用、修改和分发本项目
- ✅ 允许商业使用
- ⚠️ 你必须包含许可证副本并声明所做的重大修改
- 🔗 了解更多 Apache 2.0 信息：https://www.apache.org/licenses/LICENSE-2.0

**注意：** Manim Community 本身采用 MIT 许可证。详见 https://github.com/ManimCommunity/manim。

---

## 🙋 常见问题

**Q: 每次都需要使用三阶段工作流吗？**
A: 对于复杂视频，是的。对于简单场景，最小的 `scenes.md` 就足够了—但仍要从规划开始。

**Q: 能否与 ManimGL 而不是 ManimCE 一起使用？**
A: 本工具包专注于 ManimCE。ManimGL 有不同的 API 和约定；你需要进行调整。

**Q: 渲染视频需要多长时间？**
A: 取决于复杂性和质量。1 分钟的高质量视频可能需要 10-30 分钟。开发时使用 `-ql`（低质量），最终输出时使用 `-qh`（高质量）。

**Q: 能否导出为 GIF？**
A: 可以！使用 `manim -pql -s -f gif my_file.py MyScene` 渲染静态帧，或创建单个帧并使用 ImageMagick。

**Q: 在哪里可以获得 Manim 帮助？**
A: 查看官方文档、在 Manim Discord 上提问，或查看本工具包中的 `examples/` 和 `rules/`。

---

**祝你动画制作愉快！ 🎬**
