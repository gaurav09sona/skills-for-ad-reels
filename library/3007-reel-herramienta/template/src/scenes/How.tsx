import React from 'react';
import {C, Check, E, In, MONO, SANS, Spark, StageScene, mix, p, useSec} from '../lib';
import {sceneClock} from '../cut';
import {Avatar, Card, Envelope, Eyebrow} from '../ui';

// [x, y, best?] on the map
const PINS: [number, number, boolean][] = [
  [140, 120, false], [330, 90, true], [560, 150, false], [210, 300, true],
  [450, 260, false], [640, 330, false], [120, 430, false], [380, 420, true], [600, 470, false],
];

const Pin: React.FC<{color: string; size?: number}> = ({color, size = 46}) => (
  <svg width={size} height={size * 1.3} viewBox="0 0 24 31"><path d="M12 30s10-11 10-18A10 10 0 002 12c0 7 10 18 10 18z" fill={color} stroke="#fff" strokeWidth="2" /><circle cx="12" cy="12" r="4" fill="#fff" /></svg>
);

// "Harvey puede buscar por ti esas mejores oportunidades o esos clientes potenciales para tu negocio o producto."
export const Busca: React.FC = () => {
  const t = useSec();
  const T = sceneClock(9);
  const sweep = p(t, T(54.21), 1.5, E.inOut); // the magnifier sweeps while it "busca"
  const pick = p(t, T(56.37), 0.4);
  // camera with intent: establish the whole map, then push toward the picked pins
  const cam = p(t, T(56.2), 1.1, E.inOut);
  return (
    <StageScene>
      <In t={t} at={T(53.6)} dy={50} style={{position: 'absolute', left: 250, top: 70}}>
        <div style={{position: 'relative', width: 780, height: 600, borderRadius: 30, overflow: 'hidden', border: `2px solid ${C.line}`, background: '#E9EFE2', boxShadow: '0 24px 60px rgba(40,30,10,0.12)'}}>
          <div style={{position: 'absolute', inset: 0, scale: String(mix(1, 1.16, cam)), transformOrigin: '38% 42%'}}>
          {/* blocks and streets */}
          {Array.from({length: 20}).map((_, i) => (
            <div key={i} style={{position: 'absolute', left: 24 + (i % 5) * 152, top: 24 + Math.floor(i / 5) * 146, width: 128, height: 122, borderRadius: 14, background: i % 3 === 0 ? '#D5E6C8' : '#F6F2EA'}} />
          ))}
          {PINS.map(([x, y, best], i) => {
            const at = T(54.77) + i * 0.13;
            const k = p(t, at, 0.4, E.back);
            const keep = best ? 1 : 1 - 0.75 * pick;
            return (
              <div key={i} style={{position: 'absolute', left: x, top: y, translate: `-50% ${-100 + (1 - k) * -40}%`, opacity: p(t, at, 0.08) * keep, scale: String(best ? mix(1, 1.3, pick) : 1), transformOrigin: '50% 100%'}}>
                <Pin color={best && pick > 0.5 ? C.accent : '#7E8798'} />
              </div>
            );
          })}
          {/* magnifier */}
          <div style={{position: 'absolute', left: mix(80, 640, sweep), top: mix(380, 140, sweep) + Math.sin(sweep * Math.PI) * 140, opacity: p(t, T(54.21), 0.1) * (1 - p(t, T(56.2), 0.2)), translate: '-50% -50%'}}>
            <svg width="130" height="130" viewBox="0 0 24 24"><circle cx="10" cy="10" r="6.5" fill="rgba(255,255,255,0.45)" stroke={C.ink} strokeWidth="2.2" /><path d="M15 15l6 6" stroke={C.ink} strokeWidth="3" strokeLinecap="round" /></svg>
          </div>
          </div>
          <In t={t} at={T(57.6)} dy={30} blur={0} style={{position: 'absolute', left: 0, right: 0, bottom: 26, display: 'flex', justifyContent: 'center'}}>
            <div style={{display: 'flex', alignItems: 'center', gap: 12, background: C.ink, color: '#fff', borderRadius: 999, padding: '12px 26px', fontFamily: SANS, fontWeight: 800, fontSize: 30}}>
              <Check size={30} color={C.accent} k={p(t, T(57.8), 0.3)} /> Encajan con tu negocio
            </div>
          </In>
        </div>
      </In>
    </StageScene>
  );
};

