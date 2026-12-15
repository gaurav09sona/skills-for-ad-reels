import React from 'react';
import {C, Check, E, In, MONO, SANS, StageScene, mix, p, useSec} from '../lib';
import {sceneClock} from '../cut';
import {Avatar, Envelope, Eyebrow} from '../ui';

const COLS = ['Enviados', 'Respondieron', 'Reunión'];
const COL_W = 290;
const GAP = 20;
const ROW = 92;

// [name, color, moves: [srcTime, column][]]
const CARDS: [string, string, [number, number][]][] = [
  ['Sofía', '#2FA36B', [[86.17, 1], [91.06, 2]]],
  ['Luis', '#3D63F5', [[86.4, 1]]],
  ['Elena', '#D9A21B', []],
  ['Marco', '#8134AF', []],
  ['Ana', '#E8692A', []],
];

// Clips 13–15: "También puede enviar campañas, revisar las respuestas que te dan e incluso
// ayudarte a llevar esas llamadas a reuniones con clientes potenciales."
// On clip 15 the stage takes the whole frame (ref 1) and the board rides down to the lower half.
export const Pipeline: React.FC = () => {
  const t = useSec();
  const T = sceneClock(14);
  const grow = p(t, T(88.96), 0.45, E.inOut);
  const meet = T(91.06);

  // where each card sits at time t: column from its moves, row = order among cards in that column
  const colAt = (moves: [number, number][], at: number) => moves.reduce((c, [s, col]) => (at >= T(s) ? col : c), 0);
  const slot = (i: number, at: number) => {
    const col = colAt(CARDS[i][2], at);
    const row = CARDS.slice(0, i).filter(([, , m]) => colAt(m, at) === col).length;
    return {col, row};
  };
  const pos = (i: number) => {
    // blend between the slot before and after the latest move/re-flow, on the nudge curve
    const events = Array.from(new Set(CARDS.flatMap(([, , m]) => m.map(([s]) => T(s))))).sort((a, b) => a - b);
    let {col, row} = slot(i, -1);
    let x = col * (COL_W + GAP), y = row * ROW;
    for (const ev of events) {
      const k = p(t, ev, 0.5, E.inOut);
      if (k <= 0) break;
      const s = slot(i, ev);
      x = mix(x, s.col * (COL_W + GAP), k);
      y = mix(y, s.row * ROW, k);
    }
    return {x, y};
  };

  return (
    <div style={{position: 'absolute', left: 0, top: 0, width: 1080, height: mix(780, 1920, grow), overflow: 'hidden', background: C.cream, zIndex: 12}}>
      <StageScene>
        {/* top half, full-frame only: the meeting lands */}
        <div style={{position: 'absolute', left: 0, right: 0, top: 150, display: 'flex', flexDirection: 'column', alignItems: 'center', opacity: p(t, T(89.4), 0.2)}}>
          <In t={t} at={T(89.4)} dy={30}><Eyebrow>HASTA LA</Eyebrow></In>
          <In t={t} at={T(91.06)} dy={60} blur={12}>
            <div style={{fontFamily: SANS, fontWeight: 900, fontSize: 150, letterSpacing: '-0.045em', lineHeight: 1}}>Reunión</div>
          </In>
          <In t={t} at={T(91.3)} dy={40} pop blur={0} style={{marginTop: 34}}>
            <div style={{display: 'flex', alignItems: 'center', gap: 22, background: '#fff', border: `3px solid ${C.green}`, borderRadius: 24, padding: '20px 30px', boxShadow: '0 20px 40px rgba(40,30,10,0.12)'}}>
              <svg width="64" height="64" viewBox="0 0 24 24"><rect x="2" y="4" width="20" height="18" rx="3" fill="#fff" stroke={C.ink} strokeWidth="2" /><rect x="2" y="4" width="20" height="6" rx="3" fill={C.accent} /><path d="M7 2v4M17 2v4" stroke={C.ink} strokeWidth="2" strokeLinecap="round" /></svg>
              <div>
                <div style={{fontFamily: SANS, fontWeight: 800, fontSize: 38}}>Reunión con Sofía</div>
                <div style={{fontFamily: MONO, fontWeight: 700, fontSize: 28, color: C.muted}}>Jueves · 10:00</div>
              </div>
              <Check size={52} k={p(t, T(91.5), 0.3)} />
            </div>
          </In>
        </div>

        {/* the board */}
        <div style={{position: 'absolute', left: 540, top: mix(90, 930, grow), translate: '-50% 0px', scale: String(mix(1, 1.08, grow)), transformOrigin: '50% 0%'}}>
          <In t={t} at={T(81.3)} dy={20} style={{display: 'flex', justifyContent: 'center', marginBottom: 18}}>
            <div style={{background: C.ink, color: '#fff', borderRadius: 999, padding: '8px 24px', fontFamily: MONO, fontWeight: 800, fontSize: 28}}>TU PIPELINE</div>
          </In>
          <div style={{position: 'relative', display: 'flex', gap: GAP}}>
            {COLS.map((name, c) => (
              <div key={name} style={{width: COL_W, height: 520, borderRadius: 22, background: c === 2 ? '#DDEFE3' : '#EDE6DA', border: `2px solid ${c === 2 ? '#B9DEC6' : C.line}`, padding: '16px 14px', boxSizing: 'border-box'}}>
                <div style={{fontFamily: SANS, fontWeight: 800, fontSize: 28, color: c === 2 ? C.green : C.muted, textAlign: 'center'}}>{name}</div>
              </div>
            ))}
            {CARDS.map(([name, color, moves], i) => {
              const at = T(81.79) + i * 0.13;
              const {x, y} = pos(i);
              const col = colAt(moves, t);
              return (
                <div key={name} style={{position: 'absolute', left: 14 + x, top: 66 + y, width: COL_W - 28, opacity: p(t, at, 0.08), translate: `0px ${(1 - p(t, at, 0.4, E.back)) * -60}px`}}>
                  <div style={{height: 78, background: '#fff', borderRadius: 16, border: `2px solid ${col === 2 ? C.green : C.line}`, display: 'flex', alignItems: 'center', gap: 12, padding: '0 14px', boxShadow: '0 8px 18px rgba(40,30,10,0.08)'}}>
                    <Avatar name={name} color={color} size={46} />
                    <div style={{fontFamily: SANS, fontWeight: 800, fontSize: 28, flex: 1}}>{name}</div>
                    {col === 0 && <Envelope size={30} color={C.muted} />}
                    {col === 1 && (
                      <svg width="34" height="30" viewBox="0 0 24 21"><path d="M3 2h18a2 2 0 012 2v10a2 2 0 01-2 2H10l-5 4v-4H3a2 2 0 01-2-2V4a2 2 0 012-2z" fill="#3D63F5" /></svg>
                    )}
                    {col === 2 && <Check size={32} k={p(t, meet + 0.3, 0.3)} />}
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      </StageScene>
    </div>
  );
};
