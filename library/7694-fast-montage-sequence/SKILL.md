---
name: fast-montage-sequence
description: Reusable Remotion/React implementation of high-velocity horizontal whip-pan multi-image cuts, dual-font kinetic typography with SVG leader lines, and a 2x2 multi-image collage climax.
---

# Fast Whip-Pan Montage & 2x2 Collage (`fast-montage-sequence`)

## 1. Overview & Purpose
When a reel lists multiple services, specialties, features, or steps rapidly (e.g., *Orthopedics → Joint Replacement → Trauma Care → General Surgery*), static text lists bore viewers and kill retention. This skill replaces text lists with:
1. **Ultra-Fast Dedicated Visual Cuts** (`24 - 33 frames` / `0.8s - 1.1s` per item).
2. **Directional Whip-Pan Blur** (`translateX: 100% -> 0%` with `blur(18px 0px)`).
3. **Dual-Font Kinetic Callouts + Animated SVG Leader Lines** pointing straight into the photo subject.
4. **2x2 Multi-Image Grid Collage Climax** locking all 4 visuals together with staggered spring pop-ins.

---

## 2. Visual Reference Keyframes (`resources/`)
Inspect these extracted stills before coding to match exact layout, font pairing, gradient scrims, and leader lines:
- `resources/frame_01_whip_orthopedics.jpg` — Dedicated vertical shot with top-offset dual-font title (`Inter` label + `Georgia` serif `80px` title + `#00E096` subtitle) and emerald SVG leader line pointing down to the subject.
- `resources/frame_02_whip_joint_replacement.jpg` — Whip-pan cut #2 with angled SVG leader line pointing to the implant/detail.
- `resources/frame_03_whip_trauma_care.jpg` — Whip-pan cut #3 with high-contrast gradient scrim (`rgba(4,8,16,0.82) -> 0.25 -> 0.85`).
- `resources/frame_04_collage_2x2.jpg` — 2x2 grid (`gap: 8px`, `borderRadius: 12px`) showing all 4 visuals simultaneously with `"All Under One Roof"` dead-center.

---

## 3. Exact Typography, Physics & Timing Rules

### A. Dual-Font Pairing (High Retention Editorial Hierarchy)
- **Sans-Serif (`SANS_FONT`)**: `'Inter', 'Helvetica Neue', 'Segoe UI', sans-serif` — used for uppercase index labels (`01 / Specialty Department`, `26px`, `letterSpacing: 0.06em`) and bottom emerald tags (`#00E096`, `24px`, `0.08em`).
- **Serif (`SERIF_FONT`)**: `'Georgia', 'Playfair Display', 'Times New Roman', serif` — used for the hero title (`74px - 80px`, `fontWeight: 800`, `lineHeight: 1.04`, `letterSpacing: -0.015em`).
- **Contrast Scrim**: Always wrap center text with a subtle radial dark glow (`rgba(0,0,0,0.68) -> 0`) + full-screen vertical gradient (`rgba(4,8,16,0.82) -> 0.2 -> 0.85`) so white serif text stays 100% legible over bright photos.

### B. 5-Frame Horizontal Whip-Pan Physics
- `translateX`: `100% -> 0%` across frames `0..5` using `Easing.bezier(0.16, 1, 0.3, 1)`.
- `filter`: `blur(18px 0px)` at frame 0, `blur(10px 0px)` at frame 2, `0px` at frame 5.
- `scale`: Continuous slow settle `1.14 -> 1.03` across the cut's `25-35` frames.

### C. Animated SVG Leader Line
- Draws `strokeDashoffset` from `length -> 0` over `6 frames` (`Easing.out(Easing.cubic)`).
- Ends with a glowing `r=5` circle (`#00E096` or `#FFFFFF`) once `progress > 0.85`.

