# 配方速查（场景 → 几行代码）

**这是产出"高级感"最可靠的路径，尤其适合不想手调的情况。** 不要从零拼基础图元；先用 `vfxkit.recipes` 高层函数，再按需微调。每个配方都已内置打磨好的关键帧、缓动、辉光、调色与可读性。

通用骨架（所有场景都这么起手）：

```python
import os, sys
sys.path.insert(0, os.environ.get("VFXKIT_HOME", os.path.join(os.path.dirname(__file__), "vfx-video")))
import vfxkit as vk
from vfxkit import recipes as rx, palettes

def build():
    pal = palettes.get("aurora")                    # 选调色板，见下表
    comp = vk.Composition(1920, 1080, fps=30, duration=8, bg=pal.bg_gradient(1920, 1080))
    # ... 往里加配方 ...
    rx.cinematic_grade(comp)                         # 永远最后调用
    return comp
```

渲染与自检（**务必先自检，再渲染**）：

```bash
python <skill>/scripts/check_comp.py my.py            # 自动查：出画/空帧/低对比/重叠
python <skill>/scripts/render.py  my.py --still 2.6 --out p.png   # 关键帧看一眼
python <skill>/scripts/render.py  my.py out.mp4                    # 完整渲染
```

## 调色板（`palettes.get(name)`）

`aurora`（金→品红→青）· `cyber`（青→蓝→品红）· `sunset`（橙→红→紫）· `gold`（金）· `ice`（冰蓝）· `neon`（荧光）· `magma`（炽红）· `mono`（白银）。**换主题只需改这一个字符串。**

---

## 场景 1：文字开场 / Logo 标题（如 "Gorden"）

```python
rx.rich_background(comp, "aurora")                          # 丰富动态背景
txt = rx.kinetic_text(comp, "Gorden", palette="aurora", size=300)   # 逐字弹入+渐变+辉光
rx.particle_burst(comp, t0=txt["settle"] - 0.05)           # 落定瞬间火花
rx.text_shine(comp, txt, t0=txt["settle"] + 0.15)          # 贴文字的金属扫光
rx.tagline(comp, "C R E A T I V E   ·   D E V E L O P E R") # 副标题
```
完整范例：`examples/gorden_title/render.py`。换字/换色：改 `WORD`、`palette`。中文标题加 `cjk=True`。

## 场景 2：把一张图做成特效视频

```python
rx.ken_burns(comp, "/path/photo.jpg")                       # 推拉+平移（自动留 overscan）
rx.light_sweep(comp, t0=1.5)                                # 柔和漏光扫过
rx.kinetic_text(comp, "标题", palette="gold", size=160, y=comp.height*0.8, cjk=True, halo=False)
rx.cinematic_grade(comp, vignette=(0.55, 0.35))
```
深度视差等进阶见 `image-effects.md`。

## 场景 3：物理 / 数学模拟（先算后画）

```python
traj, meta = vk.physics.double_pendulum(duration=12, fps=30, solve_fps=240)
l1, l2 = meta["l1"], meta["l2"]
scale, pivot = 0.40*comp.height/meta["reach"], (comp.width/2, comp.height*0.4)
def pos2(t):   # 采样轨迹 -> 下端球的像素坐标
    th1,_,th2,_ = traj(t)
    x = pivot[0] + (l1*np.sin(th1) + l2*np.sin(th2))*scale
    y = pivot[1] + (l1*np.cos(th1) + l2*np.cos(th2))*scale
    return (x, y)
rx.trail(comp, pos2, color=(0.4,0.8,1.0), seconds=2.6)      # 渐隐发光拖尾（内置抗锯齿 ss=3）
# 再用一个 ShapeLayer 画杆和球（见 physics-cookbook.md）
rx.cinematic_grade(comp, chroma=0)
```
更多系统（N 体/Lorenz/抛体/弦）见 `physics-cookbook.md`。

## 场景 4：数据 / 大数字

```python
rx.rich_background(comp, "cyber", particles=True, beams=False)
big = vk.TextLayer("0", size=320, color=(1,1,1))
big.position.const([comp.width/2, comp.height/2])
# 数字滚动：用关键帧驱动一个 ShapeLayer 画当前值，或逐帧 set——见下
rx.tagline(comp, "MONTHLY ACTIVE USERS", y=comp.height*0.66)
```
数字滚动可用 `ShapeLayer`，在 `draw(t,cv)` 里按缓动算出当前值再 `cv.text(...)`：