const FLAGS: [string, number, number][] = [
  ['Sin versión móvil', 140, 62.53],
  ['Formulario roto', 290, 62.75],
  ['Sin reservas online', 430, 62.97],
];

// "después analiza sus páginas webs, identifica oportunidades"
export const Analiza: React.FC = () => {
  const t = useSec();
  const T = sceneClock(10);
  const scan = p(t, T(61.33), 1.0, E.inOut);
  return (
    <StageScene>
      <In t={t} at={T(61.0)} dy={50} style={{position: 'absolute', left: 250, top: 70}}>
        <Card style={{width: 780, height: 600, position: 'relative'}}>
          <div style={{height: 60, background: '#EFE8DC', display: 'flex', alignItems: 'center', gap: 10, padding: '0 22px'}}>
            {['#E5594F', '#E8B53A', '#5DBB63'].map((c) => <div key={c} style={{width: 16, height: 16, borderRadius: 8, background: c}} />)}
            <div style={{marginLeft: 16, flex: 1, height: 36, borderRadius: 10, background: '#fff', display: 'flex', alignItems: 'center', padding: '0 16px', fontFamily: MONO, fontWeight: 700, fontSize: 24, color: C.muted}}>panaderia-sofia.com</div>
          </div>
          {/* page skeleton */}
          <div style={{padding: 30, display: 'flex', flexDirection: 'column', gap: 18}}>
            <div style={{height: 120, borderRadius: 16, background: '#F1ECE3'}} />
            <div style={{display: 'flex', gap: 18}}>
              <div style={{flex: 1, height: 110, borderRadius: 16, background: '#F1ECE3'}} />
              <div style={{flex: 1, height: 110, borderRadius: 16, background: '#F1ECE3'}} />
            </div>
            <div style={{height: 22, width: '70%', borderRadius: 8, background: '#F1ECE3'}} />
            <div style={{height: 22, width: '50%', borderRadius: 8, background: '#F1ECE3'}} />
            <div style={{height: 60, width: 220, borderRadius: 14, background: '#F1ECE3'}} />
          </div>
          {/* scan line */}
          <div style={{position: 'absolute', left: 0, right: 0, top: mix(60, 590, scan), height: 6, background: C.accent, boxShadow: `0 0 30px ${C.accent}`, opacity: scan > 0 && scan < 1 ? 1 : 0}} />
          {FLAGS.map(([label, y, at]) => (
            <In key={label} t={t} at={T(at)} dx={60} dy={0} blur={4} style={{position: 'absolute', right: 26, top: y}}>
              <div style={{display: 'flex', alignItems: 'center', gap: 12, background: C.ink, color: '#fff', borderRadius: 14, padding: '12px 20px', fontFamily: SANS, fontWeight: 800, fontSize: 28, boxShadow: '0 10px 24px rgba(0,0,0,0.2)'}}>
                <div style={{width: 30, height: 30, borderRadius: 15, background: C.accent, display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: MONO, fontSize: 22}}>!</div>
                {label}
              </div>
            </In>
          ))}
        </Card>
      </In>
    </StageScene>
  );
};

const MAILS: [string, string, string][] = [
  ['Sofía', '#2FA36B', 'vi que tu web no tiene versión móvil…'],
  ['Luis', '#3D63F5', 'tu formulario de contacto no envía…'],
  ['Elena', '#D9A21B', '¿y si tus clientes reservaran online?'],
  ['Marco', '#8134AF', 'tu tienda carga en 9 segundos…'],
];

