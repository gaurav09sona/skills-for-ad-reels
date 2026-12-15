# 超越配方：自定义一切（配方是地板，不是天花板）

**重要观念：`recipes` 只是"打包好的常见做法"，不是能力上限。** 任何配方都能和底层图元自由混用，也能被完全绕过。这个引擎的能力上限是——**"凡是你能用代码算出每一帧像素的，都能做"**。下面是四个"无限自由"的逃生通道。

## 1. 自定义逐帧绘制：`ShapeLayer(draw_fn)` 能画任何东西

`draw_fn(t, cv)` 每帧调用，`t` 是当前时间，`cv` 是画布。里面就是普通 Python——用任意数学/逻辑算出该画什么。配方里所有"高级"效果（光束、粒子、拖尾、扫光）本质都是它。

```python
def draw(t, cv):                      # 例：音频均衡器条 + 李萨如曲线，纯过程生成
    n = 40; W, H = cv.width, cv.height
    for i in range(n):
        amp = (np.sin(t*3 + i*0.5)*0.5 + 0.5)
        bh = 40 + amp*360
        cv.rect(i*W/n+4, H/2-bh/2, (i+1)*W/n-4, H/2+bh/2, (0.3+0.7*amp, 0.4, 1-0.5*amp, 0.95), radius=6)
comp.add(vk.ShapeLayer(draw, ss=3).fx(vk.fx.glow(0.4, 16, 0.9)))
```

能画的：任意形状/曲线/文字、L 系统分形、星空、流场、波形、网络连线、手写路径、逐帧形变（morph）、粒子系统、烟花、雨雪、地图、图表、进度环……只要写得出公式或循环。

## 2. 自定义像素特效：任何 `img -> img` 的 numpy 函数

特效就是一个吃 `(H,W,4)` float RGBA、吐同形状数组的函数。内置的 `glow/vignette/...` 都是这样。你可以写任意滤镜：

```python
def scanlines(img):                   # 自定义：扫描线 + 行明暗
    h = img.shape[0]
    rows = (np.sin(np.arange(h)*0.6)*0.5 + 0.5)
    out = img.copy(); out[..., :3] *= (0.75 + 0.25*rows)[:, None, None]
    return out

def kaleidoscope(img):                # 自定义：镜像万花筒
    h, w = img.shape[:2]; out = img.copy()
    out[:, w//2:] = img[:, w//2:0:-1][:, :w-w//2]
    return out

comp.fx(scanlines)                    # 整片用 / layer.fx(...) 单层用
```

能做的：色彩分级、置换/扭曲、辉光/泛光、像素化、半色调、RGB 故障、镜像、卷积锐化/边缘、热浪、色差、暗角、颗粒……凡是数组运算都行（`numpy`/`scipy.ndimage` 任你用）。
> 注意：特效函数本身**不接收 `t`**（按帧滤镜）。要随时间变化的几何，放进 `draw_fn(t, cv)`；要随时间变化的**像素滤镜**，把内容画进 `ShapeLayer` 并在 `draw_fn` 里直接算（那里有 `t`）。

## 3. 自定义物理 / 数学：自己写方程

`vk.physics` 内置了双摆/N 体/Lorenz/抛体/弦，但你完全可以自己写——`scipy.integrate.solve_ivp` 解任意 ODE，或任意闭式公式，返回一个"按时间采样"的函数：

```python
from scipy.integrate import solve_ivp
import numpy as np
def my_system(duration, fps):
    def deriv(t, y):                  # 写你自己的运动方程
        x, v = y
        return [v, -9.8*np.sin(x) - 0.1*v]   # 例：带阻尼的单摆
    tg = np.linspace(0, duration, int(duration*fps)+1)
    sol = solve_ivp(deriv, (0, duration), [2.5, 0], t_eval=tg, rtol=1e-9)
    return vk.physics.Interp(sol.t, sol.y.T)   # 复用内置的插值采样器
```

非微分方程的数学动画（傅里叶逼近、分形生长、参数曲线、概率模拟）同理：用 numpy 算出"某时刻该显示的点集"，在 `draw_fn` 里画。

## 4. 自定义缓动 / 关键帧曲线

`Track.key(t, v, easing)` 的 `easing` 可以是任何 `float->float` 的函数：

```python
import math
def wobble(p):                        # 自定义缓动：到位后抖几下
    return 1 - math.exp(-6*p)*math.cos(10*p)
layer.position.key(0, [0,540]).key(1.5, [960,540], wobble)
layer.scale.key(0, 0.5).key(1, 1.0, vk.spring(0.3, 12))   # 或用物理弹簧
```

## 组合 = 发明新效果

所有"招牌"效果都是简单件的组合，你也能：
- `mask-text` 思路：用 `alpha_mask(任意形状mask)` 把效果限制在任意区域（不只文字）——做扫描线、局部高光、形状揭示。
- 两层不同 `blend` 的 `ShapeLayer` 叠加（`screen`/`add`/`multiply`）= 复杂光效。
- `draw_fn` 里读上一帧无法做（无状态），但可以让画面"生长"：每帧用 `t` 决定画到第几步（如曲线从头画到当前）。
- 伪 3D：用 `rotation` + 非等比 `scale` + 透视投影公式在 `draw_fn` 里手算，可做翻牌/立方体/视差。

## 诚实的边界（引擎本身的性质，不是配方的限制）

| 边界 | 说明 | 绕过办法 |
|---|---|---|
| **2D 栅格合成** | 没有真 3D（真实网格/相机/光照/遮挡）。 | 用透视公式做"伪 3D / 2.5D"；真 3D 需另接 3D 引擎（Blender/three.js）再当图片/序列帧导入。 |
| **CPU 渲染** | 复杂/长视频慢（每帧 numpy）。 | 草稿降分辨率/`ss`；网页路径可用 WebGL 着色器跑 GPU 实时。 |
| **无音轨** | 输出是纯视频 MP4。 | 渲染后用 `ffmpeg` 合并 BGM/配音：`ffmpeg -i out.mp4 -i bgm.mp3 -c:v copy -shortest final.mp4`。 |
| **矢量公式排版** | 不如 LaTeX 锐利。 | 需要高质量数学公式时用可选的 Manim（见 `manim-optional.md`）。 |
| **实时交互** | MP4 不可交互。 | 要交互/拖参数用网页路径（`web-animation.md`）。 |

**结论：在"2D 逐帧合成"这个范式内，没有功能白名单——配方覆盖常见场景让弱模型稳，底层图元 + 自定义特效/物理/缓动让任何想法都能落地。** 上面每个小节的代码片段都可直接拼成一个零配方、纯自定义的项目。