### D. 2x2 Multi-Image Collage Climax
- CSS Grid: `gridTemplateColumns: "1fr 1fr"`, `gridTemplateRows: "1fr 1fr"`, `gap: 8`, `padding: 8`.
- Each panel pops in with `spring({ damping: 14, stiffness: 220, mass: 0.6 })` staggered by `4 frames` (`delay: 0, 4, 8, 12`).
- Outer grid slowly pulls back (`scale: 1.08 -> 1.0`) while the center punchline pops over the intersection.

---

## 4. Token-Efficient Array-Driven Component (Copy-Paste Ready)

Instead of writing separate JSX blocks for every service/cut, pass a single `cuts` array to `FastWhipMontage`:

```tsx
import React from "react";
import { AbsoluteFill, Easing, Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";

const SANS_FONT = "'Inter', 'Helvetica Neue', sans-serif";
const SERIF_FONT = "'Georgia', 'Playfair Display', serif";

export interface MontageCut {
  imageSrc: string;
  topLabel: string;
  title: string;
  bottomLabel: string;
  durationFrames: number;
  lineEnd?: { x: number; y: number };
}

export const FastWhipMontage: React.FC<{
  cuts: MontageCut[];
  collageTitle: string;
  collageTopLabel: string;
  collageBottomLabel: string;
  collageDurationFrames?: number;
}> = ({ cuts, collageTitle, collageTopLabel, collageBottomLabel, collageDurationFrames = 55 }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  // Compute start frames automatically from durations
  let cursor = 0;
  const timeline = cuts.map((cut) => {
    const start = cursor;
    cursor += cut.durationFrames;
    return { ...cut, start, end: cursor };
  });
  const collageStart = cursor;

  const activeCut = timeline.find((c) => frame >= c.start && frame < c.end);

  if (activeCut) {
    const rel = frame - activeCut.start;
    const tx = interpolate(rel, [0, 5], [100, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.bezier(0.16, 1, 0.3, 1) });
    const blurX = interpolate(rel, [0, 2, 5], [18, 10, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
    const scale = interpolate(rel, [0, activeCut.durationFrames], [1.14, 1.03], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
    const pop = spring({ frame: rel, fps, config: { damping: 14, stiffness: 240, mass: 0.6 } });
    const endPt = activeCut.lineEnd ?? { x: 540, y: 960 };
    const lineProg = interpolate(rel, [3, 9], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });
    const len = Math.hypot(endPt.x - 540, endPt.y - 730);

    return (
      <AbsoluteFill style={{ backgroundColor: "#06080E", overflow: "hidden" }}>
        <AbsoluteFill style={{ transform: `translateX(${tx.toFixed(2)}%) scale(${scale.toFixed(4)})`, filter: blurX > 0.4 ? `blur(${blurX.toFixed(1)}px 0px)` : undefined }}>
          <Img src={staticFile(activeCut.imageSrc)} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
          <div style={{ position: "absolute", inset: 0, background: "linear-gradient(180deg, rgba(4,8,16,0.82) 0%, rgba(4,8,16,0.2) 50%, rgba(4,8,16,0.85) 100%)" }} />

          <div style={{ position: "absolute", top: "calc(50% - 320px)", left: 60, right: 60, transform: `translateY(-50%) scale(${interpolate(pop, [0, 1], [0.88, 1]).toFixed(3)})`, textAlign: "center", zIndex: 35 }}>
            <div style={{ fontFamily: SANS_FONT, fontWeight: 600, fontSize: 26, letterSpacing: "0.06em", color: "rgba(255,255,255,0.88)", marginBottom: 8 }}>{activeCut.topLabel}</div>
            <div style={{ fontFamily: SERIF_FONT, fontWeight: 800, fontSize: 78, lineHeight: 1.04, color: "#FFFFFF", textShadow: "0 0 24px rgba(255,255,255,0.4), 0 6px 24px rgba(0,0,0,0.95)" }}>{activeCut.title}</div>
            <div style={{ fontFamily: SANS_FONT, fontWeight: 600, fontSize: 24, letterSpacing: "0.08em", textTransform: "uppercase", color: "#00E096", marginTop: 12 }}>{activeCut.bottomLabel}</div>
          </div>

          <svg style={{ position: "absolute", inset: 0, width: "100%", height: "100%", pointerEvents: "none", zIndex: 32 }}>
            <line x1={540} y1={730} x2={endPt.x} y2={endPt.y} stroke="#00E096" strokeWidth={2} strokeDasharray={len} strokeDashoffset={len * (1 - lineProg)} />
            {lineProg > 0.85 && <circle cx={endPt.x} cy={endPt.y} r={5} fill="#00E096" />}
          </svg>
        </AbsoluteFill>
      </AbsoluteFill>
    );
  }

  // 2x2 Grid Collage Climax
  const cRel = frame - collageStart;
  return (
    <AbsoluteFill style={{ backgroundColor: "#000000" }}>
      <div
        style={{
          position: "absolute",
          inset: 0,
          display: "grid",
          gridTemplateColumns: "1fr 1fr",
          gridTemplateRows: "1fr 1fr",
          gap: 8,
          padding: 8,
          transform: `scale(${interpolate(cRel, [0, collageDurationFrames], [1.08, 1.0], { extrapolateRight: "clamp" }).toFixed(4)})`,
        }}
      >
        {cuts.slice(0, 4).map((item, idx) => {
          const cardPop = spring({ frame: Math.max(0, cRel - idx * 4), fps, config: { damping: 14, stiffness: 220, mass: 0.6 } });
          return (
            <div key={idx} style={{ position: "relative", borderRadius: 12, overflow: "hidden", opacity: cardPop, transform: `scale(${interpolate(cardPop, [0, 1], [0.9, 1]).toFixed(3)})` }}>
              <Img src={staticFile(item.imageSrc)} style={{ width: "100%", height: "100%", objectFit: "cover", filter: "brightness(0.68)" }} />
              <div style={{ position: "absolute", bottom: 24, left: 24, right: 24, fontFamily: SANS_FONT, fontWeight: 700, fontSize: 26, color: "#FFFFFF", textShadow: "0 2px 12px rgba(0,0,0,0.95)" }}>{item.title}</div>
            </div>
          );
        })}
      </div>

      <div style={{ position: "absolute", top: "50%", left: 60, right: 60, transform: "translateY(-50%)", textAlign: "center", zIndex: 35 }}>
        <div style={{ position: "absolute", inset: "-50px -80px", background: "radial-gradient(ellipse at center, rgba(0,0,0,0.68) 0%, rgba(0,0,0,0) 80%)", zIndex: -1 }} />
        <div style={{ fontFamily: SANS_FONT, fontWeight: 600, fontSize: 26, color: "rgba(255,255,255,0.88)", marginBottom: 8 }}>{collageTopLabel}</div>
        <div style={{ fontFamily: SERIF_FONT, fontWeight: 800, fontSize: 72, lineHeight: 1.04, color: "#FFFFFF", textShadow: "0 0 24px rgba(255,255,255,0.4), 0 6px 24px rgba(0,0,0,0.95)" }}>{collageTitle}</div>
        <div style={{ fontFamily: SANS_FONT, fontWeight: 600, fontSize: 24, letterSpacing: "0.08em", textTransform: "uppercase", color: "#00E096", marginTop: 12 }}>{collageBottomLabel}</div>
      </div>
    </AbsoluteFill>
  );
};
```

---

## 5. Anti-Patterns (Avoid These)
- ❌ Never list 4+ services on one static screen with bullet points. Always dedicate 1 distinct visual per concept (`24-33 frames`).
- ❌ Never reuse the same photo across consecutive rapid cuts.
- ❌ Never skip the 2x2 collage climax — it visually unifies the rapid cuts into one memorable takeaway.
