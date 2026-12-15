# 03 — Slogan Outro

> 5-second end card on black. Gold text fades in from blurred, subtitle + tagline
> follow. Uses placeholder copy "YOUR BRAND / CRAFTED WITH INTENT / EST · 2024".

**Size**: 1080 × 1920 (9:16) · **Duration**: 5s

## Run

```bash
npm install
npx playwright install chromium
node record.mjs
```

Output: `out/slogan-outro.mp4`.

## What it demonstrates

- CSS `filter: blur()` transition for the "blurred → sharp" text reveal
- Gradient-clipped text (`-webkit-background-clip: text`) for the gold effect
- Staggered timing across decorative rules, brand, tagline, and `EST` line
- Useful as an ending card to append to AI-generated footage via `overlay_slogan.py`

---

## 中文版

5 秒落版。黑底 + 金色文字从模糊到清晰，副标题依次淡入。占位文案
"YOUR BRAND / CRAFTED WITH INTENT / EST · 2024"。

**尺寸**: 1080 × 1920 (9:16) · **时长**: 5s

### 运行

```bash
npm install
npx playwright install chromium
node record.mjs
```

产物：`out/slogan-outro.mp4`。
