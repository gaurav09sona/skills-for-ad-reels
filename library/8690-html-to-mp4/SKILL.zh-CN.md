---
name: html-to-mp4
description: 把 HTML + CSS + JS 动画通过 headless Chromium 录制成 MP4，适用于 AI 视频模型（Sora / Veo / Runway / Seedance）做不到的场景：精准中文字渲染、UI 聊天界面、数据可视化、时间轴驱动的脚本动画。每次视频成本：0。迭代成本：~20 秒。
---

> **英文版：[SKILL.md](./SKILL.md)**

# HTML → MP4 动画生成 Skill

把 HTML + CSS + JS 动画通过 headless Chromium 录成 MP4。用于任何 AI 视频模型
做不到的场景 —— 精准文字、像素级 UI、数据可视化、逐帧脚本。

## 什么时候用（vs. AI 视频模型）

| 需求 | 工具 |
|------|------|
| 真人表演、真实场景、运镜 | AI 视频模型（Sora / Veo / Runway） |
| 精准文字、聊天 UI、消息逐条出现 | **本 Skill** |
| 数据可视化动画（柱状图生长、数字滚动） | **本 Skill** |
| Logo / slogan 落版 | **本 Skill**（或 `overlay_slogan.py`） |
| 3D 产品渲染 | 专业 3D 工具 |

**核心判断**：AI 视频模型拿不住精准文字和像素级 UI。只要需求里写着"这行字
必须是 X""这个按钮必须在 Y 位置"，就用本 Skill。

---

## 工作流（5 步）

### 1. 先问清楚再写代码

- **画布尺寸**：
  - 竖屏 9:16 → `1080×1920`（抖音 / 视频号 / 小红书 / Shorts）
  - 横屏 16:9 → `1920×1080`（B站 / YouTube / 发布会）
  - 方形 1:1 → `1080×1080`（微博 / 朋友圈 / 方形广告）
- **时长**：几秒？超过 30s 考虑分段。
- **每一帧内容**：每个时间点发生什么？
- **视觉参考**：用户有截图 / 参考视频吗？（强烈建议要）

### 2. 复制模板

```bash
mkdir -p /path/to/project && cd /path/to/project
cp -r ~/.claude/skills/html-to-mp4/template/* .
npm install                       # 首次
npx playwright install chromium   # 首次
```

### 3. 写 `index.html`

模板给了三个关键结构：

- **画布锁定**：`body { width: 1080px; height: 1920px; }`（必须等于 `record.mjs`
  的 VIEWPORT）
- **TIMELINE 数组**：JS 在时间点给元素加 `.show`
- **CSS 过渡**：`.item` 默认 `opacity: 0; transform: translateY(30px)`，
  `.show` 后回到终态

**常见模式**：
- 消息/卡片逐条出现 → TIMELINE + CSS transition
- 内容超出画面 → 父容器 `translateY` 整体上移（见 `examples/01-chat-mockup`）
- 数字滚动 → `requestAnimationFrame` + `lerp`
- SVG 线条绘制 → `stroke-dashoffset` 动画
- 柱状图生长 → `height` 或 `scaleY` 动画

### 4. 录制

```bash
node record.mjs
```

Playwright 启动 headless Chromium → 打开 `index.html` → 等 `DURATION_MS` →
保存 webm → ffmpeg 转 mp4 → 删 webm。

产物：`out/{OUT_NAME}`，H.264 / yuv420p / libx264 / CRF 20 / faststart。

### 5. 迭代

用户说"字再粗一点"/"红色换深一点"/"第 3 条消息晚 0.5 秒"：

- 改 `index.html` 的 CSS / TIMELINE
- `node record.mjs` 重跑（~20 秒）
- 0 成本、0 等待（对比 AI 视频：每次 ~¥15 + 几分钟 + 可能被审核拦截）

---

## `record.mjs` 关键参数

```js
const VIEWPORT = { width: 1080, height: 1920 };   // 画布尺寸
const DURATION_MS = 16000;                         // 录制时长（毫秒）
const OUT_DIR = './out';
const OUT_NAME = 'my_animation.mp4';
```

**每个项目必改**：`VIEWPORT` / `DURATION_MS` / `OUT_NAME`。

---

## HTML 写作规范（agent 自用）

