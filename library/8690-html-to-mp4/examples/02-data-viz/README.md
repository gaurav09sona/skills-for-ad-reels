# 02 — Data Viz

> Bar chart growing from 0 to final height, with numbers counting up alongside.
> Uses generic "Q1–Q4 2024 Revenue Growth" framing.

**Size**: 1920 × 1080 (16:9) · **Duration**: 12s · **Style**: Keynote-inspired

## Run

```bash
npm install
npx playwright install chromium
node record.mjs
```

Output: `out/data-viz.mp4`.

## What it demonstrates

- Keynote-style hero number: blurred → sharp reveal with cubic-bezier easing
- `requestAnimationFrame` number count-up ($0.0 → $84.3B) with ease-out
- Subtle radial gradient background (not pure black — deep navy glow)
- Understated quarterly breakdown bars below the hero stat
- Green growth badge with arrow (iOS system-green palette)
- Typography: SF Pro Display with tight letter-spacing, `tnum` figures

---

## 中文版

苹果发布会风格数据可视化：黑底 + 深蓝微光 + 巨大 hero 数字（模糊→清晰）
+ 数字滚动 + 克制的季度细柱状图 + 绿色增长徽章。

**尺寸**: 1920 × 1080 (16:9) · **时长**: 12s · **风格**: Keynote-inspired

### 运行

```bash
npm install
npx playwright install chromium
node record.mjs
```

产物：`out/data-viz.mp4`。
