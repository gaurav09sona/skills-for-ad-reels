import React from 'react';
import {useCurrentFrame, useVideoConfig} from 'remotion';
import {captions} from './data/captions';
import {C, E, MONO, STAGE_H, p} from './lib';

// Seam captions (refs): 1-3 words, uppercase, black chip on the split line, keyword in accent.
export const SeamCaptions: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const ms = (frame / fps) * 1000;
  const cap = captions.find((c) => ms >= c.startMs && ms < c.endMs);
  if (!cap) return null;
  const t = (ms - cap.startMs) / 1000;
  const k = p(t, 0, 0.12, E.out);
  return (
    <div
      style={{
        position: 'absolute',
        left: 0,
        right: 0,
        top: STAGE_H,
        display: 'flex',
        justifyContent: 'center',
        translate: `0px ${-50 + (1 - k) * 10}%`,
        zIndex: 20,
      }}
    >
      <div
        style={{
          background: C.ink,
          color: '#fff',
          fontFamily: MONO,
          fontWeight: 800,
          fontSize: 50,
          letterSpacing: '0.02em',
          lineHeight: 1,
          padding: '14px 26px 15px',
          borderRadius: 10,
          whiteSpace: 'nowrap',
          scale: String(0.94 + 0.06 * k),
          boxShadow: '0 8px 24px rgba(0,0,0,0.25)',
        }}
      >
        {cap.words.map((w, i) => (
          <span key={i} style={{color: w.k ? C.accent : '#fff'}}>
            {(i ? ' ' : '') + w.t}
          </span>
        ))}
      </div>
    </div>
  );
};