```python
def counter(t, cv):
    p = min(1.0, max(0.0, (t-0.5)/2.0)); e = vk.get_easing("ease_out_expo")(p)
    val = int(e * 1_280_000)
    cv.text(comp.width/2, comp.height/2, f"{val:,}", size=320, color=(1,1,1), anchor="mm")
comp.add(vk.ShapeLayer(counter, ss=2).fx(vk.fx.glow(0.5, 20, 0.8)))
```

## 场景 5：转场 + 多场景串联

场景 = 带 `start/end` 时间窗的图层；转场是覆盖在切点上的全屏叠层（中点完全遮住，两场景在背后无缝交换）。

```python
# 场景 A 的层 end=CUT+0.3；场景 B 的层 start=CUT+0.2
rx.transition(comp, "pixel_dissolve", t0=CUT-0.1, dur=0.7, color=(0.02,0.03,0.08))
# kind 可选：fade / flash / wipe_left / wipe_right / wipe_up / wipe_down / iris / pixel_dissolve / glitch
rx.transition(comp, "flash", t0=DUR-0.45, dur=0.4, color=(1,1,1))   # 收尾闪白
```

## 场景 6：3D 透视翻转入场（真透视，非伪 3D）

```python
img = vk.text_image("3D FLIP", size=210, gradient=(pal.grad(0.2), pal.grad(0.95), 0),
                    font_path="/System/Library/Fonts/Supplemental/Arial Bold.ttf")
flip = rx.flip_in(comp, img, t0=0.5, dur=1.0, axis="y")   # axis="x" 绕水平轴翻
```
`source` 给图片数组或路径（logo、文字图都行）。卡片从边缘朝向旋转入场，带真实透视梯形。

## 场景 7：音频律动条 / 均衡器（音乐视频感）

```python
rx.rich_background(comp, "cyber", beams=False)
rx.equalizer(comp, palette="cyber", base_y=comp.height*0.6, height=300, beat=2.4)
```
默认是过程式律动（按节拍脉动）。要**真实音频驱动**：用 ffmpeg 把音频解码为 PCM，每帧算 RMS/FFT 替换条高（见 `extend.md`）。

多场景串联（均衡器 → `rx.transition(kind="pixel_dissolve")` 转场 → `rx.flip_in` 3D 翻转 → `rx.transition(kind="flash")` 闪白）：把上面这些配方按时间顺序依次加到同一个 `comp` 即可。

## 场景 8：下三分标题（lower-third / 字幕条）

```python
bar = vk.Layer(vk.solid(900, 130, (0,0,0,0.55)), anchor=(0,0.5))
bar.position.const([100, comp.height-160])
bar.opacity.key(0.3,0).key(0.9,1,"ease_out_cubic")
comp.add(bar)
name = vk.TextLayer("张三 · 产品设计师", size=46, color=(1,1,1), cjk=True)
name.position.const([140, comp.height-160]); name.anchor=(0,0.5)
name.opacity.key(0.6,0).key(1.1,1,"ease_out_cubic")
comp.add(name)
```

---

## 微调旋钮（够用就行，别过度）

| 想要 | 改什么 |
|---|---|
| 换主题配色 | `palettes.get("cyber"/"sunset"/...)` 并把同名传给各配方 |
| 背景更/更不喧闹 | `rich_background(comp, pal, intensity=1.4)` 或关掉某层 `beams=False` |
| 扫光更强/更弱 | `text_shine(comp, txt, t0=..., strength=1.3)` |
| 入场更快/更弹 | `kinetic_text(..., stagger=0.06, entrance=0.7)` |
| 调色更克制 | `cinematic_grade(comp, chroma=0, grain=0)` |
| 竖版手机 | `Composition(1080, 1920, ...)`，字号/位置按比例缩 |

## 纪律（弱模型尤其照做）

1. **先 recipes，后手写。** 能用配方就别拼图元。
2. **先 `check_comp.py` 自检**，按提示改，再渲染。
3. 渲染前先 `--still` 一两张关键帧（能看图就看）。
4. 一屏一件事；`cinematic_grade` 永远最后调。
5. 物理/数学：`vk.physics.*` 先算轨迹，再 `rx.trail` / `ShapeLayer` 画。
