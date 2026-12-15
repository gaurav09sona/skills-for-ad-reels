import React from 'react';
import {C, E, MONO, SANS, mix, p} from './lib';

export const Card: React.FC<{style?: React.CSSProperties; children: React.ReactNode}> = ({style, children}) => (
  <div style={{background: C.paper, border: `2px solid ${C.line}`, borderRadius: 28, boxShadow: '0 24px 60px rgba(40,30,10,0.12)', overflow: 'hidden', ...style}}>{children}</div>
);

// Rubber stamp: slams in from 1.6x, settles at `rot`.
export const Stamp: React.FC<{t: number; at: number; rot?: number; color?: string; size?: number; bg?: string; style?: React.CSSProperties; children: React.ReactNode}> = ({
  t,
  at,
  rot = -8,
  color = C.accent,
  size = 40,
  bg = C.cream,
  style,
  children,
}) => {
  const k = p(t, at, 0.35, E.back);
  return (
    <div
      style={{
        position: 'absolute',
        rotate: `${mix(rot - 8, rot, k)}deg`,
        scale: String(mix(1.6, 1, k)),
        opacity: p(t, at, 0.08),
        border: `5px solid ${color}`,
        color,
        background: bg,
        borderRadius: 14,
        padding: '6px 18px',
        fontFamily: MONO,
        fontWeight: 800,
        fontSize: size,
        whiteSpace: 'nowrap',
        ...style,
      }}
    >
      {children}
    </div>
  );
};

// Diagonal banner (ref 2): crosses the stage, enters from the right (the film's current runs left).
export const Banner: React.FC<{t: number; at: number; top: number; rot?: number; color?: string; children: React.ReactNode}> = ({t, at, top, rot = -6, color = C.ink, children}) => {
  const k = p(t, at, 0.4);
  return (
    <div style={{position: 'absolute', left: -60, right: -60, top, rotate: `${rot}deg`, translate: `${(1 - k) * 1200}px 0px`, background: color, color: '#fff', padding: '18px 0', display: 'flex', justifyContent: 'center', gap: 40, fontFamily: SANS, fontWeight: 900, fontSize: 84, letterSpacing: '-0.02em', boxShadow: '0 20px 40px rgba(0,0,0,0.25)', zIndex: 6}}>
      {children}
    </div>
  );
};

export const Avatar: React.FC<{name: string; color: string; size?: number}> = ({name, color, size = 64}) => (
  <div style={{width: size, height: size, borderRadius: size / 2, background: color, color: '#fff', fontFamily: SANS, fontWeight: 800, fontSize: size * 0.46, display: 'flex', alignItems: 'center', justifyContent: 'center', flexShrink: 0}}>{name[0]}</div>
);

export const Envelope: React.FC<{size?: number; color?: string}> = ({size = 40, color = C.accent}) => (
  <svg width={size} height={size * 0.75} viewBox="0 0 32 24" style={{flexShrink: 0}}>
    <rect x="1" y="1" width="30" height="22" rx="4" fill={color} />
    <path d="M3 4l13 9 13-9" stroke="#fff" strokeWidth="2.4" fill="none" strokeLinecap="round" strokeLinejoin="round" />
  </svg>
);

export const Eyebrow: React.FC<{children: React.ReactNode; color?: string}> = ({children, color = C.muted}) => (
  <div style={{fontFamily: MONO, fontWeight: 700, fontSize: 30, letterSpacing: '0.22em', color}}>{children}</div>
);

export const LEADS: [string, string][] = [
  ['Ana', '#E8692A'],
  ['Luis', '#3D63F5'],
  ['Sofía', '#2FA36B'],
  ['Marco', '#8134AF'],
  ['Elena', '#D9A21B'],
  ['Pablo', '#E0457B'],
];
