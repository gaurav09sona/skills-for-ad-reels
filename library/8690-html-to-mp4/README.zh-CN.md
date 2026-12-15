# html-to-mp4

> **AI 视频模型搞不定"精准文字"和"像素级 UI"时，写 HTML 动画。**

<p align="center">
  <img src="docs/hero-chat-wechat.gif" alt="微信风格后宫群聊 demo" width="320">
  <br/>
  <sub><i>一份 HTML 渲染出的 14 秒聊天动画——清晰中文、真实头像、"移出群聊"的戏剧收尾。详见 <a href="./examples/05-chat-wechat-style">examples/05-chat-wechat-style</a>。</i></sub>
</p>

用 Playwright + ffmpeg 把 HTML + CSS + JS 动画录成 MP4。
每次迭代 0 成本、~20 秒反馈、1080p 画质。

独立 CLI 工具可用，也可以作为 [Claude Code skill](https://docs.claude.com/en/docs/claude-code/)。

[English README](./README.md)

## 为什么做这个

Sora / Veo / Runway / Seedance / Kling 这些 AI 视频模型，擅长电影感画面，但
两件事做不了：

1. **精准的文字** —— 中文/日文/韩文基本糊；英文 slogan 和按钮文字也经常
   走形或拼错。
2. **像素级 UI** —— 聊天气泡、产品界面、数据图表，任何"这个按钮必须在
   这个位置"的场景。

这些恰好是 HTML 的主场。本项目把 HTML 动画确定性地录制为 MP4，0 成本。

| 需求 | 推荐工具 |
|------|---------|
| 真人表演、真实场景、运镜 | AI 视频模型 |
| 精准文字、UI 聊天界面 | **本项目** |
| 数据可视化动画（图表生长、数字滚动） | **本项目** |
| Logo / slogan 落版 | **本项目** |
| 3D 产品渲染 | 专业 3D 工具 |

## 工作原理

```
index.html (你的动画)  →  Playwright headless Chromium  →  .webm
                                                              ↓
                                        ffmpeg libx264  →  .mp4
```

Playwright 用固定 viewport 打开 HTML，录制 `DURATION_MS` 毫秒，然后 ffmpeg
转成 H.264 MP4（yuv420p + faststart，全平台能播）。

## 快速开始

前置：Node.js 18+、ffmpeg、Python 3（仅在用 `overlay_slogan.py` 时需要）。

```bash
# macOS
brew install node ffmpeg

# 1. 复制 template 到工作目录
cp -r template my-animation
cd my-animation

# 2. 首次安装
npm install
npx playwright install chromium

# 3. 编辑 index.html —— 改 TIMELINE 和样式
#    （body 宽高必须等于 record.mjs 里的 VIEWPORT）

# 4. 录制
node record.mjs

# 5. 产物：./out/output.mp4
```

## 迭代

改 `index.html` → 跑 `node record.mjs` → 20 秒后新 MP4 出来。就这么简单。
没有云端额度、没有速率限制、没有审核误伤。

## 成本预估

一次完整的 HTML → MP4（AI 起稿写动画，录制脚本输出成片）：

> **单条 ~¥10 – ¥40（~$1.5 – $5.5）** 的 LLM token 费。

按 Claude Opus 4.7 定价（输入 $15/M、输出 $75/M）粗估，一次对话约 20K – 50K
输入 + 5K – 15K 输出。如果订阅了 Claude Code Max（约 $100 – $200/月），高频
迭代等于封顶月费。

本地算力（Chromium + ffmpeg，每次约 20 秒）免费。没有单次渲染费、没有速率
限制、没有内容审核误伤 —— 对比付费 AI 视频栈"每次编辑都是新付费渲染"。

## 例子

每个例子都是独立项目，`cd` 进去 → `npm install` → `node record.mjs`。

| 例子 | 展示 | 尺寸 | 时长 |
|------|------|------|------|
| [`examples/01-chat-mockup`](./examples/01-chat-mockup) | Messenger 风格聊天，消息逐条出现、自动上滑 | 1080×1920 | 14s |
| [`examples/02-data-viz`](./examples/02-data-viz) | 柱状图从 0 生长、数字滚动 | 1920×1080 | 10s |
| [`examples/03-slogan-outro`](./examples/03-slogan-outro) | 黑底金字 slogan 落版 | 1080×1920 | 5s |
| [`examples/04-product-ui`](./examples/04-product-ui) | App UI 演示：按钮点击 → 弹窗 → 加载 → 关闭 | 1080×1920 | 12s |
| [`examples/05-chat-wechat-style`](./examples/05-chat-wechat-style) | 微信风格群聊：中文气泡、真实头像、梅花图、戏剧性"移出群聊" | 1080×1920 | 14s |

## 在 Claude Code 中使用

仓库里有 `SKILL.md`，可以当 Claude Code skill 用：

```bash
cp -r . ~/.claude/skills/html-to-mp4/
```

之后在 Claude Code 里直接描述你要的动画，Claude 会自动从 `template/` 复制
一份，写 HTML，跑录制脚本。

## 关键配置：`record.mjs`

```js
const VIEWPORT = { width: 1080, height: 1920 };   // 必须等于 body 宽高
const DURATION_MS = 16000;                         // 录制时长（ms）
const OUT_NAME = 'output.mp4';
```

每个项目改这三行即可，其他是管道。

## HTML 写法（TIMELINE 模式）

```html
<style>
  .item { opacity: 0; transform: translateY(30px);
          transition: opacity .4s, transform .4s; }
  .item.show { opacity: 1; transform: translateY(0); }
</style>

<div class="item" id="m1">第一个元素</div>
<div class="item" id="m2">第二个元素</div>

<script>
  const TIMELINE = [
    { id: 'm1', at:  500 },   // 页面加载后多少 ms 出现
    { id: 'm2', at: 2000 },
  ];
  window.addEventListener('load', () => {
    setTimeout(() => {
      TIMELINE.forEach(t =>
        setTimeout(() => document.getElementById(t.id).classList.add('show'), t.at));
    }, 300);   // 300ms 延迟，让录制捕获干净首帧
  });
</script>
```

其他模式：

- **聊天自动上滑**：新气泡超出视口时，对父容器 `translateY` 整体上移
  （见 `examples/01-chat-mockup`）。
- **数字滚动**：`requestAnimationFrame` + 线性插值。
- **SVG 线条绘制**：`stroke-dashoffset` 从 `length` 动画到 `0`。
- **柱状图生长**：`height` 或 `scaleY` 配 CSS transition。

## 叠加 slogan 到已有视频

`template/overlay_slogan.py` 把 Pillow 渲染的 PNG 叠到 MP4。适用于"AI 视频
画面好但文字糊"的场景。

```bash
python3 overlay_slogan.py in.mp4 out.mp4 "YOUR SLOGAN" --style=neon
python3 overlay_slogan.py in.mp4 out.mp4 "YOUR BRAND" --style=classic --sub="TAGLINE"
```

两种风格：
- `neon`：底部倾斜的荧光黄字 + 黑描边。
- `classic`：全屏暗底 + 居中金字 + 装饰线条。

字体/颜色/位置在脚本里直接改，一次运行 ≈ 10 秒。

## 常见坑

| 问题 | 解决 |
|------|------|
| `Cannot find package 'playwright'` | `npm install && npx playwright install chromium` |
| `ffmpeg: command not found` | `brew install ffmpeg` 或 `apt install ffmpeg` |
| 首帧黑屏 | `DURATION_MS` 太紧，动画比录制先跑完首帧 — 在 `TIMELINE` 里加 ~300ms 延迟 |
| 视频里图片没出来 | 别删 `record.mjs` 里的 `Promise.all(document.images)` 段 |
| 字体显示异常 | 显式设 `font-family`。中文要带 `"PingFang SC"`、`"Hiragino Sans GB"`、`"Noto Sans CJK SC"` |
| 录出了滚动条 | `html, body` 加 `overflow: hidden` |

## 贡献

见 [CONTRIBUTING.md](./CONTRIBUTING.md)。

## License

MIT — 见 [LICENSE](./LICENSE)。
