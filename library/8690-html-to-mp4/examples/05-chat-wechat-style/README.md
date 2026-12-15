# 05 — Chat Mockup (WeChat style, CJK)

> WeChat-style group chat animation with precise CJK rendering.
> Demonstrates the #1 thing AI video models still can't do:
> clean, legible Chinese/Japanese/Korean text with pixel-accurate UI chrome.

**Size**: 1080 × 1920 (9:16) · **Duration**: 14s · **Style**: iOS WeChat

## Run

```bash
npm install
npx playwright install chromium
node record.mjs
```

Output: `out/chat-wechat.mp4`.

## What it demonstrates

- **CJK text rendering** — sharp Chinese characters at 38px bubble font, unthinkable for Sora/Veo
- **Faithful WeChat chrome** — status bar, bell icon, grouped header, ticker tape system message
- **Real image assets** — character portrait avatars + a plum-blossom scene image, loaded from `assets/` and referenced by plain `<img>` / `background-image`
- **Auto-scroll on overflow** — `translateY` on the scroll container, no native scrollbar
- **Dramatic punctuation** — the final "X被移出群聊" system message gets a red flash pulse for comic timing
- **Rounded-square avatars** — iOS-WeChat shape (`border-radius: 12px`, not a full circle)

## The content (parody)

This uses public cultural-IP character names (甄嬛/华妃/沈眉庄/皇后/安陵容 —
stock palace-drama archetypes) in a parody "post-mortem group chat" format,
a well-established Chinese-internet meme. No real brand, image, or client data.

Replace the character names and copy with your own for production use.

---

## 中文版

微信风格后宫群聊动画，展示 AI 视频模型最搞不定的一件事：**干净清晰的中文正文 + 像素级 UI 还原**。

**尺寸**: 1080 × 1920 (9:16) · **时长**: 14s · **风格**: iOS 微信

### 运行

```bash
npm install
npx playwright install chromium
node record.mjs
```

产物：`out/chat-wechat.mp4`。

### 展示能力

- **CJK 精准文字**：38px 气泡正文，Sora/Veo 做不到的清晰度
- **还原微信 UI**：状态栏、铃铛、群名居中、系统消息胶囊
- **真实图片素材**：角色头像 + 梅花雪景图放在 `assets/`，HTML 用 `<img>` / `background-image` 引用
- **自动上滑**：气泡超出视口时，对容器做 `translateY`，不出现滚动条
- **戏剧性收尾**：最后一条"X 已被移出群聊"带红色 flash 脉冲，点题"综艺感"
- **圆角方形头像**：iOS 微信风格（`border-radius: 12px`，不是正圆）

### 关于内容（梗图二创）

用的是公共文化 IP 角色名（甄嬛/华妃/沈眉庄/皇后/安陵容 —— 宫斗剧通用脸谱），
以及中文互联网上流行的"后宫复盘群"梗格式。不涉及任何真实品牌、影视剧照或客户数据。

生产使用时替换成你自己的角色和文案即可。
