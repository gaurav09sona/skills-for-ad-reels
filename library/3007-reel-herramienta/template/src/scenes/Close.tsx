import React from 'react';
import {C, Check, E, In, MONO, SANS, Spark, StageScene, mix, p, useSec} from '../lib';
import {sceneClock} from '../cut';
import {Avatar, Banner, Card, Envelope, Eyebrow, Stamp} from '../ui';

const NIGHT = '#151412';

const Gem: React.FC<{size?: number}> = ({size = 120}) => (
  <svg width={size} height={size * 0.86} viewBox="0 0 64 55">
    <path d="M14 2h36l14 16-32 36L0 18z" fill="#7FD3F7" />
    <path d="M0 18h64L32 54z" fill="#4DB6E8" />
    <path d="M14 2l6 16h24l6-16" fill="#B5E8FB" />
    <path d="M20 18l12 36 12-36" fill="#66C6F0" />
  </svg>
);

// "Y una de las cosas que más me llamó la atención … es que puedes utilizarlo con tu suscripción de Claude Code. Y es una joya."
// The dark block (ref 2): the one beat where the film's ground flips.
export const Suscripcion: React.FC = () => {
  const t = useSec();
  const T = sceneClock(17);
  const lift = p(t, T(102.6), 0.5, E.inOut); // nudge: headline rises and shrinks for the plan card
  const HEAD: [string, number][] = [['Lo', 99.72], ['que', 99.88], ['más', 100.04], ['me', 100.2], ['gustó', 100.28]];
  const gem = p(t, T(104.91), 0.4, E.back);
  return (
    <StageScene>
      <div style={{position: 'absolute', inset: 0, background: `radial-gradient(ellipse at 50% 30%, #2A2520 0%, ${NIGHT} 70%)`}} />
      <div style={{position: 'absolute', left: 30, right: 30, top: 200, translate: `0px ${-130 * lift}px`, scale: String(mix(1, 0.62, lift)), display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
        <div style={{display: 'flex', gap: 20, fontFamily: SANS, fontWeight: 900, fontSize: 88, letterSpacing: '-0.04em', color: '#fff', lineHeight: 1.05}}>
          {HEAD.map(([w, at]) => (
            <In key={w} t={t} at={T(at)} dy={60} blur={10}>{w === 'gustó' ? <span style={{color: C.accent}}>{w}</span> : w}</In>
          ))}
        </div>
        <In t={t} at={T(101.0)} dy={24} style={{marginTop: 18}}><Eyebrow color="#A59E92">(Y YA TE LO DIJE)</Eyebrow></In>
      </div>
      <In t={t} at={T(102.9)} dy={60} style={{position: 'absolute', left: 260, top: 300}}>
        <div style={{width: 700, background: '#22201C', border: '2px solid #3A3631', borderRadius: 26, padding: '26px 30px', boxSizing: 'border-box'}}>
          <div style={{display: 'flex', alignItems: 'center', gap: 18}}>
            <div style={{width: 70, height: 70, borderRadius: 18, background: '#fff', display: 'flex', alignItems: 'center', justifyContent: 'center'}}><Spark size={46} /></div>
            <div>
              <div style={{fontFamily: SANS, fontWeight: 600, fontSize: 26, color: '#A59E92'}}>Tu suscripción</div>
              <div style={{fontFamily: SANS, fontWeight: 900, fontSize: 44, color: '#fff'}}>de <span style={{color: C.accent}}>Claude Code</span></div>
            </div>
            <div style={{flex: 1}} />
            <Check size={52} k={p(t, T(103.9), 0.35)} />
          </div>
          <div style={{display: 'flex', gap: 14, marginTop: 22}}>
            {[['Sin API key', 104.0], ['Sin pago por token', 104.2]].map(([x, at]) => (
              <In key={x as string} t={t} at={T(at as number)} dy={20} blur={0}>
                <div style={{border: '2px solid #3A3631', borderRadius: 999, padding: '8px 20px', fontFamily: SANS, fontWeight: 700, fontSize: 26, color: '#E8E2D8'}}>✓ {x}</div>
              </In>
            ))}
          </div>
        </div>
      </In>
      {/* "una joya" */}
      <div style={{position: 'absolute', left: 900, top: 625, translate: '-50% -50%', scale: String(mix(0.2, 1, gem)), rotate: `${mix(-30, 8, gem)}deg`, opacity: p(t, T(104.91), 0.06)}}>
        <Gem size={150} />
      </div>
      <Stamp t={t} at={T(105.39)} rot={-6} color="#7FD3F7" bg={NIGHT} size={50} style={{left: 470, top: 590}}>UNA JOYA</Stamp>
    </StageScene>
  );
};

// "Eso sí, necesitas configurarlo y tener una cuenta de correos para poder enviarlos, obviamente."
export const Config: React.FC = () => {
  const t = useSec();
  const T = sceneClock(18);
  const fly = p(t, T(119.08), 0.6, E.in);
  return (
    <StageScene>
      <In t={t} at={T(116.2)} dy={50} style={{position: 'absolute', left: 260, top: 110}}>
        <Card style={{width: 740, padding: '28px 34px'}}>
          <div style={{display: 'flex', alignItems: 'center', gap: 16}}>
            <div style={{background: C.accentSoft, color: C.accent, borderRadius: 12, padding: '6px 16px', fontFamily: MONO, fontWeight: 800, fontSize: 28}}>ESO SÍ</div>
            <div style={{fontFamily: SANS, fontWeight: 900, fontSize: 50, letterSpacing: '-0.03em'}}>Antes de usarlo</div>
          </div>
          <div style={{display: 'flex', flexDirection: 'column', gap: 16, marginTop: 26}}>
            {[
              ['Configurar Harvey', 116.76, null],
              ['Una cuenta de correo', 117.96, 'mail'],
            ].map(([label, at, icon]) => (
              <In key={label as string} t={t} at={T(at as number)} dy={30} blur={4}>
                <div style={{position: 'relative', display: 'flex', alignItems: 'center', gap: 18, height: 96, border: `2px solid ${C.line}`, borderRadius: 18, padding: '0 24px', background: '#fff'}}>
                  <Check size={44} k={p(t, T(at as number) + 0.35, 0.3)} />
                  <div style={{fontFamily: SANS, fontWeight: 800, fontSize: 38}}>{label}</div>
                  <div style={{flex: 1}} />
                  {icon === 'mail' ? (
                    <div style={{translate: `${fly * 420}px ${-fly * 160}px`, rotate: `${fly * -18}deg`, opacity: 1 - p(t, T(119.08) + 0.45, 0.15)}}>
                      <Envelope size={64} />
                    </div>
                  ) : (
                    <svg width="52" height="52" viewBox="0 0 24 24"><path d="M12 8a4 4 0 100 8 4 4 0 000-8zm9 4l-2.2-.6-.6-1.5 1.1-2-1.8-1.8-2 1.1-1.5-.6L13.4 4h-2.8l-.6 2.2-1.5.6-2-1.1-1.8 1.8 1.1 2-.6 1.5L3 11.6v2.8l2.2.6.6 1.5-1.1 2 1.8 1.8 2-1.1 1.5.6.6 2.2h2.8l.6-2.2 1.5-.6 2 1.1 1.8-1.8-1.1-2 .6-1.5 2.2-.6z" fill={C.muted} /></svg>
                  )}
                </div>
              </In>
            ))}
          </div>
        </Card>
      </In>
    </StageScene>
  );
};

// "Y lo mejor es que Harvey es open source. ¿Qué quiere decir esto? Que es gratis."
export const Gratis: React.FC = () => {
  const t = useSec();
  const T = sceneClock(19);
  return (
    <StageScene>
      <div style={{position: 'absolute', left: 60, top: 90, display: 'flex', flexDirection: 'column'}}>
        <In t={t} at={T(123.0)} dy={24}><Eyebrow>LO MEJOR</Eyebrow></In>
        <In t={t} at={T(123.49)} dy={50}>
          <div style={{fontFamily: SANS, fontWeight: 900, fontSize: 96, letterSpacing: '-0.04em', lineHeight: 1.05}}>Harvey es…</div>
        </In>
      </div>
      <Banner t={t} at={T(124.21)} top={300} rot={-5}>
        <span>OPEN</span><span style={{color: C.accent}}>SOURCE</span>
      </Banner>
      <In t={t} at={T(125.01)} dy={30} style={{position: 'absolute', left: 330, top: 470}}>
        <div style={{fontFamily: SANS, fontWeight: 900, fontSize: 90, color: C.muted}}>=</div>
      </In>
      <Stamp t={t} at={T(126.05)} rot={-8} color={C.green} size={96} style={{left: 440, top: 478}}>GRATIS</Stamp>
    </StageScene>
  );
};

const COMMENTS: [string, string, string][] = [
  ['dani.codes', 'HARVEY 🔥', '#E8692A'],
  ['vale_mx', 'Harvey!!', '#3D63F5'],
  ['luis.dev', 'HARVEY 🙌', '#2FA36B'],
];

// "Y si quieres probarlo, simplemente comenta Harvey y yo te envío la guía completa para poder instalarlo."
export const Cta: React.FC = () => {
  const t = useSec();
  const T = sceneClock(20);
  return (
    <StageScene exit={false}>
      <In t={t} at={T(153.2)} dy={50} style={{position: 'absolute', left: 250, top: 70}}>
        <Card style={{width: 560, height: 470, borderRadius: 30}}>
          <div style={{height: 76, display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: SANS, fontWeight: 800, fontSize: 32, borderBottom: `2px solid ${C.line}`}}>Comentarios</div>
          <In t={t} at={T(154.22)} dy={30} style={{margin: '20px 22px 6px'}}>
            <div style={{background: C.accent, color: '#fff', borderRadius: 18, padding: '14px 20px', fontFamily: SANS, fontWeight: 800, fontSize: 34, display: 'flex', alignItems: 'center', gap: 12}}>
              📌 Comenta <span style={{background: '#fff', color: C.accent, borderRadius: 10, padding: '2px 12px', fontFamily: MONO}}>&quot;HARVEY&quot;</span>
            </div>
          </In>
          <div style={{padding: '4px 28px'}}>
            {COMMENTS.map(([user, text, color], i) => (
              <In key={user} t={t} at={T(154.62) + i * 0.25} dy={30} blur={0}>
                <div style={{display: 'flex', alignItems: 'center', gap: 16, height: 84}}>
                  <Avatar name={user} color={color} size={50} />
                  <div>
                    <div style={{fontFamily: SANS, fontWeight: 600, fontSize: 22, color: C.muted}}>{user}</div>
                    <div style={{fontFamily: SANS, fontWeight: 800, fontSize: 30}}>{text}</div>
                  </div>
                  <div style={{flex: 1}} />
                  <div style={{fontSize: 26, color: i === 0 ? '#E0245E' : C.line}}>♥</div>
                </div>
              </In>
            ))}
          </div>
        </Card>
      </In>
      {/* "te envío la guía": the DM card slides over the sheet */}
      <In t={t} at={T(155.66)} dx={120} dy={0} blur={8} style={{position: 'absolute', left: 600, top: 330}}>
        <div style={{width: 420, background: C.ink, color: '#fff', borderRadius: 26, padding: '22px 24px', boxShadow: '0 24px 50px rgba(0,0,0,0.3)'}}>
          <div style={{fontFamily: MONO, fontWeight: 700, fontSize: 22, color: C.accent, letterSpacing: '0.1em'}}>MENSAJE</div>
          <div style={{fontFamily: SANS, fontWeight: 900, fontSize: 36, marginTop: 4}}>Guía para instalar Harvey</div>
          <div style={{display: 'flex', flexDirection: 'column', gap: 10, marginTop: 14}}>
            {['Clonar el repo', 'Conectar Claude Code', 'Configurar tu correo'].map((x, i) => (
              <div key={x} style={{display: 'flex', alignItems: 'center', gap: 12, fontFamily: SANS, fontWeight: 600, fontSize: 26, opacity: p(t, T(156.0) + i * 0.18, 0.12)}}>
                <Check size={28} k={p(t, T(156.05) + i * 0.18, 0.3)} /> {x}
              </div>
            ))}
          </div>
        </div>
      </In>
    </StageScene>
  );
};

// After the last word: the stage takes the whole frame and lands the call to action.
export const EndCard: React.FC = () => {
  const t = useSec();
  const k = p(t, 0, 0.42, E.out);
  return (
    <div style={{position: 'absolute', left: 0, right: 0, top: 0, height: mix(780, 1920, k), background: C.cream, overflow: 'hidden', zIndex: 30, borderBottom: k < 1 ? `4px solid ${C.ink}` : undefined}}>
      <div style={{position: 'absolute', left: 0, right: 0, top: 640, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 10}}>
        <In t={t} at={0.15} dy={60}>
          <div style={{fontFamily: SANS, fontWeight: 900, fontSize: 150, letterSpacing: '-0.04em', color: C.ink, lineHeight: 1}}>Comenta</div>
        </In>
        <In t={t} at={0.25} dy={60}>
          <div style={{fontFamily: MONO, fontWeight: 800, fontSize: 124, color: C.accent, lineHeight: 1.1}}>&quot;HARVEY&quot;</div>
        </In>
        <In t={t} at={0.4} dy={30} blur={0}>
          <div style={{marginTop: 30, fontFamily: MONO, fontWeight: 700, fontSize: 38, letterSpacing: '0.16em', color: C.muted}}>Y TE ENVÍO LA GUÍA</div>
        </In>
      </div>
    </div>
  );
};
