import React from 'react';
import {Easing, interpolate, useCurrentFrame, useVideoConfig} from 'remotion';
import {loadFont as loadGeist} from '@remotion/google-fonts/Geist';
import {loadFont as loadGeistMono} from '@remotion/google-fonts/GeistMono';

export const {fontFamily: SANS} = loadGeist('normal', {weights: ['500', '600', '700', '800', '900'], subsets: ['latin', 'latin-ext']});
export const {fontFamily: MONO} = loadGeistMono('normal', {weights: ['500', '700', '800'], subsets: ['latin', 'latin-ext']});

export const C = {
  cream: '#F3EEE5',
  paper: '#FFFDF9',
  ink: '#141414',
  accent: '#E8692A',
  accentSoft: '#FBE3D4',
  muted: '#8A8378',
  line: '#E2DACB',
  green: '#2FA36B',
  term: '#1C1B19',
  termText: '#ECE7DE',
};

// Stage = top graphics area; the seam caption sits on STAGE_H.
export const W = 1080;
export const STAGE_H = 780;

export const E = {
  out: Easing.bezier(0.16, 1, 0.3, 1), // ~power4.out
  in: Easing.bezier(0.7, 0, 0.84, 0), // ~power4.in
  inOut: Easing.bezier(0.65, 0, 0.35, 1),
  back: Easing.bezier(0.34, 1.5, 0.64, 1),
};

export const useSec = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  return frame / fps;
};

// 0→1 progress of a tween that starts at `at` (seconds) and lasts `d`.
export const p = (t: number, at: number, d: number, easing = E.out) =>
  interpolate(t, [at, at + d], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing});

export const mix = (a: number, b: number, k: number) => a + (b - a) * k;

export const typed = (text: string, t: number, start: number, end: number) =>
  text.slice(0, Math.round(text.length * p(t, start, end - start, Easing.linear)));

// Waterfall-entry element: rises in with blur at `at`.
export const In: React.FC<{
  t: number;
  at: number;
  dy?: number;
  dx?: number;
  d?: number;
  blur?: number;
  pop?: boolean;
  style?: React.CSSProperties;
  children: React.ReactNode;
}> = ({t, at, dy = 50, dx = 0, d = 0.45, blur = 8, pop = false, style, children}) => {
  const k = p(t, at, d, pop ? E.back : E.out);
  const o = p(t, at, 0.12);
  return (
    <div
      style={{
        opacity: o,
        translate: `${(1 - k) * dx}px ${(1 - k) * dy}px`,
        scale: pop ? String(mix(0.6, 1, k)) : undefined,
        filter: blur ? `blur(${(1 - p(t, at, d * 0.8)) * blur}px)` : undefined,
        ...style,
      }}
    >
      {children}
    </div>
  );
};

// Stage scene wrapper. Seams follow the house current (LEFT) with cut-the-curve:
// exit accelerates left (power4.in) and the next scene enters mid-flight from the right
// (power4.out), same ~12% travel, zero overlap.
export const StageScene: React.FC<{enter?: boolean; exit?: boolean; children: React.ReactNode}> = ({
  enter = true,
  exit = true,
  children,
}) => {
  const t = useSec();
  const {durationInFrames, fps} = useVideoConfig();
  const dur = durationInFrames / fps;
  const TRAVEL = 130;
  const ein = enter ? p(t, 0, 0.32) : 1;
  const eout = exit ? p(t, dur - 0.22, 0.22, E.in) : 0;
  const x = (1 - ein) * TRAVEL - eout * TRAVEL;
  const blur = (1 - ein) * 10 + eout * 10;
  const o = (enter ? p(t, 0, 0.06) : 1) * (exit ? 1 - p(t, dur - 0.06, 0.06) : 1);
  return (
    <div style={{position: 'absolute', inset: 0, translate: `${x}px 0px`, filter: `blur(${blur}px)`, opacity: o}}>
      {children}
    </div>
  );
};

export const Spark: React.FC<{size?: number; color?: string}> = ({size = 32, color = C.accent}) => (
  <svg width={size} height={size} viewBox="0 0 24 24" style={{flexShrink: 0}}>
    {Array.from({length: 8}).map((_, i) => (
      <rect key={i} x="11" y="1.5" width="2" height="9" rx="1" fill={color} transform={`rotate(${i * 45} 12 12)`} />
    ))}
  </svg>
);

export const Check: React.FC<{size?: number; color?: string; k?: number}> = ({size = 28, color = C.green, k = 1}) => (
  <svg width={size} height={size} viewBox="0 0 24 24" style={{flexShrink: 0}}>
    <circle cx="12" cy="12" r="11" fill={color} />
    <path d="M7 12.5l3.2 3.2L17 9" stroke="#fff" strokeWidth="2.6" fill="none" strokeLinecap="round" strokeLinejoin="round" strokeDasharray="16" strokeDashoffset={16 * (1 - k)} />
  </svg>
);
