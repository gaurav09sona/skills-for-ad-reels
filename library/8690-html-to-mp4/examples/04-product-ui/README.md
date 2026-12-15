# 04 — Product UI

> Mobile app UI interaction: tap "Generate Report" → modal slides up from bottom
> → loading spinner → stats content fills in → tap "Close" → modal dismisses.
> All inline SVG icons, no real brand references.

**Size**: 1080 × 1920 (9:16) · **Duration**: 12s

## Run

```bash
npm install
npx playwright install chromium
node record.mjs
```

Output: `out/product-ui.mp4`.

## What it demonstrates

- Tap-ripple effect (SVG-free, pure CSS keyframes on a radial gradient)
- Button press feedback (`scale(0.96)` via class toggle)
- Bottom-sheet modal with `translateY` slide-in and backdrop fade
- Loading → loaded state transition inside the modal
- Inline SVG icons (lucide-style, all hand-drawn — no brand logos)

---

## 中文版

手机 app UI 交互：点击 "Generate Report" → 弹窗从底部滑出 → 加载 spinner →
数据填入 → 点击 "Close" → 弹窗收回。图标全是内联 SVG，不引用任何真实产品。

**尺寸**: 1080 × 1920 (9:16) · **时长**: 12s

### 运行

```bash
npm install
npx playwright install chromium
node record.mjs
```

产物：`out/product-ui.mp4`。
