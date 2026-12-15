---
name: video-hyperframes
description: "Hyperframes / Remotion 兼容的连续帧动画视频脚本; 电影感深色背景 + 霓虹强调色, 自动播放帧切换, 含进度条与元数据标记"
version: "1.0.0"
---

# Hyperframes 视频脚本 (Video Frame Sequence)

电影感连续帧动画脚本，输出 N 个全屏帧自动播放，兼容 Remotion / Hyperframes 渲染管线。深色背景 + 霓虹强调色，字号巨大，每帧只承载一个镜头或概念。

## 使用场景

- 产品发布 / 功能介绍短视频脚本
- 技术概念解释动画（hook → 论证 → 结论 → CTA）
- 社交媒体竖版/横版视频帧设计
- 需要导出为 mp4 的演示动画（通过 Remotion 渲染）
- 16:9 (1920×1080) 横向视频帧序列

## 帧结构与播放

- 输出 N 个连续 `<section class="frame">`，每个 `w-[1920px] h-[1080px]`；N 由用户内容信息密度决定（短脚本 6-10 帧起步，长脚本应更多，每帧只承载一个镜头/概念）。
- 每帧表达一个镜头/概念：文字 + 视觉构图（中央构图 / 黄金分割 / 三分法）。
- 每帧底部隐藏标记 `<!-- frame:N duration:3000 transition:fade -->` 供后续 Remotion / Hyperframes 渲染脚本读取。
- 顶部加一段 JavaScript 自动播放：每 3 秒切换到下一帧，也支持点击 / 方向键控制；角落显示进度条。
- 第 1 帧是 hook（一个数据 / 一个反常识 / 一个问题），第 2-N 是论证，最后是结论 + CTA。
- 字号巨大（text-9xl），一句话即可，不要堆砌。
- 输出最后包含一段简短注释 `<!-- HYPERFRAMES_META: ... -->`，包含每帧 duration / transition / sceneSummary 的 JSON 元数据，用于后续转 Remotion。

## 配色 — 电影感深色 + 霓虹强调

- 深色背景：`#0a0a0b`（非纯黑 `#000`）
- 主强调色：`#e9b94a`（金色霓虹）
- 辅助强调色：`#c96442`（暖铜色）
- 第三强调色：`#6c3aa6`（紫色，用于多色区分场景）
- 文字色：`#f1efea`（暖白，非纯白 `#fff`）；低透明度文字 `opacity: 0.55`
- 渐变光晕：强调色大圆 blur(180px) 作为背景氛围层

## 视觉细节

- 背景网格：`linear-gradient` 1px 线条，64px 间距，opacity 0.08
- 强调文字：Georgia italic / 衬线字体，加粗 700，使用强调色
- 帧编号：左上角，JetBrains Mono 等宽字体，14px，letter-spacing 0.18em
- Label 标签：14px uppercase，letter-spacing 0.28em，低透明度
- 控制条：底部居中，毛玻璃效果（backdrop-filter blur + 半透明背景 + 细边框），圆角 999px
- 进度条：顶部 3px 高度，强调色填充，跟随帧播放进度

## 核心设计约束

### 1. CJK-first Font Stack

- Display 用 `Inter Tight` (英) / `Noto Sans SC` (中)，weight 800-900
- 等宽用 `JetBrains Mono`
- 通用后备：`source-han` for Chinese，`Manrope` / `SF Pro` for Latin

### 2. 8px Baseline Grid

- 所有 spacing、line-height、font-size 必须是 8 的倍数
- 帧内 padding 96px
- 字号层级：hook 160px / 论证 128px / 公式 88px / CTA 96px

### 3. 色彩对比度 ≥ 4.5

- 文字与深色背景的对比度必须满足 WCAG AA 标准
- 低透明度文字（帧编号、label）接受较低对比度，但主要内容必须 ≥ 4.5

### 4. 无纯黑纯白

- 不使用 `#000000` / `#ffffff`
- 深色背景改用 `#0a0a0b`
- 文字改用 `#f1efea`
- 圆角和柔和阴影：控制条使用圆角 999px + 毛玻璃效果

### 5. 必须使用真实数据

- 严禁 lorem ipsum、数据捏造、"Your text here"
- 严禁占位图片 URL
- 所有视觉元素用纯 CSS / SVG 内联描绘（色块 + blur 光晕）
- 中文与英文混排时留半角空格（盘古之白）

## 输出格式

- 单文件 HTML，`<!DOCTYPE html>` 开头，`</html>` 结束
- 通过 CDN 引入 Tailwind v3 Play (`https://cdn.tailwindcss.com`) 与 Google Fonts
- 保持单文件可双击打开即用，自动播放帧序列
- 不引用任何外部图片 URL，优先使用 CSS / SVG 内联绘制
- 不使用 markdown 代码围栏包裹，不附加解释性文字
- 帧底隐藏 `<!-- frame:N duration:Ms transition:fade -->` 标记
- 文件末尾隐藏 `<!-- HYPERFRAMES_META: {...} -->` JSON 元数据

## 示例提示词

```
用 Hyperframes 视频脚本风格，生成一份关于「AI Agent 取代传统 SaaS」的 8 帧动画视频脚本。

关键论点：
- Hook: 90% 的 SaaS 功能你从来没点过
- 论证: 传统 SaaS 是功能堆砌，AI Agent 是意图驱动
- 数据: 用户平均只用 3 个功能，却为 47 个买单
- CTA: 试试 agent-first 的工作流

配色使用默认电影感深色 + 金色霓虹强调，每帧 3-5 秒，帧间 fade 过渡。
```
