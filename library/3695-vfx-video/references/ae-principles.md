# AE 实现原理 → vfxkit 对照

特效视频的"做法"几乎都来自 After Effects 的几个核心抽象。vfxkit 就是这些抽象的最小实现。把需求翻译成这些概念，再翻译成 vfxkit 代码，就不会乱。

| AE 概念 | 是什么 | vfxkit 对应 |
|---|---|---|
| **Composition 合成** | 画幅/帧率/时长/背景 + 一摞图层 | `vk.Composition(w,h,fps,duration,bg)` |
| **Layer 图层** | 一个素材 + 变换 + 特效栈 + 混合模式 | `vk.Layer / ImageLayer / TextLayer / ShapeLayer` |
| **Transform 变换** | 锚点/位置/缩放/旋转/不透明度 | `layer.anchor` + `layer.position/scale/rotation/opacity`（都是 `Track`） |
| **Keyframe 关键帧** | 某属性在某时刻的值 | `track.key(t, value, easing)` |
| **Interpolation 插值/缓动** | 关键帧之间怎么过渡（线性/缓入缓出/弹性） | `easing.py` 的曲线名，或 `vk.spring(zeta, omega)` |
| **Effects 特效** | 作用在图层像素上的滤镜栈（模糊/辉光/调色…） | `layer.fx(...)`，函数来自 `vk.fx` |
| **Adjustment / 整体调色** | 作用在整个合成上的特效 | `comp.fx(...)` |
| **Blend mode 混合模式** | 图层怎么叠到下层（正常/相加/滤色/正片叠底） | `Layer(..., blend="screen")` |
| **Motion blur 运动模糊** | 快门期间的多重采样累加 | `render_video(motion_blur=8, shutter=0.5)` |
| **Mask / Track matte** | 用形状/亮度限制可见区域 | 用 `ShapeLayer` 画 alpha + `blend`，或自定义 effect |
| **Parenting / Null** | 让多个图层跟随一个变换 | 共享同一个 `Track` 实例，或在 `draw_fn` 里统一算 |
| **Expressions 表达式** | 用代码驱动属性（如 wiggle、跟随时间） | 直接在 `ShapeLayer.draw_fn(t, cv)` 或自定义 effect 里写 Python |

## 关键心智模型

1. **图层从下往上合成。** `comp.add()` 的顺序就是 z 序，先加的在底。
2. **属性即时间的函数。** 任何会动的量都是 `Track`：`opacity.key(0,0).key(0.8,1,"ease_out_cubic")`。没动的就给常量 `track.const(v)` 或构造时传值。
3. **锚点决定旋转/缩放中心。** `anchor=(0.5,0.5)` 是中心；`position` 指的是"把锚点放到画面的哪个像素"。
4. **特效是纯函数 `img→img`。** 顺序有意义（先 `glow` 再 `vignette` ≠ 反过来），和 AE 的特效栈一样自上而下执行。
5. **"表达式"就是普通 Python。** 需要 wiggle/正弦摆动/跟随物理量？在 `ShapeLayer` 的 `draw_fn` 或一个自定义 effect 闭包里写公式，读 `t`。

## 把 AE 工作流落到 vfxkit

AE 里你会：建合成 → 拖素材成图层 → 打关键帧 → 加特效 → 调混合 → 加运动模糊 → 渲染。vfxkit 一一对应：

```python
comp = vk.Composition(1920, 1080, fps=30, duration=5, bg=(0.03,0.03,0.06,1))

logo = vk.ImageLayer("logo.png", anchor=(0.5,0.5))
logo.position.const([960, 540])
logo.scale.key(0, 0.6).key(0.9, 1.0, vk.spring(0.4, 9))   # 弹性入场
logo.opacity.key(0, 0).key(0.5, 1, "ease_out_cubic")
logo.rotation.key(0, -8).key(0.9, 0, "ease_out_back")
logo.fx(vk.fx.glow(0.6, 20, 0.8), vk.fx.drop_shadow(0, 12, 16, 0.5))
comp.add(logo)

comp.fx(vk.fx.vignette(0.5, 0.4), vk.fx.grain(0.02, seed=1))   # 整体调色
comp.render_video("out.mp4", motion_blur=8)                    # 运动模糊定稿
```

## 自定义"表达式"特效（进阶）

需要某个 AE 内置没有的特效时，写一个 `img → img` 闭包即可：

```python
import numpy as np
def wiggle_opacity(amp=0.1, freq=3.0):
    def fx(img):          # 注意：effect 不接收 t，需要时间就用 ShapeLayer
        return img
    return fx
```

特效本身不接收时间；**需要随时间变化的几何/位置，应该放在 `ShapeLayer.draw_fn(t, cv)` 里**（那里能拿到 `t`），特效栈只做"看起来怎样"（模糊/辉光/调色/扭曲）。这条分工是保持代码清晰的关键。
