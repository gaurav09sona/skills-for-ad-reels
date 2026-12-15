import React from 'react';
import {C, E, MONO, p, useSec} from './lib';

// Carrier across PASO 1 → 2 → 3: one chip stays put while the scenes under it change; only the number rolls.
// `steps` are local seconds (this Sequence starts on the PASO 1 seam).

export const StepRail: React.FC<{steps: number[]; exitAt: number}> = ({steps, exitAt}) => {
  const t = useSec();
  const ein = p(t, 0, 0.32);
  const eout = p(t, exitAt, 0.22, E.in);
  const step = steps.filter((s) => t >= s).length; // 1..3
  const roll = p(t, steps[step - 1], 0.3);
  return (
    <div
      style={{
        position: 'absolute',
        top: 44,
        left: 0,
        right: 0,
        display: 'flex',
        justifyContent: 'center',
        translate: `${(1 - ein) * 130 - eout * 130}px 0px`,
        filter: `blur(${(1 - ein) * 10 + eout * 10}px)`,
        opacity: p(t, 0, 0.06) * (1 - p(t, exitAt + 0.16, 0.06)),
        zIndex: 10,
      }}
    >
      <div style={{display: 'flex', alignItems: 'center', gap: 18, background: C.ink, borderRadius: 999, padding: '10px 14px 10px 30px'}}>
        <div style={{fontFamily: MONO, fontWeight: 800, fontSize: 38, color: '#fff', display: 'flex', alignItems: 'center', gap: 14}}>
          PASO
          <div style={{height: 46, overflow: 'hidden', width: 28, position: 'relative'}}>
            <div style={{position: 'absolute', translate: `0px ${(1 - roll) * 46}px`, color: C.accent, lineHeight: '46px'}}>{step}</div>
            {step > 1 && <div style={{position: 'absolute', translate: `0px ${-roll * 46}px`, color: C.accent, lineHeight: '46px'}}>{step - 1}</div>}
          </div>
        </div>
        <div style={{display: 'flex', gap: 8}}>
          {[1, 2, 3].map((n) => (
            <div key={n} style={{width: 46, height: 10, borderRadius: 5, background: '#3A3835', overflow: 'hidden'}}>
              <div style={{width: `${(n < step ? 1 : n === step ? roll : 0) * 100}%`, height: '100%', background: n === step ? C.accent : '#fff'}} />
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};
