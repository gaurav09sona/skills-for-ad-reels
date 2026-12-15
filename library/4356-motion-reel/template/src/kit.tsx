import React from 'react';
import {Easing, interpolate, spring, useCurrentFrame} from 'remotion';
import {loadFont} from '@remotion/google-fonts/Inter';
import {THEME as C} from './theme';

export {C};
export const {fontFamily} = loadFont('normal', {weights: ['400', '500', '600', '700'], subsets: ['latin']});
export const FPS = 30;
/** Seconds on the program timeline. Scenes get this as `t` and key every animation off word times. */
export const useT = () => useCurrentFrame() / FPS;

const OUT = Easing.bezier(0.22, 1, 0.36, 1);

/** Eased 0..1 (or a..b) between two times, clamped. */
export const ez = (t: number, t0: number, t1: number, a = 0, b = 1, easing: (n: number) => number = OUT) =>
  interpolate(t, [t0, t1], [a, b], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing});

/** Spring 0..1 starting at t0. */
export const sp = (t: number, t0: number, cfg: {damping?: number; stiffness?: number; mass?: number} = {}) =>
  spring({frame: Math.max(0, (t - t0) * FPS), fps: FPS, config: {damping: 15, stiffness: 170, mass: 0.9, ...cfg}});

export const abs = (left: number, top: number, extra: React.CSSProperties = {}): React.CSSProperties => ({position: 'absolute', left, top, ...extra});

export const card: React.CSSProperties = {
  background: '#fff',
  boxShadow: '0 24px 60px rgba(25,40,80,0.10), 0 2px 6px rgba(25,40,80,0.05)',
  border: '1.5px solid rgba(0,0,0,0.05)',
  boxSizing: 'border-box',
};

/** Entrance: fade + small rise + scale, on a spring. */
export const Pop: React.FC<{t: number; at: number; y?: number; s?: number; bouncy?: boolean; style?: React.CSSProperties; children?: React.ReactNode}> = ({
  t, at, y = 36, s = 0.92, bouncy, style, children,
}) => {
  const p = sp(t, at, bouncy ? {damping: 10, stiffness: 180} : {});
  return <div style={{...style, opacity: ez(t, at, at + 0.14), transform: `translateY(${(1 - p) * y}px) scale(${s + (1 - s) * p})`}}>{children}</div>;
};

/** Words land one at a time in the accent colour, then settle to ink. `times` = when each word lands (use the spoken word times). */
export const Words: React.FC<{t: number; text: string; times: number[]; fs?: number; style?: React.CSSProperties}> = ({t, text, times, fs = 76, style}) => (
  <div style={{display: 'flex', flexWrap: 'wrap', justifyContent: 'center', gap: `0 ${fs * 0.26}px`, fontSize: fs, fontWeight: 700, letterSpacing: '-0.035em', lineHeight: 1.15, ...style}}>
    {text.split(' ').map((w, i) => {
      const a = times[i] ?? times[times.length - 1];
      const p = sp(t, a, {damping: 14, stiffness: 200});
      return (
        <span key={i} style={{opacity: ez(t, a, a + 0.1), transform: `translateY(${(1 - p) * 24}px)`, color: t < a + 0.35 ? C.accent : C.ink, display: 'inline-block'}}>
          {w}
        </span>
      );
    })}
  </div>
);

/** Top half of the split layout, with a slow push-in across the shot (a..b) so it never sits still. */
export const Top: React.FC<{t: number; a: number; b: number; bg?: string; push?: number; children?: React.ReactNode}> = ({t, a, b, bg = C.tint, push = 0.045, children}) => (
  <div style={{position: 'absolute', left: 0, top: 0, width: 1080, height: 960, overflow: 'hidden', background: bg}}>
    <div style={{position: 'absolute', inset: 0, transformOrigin: '50% 50%', transform: `scale(${1 + (push * (t - a)) / (b - a)})`}}>{children}</div>
  </div>
);

/** Full-screen graphics, with the same slow push. */
export const Full: React.FC<{t: number; a: number; b: number; bg?: string; push?: number; children?: React.ReactNode}> = ({t, a, b, bg = C.bg, push = 0.035, children}) => (
  <div style={{position: 'absolute', inset: 0, overflow: 'hidden', background: bg}}>
    <div style={{position: 'absolute', inset: 0, transformOrigin: '50% 50%', transform: `scale(${1 + (push * (t - a)) / (b - a)})`}}>{children}</div>
  </div>
);

