# 物理 / 数学模拟配方（先算后画）

核心套路恒定三步：

1. **算**：`traj, meta = vk.physics.XXX(duration, fps, ...)` —— 用 `scipy` 解微分方程，得到能在任意时刻采样的 `Interp`。
2. **映射**：把物理量（米/无量纲）换算成屏幕像素。
3. **画**：`ShapeLayer(draw)`，在 `draw(t, cv)` 里 `state = traj(t)`，按 state 画杆/球/曲线/拖尾。

> 为什么先算？因为渲染是"按帧采样"，而数值积分需要细步长才稳定。`solve_fps`（求解步频）通常远高于视频 `fps`；`Interp` 负责在两者之间插值。这就是双摆这类混沌系统能稳定重现的关键。

## 内置求解器（`vk.physics`）

| 函数 | state 布局 | meta | 典型画法 |
|---|---|---|---|
| `double_pendulum(...)` | `[θ1, ω1, θ2, ω2]`（弧度） | `l1,l2,reach` | 两段杆 + 两球 + 下球拖尾 |
| `damped_spring(...)` | `[x, v]` | `omega,zeta` | 沿一轴运动的块 + 弹簧线 |
| `projectile(...)` | `[x, y, vx, vy]` | `g` | 抛物线轨迹 + 残影 |
| `n_body(...)` | `[x0,y0,...,vx0,vy0,...]` | `n, mass` | N 个发光体 + 各自拖尾 |
| `lorenz(...)` | `[x, y, z]` | 参数 | 投影到 2D 的混沌曲线（蝴蝶） |
| `wave_string(...)` | `n` 个点的位移 | `x, n, length` | 振动弦 polyline |

所有函数返回 `(Interp, meta)`。`Interp(t)` 接受标量或数组，越界自动夹到端点。

## 配方 1：双摆（完整可跑代码见下）

```python
traj, meta = vk.physics.double_pendulum(duration=14, fps=30, theta1=120, theta2=-10,
                                        l1=1, l2=1, m1=2, m2=1, solve_fps=240)
l1, l2, reach = meta["l1"], meta["l2"], meta["reach"]
scale = 0.40 * H / reach
pivot = np.array([W/2, H*0.40])

def positions(t):
    th1, _, th2, _ = traj(t)
    x1, y1 = l1*np.sin(th1), -l1*np.cos(th1)
    x2, y2 = x1 + l2*np.sin(th2), y1 - l2*np.cos(th2)
    p1 = pivot + np.array([x1, -y1])*scale     # 物理 y 向上，屏幕 y 向下，取负
    p2 = pivot + np.array([x2, -y2])*scale
    return p1, p2

def draw(t, cv):
    p1, p2 = positions(t)
    # 拖尾：采样过去 N 个时刻，alpha 由旧到新递增
    ts = np.linspace(max(0,t-2.6), t, 90)
    pts = [positions(tt)[1] for tt in ts]
    for i in range(1, len(pts)):
        a = (i/len(pts))**2 * 0.9
        cv.line(*pts[i-1], *pts[i], (0.4,0.8,1.0,a), width=max(1,int(3*a+1)))
    cv.line(*pivot, *p1, (0.85,0.88,0.95,1), 5); cv.line(*p1, *p2, (0.85,0.88,0.95,1), 5)
    cv.disc(*pivot, 8, (0.7,0.75,0.85,1)); cv.disc(*p1, 18, (1,0.85,0.4,1)); cv.disc(*p2, 22, (1,0.45,0.2,1))

comp.add(vk.ShapeLayer(draw).fx(vk.fx.glow(0.35, 16, 0.9)))
```

## 配方 2：N 体引力（拖尾星轨）

```python
traj, meta = vk.physics.n_body(duration=16, fps=30)   # 默认 3 体
n, mass = meta["n"], meta["mass"]
scale, center = 180, np.array([W/2, H/2])
colors = [(1,0.8,0.3),(0.4,0.8,1),(1,0.4,0.6)]
def bodies(t):
    y = traj(t); return y[:2*n].reshape(n,2)
def draw(t, cv):
    for k in range(n):
        ts = np.linspace(max(0,t-4), t, 120)
        pts = [center + bodies(tt)[k]*scale for tt in ts]
        for i in range(1,len(pts)):
            a=(i/len(pts))**2*0.8; cv.line(*pts[i-1],*pts[i],(*colors[k],a),2)
        p = center + bodies(t)[k]*scale
        cv.disc(*p, 6+6*mass[k], (*colors[k],1))
comp.add(vk.ShapeLayer(draw).fx(vk.fx.glow(0.3,14,1.0)))
```

## 配方 3：Lorenz 吸引子（逐渐生长的曲线）

```python
traj, meta = vk.physics.lorenz(duration=20, fps=30)
def draw(t, cv):
    ts = np.linspace(0, t, int(t*120)+2)        # 从头画到当前
    P = traj(ts)                                 # (M,3)
    sx, sy = 18, 12; cx, cy = W/2, H*0.62
    pts = [(cx + x*sx, cy - z*sy) for x,_,z in P]   # 投影到 x-z 平面
    for i in range(1,len(pts)):
        a = i/len(pts); cv.line(*pts[i-1],*pts[i],(0.5+0.5*a,0.7,1.0,0.5+0.4*a),2)
comp.add(vk.ShapeLayer(draw).fx(vk.fx.glow(0.25,10,0.9)))
```

## 配方 4：振动弦 / 1D 波

```python
traj, meta = vk.physics.wave_string(duration=6, fps=30, n=200, c=1.2, pluck=0.35)
x = meta["x"]; length = meta["length"]
def draw(t, cv):
    u = traj(t)                                  # n 个位移
    pts = [(60 + xi/length*(W-120), H/2 - ui*600) for xi, ui in zip(x, u)]
    cv.polyline(pts, (0.6,0.9,1.0,1.0), 3)
comp.add(vk.ShapeLayer(draw).fx(vk.fx.glow(0.3,8,0.8)))
```

## 自己加一个系统

照 `vfxkit/physics.py` 里 `double_pendulum` 的样子：写 `deriv(t, y)`，调 `solve_ivp(deriv,(0,T),y0,t_eval=grid,method="DOP853",rtol=1e-9,atol=1e-9)`，返回 `Interp(sol.t, sol.y.T)` 和一个 `meta` 字典。混沌/刚性系统用 `DOP853` 或 `Radau`，普通用 `RK45`。

## 数学（非 ODE）也一样

不是微分方程的数学动画（函数图像生长、傅里叶级数逼近、参数曲线）同理：用 numpy 把"某时刻该显示的点集"算出来，`draw_fn` 里画。例如傅里叶方波逼近：`y = Σ 4/(πk) sin(kωx)`，让项数 `K` 随 `t` 增加，每帧画当前 `K` 项的合成曲线。
