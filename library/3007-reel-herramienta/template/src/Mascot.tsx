import React from 'react';
import {C, E, mix, p, useSec} from './lib';
import {out} from './cut';

// Harvey: an original bat-vigilante mascot (cowl, cape, mask) with an "H" chest emblem.
// Deliberately NOT DC's Batman: no bat symbol, no name.
const SUIT = '#565E6E';
const COWL = '#2A2D35';
const CAPE = '#1F2127';
const SKIN = '#F1C7A3';

export const Bat: React.FC<{size?: number; arm?: number; cape?: number}> = ({size = 260, arm = 0, cape = 0}) => (
  <svg width={size * (200 / 260)} height={size} viewBox="0 0 200 260" style={{overflow: 'visible', display: 'block'}}>
    {/* cape: flares while moving (`cape`), never idles */}
    <path
      d={`M62 118 L138 118 L${172 + cape * 14} 246 Q${155 + cape * 10} 236 ${142 + cape * 6} 248 Q128 238 114 250 Q100 240 86 250 Q72 238 ${58 - cape * 6} 248 Q${45 - cape * 10} 236 ${28 - cape * 14} 246 Z`}
      fill={CAPE}
    />
    {/* legs + boots */}
    <rect x="76" y="200" width="20" height="40" rx="6" fill={SUIT} />
    <rect x="104" y="200" width="20" height="40" rx="6" fill={SUIT} />
    <rect x="72" y="232" width="27" height="18" rx="8" fill={COWL} />
    <rect x="101" y="232" width="27" height="18" rx="8" fill={COWL} />
    {/* left arm hangs */}
    <g transform="rotate(14 64 128)">
      <rect x="50" y="124" width="20" height="62" rx="10" fill={SUIT} />
      <circle cx="60" cy="188" r="12" fill={COWL} />
    </g>
    {/* body */}
    <rect x="60" y="114" width="80" height="96" rx="28" fill={SUIT} />
    <rect x="60" y="180" width="80" height="13" fill="#E8A42A" />
    <rect x="93" y="179" width="14" height="15" rx="3" fill="#C98A1C" />
    <circle cx="100" cy="148" r="19" fill={C.accent} />
    <text x="100" y="156" textAnchor="middle" fontFamily="Arial Black, Arial" fontWeight={900} fontSize="23" fill="#fff">H</text>
    {/* right arm raises with `arm` (0 down → 1 fist up) */}
    <g transform={`rotate(${mix(-14, -150, arm)} 136 128)`}>
      <rect x="130" y="124" width="20" height="62" rx="10" fill={SUIT} />
      <circle cx="140" cy="188" r="12" fill={COWL} />
    </g>
    {/* head: cowl with ears, mask, lower face */}
    <path d="M62 44 L70 4 L86 34 Z" fill={COWL} />
    <path d="M138 44 L130 4 L114 34 Z" fill={COWL} />
    <circle cx="100" cy="74" r="46" fill={COWL} />
    <path d="M62 86 Q100 70 138 86 Q138 120 100 122 Q62 120 62 86 Z" fill={SKIN} />
    <ellipse cx="83" cy="72" rx="11" ry="6" fill="#fff" transform="rotate(12 83 72)" />
    <ellipse cx="117" cy="72" rx="11" ry="6" fill="#fff" transform="rotate(-12 117 72)" />
    <path d="M86 100 Q100 110 114 100" stroke={COWL} strokeWidth="4" fill="none" strokeLinecap="round" />
  </svg>
);

// Carrier: Harvey persists across scenes and travels between spots on the nudge curve.
// Keys are SOURCE seconds; x/y = feet position in stage px; arm 0..1.
type Key = {at: number; x: number; y: number; s: number; arm?: number};

export const MascotTrack: React.FC<{keys: Key[]; enterAt: number}> = ({keys, enterAt}) => {
  const t = useSec(); // this Sequence starts at frame 0 of the film
  const outs = keys.map((k) => ({...k, o: out(k.at)}));
  let cur = outs[0];
  let x = cur.x, y = cur.y, s = cur.s, arm = cur.arm ?? 0, moving = 0;
  for (let i = 1; i < outs.length; i++) {
    const k = p(t, outs[i].o, 0.5, E.inOut);
    if (k <= 0) break;
    x = mix(x, outs[i].x, k);
    y = mix(y, outs[i].y, k);
    s = mix(s, outs[i].s, k);
    arm = mix(arm, outs[i].arm ?? 0, k);
    moving = Math.max(moving, Math.sin(Math.PI * k));
    cur = outs[i];
  }
  const e = out(enterAt);
  const drop = p(t, e, 0.45, E.back);
  if (t < e) return null;
  return (
    <div style={{position: 'absolute', left: x, top: y, translate: '-50% -100%', scale: String(s * mix(0.4, 1, drop)), transformOrigin: '50% 100%', opacity: p(t, e, 0.08), zIndex: 8}}>
      <div style={{translate: `0px ${(1 - drop) * -160}px`}}>
        <Bat size={260} arm={arm} cape={Math.max(moving, 1 - drop)} />
      </div>
    </div>
  );
};