// "Y usa inteligencia artificial para redactar correos personalizados para cada usuario o cada empresa potencial."
export const Correos: React.FC = () => {
  const t = useSec();
  const T = sceneClock(11);
  const named = p(t, T(67.76), 0.3); // "personalizados": the names light up
  return (
    <StageScene>
      <In t={t} at={T(65.3)} dy={0} pop blur={0} style={{position: 'absolute', left: 250, top: 120}}>
        <div style={{width: 170, height: 170, borderRadius: 40, background: C.paper, border: `2px solid ${C.line}`, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', gap: 6, boxShadow: '0 20px 40px rgba(40,30,10,0.12)'}}>
          <div style={{rotate: `${Math.min(t, T(68.4)) * 120}deg`, display: 'flex'}}><Spark size={78} /></div>
          <div style={{fontFamily: MONO, fontWeight: 800, fontSize: 24}}>Claude</div>
        </div>
      </In>
      <In t={t} at={T(65.6)} dy={20} style={{position: 'absolute', left: 250, top: 320, width: 170, textAlign: 'center'}}>
        <Eyebrow color={C.accent}>REDACTA</Eyebrow>
      </In>
      <div style={{position: 'absolute', left: 450, top: 70, width: 590, height: 640, overflow: 'hidden'}}>
        <div style={{display: 'flex', flexDirection: 'column', gap: 16}}>
          {MAILS.map(([name, color, line], i) => {
            const at = i < 3 ? T(66.48) + i * 0.3 : T(69.9);
            return (
              <In key={name} t={t} at={at} dx={80} dy={0} blur={6}>
                <Card style={{height: 134, padding: '18px 22px', boxSizing: 'border-box', display: 'flex', gap: 16, borderRadius: 22}}>
                  <Avatar name={name} color={color} size={54} />
                  <div style={{flex: 1}}>
                    <div style={{display: 'flex', alignItems: 'center', gap: 10, fontFamily: SANS, fontWeight: 800, fontSize: 30}}>
                      Hola <span style={{background: named > 0.5 ? C.accentSoft : 'transparent', color: named > 0.5 ? C.accent : C.ink, borderRadius: 8, padding: '0 8px'}}>{name}</span>,
                      <div style={{flex: 1}} />
                      <Envelope size={34} color={i === 3 ? C.accent : C.muted} />
                    </div>
                    <div style={{fontFamily: SANS, fontWeight: 500, fontSize: 25, color: C.muted, marginTop: 8}}>{line}</div>
                  </div>
                </Card>
              </In>
            );
          })}
        </div>
      </div>
      <In t={t} at={T(70.56)} dy={0} pop blur={0} style={{position: 'absolute', left: 250, top: 420}}>
        <div style={{background: C.ink, color: '#fff', borderRadius: 16, padding: '12px 18px', fontFamily: MONO, fontWeight: 800, fontSize: 26, width: 134, textAlign: 'center', lineHeight: 1.2}}>1 POR<br />EMPRESA</div>
      </In>
    </StageScene>
  );
};

// "Pero no termina ahí."
export const NoTermina: React.FC = () => {
  const t = useSec();
  const T = sceneClock(13);
  return (
    <StageScene>
      <div style={{position: 'absolute', left: 230, right: 40, top: 240, display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
        <div style={{display: 'flex', gap: 22, fontFamily: SANS, fontWeight: 900, fontSize: 100, letterSpacing: '-0.04em', lineHeight: 1.1}}>
          <In t={t} at={T(73.51)} dy={60}>Pero</In>
          <In t={t} at={T(73.75)} dy={60}>no</In>
          <In t={t} at={T(73.91)} dy={60}>termina</In>
        </div>
        <div style={{display: 'flex', alignItems: 'baseline', gap: 6, fontFamily: SANS, fontWeight: 900, fontSize: 100, letterSpacing: '-0.04em', color: C.accent}}>
          <In t={t} at={T(74.31)} dy={60}>ahí</In>
          {[0, 1, 2].map((i) => (
            <In key={i} t={t} at={T(74.42) + i * 0.08} dy={0} pop blur={0}>.</In>
          ))}
        </div>
      </div>
    </StageScene>
  );
};
