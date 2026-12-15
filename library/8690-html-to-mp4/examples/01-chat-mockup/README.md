# 01 — Chat Mockup

> Messenger-style chat with messages appearing one by one and auto-scrolling when
> content overflows. No real brand — uses generic "Launch Team" with Alice / Bob / Charlie.

**Size**: 1080 × 1920 (9:16) · **Duration**: 14s

## Run

```bash
npm install
npx playwright install chromium
node record.mjs
```

Output: `out/chat-mockup.mp4`.

## What it demonstrates

- `TIMELINE` array for deterministic message sequencing
- CSS transitions for fade + slide-in animation
- Auto-scroll via `translateY` on the parent container (no native scrollbar —
  scrollbars would show up in the recording)
- System message styling for "Charlie joined the conversation"

---

## 中文版

Messenger 风格聊天，消息逐条出现，超出视口时父容器整体上滑（不用 native
滚动条，否则会录进去）。用通用的 "Launch Team" 场景，Alice / Bob / Charlie
三个占位人物。

**尺寸**: 1080 × 1920 (9:16) · **时长**: 14s

### 运行

```bash
npm install
npx playwright install chromium
node record.mjs
```

产物：`out/chat-mockup.mp4`。
