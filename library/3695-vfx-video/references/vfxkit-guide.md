# vfxkit 引擎指南（API + 纪律 + 排错）

`vfxkit` 是本 skill 自带的纯 Python 合成引擎。依赖：`numpy scipy pillow` + 系统 `ffmpeg`。无需 Manim。

## 0. 怎么跑

项目文件定义一个 `build()` 返回 `Composition`，用运行器渲染（运行器自动把 vfxkit 加进 `sys.path`）：

```bash
python <skill>/scripts/render.py my_video.py --still 1.5   # 出一张 PNG 看布局（快）
python <skill>/scripts/render.py my_video.py out.mp4        # 完整渲染
python <skill>/scripts/render.py my_video.py out.mp4 --mb 8 --crf 18 --preset slow   # 定稿+运动模糊
```

`<skill>` = 本 skill 目录（项目内为 `vfx-video/`，即 `特效视频/vfx-video`）。

## 1. 核心对象

### Composition
```python
comp = vk.Composition(width=1920, height=1080, fps=30, duration=5.0, bg=(0,0,0,1))
# bg 也可以直接传一张全屏图（渐变/底图），省一次合成：
#   comp = vk.Composition(1920,1080, bg=vk.linear_gradient(1920,1080,(.1,.06,.2),(0,0,0),90))
comp.add(layer)              # 按调用顺序叠放（先加在底层）
comp.fx(effect1, effect2)    # 整体调色，作用在合成后的整帧
comp.save_frame(t, "f.png")  # 渲染单帧（自检布局）
comp.render_video("out.mp4", crf=18, preset="medium", motion_blur=0, shutter=0.5)
```
> 尺寸会自动取偶数（H.264 yuv420p 要求）。颜色都是 0..1 的 `(r,g,b)` 或 `(r,g,b,a)`。

### 图层四种
```python
vk.Layer(source, blend="normal", start=0, end=1e9)   # source: 数组 / PIL.Image / callable(t)->数组
vk.ImageLayer("photo.jpg")                            # 从文件/数组加载
vk.TextLayer("标题", size=120, color=(1,1,1), cjk=True, stroke_width=2, stroke_color=(0,0,0))
vk.ShapeLayer(draw_fn, ss=3)                          # draw_fn(t, canvas) 每帧重绘（物理/图表/粒子）
```
> **抗锯齿（重要）**：Pillow 画线/圆/多边形**默认无抗锯齿**，斜线会有锯齿。`ShapeLayer` 用**超采样**消除：`ss=3` 在 3× 缓冲上绘制再 LANCZOS 缩小（默认值，斜线平滑）；`ss=4` 更锐用于定稿；`ss=2` 更快用于草稿；`ss=1` 关闭。文字层（`TextLayer`/`cv.text`）本身经 FreeType 已抗锯齿，无需 ss。

### 变换（都是 Track）
```python
layer.anchor = (0.5, 0.5)         # 锚点：0..1 相对自身尺寸（旋转/缩放中心）
layer.position.const([960, 540])  # 把锚点放到这个像素
layer.position.key(0,[0,540]).key(2,[960,540], "ease_out_back")
layer.scale.key(0, 0.6).key(0.9, 1.0, vk.spring(0.4, 9))   # 标量=等比；也可 [sx,sy]
layer.rotation.key(0, -10).key(0.9, 0, "ease_out_back")    # 角度，顺时针为正
layer.opacity.key(0, 0).key(0.5, 1, "ease_out_cubic")
```
> **位置默认自动居中**：没给 position 的图层会被放在画面中心。给了（`.key`/`.const`/构造传值）就用你的值。

### Track（关键帧/缓动）
```python
t = vk.Track(default)             # 标量或矢量
t.key(time, value, easing="ease_in_out_cubic")   # 链式；easing 控制"到达此关键帧的那段曲线"
t.const(value)                    # 退化为常量
t.value(time)                     # 求值（标量返回 float，矢量返回 ndarray）
```

## 2. 缓动曲线（`vk.easing` 名字）

`linear` `ease_in/out/in_out_(quad|cubic|quart|expo|sine)` `ease_(in|out|in_out)_back` `ease_out_elastic` `ease_out_bounce`。
物理弹簧：`vk.spring(zeta=0.5, omega=8.0)`（zeta<1 会过冲/回弹，返回一个可当 easing 用的函数）。

入场用 `ease_out_*`，离场用 `ease_in_*`，全程平滑用 `ease_in_out_*`，要"弹一下"用 `ease_out_back` / `spring`。

## 3. 特效（`vk.fx`，函数返回 `img→img` 闭包）

| 类别 | 函数 | 关键参数 |
|---|---|---|
| 模糊/辉光 | `blur(radius, downsample=1)` · `glow(threshold,radius,intensity)` · `directional_blur(angle_deg,length)` | 大模糊用 `downsample=4` 提速；glow 做霓虹/光感最有用 |
| 调色 | `exposure(ev)` · `contrast(amount,pivot)` · `saturation(amount)` · `tint(color,amount)` | |
| 镜头/胶片 | `vignette(amount,softness)` · `grain(amount,seed)` · `chromatic_aberration(shift)` | grain 必须给 `seed` 保证确定性 |
| 扭曲 | `displace_sine(amp,wavelength,phase,axis)` | 热浪/水波/抖动 |
| 阴影/遮罩 | `drop_shadow(dx,dy,radius,opacity,color)` · `alpha_mask(mask)` | `alpha_mask` 把效果限制在某形状内（如只在文字上） |