### 锁死画布

```css
html, body {
  margin: 0; padding: 0;
  background: #000;   /* 录制前第一帧的颜色 */
  overflow: hidden;   /* 绝不让滚动条漏进录制 */
}
body {
  width: 1080px; height: 1920px;   /* 必须等于 record.mjs VIEWPORT */
}
```

### TIMELINE 模式（推荐）

```html
<div class="msg" id="m1">...</div>
<div class="msg" id="m2">...</div>

<style>
.msg { opacity: 0; transform: translateY(30px); transition: opacity .35s, transform .35s; }
.msg.show { opacity: 1; transform: translateY(0); }
</style>

<script>
const TIMELINE = [
  { id: 'm1', at: 500 },
  { id: 'm2', at: 2000 },
  { id: 'm3', at: 4000 },
];
window.addEventListener('load', () => {
  setTimeout(() => {
    TIMELINE.forEach(t => {
      setTimeout(() => document.getElementById(t.id).classList.add('show'), t.at);
    });
  }, 300);   // 300ms 初始延迟，让录制捕获干净首帧
});
</script>
```

### 内容超出时自动上滑

见 `examples/01-chat-mockup/index.html` —— 不用 native 滚动条（录制会带上），
而是新气泡超出视口时把父容器整体 `translateY` 上移。

### 字体

优先系统字体 + 多级回退：

```css
font-family: -apple-system, "Segoe UI", "PingFang SC", "Hiragino Sans GB",
             "Noto Sans CJK SC", sans-serif;
```

如果一定要用特定 Web 字体，用 `@font-face` + base64 内嵌，避免"首帧字体没
加载完就开始录"的 bug。

### 等图片加载

`record.mjs` 里已经写了：

```js
await page.evaluate(async () => {
  await Promise.all(
    Array.from(document.images).map(img =>
      img.complete ? Promise.resolve()
                   : new Promise(r => { img.onload = img.onerror = r; })
    )
  );
});
```

这段别删。否则会出现"动画都跑完了图还是空白"的废片。

---

## 叠 slogan（不重录、直接合成）

如果 AI 视频画面 OK 但字糊，用 `template/overlay_slogan.py`：

1. Pillow 生成透明 PNG（字体/颜色/描边/阴影/旋转全可调）
2. ffmpeg 把 PNG 叠到视频指定时段，支持 fade-in

单独脚本，不依赖 Skill 其他部分。

---

## 常见坑

| 症状 | 修 |
|------|-----|
| `Cannot find package 'playwright'` | `npm install && npx playwright install chromium` |
| webm 生成了但 mp4 转码失败 | 检查 `which ffmpeg`，`brew install ffmpeg` |
| 首帧黑屏 | 录制抓到 300ms 延迟中段了 —— `page.goto` 后加 `waitForTimeout(100)` |
| 中文显示方块 | 字体栈少字体 —— 用上面的 CJK 安全栈 |
| 视频里图片空白 | 别删 `Promise.all(document.images)` 段 |
| 改一个字又要重跑 | 这就是本 Skill 的价值 —— 20 秒出新片 |

---

## 项目结构

```
your-project/
├── package.json           # playwright 依赖
├── index.html             # 动画主体（你/agent 写）
├── record.mjs             # 录制脚本（通常不动）
├── overlay_slogan.py      # 可选：字幕叠加
├── assets/                # 图/音/字体
└── out/                   # 产物（gitignored）
```

---

## 已有例子

- **examples/01-chat-mockup/** — Messenger 风格聊天 UI，消息逐条出现 + 自动
  上滑。`1080×1920 / 14s`
- **examples/02-data-viz/** — 柱状图从 0 生长，数字滚动。`1920×1080 / 10s`
- **examples/03-slogan-outro/** — 黑底金字 slogan 落版。`1080×1920 / 5s`
- **examples/04-product-ui/** — App UI 演示：按钮 → 弹窗 → 加载 → 关闭。
  `1080×1920 / 12s`

---

## 团队分享

克隆本仓库到 `~/.claude/skills/html-to-mp4/`，装好 Node 18+ 和 ffmpeg 即可
使用。或者单独拷贝 `template/` 文件夹，`npm install && node record.mjs`
就能独立运行，不依赖 Claude Code。
