# Manim（可选引擎）—— 仅在需要 LaTeX 矢量公式时用

**默认不需要 Manim。** vfxkit 已能做文字/形状动画、图片特效、物理模拟。只有当产物的核心是**高质量数学公式排版 / 矢量几何精确变形**（如逐步推导一个 LaTeX 方程、圆变方的平滑 morph），Manim 才有明显优势。

## 安装（按需）

```bash
bash <skill>/scripts/setup.sh --with-manim     # 额外装 manim
# 公式高质量排版还需 LaTeX：mac 用 brew install --cask basictex（体积小）
```
没有 LaTeX 时，Manim 里用 `Text(...)` + Unicode 代替 `MathTex`/`Tex`（否则 `latex failed`）。

## 与本 skill 的关系

- 物理"先算后画"在 Manim 里同样适用：用 `vk.physics.*` 解出 `Interp`，再用 `ValueTracker` + `add_updater` 或预采样的 `VMobject` 驱动 mobject。
- 工作流（需求→分镜→静帧自检→渲染）完全一致；只是把"`ShapeLayer.draw_fn`"换成"Manim Scene + updater"。
- 如果只是想要漂亮的特效成片，**别用 Manim**，用 vfxkit 更快更可控。

## 最小物理示例（Manim + scipy 轨迹）

```python
import sys, os
sys.path.insert(0, os.environ.get("VFXKIT_HOME", "<skill>"))
import numpy as np
from manim import *
import vfxkit as vk

class DoublePendulum(Scene):
    def construct(self):
        traj, meta = vk.physics.double_pendulum(duration=10, fps=60, solve_fps=240)
        l1, l2 = meta["l1"], meta["l2"]
        pivot = UP*2
        t = ValueTracker(0)
        def pts():
            th1,_,th2,_ = traj(t.get_value())
            p1 = pivot + np.array([l1*np.sin(th1), -l1*np.cos(th1), 0])
            p2 = p1   + np.array([l2*np.sin(th2), -l2*np.cos(th2), 0])
            return p1, p2
        rod = always_redraw(lambda: VGroup(
            Line(pivot, pts()[0]), Line(pts()[0], pts()[1])))
        b1 = always_redraw(lambda: Dot(pts()[0], color=YELLOW, radius=0.12))
        b2 = always_redraw(lambda: Dot(pts()[1], color=ORANGE, radius=0.14))
        self.add(rod, b1, b2)
        self.play(t.animate.set_value(10), run_time=10, rate_func=linear)
```

渲染：`bash <skill>/scripts/setup.sh --with-manim` 后用 `manim -qm scene.py DoublePendulum`。

## 参考

实现原理与更多 API：[ManimCommunity/manim](https://github.com/ManimCommunity/manim)。若已安装 `math-explainer` skill，其文档也可参考（但本 skill 的物理/特效能力不依赖它）。
