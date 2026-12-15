import React from "react";
import { AbsoluteFill, Img, interpolate, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { ease } from "./motion";
import { overlays } from "./overlays";
import { c, Grain } from "./scenes";
import type { Grade, Move, Portrait } from "./storyboard";

export const grades: Record<Grade, string> = {
  neutral: "none",
  cold: "saturate(0.72) brightness(0.95)",
  tense: "saturate(0.85) contrast(1.06) brightness(0.92)",
  warm: "saturate(1.12) sepia(0.08) brightness(1.03)",
};

type Overlay = React.FC & { box?: [number, number, number, number] };

const progress = (frame: number, length: number, hold = 0) => {
  const linear = interpolate(frame, [0, length], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return hold ? ease.move(Math.min(1, Math.max(0, (linear - hold) / (1 - hold)))) : linear;
};

const DRIFT_X = 7;
const DRIFT_Y = 5;
const OVERSCAN = 2 * Math.max(DRIFT_X, DRIFT_Y) + 2;

const drift = (frame: number, k = 1) => `${Math.sin(frame / 47) * DRIFT_X * k}px ${Math.cos(frame / 61) * DRIFT_Y * k}px`;

const Canvas = ({ image, Over, left, top, scale }: { image: string; Over?: Overlay; left: number; top: number; scale: number }) => (
  <div style={{ position: "absolute", width: 1920, height: 1080, left, top, scale: String(scale), transformOrigin: "0 0" }}>
    <Img src={staticFile(image)} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
    {Over ? <Over /> : null}
  </div>
);

type Span = [number, number];
type View = { x: Span; y: Span };

const zoomed = ([a, b]: Span, origin: number, zoom: number): Span => [origin + (a - origin) / zoom, origin + (b - origin) / zoom];

const warned = new Set<string>();
const warnOutside = (image: string, overlay: string, Over: Overlay | undefined, views: View[]) => {
  const box = Over?.box;
  const key = `${image}|${overlay}`;
  if (!box || warned.has(key)) return;
  const cut = views.find(({ x, y }) => box[0] < x[0] || box[0] + box[2] > x[1] || box[1] < y[0] || box[1] + box[3] > y[1]);
  if (!cut) return;
  warned.add(key);
  const f = (s: Span) => `${s[0].toFixed(1)}–${s[1].toFixed(1)}`;
  console.warn(`plate ${image}: overlay "${overlay}" x ${box[0]}–${box[0] + box[2]} y ${box[1]}–${box[1] + box[3]} % is outside the portrait crop window x ${f(cut.x)} y ${f(cut.y)} % (plates.md § 7)`);
};

const PortraitPlate = ({ image, Over, overlay = "", portrait, move, frame }: { image: string; Over?: Overlay; overlay?: string; portrait: Portrait; move: Move; frame: number }) => {
  const { durationInFrames, width, height } = useVideoConfig();
  const k = Math.max(width / 1920, height / 1080);
  const cw = 1920 * k;
  const ch = 1080 * k;
  const top = (height - ch) / 2;
  const base = portrait.scale ?? 1;
  const pm = portrait.move ?? { from: [1, ...portrait.focus], to: [1.06, ...portrait.focus], hold: move.hold };
  const second = portrait.crop2 && frame >= portrait.crop2.at ? portrait.crop2 : undefined;
  const focus = second?.focus ?? portrait.focus;
  const length = second ? durationInFrames - second.at : portrait.crop2 ? portrait.crop2.at : durationInFrames;
  const t = progress(second ? frame - second.at : frame, length, second ? 0 : pm.hold);
  const origin: [number, number] = second ? focus : [pm.from[1] + (pm.to[1] - pm.from[1]) * t, pm.from[2] + (pm.to[2] - pm.from[2]) * t];
  const s = pm.from[0] + (pm.to[0] - pm.from[0]) * t;
  const leftFor = (f: [number, number]) => Math.min(0, Math.max(width - cw, width / 2 - (f[0] / 100) * cw));
  const left = leftFor(focus);
  const zoom = (portrait.letterbox ? 1.01 : 1.03) * base * Math.max(pm.from[0], pm.to[0]);
  const cropFor = (f: [number, number]): Span => (portrait.letterbox ? [0, 100] : [(-leftFor(f) / cw) * 100, ((width - leftFor(f)) / cw) * 100]);
  const shots: { crop: Span; origin: [number, number] }[] = [
    { crop: cropFor(portrait.focus), origin: [pm.from[1], pm.from[2]] },
    { crop: cropFor(portrait.focus), origin: [pm.to[1], pm.to[2]] },
    ...(portrait.crop2 ? [{ crop: cropFor(portrait.crop2.focus), origin: portrait.crop2.focus }] : []),
  ];
  warnOutside(image, overlay, Over, shots.map(({ crop, origin }) => ({ x: zoomed(crop, origin[0], zoom), y: zoomed([0, 100], origin[1], zoom) })));
  if (portrait.letterbox) {
    const band = width / 1920;
    const bh = 1080 * band;
    return (
      <AbsoluteFill>
        <AbsoluteFill style={{ filter: "blur(60px) brightness(0.28) saturate(0.8)", scale: "1.25" }}>
          <Canvas image={image} left={(width - cw) / 2} top={top} scale={k} />
        </AbsoluteFill>
        <div style={{ position: "absolute", left: 0, top: (height - bh) / 2, width, height: bh, overflow: "hidden", boxShadow: "0 20px 60px rgba(0,0,0,0.5)" }}>
          <AbsoluteFill style={{ translate: drift(frame, 0.4), scale: String(1.01 * base * s), transformOrigin: `${origin[0]}% ${origin[1]}%` }}>
            <Canvas image={image} Over={Over} left={0} top={0} scale={band} />
          </AbsoluteFill>
        </div>
      </AbsoluteFill>
    );
  }
  return (
    <AbsoluteFill style={{ translate: drift(frame, 0.6), scale: String(1.03 * base * s), transformOrigin: `${left + (origin[0] / 100) * cw}px ${top + (origin[1] / 100) * ch}px` }}>
      <Canvas image={image} Over={Over} left={left} top={top} scale={k} />
    </AbsoluteFill>
  );
};

export const PlateScene = ({ image, move, grade = "neutral", overlay, portrait }: { image: string; move: Move; grade?: Grade; overlay?: string; portrait?: Portrait }) => {
  const frame = useCurrentFrame();
  const { durationInFrames, width, height } = useVideoConfig();
  const w = Math.max(width + OVERSCAN, ((height + OVERSCAN) * 16) / 9);
  const h = (w * 9) / 16;
  const t = progress(frame, durationInFrames, move.hold);
  const [s0, x0, y0] = move.from;
  const [s1, x1, y1] = move.to;
  const Over: Overlay | undefined = overlay ? overlays[overlay] : undefined;
  return (
    <AbsoluteFill style={{ overflow: "hidden", backgroundColor: c.screen }}>
      {portrait && height > width ? (
        <AbsoluteFill style={{ filter: grades[grade] }}>
          <PortraitPlate image={image} Over={Over} overlay={overlay} portrait={portrait} move={move} frame={frame} />
        </AbsoluteFill>
      ) : (
        <AbsoluteFill
          style={{
            filter: grades[grade],
            translate: drift(frame),
            scale: String(s0 + (s1 - s0) * t),
            transformOrigin: `${x0 + (x1 - x0) * t}% ${y0 + (y1 - y0) * t}%`,
          }}
        >
          <Canvas image={image} Over={Over} left={(width - w) / 2} top={(height - h) / 2} scale={w / 1920} />
        </AbsoluteFill>
      )}
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at center, transparent 60%, rgba(0,0,0,0.28) 100%)" }} />
      <Grain />
    </AbsoluteFill>
  );
};
