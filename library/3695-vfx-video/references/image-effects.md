# 把一张图片做成带特效的动画视频

完整可跑模板见 `templates/image_effect.py`。思路：把图片当成一个 `ImageLayer`，用关键帧给它"加运动"，再叠光效/粒子/调色。

```bash
VFX_IMAGE=/path/photo.jpg python <skill>/scripts/render.py templates/image_effect.py out.mp4
```

## 1. Ken Burns（最基础也最有效）

缓慢的推拉 + 平移，让静图"活"起来。**关键：留 overscan**，否则平移会露出画面边缘黑边。

```python
img = vk.to_float(Image.open(path).convert("RGBA")); ih, iw = img.shape[:2]
cover = max(W/iw, H/ih)                       # 刚好铺满画面的缩放
photo = vk.ImageLayer(img); photo.position.const([W/2, H/2])
photo.scale.key(0, cover*1.18).key(DUR, cover*1.06, "ease_in_out_sine")   # 始终 >cover，留余量
mx = 0.02*W
photo.position.key(0, [W/2-mx, H/2]).key(DUR, [W/2+mx, H/2], "ease_in_out_sine")
comp.add(photo)
```

口诀：**最小缩放 ≥ cover×1.06**，平移幅度别超过 overscan 余量。

## 2. 光扫 / 漏光（light leak）

一条柔和亮条横扫，`blend="screen"` + 大模糊：

```python
def sweep(t, cv):
    x = -0.3*W + 1.6*W*(t/DUR)
    cv.polygon([(x,0),(x+160,0),(x+160-300,H),(x-300,H)], (1,1,1,0.5))
comp.add(vk.ShapeLayer(sweep, blend="screen").fx(vk.fx.blur(60)))
```

## 3. 浮尘 / 粒子（确定性）

```python
rng = np.random.default_rng(7)
motes = rng.uniform([0,0],[W,H],size=(60,2)); sizes=rng.uniform(1.5,4,60); speeds=rng.uniform(6,20,60)
def dust(t, cv):
    for (mx,my),s,v in zip(motes,sizes,speeds):
        cv.disc(mx, (my - v*t) % H, s, (1,0.95,0.8,0.6))
comp.add(vk.ShapeLayer(dust, blend="screen").fx(vk.fx.glow(0.2,6,1.0)))
```

## 4. 电影调色（comp 级）

```python
comp.fx(vk.fx.tint((1.0,0.92,0.8), 0.12), vk.fx.saturation(1.12),
        vk.fx.vignette(0.55,0.35), vk.fx.chromatic_aberration(3.0), vk.fx.grain(0.025, seed=11))
```

## 5. 2.5D 视差（前景/背景分层）—— 进阶

单张平面图要做"真"视差，需要把它分成**远近不同的层**，让它们以不同速率移动/缩放，产生立体纵深。两种来源：

- **手动分层**：用 PS/抠图把"主体"和"背景"分成两张带 alpha 的 PNG，分别做 `ImageLayer`，前景平移幅度大、背景小：
  ```python
  bg = vk.ImageLayer("bg.png"); fg = vk.ImageLayer("fg.png")   # fg 带透明
  bg.position.key(0,[W/2-10,H/2]).key(DUR,[W/2+10,H/2],"ease_in_out_sine")
  fg.position.key(0,[W/2-40,H/2]).key(DUR,[W/2+40,H/2],"ease_in_out_sine")  # 动得更多=更近
  comp.add(bg); comp.add(fg)
  ```
- **深度图驱动**：用单目深度估计（如 MiDaS / Depth-Anything）得到 depth map，再按深度做逐像素位移（network/inpaint 补洞）。这超出本引擎内置范围；若用户需要，可单独用 `torch + MiDaS` 生成 depth.png，再写一个按 depth 做 `map_coordinates` 位移的自定义 effect。先确认用户有这个需求再做，别默认引入重依赖。

## 6. 其它常见图片特效

| 想要 | 做法 |
|---|---|
| 黑白/复古 | `comp.fx(vk.fx.saturation(0.0))` 或 `saturation(0.3)+tint(棕)` |
| 呼吸式缩放 | `scale.key(0,c*1.0).key(DUR/2,c*1.05,"ease_in_out_sine").key(DUR,c*1.0,...)` |
| 入场揭示 | 在图上叠一个 `ShapeLayer` 画黑色遮罩，遮罩位置/大小做关键帧（擦除/圆形揭示） |
| 抖动/故障 | `displace_sine` + `chromatic_aberration` 加大，配合短时 `position` 抖动 |
| 聚焦虚化 | 复制一层做 `blur`，上层主体用遮罩露出清晰部分 |

## 自检

- `--still` 看 overscan 是否够（平移到两端都不露边）。
- 光扫/粒子是否过曝（screen 叠加容易白成一片，降低 alpha 或 glow intensity）。
- 调色后主体是否还清晰、文字对比是否够。
