import React from "react";
import { useCurrentFrame } from "remotion";
import { BRAND, C, F, HAIR, T } from "./theme";

export const Fill: React.FC<{ bg?: string; children?: React.ReactNode; style?: React.CSSProperties }> =
  ({ bg = C.light, children, style }) => (
    <div style={{ position: "absolute", inset: 0, background: bg, overflow: "hidden", ...style }}>{children}</div>
  );

export const Camera: React.FC<{
  dur: number; amount?: number; originX?: number; originY?: number; driftY?: number; children: React.ReactNode;
}> = ({ dur, amount = 0.016, originX = 960, originY = 520, driftY = 0, children }) => {
  const frame = useCurrentFrame();
  const t = Math.min(1, Math.max(0, frame / Math.max(1, dur - 1)));
  const bell = t === 0 || t === 1 ? 0 : (1 - Math.cos(2 * Math.PI * t)) / 2;
  return <div style={{
    position: "absolute", inset: 0, transformOrigin: `${originX}px ${originY}px`,
    transform: `translateY(${-driftY * bell}px) scale(${1 + amount * bell})`,
  }}>{children}</div>;
};

export const Reveal: React.FC<{ t: number; children: React.ReactNode; distance?: number }> =
  ({ t, children, distance = 1.05 }) => (
    <span style={{ display: "inline-block", overflow: "hidden", verticalAlign: "bottom", paddingBottom: "0.08em" }}>
      <span style={{ display: "inline-block", transform: `translateY(${(1 - t) * distance * 100}%)` }}>{children}</span>
    </span>
  );

export const Headline: React.FC<{ children: React.ReactNode; color?: string; size?: number; style?: React.CSSProperties }> =
  ({ children, color = C.ink, size = T.headline, style }) => (
    <div style={{
      fontFamily: F.sans, fontWeight: 600, fontSize: size, lineHeight: 1,
      letterSpacing: -size * (size >= T.display ? 0.045 : 0.04), color, ...style,
    }}>{children}</div>
  );

export const Accent: React.FC<{ children: React.ReactNode; color?: string }> = ({ children, color }) => (
  <span style={{ fontFamily: F.serif, fontStyle: "italic", fontWeight: 400, letterSpacing: 0, color }}>{children}</span>
);

export const Mark: React.FC<{
  size?: number; color?: string; path?: string; viewBox?: string; style?: React.CSSProperties;
}> = ({ size = 160, color = C.accent, path = BRAND.mark.path, viewBox = BRAND.mark.viewBox, style }) => (
  <svg width={size} height={size} viewBox={viewBox} style={{ display: "block", ...style }}>
    <path d={path} fill={color} fillRule="evenodd" />
  </svg>
);

export const Chip: React.FC<{ label: string; dark?: boolean; style?: React.CSSProperties }> =
  ({ label, dark = false, style }) => (
    <div style={{
      width: 300, height: 84, borderRadius: 18, display: "flex", alignItems: "center", justifyContent: "center",
      background: dark ? C.surfaceDark : C.paper, boxShadow: `inset 0 0 0 ${HAIR}px ${dark ? C.lineDark : C.lineLight}`,
      color: dark ? C.light : C.ink, fontFamily: F.sans, fontWeight: 500, fontSize: T.body, ...style,
    }}>{label}</div>
  );

export const Meter: React.FC<{
  x: number; y: number; w: number; h?: number; progress: number; fill?: string; track?: string; style?: React.CSSProperties;
}> = ({ x, y, w, h = 40, progress, fill = C.ink, track = C.trackLight, style }) => (
  <div style={{
    position: "absolute", left: x, top: y, width: w, height: h, borderRadius: h / 2,
    background: track, overflow: "hidden", ...style,
  }}>
    <div style={{ width: `${Math.max(0, Math.min(1, progress)) * 100}%`, height: "100%", borderRadius: h / 2, background: fill }} />
  </div>
);

export const LAUNCH = { x: 360, y: 650, w: 1200, h: 40 } as const;
export const LaunchLabel: React.FC<{ progress?: number; t?: number }> = ({ progress = 1, t = 1 }) => (
  <div style={{
    position: "absolute", left: LAUNCH.x, top: LAUNCH.y - 56, width: LAUNCH.w,
    display: "flex", justifyContent: "space-between", fontFamily: F.mono, fontSize: T.mono,
    lineHeight: "36px", color: C.secondaryLight,
  }}>
    <Reveal t={t}>Your next release</Reveal>
    <Reveal t={t}>{progress === 1 ? "Ready" : `${Math.round(progress * 100)}%`}</Reveal>
  </div>
);
export const LaunchMeter: React.FC<{ progress?: number; offsetY?: number }> = ({ progress = 1, offsetY = 0 }) => (
  <div style={{ position: "absolute", inset: 0, transform: `translateY(${offsetY}px)` }}>
    <LaunchLabel progress={progress} />
    <Meter {...LAUNCH} progress={progress} />
  </div>
);

export const HeroMark: React.FC = () => (
  <Mark style={{ position: "absolute", left: 880, top: 440 }} />
);
