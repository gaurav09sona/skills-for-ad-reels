import React from 'react';
import {Easing} from 'remotion';
import {C, E, In, MONO, SANS, StageScene, mix, p, useSec} from '../lib';
import {sceneClock} from '../cut';
import {Card, Envelope} from '../ui';

const YA = [40.04, 40.2, 40.44, 40.6, 40.76];

// "Imagina que tienes una agencia de desarrollo web o desarrollo de software y tú necesitas vender, pero ya, ya, ya, ya, ya."
export const Agencia: React.FC = () => {
  const t = useSec();
  const T = sceneClock(6);
  return (
    <StageScene>
      <In t={t} at={T(36.6)} dy={50} style={{position: 'absolute', left: 250, top: 90}}>
        <Card style={{width: 520}}>
          <div style={{height: 52, background: '#EFE8DC', display: 'flex', alignItems: 'center', gap: 10, padding: '0 20px'}}>
            {['#E5594F', '#E8B53A', '#5DBB63'].map((c) => <div key={c} style={{width: 16, height: 16, borderRadius: 8, background: c}} />)}
          </div>
          <div style={{padding: '26px 30px 30px'}}>
            <div style={{fontFamily: MONO, fontWeight: 700, fontSize: 26, color: C.muted, letterSpacing: '0.12em'}}>TU AGENCIA</div>
            <div style={{fontFamily: SANS, fontWeight: 900, fontSize: 58, letterSpacing: '-0.03em', marginTop: 6}}>Estudio Dev</div>
            <div style={{display: 'flex', flexDirection: 'column', gap: 14, marginTop: 22}}>
              {[['Desarrollo web', 37.72], ['Software a medida', 38.6]].map(([x, at]) => (
                <In key={x as string} t={t} at={T(at as number)} dx={40} dy={0} blur={0}>
                  <div style={{display: 'flex', alignItems: 'center', gap: 14, fontFamily: SANS, fontWeight: 700, fontSize: 32}}>
                    <div style={{width: 14, height: 14, borderRadius: 7, background: C.accent}} /> {x}
                  </div>
                </In>
              ))}
            </div>
            <In t={t} at={T(39.16)} dy={20} blur={0} style={{marginTop: 26}}>
              <div style={{display: 'flex', alignItems: 'center', justifyContent: 'space-between', background: C.accentSoft, borderRadius: 16, padding: '14px 20px', fontFamily: SANS, fontWeight: 800, fontSize: 30}}>
                <span>Clientes este mes</span>
                <span style={{fontFamily: MONO, color: C.accent}}>0</span>
              </div>
            </In>
          </div>
        </Card>
      </In>
      {/* "vender, pero YA" — each "ya" slams a stamp */}
      <In t={t} at={T(39.56)} dy={40} style={{position: 'absolute', left: 800, top: 110}}>
        <div style={{fontFamily: SANS, fontWeight: 900, fontSize: 64, letterSpacing: '-0.03em'}}>Vender…</div>
      </In>
      {YA.map((at, i) => (
        <div key={at} style={{position: 'absolute', left: 810 + (i % 2) * 70, top: 220 + i * 92}}>
          <YaStamp t={t} at={T(at)} rot={i % 2 ? 8 : -8} big={i === YA.length - 1} />
        </div>
      ))}
    </StageScene>
  );
};

const YaStamp: React.FC<{t: number; at: number; rot: number; big: boolean}> = ({t, at, rot, big}) => {
  const k = p(t, at, 0.3, E.back);
  return (
    <div style={{rotate: `${mix(rot - 10, rot, k)}deg`, scale: String(mix(1.8, 1, k)), opacity: p(t, at, 0.06), background: big ? C.accent : C.ink, color: '#fff', borderRadius: 14, padding: '4px 22px', fontFamily: SANS, fontWeight: 900, fontSize: big ? 76 : 60, letterSpacing: '-0.02em'}}>
      YA{big ? '!' : ''}
    </div>
  );
};

const TASKS: [string, number, number][] = [
  ['Buscar negocios', 44.19, 3],
  ['Buscar oportunidades', 45.06, 4],
  ['Escribir correos', 48.8, 5],
];

// "en lugar de pasar horas buscando negocios, buscando oportunidades … y escribiendo correos"
export const Horas: React.FC = () => {
  const t = useSec();
  const T = sceneClock(7);
  // hours tick up as each task lands; the clock hand turns only while hours are being burned
  const hours = TASKS.reduce((h, [, at, n]) => h + n * p(t, T(at), 0.6, Easing.linear), 0);
  const handEnd = T(49.29);
  const hand = Math.min(t, handEnd) * 220;
  return (
    <StageScene>
      <In t={t} at={T(42.9)} dy={50} style={{position: 'absolute', left: 250, top: 90}}>
        <Card style={{width: 760, padding: '28px 34px'}}>
          <div style={{display: 'flex', alignItems: 'center', gap: 22}}>
            <svg width="86" height="86" viewBox="0 0 40 40">
              <circle cx="20" cy="20" r="18" fill="#fff" stroke={C.ink} strokeWidth="3" />
              <line x1="20" y1="20" x2="20" y2="9" stroke={C.ink} strokeWidth="3" strokeLinecap="round" transform={`rotate(${hand / 12} 20 20)`} />
              <line x1="20" y1="20" x2="20" y2="6" stroke={C.accent} strokeWidth="2.4" strokeLinecap="round" transform={`rotate(${hand} 20 20)`} />
            </svg>
            <div>
              <div style={{fontFamily: MONO, fontWeight: 700, fontSize: 26, letterSpacing: '0.14em', color: C.muted}}>A MANO</div>
              <div style={{fontFamily: SANS, fontWeight: 900, fontSize: 54, letterSpacing: '-0.03em'}}>Horas perdidas</div>
            </div>
            <div style={{flex: 1}} />
            <div style={{fontFamily: MONO, fontWeight: 800, fontSize: 72, color: '#D9453B'}}>{Math.round(hours)}h</div>
          </div>
          <div style={{display: 'flex', flexDirection: 'column', gap: 14, marginTop: 26}}>
            {TASKS.map(([label, at, n]) => (
              <In key={label} t={t} at={T(at)} dy={30} blur={4}>
                <div style={{display: 'flex', alignItems: 'center', gap: 18, height: 84, border: `2px solid ${C.line}`, borderRadius: 18, padding: '0 24px', background: '#fff'}}>
                  {label.startsWith('Escribir') ? <Envelope size={40} color={C.muted} /> : (
                    <svg width="38" height="38" viewBox="0 0 24 24"><circle cx="10" cy="10" r="6.5" fill="none" stroke={C.muted} strokeWidth="2.6" /><path d="M15 15l6 6" stroke={C.muted} strokeWidth="2.8" strokeLinecap="round" /></svg>
                  )}
                  <div style={{fontFamily: SANS, fontWeight: 700, fontSize: 34}}>{label}</div>
                  <div style={{flex: 1}} />
                  <div style={{fontFamily: MONO, fontWeight: 800, fontSize: 32, color: '#D9453B', opacity: p(t, T(at) + 0.25, 0.2)}}>+{n}h</div>
                </div>
              </In>
            ))}
          </div>
        </Card>
      </In>
    </StageScene>
  );
};