### 文字扫光（贴合文字的金属高光，而非整屏硬光条）

要让高光"沿着文字滑过"，先把文字的 alpha 累积成一张全屏遮罩 `word_mask (H,W)`，再让一个移动亮带 `ShapeLayer` 先模糊、后 `alpha_mask(word_mask)`、最后 `blend="screen"`：

```python
word_mask = np.zeros((H, W), np.float32)   # 把每个字母 alpha 用 np.maximum 贴到静止位置
# ... 生成 word_mask ...
def shine(t, cv):                          # 画一条斜向移动的柔和亮带（多条半透明斜条叠出渐变）
    st = (t - 1.95) / 1.1
    if 0 <= st <= 1:
        xc = band_left + band_span * st
        for off, a in ((-110,.12),(-60,.28),(0,.55),(60,.28),(110,.12)):
            x = xc + off
            cv.polygon([(x,by-280),(x+26,by-280),(x+26-150,by+280),(x-150,by+280)], (1,1,1,a))
comp.add(vk.ShapeLayer(shine, blend="screen", ss=1, start=1.9, end=3.15)
         .fx(vk.fx.blur(14, downsample=2), vk.fx.alpha_mask(word_mask)))
```

同理可做"只在某物体上"的反光/描边/扫描线。完整示例见 `examples/gorden_title/render.py`。

用法：图层级 `layer.fx(vk.fx.glow(0.6,20,0.8))`；合成级 `comp.fx(vk.fx.vignette(0.5,0.4), vk.fx.grain(0.02, seed=1))`。**顺序即执行顺序。**

## 4. 绘制 API（`ShapeLayer` 里的 `canvas`）

```python
def draw(t, cv):              # cv 是 comp 尺寸的透明画布
    cv.disc(x, y, r, (r,g,b,a), outline=None, width=1)
    cv.line(x0,y0,x1,y1, color, width=3)
    cv.polyline([(x,y),...], color, width=2)
    cv.polygon([(x,y),...], color, outline=None, width=1)
    cv.rect(x0,y0,x1,y1, color, radius=0, outline=None, width=1)
    cv.text(x, y, "字", size=48, color=(1,1,1), cjk=True, anchor="mm")  # anchor 见 Pillow
```
颜色 0..1；坐标系原点左上、y 向下。`ShapeLayer` 直接在画面坐标里画，所以一般不用再设 position。

## 5. 纪律（避免低级错误）

1. **先静帧自检。** 写完就 `--still T`，用读图能力看一眼：无重叠、无出画、文字清晰、对比够。没问题再渲视频。
2. **一屏一件事。** 元素该退场就用 `opacity.key(..., 0, "ease_in_cubic")` 淡出，别堆叠。
3. **确定性。** 任何随机（粒子、grain）都传固定 `seed`，否则两次渲染不一致。`ShapeLayer` 里别用 `time.time()`，只用入参 `t`。
4. **物理/数学：先算后画。** 用 `vk.physics.*` 解出轨迹 `Interp`，`draw_fn` 里 `traj(t)` 采样再画。不要在 `draw_fn` 里现场积分。
5. **CJK 文本必须 `cjk=True`**，否则中文/箭头/特殊符号变方框。
6. **画质**：默认 1080p；`ShapeLayer` 用 `ss=3` 抗锯齿（斜线/曲线必须，否则锯齿）。定稿可 `ss=4` + `--mb 8`。
7. **性能**：草稿用 `ss=2` + 低分辨率 + `preset="ultrafast"`；`chromatic_aberration`/`displace_sine`/`motion_blur` 是全帧重算，草稿可省。`vignette`/`chromatic`/`grain`/`glow` 的静态部分已自动缓存，多帧渲染只在首帧付一次成本。

## 6. 常见错误速查

| 现象 | 原因 | 处理 |
|---|---|---|
| `ffmpeg not found` | 没装 ffmpeg | `brew install ffmpeg` |
| `ffmpeg failed (code ...)` | 尺寸为奇数 / 编码参数 | 尺寸自动取偶；看打印的 stderr 末尾 |
| 中文/符号成方框 | 没开 cjk | `TextLayer(..., cjk=True)` 或 `cv.text(..., cjk=True)` |
| 图层没出现 | 在 `start..end` 窗外 / opacity=0 / 位置出画 | 查时间窗与关键帧；`--still` 该时刻确认 |
| 文字不在期望位置 | 忘了它默认居中 | 显式 `position.const([...])` |
| `TypeError: only 0-dimensional...` | 标量 Track 被塞了矢量值（旧版） | 已修复；矢量请一开始就 `Track([x,y])` 或直接 `.key(t,[x,y])` |
| 斜线/曲线有锯齿 | `ShapeLayer` 的 `ss` 太低 | 用 `ss=3`（默认）或 `ss=4`；别用 `ss=1` |
| 渲染很慢 | 全帧特效 + 高分辨率 + 高 ss | 草稿降配（见纪律 6–7） |
| 拖尾/运动发虚 | 没用运动模糊或步长太大 | `render_video(motion_blur=8)`；物理 `solve_fps` 调高 |

更多配方见 `image-effects.md`（图片特效）、`physics-cookbook.md`（物理模拟）、`web-animation.md`（网页）。