/** Phone frame with a Dynamic Island. Put screen content in children (absolute positioned). */
export const Phone: React.FC<{w: number; h: number; bg?: string; time?: string; children?: React.ReactNode}> = ({w, h, bg = '#FAFAFB', time = '9:41', children}) => (
  <div style={{width: w, height: h, borderRadius: w * 0.17, background: C.ink, padding: 14, boxSizing: 'border-box', boxShadow: '0 40px 90px rgba(20,40,90,0.22)'}}>
    <div style={{position: 'relative', width: '100%', height: '100%', borderRadius: w * 0.17 - 13, background: bg, overflow: 'hidden'}}>
      <div style={{position: 'absolute', left: '50%', top: 20, width: w * 0.3, height: 52, marginLeft: -w * 0.15, borderRadius: 26, background: C.ink}} />
      <div style={{position: 'absolute', left: w * 0.09, top: 28, fontSize: 28, fontWeight: 600}}>{time}</div>
      <div style={{position: 'absolute', right: w * 0.08, top: 34, width: 46, height: 22, borderRadius: 7, background: C.ink}} />
      {children}
    </div>
  </div>
);

/** Composer pill. Types `text` between t0 and t1 in word chunks, caret blinking; the send button presses at `press`. */
export const Composer: React.FC<{t: number; text: string; t0: number; t1: number; placeholder?: string; press?: number; w?: number; fs?: number}> = ({
  t, text, t0, t1, placeholder = 'Ask anything', press, w = 940, fs = 44,
}) => {
  const words = text.split(' ');
  const shown = words.slice(0, Math.round(ez(t, t0, t1, 0, words.length, Easing.linear))).join(' ');
  const down = press != null && t >= press && t < press + 0.12 ? 0.92 : press != null && t >= press ? 0.92 + 0.08 * sp(t, press + 0.12, {damping: 9, stiffness: 300}) : 1;
  const caret = <span style={{display: 'inline-block', width: 4, height: fs * 1.15, background: C.ink, verticalAlign: 'middle', margin: '0 3px', opacity: t % 1 < 0.55 ? 1 : 0}} />;
  return (
    <div style={{...card, width: w, height: 140, borderRadius: 70, display: 'flex', alignItems: 'center', padding: '0 22px 0 44px', gap: 24}}>
      <div style={{flex: 1, fontSize: fs, fontWeight: 500, whiteSpace: 'nowrap', overflow: 'hidden', letterSpacing: '-0.02em'}}>
        {shown ? <>{shown}{caret}</> : <>{caret}<span style={{color: '#A9A9AE'}}>{placeholder}</span></>}
      </div>
      <div style={{width: 96, height: 96, borderRadius: 48, background: shown ? C.accent : C.soft, display: 'flex', alignItems: 'center', justifyContent: 'center', flexShrink: 0, transform: `scale(${down})`}}>
        <svg width={44} height={44} viewBox="0 0 48 48"><path d="M24 38 V11 M12 22 L24 10 L36 22" stroke="#fff" strokeWidth={5} fill="none" strokeLinecap="round" strokeLinejoin="round" /></svg>
      </div>
    </div>
  );
};

export const Check: React.FC<{size: number; p?: number; color?: string}> = ({size, p = 1, color = C.good}) => (
  <svg width={size} height={size} viewBox="0 0 40 40" style={{transform: `scale(${p})`, flexShrink: 0}}>
    <circle cx={20} cy={20} r={20} fill={color} />
    <path d="M11.5 20.5 L17.5 26.5 L29 14" stroke="#fff" strokeWidth={4} fill="none" strokeLinecap="round" strokeLinejoin="round" />
  </svg>
);

export const Spinner: React.FC<{size: number; t: number}> = ({size, t}) => (
  <svg width={size} height={size} viewBox="0 0 40 40" style={{transform: `rotate(${t * 420}deg)`, flexShrink: 0}}>
    <circle cx={20} cy={20} r={16} stroke="#E4E4E8" strokeWidth={5} fill="none" />
    <path d="M20 4 A16 16 0 0 1 36 20" stroke={C.accent} strokeWidth={5} fill="none" strokeLinecap="round" />
  </svg>
);

/** Number that counts from a to b between t0 and t1 (ease-out). */
export const count = (t: number, t0: number, t1: number, a: number, b: number) => Math.round(ez(t, t0, t1, a, b, Easing.out(Easing.cubic)));
