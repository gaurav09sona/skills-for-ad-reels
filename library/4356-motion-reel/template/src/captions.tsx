import React from 'react';
import {C, sp} from './kit';
import WORDS from './words.json';

type W = {w: string; s: number; e: number};
// Chunks of 1-4 words: break after punctuation, past ~16 characters, or at a pause.
const CHUNKS: W[][] = [];
for (const w of WORDS as W[]) {
  const cur = CHUNKS[CHUNKS.length - 1];
  const prev = cur?.[cur.length - 1];
  const len = cur ? cur.map((x) => x.w.trim()).join(' ').length : 0;
  if (!cur || /[.,!?;:]["”’)]*$/.test(prev!.w.trim()) || cur.length >= 4 || len + w.w.trim().length > 16 || w.s - prev!.e > 0.35) CHUNKS.push([w]);
  else cur.push(w);
}

/** White pill on the seam (y 960). Unspoken words grey, the spoken word in the accent colour, spoken words ink. */
export const Captions: React.FC<{t: number}> = ({t}) => {
  const i = CHUNKS.findIndex((c, k) => t >= c[0].s - 0.03 && t < (CHUNKS[k + 1]?.[0].s ?? c[c.length - 1].e + 0.4) - 0.03);
  if (i < 0) return null;
  const c = CHUNKS[i];
  const pop = sp(t, c[0].s - 0.03, {damping: 16, stiffness: 300});
  return (
    <div style={{position: 'absolute', left: 0, top: 960, width: 1080, height: 0, display: 'flex', justifyContent: 'center', alignItems: 'center'}}>
      <div style={{background: '#fff', borderRadius: 60, padding: '20px 42px', boxShadow: '0 14px 40px rgba(10,20,40,0.22), 0 2px 6px rgba(10,20,40,0.10)', border: '1.5px solid rgba(0,0,0,0.06)',
        fontSize: 58, fontWeight: 700, letterSpacing: '-0.025em', whiteSpace: 'nowrap', display: 'flex', gap: 15, transform: `scale(${0.9 + 0.1 * pop})`}}>
        {c.map((w, k) => {
          const next = c[k + 1]?.s ?? w.e;
          return <span key={k} style={{color: t < w.s ? '#C4C4C9' : t < next ? C.accent : C.ink}}>{w.w.trim()}</span>;
        })}
      </div>
    </div>
  );
};
