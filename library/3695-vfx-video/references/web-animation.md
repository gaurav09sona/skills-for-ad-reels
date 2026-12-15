# 网页展示动画（自包含 HTML）

完整模板见 `templates/web_animation.html`。当用户想要**网页里展示**（可嵌入、可交互、可拖参数）而不是导出 MP4 时走这条路。同样遵循"先算后画"。

## 何时选网页 vs 视频

- 要**自己拖参数即时看变化**（改角度/样本数/速度）、要嵌进页面、要交互 → **网页**。
- 要**固定时长成片**、要发到视频平台、要叠重特效/运动模糊 → **视频（vfxkit）**。
- 都要 → 先用 vfxkit 出主线视频，再做一个网页让用户动手探索。

## 骨架（单文件、深色、DPR 自适应）

```html
<canvas id="c"></canvas>
<script>
const c = document.getElementById('c'), ctx = c.getContext('2d');
let DPR=1, W=0, H=0;
function resize(){ DPR=Math.min(devicePixelRatio||1,2); W=innerWidth; H=innerHeight;
  c.width=W*DPR; c.height=H*DPR; ctx.setTransform(DPR,0,0,DPR,0,0); }
addEventListener('resize', resize); resize();
let last=performance.now();
function frame(now){
  const dt=Math.min((now-last)/1000, 1/30); last=now;   // 夹住 dt 防卡顿炸裂
  // 1) 推进物理（细分子步保证稳定）
  // 2) ctx.clearRect(0,0,W,H); 画背景/拖尾/主体
  requestAnimationFrame(frame);
}
requestAnimationFrame(frame);
</script>
```

## 两种"先算后画"

1. **实时积分**（交互友好）：每帧用 RK4 推进状态，子步 `steps=8` 提稳定性。模板里的双摆就是这种。优点：能随时响应用户改参数。
2. **预计算 + 回放**：进页面时把整条轨迹算进数组，`requestAnimationFrame` 按时间索引取值绘制。优点：开销恒定、可拖时间轴。适合复杂或一次性的轨迹。

RK4（JS 版，见模板 `rk4()`）足以驱动绝大多数 ODE。

## 文字 / 形状动画

- **文字**：纯 CSS keyframes 做入场（`@keyframes rise`：opacity+translateY），渐变文字用 `background-clip:text`。kinetic typography（逐字、打字机、数字滚动）可用少量 JS 控制每个 `<span>` 的 `style`。
- **形状**：Canvas 2D（`arc/lineTo/fill`，`shadowBlur` 做辉光）或 SVG + CSS。背景级"特效"（流体/极光/粒子场）可用 WebGL 片元着色器。

## 交互

- 一个可拖的量 = 一个 `<input type=range>`，`oninput` 改参数并（若是预计算）触发重绘。
- 点击/键盘可用来重置、暂停、切换。模板里点击画面重置双摆初角。

## 质量底线

- 单文件可直接双击打开（CDN 资源或全内联，无构建步骤）。
- DPR 自适应不糊；resize 不变形。
- 至少 1 个真正影响画面的交互（若定位为"可交互"）。
- 中文字体栈含 `PingFang SC / Noto Sans SC`，移动端可用。

## 把网页转成视频（可选）

如果做了网页又想要 MP4：要么用 vfxkit 重做一遍（推荐，确定性 + 运动模糊），要么用 puppeteer 逐帧截图再 ffmpeg 合成（参考已有的 `react-bits-video` skill 的 HTML→MP4 渲染管线）。
