import React from 'react';
import {C, Check, E, In, MONO, SANS, Spark, StageScene, mix, p, typed, useSec} from '../lib';
import {sceneClock} from '../cut';
import {Avatar, Banner, Card, Eyebrow, LEADS, Stamp} from '../ui';

// "¿Y si te dijera que estoy vendiendo sin siquiera mover un dedo y todo gracias a la IA? Te quedas loco"
export const Hook: React.FC = () => {
  const t = useSec();
  const T = sceneClock(0);
  const nudge = p(t, T(4.9), 0.5, E.inOut); // title rises to make room for the sales feed
  const push = p(t, T(6.87), 0.3, E.out); // Z push in lockstep with the speaker's punch-in on "te quedas loco"
  return (
    <StageScene enter={false}>
      <div style={{position: 'absolute', inset: 0, scale: String(mix(1, 1.07, push)), transformOrigin: '50% 45%'}}>
      <div style={{position: 'absolute', left: 0, right: 0, top: 170, translate: `0px ${-90 * nudge}px`, display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
        <In t={t} at={T(3.59)} dy={70} blur={12}>
          <div style={{fontFamily: SANS, fontWeight: 900, fontSize: 168, lineHeight: 0.95, letterSpacing: '-0.045em', color: C.ink}}>Vendiendo</div>
        </In>
        <div style={{display: 'flex', gap: 22, fontFamily: SANS, fontWeight: 900, fontSize: 76, letterSpacing: '-0.03em', lineHeight: 1.15, color: C.ink}}>
          <In t={t} at={T(3.99)} dy={40}>sin</In>
          <In t={t} at={T(4.39)} dy={40}>mover</In>
          <In t={t} at={T(4.63)} dy={40}>un</In>
          <In t={t} at={T(4.71)} dy={40}><span style={{color: C.accent}}>dedo</span></In>
        </div>
        <Stamp t={t} at={T(5.59)} rot={-7} style={{top: -34, right: 96}}>CON IA</Stamp>
      </div>
      {/* the feed: clients land on their own */}
      <div style={{position: 'absolute', left: 0, right: 0, top: 410, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 16}}>
        {LEADS.slice(0, 3).map(([name, color], i) => (
          <In key={name} t={t} at={T(4.95) + i * 0.22} dy={40} blur={6}>
            <div style={{width: 640, height: 92, background: C.paper, border: `2px solid ${C.line}`, borderRadius: 22, display: 'flex', alignItems: 'center', gap: 20, padding: '0 24px', boxSizing: 'border-box', boxShadow: '0 14px 30px rgba(40,30,10,0.08)'}}>
              <Avatar name={name} color={color} size={56} />
              <div style={{fontFamily: SANS, fontWeight: 800, fontSize: 32}}>Nuevo cliente</div>
              <div style={{fontFamily: SANS, fontWeight: 600, fontSize: 28, color: C.muted}}>· {name}</div>
              <div style={{flex: 1}} />
              <Check size={40} k={p(t, T(5.1) + i * 0.22, 0.3)} />
            </div>
          </In>
        ))}
      </div>
      </div>
    </StageScene>
  );
};

const DESC = 'Agente autónomo de ventas para Claude Code';

// "Pues encontré un repositorio que acaban de crear que se llama Harvey y esto es totalmente gratis y open source."
export const Repo: React.FC = () => {
  const t = useSec();
  const T = sceneClock(2);
  return (
    <StageScene>
      <In t={t} at={T(9.9)} dy={50} style={{position: 'absolute', left: 60, top: 110}}>
        <Card style={{width: 700, padding: '30px 34px'}}>
          <div style={{display: 'flex', alignItems: 'center', gap: 16}}>
            <svg width="44" height="44" viewBox="0 0 24 24"><path d="M4 3h13a3 3 0 013 3v15H7a3 3 0 01-3-3z" fill="none" stroke={C.ink} strokeWidth="2" /><path d="M4 18a3 3 0 013-3h13" fill="none" stroke={C.ink} strokeWidth="2" /></svg>
            <div style={{fontFamily: MONO, fontWeight: 700, fontSize: 32, color: C.muted, whiteSpace: 'nowrap'}}>
              ethanplusai/<span style={{fontWeight: 800, fontSize: 38, color: C.ink, opacity: p(t, T(11.91), 0.1)}}>harvey</span>
            </div>
            <div style={{flex: 1}} />
            <In t={t} at={T(10.71)} dy={0} pop blur={0}>
              <div style={{background: C.accentSoft, color: C.accent, borderRadius: 999, padding: '6px 18px', fontFamily: MONO, fontWeight: 800, fontSize: 26}}>NUEVO</div>
            </In>
          </div>
          <div style={{marginTop: 22, height: 84, fontFamily: SANS, fontWeight: 600, fontSize: 34, lineHeight: 1.25, color: C.ink}}>{typed(DESC, t, T(12.0), T(13.2))}</div>
          <div style={{marginTop: 18, display: 'flex', gap: 14}}>
            {['Claude Code', 'Ventas', 'Agente'].map((x, i) => (
              <In key={x} t={t} at={T(12.4) + i * 0.12} dy={20} blur={0}>
                <div style={{border: `2px solid ${C.line}`, borderRadius: 999, padding: '6px 18px', fontFamily: SANS, fontWeight: 700, fontSize: 26, color: C.muted}}>{x}</div>
              </In>
            ))}
          </div>
        </Card>
      </In>
      {/* "HOLA soy Harvey" sticker next to the mascot */}
      <In t={t} at={T(12.0)} dy={30} pop blur={0} style={{position: 'absolute', left: 790, top: 250}}>
        <div style={{rotate: '6deg', width: 220, borderRadius: 16, overflow: 'hidden', border: `3px solid ${C.ink}`, background: '#fff', boxShadow: '0 12px 26px rgba(0,0,0,0.15)'}}>
          <div style={{background: C.accent, color: '#fff', textAlign: 'center', fontFamily: MONO, fontWeight: 800, fontSize: 30, padding: '6px 0'}}>HOLA, SOY</div>
          <div style={{textAlign: 'center', fontFamily: SANS, fontWeight: 900, fontSize: 50, padding: '6px 0 10px'}}>Harvey</div>
        </div>
      </In>
      <Stamp t={t} at={T(13.35)} rot={-9} color={C.green} size={46} style={{left: 470, top: 74}}>GRATIS</Stamp>
      <Banner t={t} at={T(13.91)} top={520}>
        <span>OPEN</span><span style={{color: C.accent}}>SOURCE</span>
      </Banner>
    </StageScene>
  );
};

// "básicamente es un agente autónomo de ventas que utiliza Claude Code para encontrar tus mejores clientes y mejores oportunidades"
export const Agente: React.FC = () => {
  const t = useSec();
  const T = sceneClock(3);
  const spots = [
    [150, 330], [110, 500], [230, 640],
    [930, 330], [970, 500], [850, 640],
  ];
  return (
    <StageScene>
      <div style={{position: 'absolute', left: 0, right: 0, top: 60, display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
        <In t={t} at={T(25.9)} dy={24}><Eyebrow>UN AGENTE</Eyebrow></In>
        <div style={{display: 'flex', gap: 24, fontFamily: SANS, fontWeight: 900, fontSize: 96, letterSpacing: '-0.04em', lineHeight: 1.05}}>
          <In t={t} at={T(26.38)} dy={50}>autónomo</In>
          <In t={t} at={T(26.94)} dy={50}><span style={{color: C.accent}}>de ventas</span></In>
        </div>
      </div>
      <In t={t} at={T(28.38)} dy={0} pop blur={0} style={{position: 'absolute', left: 590, top: 245}}>
        <div style={{display: 'flex', alignItems: 'center', gap: 12, background: C.ink, color: '#fff', borderRadius: 999, padding: '12px 24px', fontFamily: SANS, fontWeight: 800, fontSize: 32}}>
          <Spark size={32} /> Claude Code
        </div>
      </In>
      {/* best clients orbit in */}
      {LEADS.map(([name, color], i) => {
        const at = T(29.9) + (i % 3) * 0.14 + (i >= 3 ? 0.07 : 0) + (i % 3 === 2 ? 0.45 : 0);
        const k = p(t, at, 0.5);
        const [x, y] = spots[i];
        return (
          <div key={name} style={{position: 'absolute', left: mix(540, x, k), top: mix(560, y, k), translate: '-50% -50%', opacity: p(t, at, 0.1), scale: String(mix(0.4, 1, k))}}>
            <div style={{position: 'relative'}}>
              <Avatar name={name} color={color} size={88} />
              <div style={{position: 'absolute', right: -8, bottom: -6}}><Check size={34} k={p(t, at + 0.3, 0.3)} /></div>
            </div>
          </div>
        );
      })}
    </StageScene>
  );
};

// "Y lo más interesante es cómo funciona."
export const Funciona: React.FC = () => {
  const t = useSec();
  const T = sceneClock(5);
  const line = p(t, T(34.2), 0.4);
  return (
    <StageScene>
      <div style={{position: 'absolute', left: 230, right: 40, top: 230, display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
        <In t={t} at={T(33.4)} dy={24}><Eyebrow>LO INTERESANTE</Eyebrow></In>
        <div style={{display: 'flex', gap: 20, fontFamily: SANS, fontWeight: 900, fontSize: 92, letterSpacing: '-0.04em', lineHeight: 1.1}}>
          <In t={t} at={T(33.95)} dy={60}>¿Cómo</In>
          <In t={t} at={T(34.15)} dy={60}><span style={{color: C.accent}}>funciona?</span></In>
        </div>
        <div style={{height: 10, width: 520, borderRadius: 5, background: C.accent, scale: `${line} 1`, transformOrigin: '0% 50%'}} />
      </div>
    </StageScene>
  );
};
