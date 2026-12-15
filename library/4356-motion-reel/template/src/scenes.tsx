import React from 'react';
import {Easing} from 'remotion';
import {C, Check, Composer, Full, Phone, Pop, Spinner, Top, Words, abs, card, count, ez, sp} from './kit';

// One component per shot id in shots.json. `t` = seconds on the program timeline; every `at` is a word time from words.json.
// These are the demo scenes ("I plan my whole week in ten minutes"). Replace them for each reel; keep the pattern.
type P = {t: number};

/* hook · face: stat chip over the speaker, counts up on "ten minutes" */
const Hook: React.FC<P> = ({t}) => (
  <Pop t={t} at={0.3} style={abs(190, 1290, {...card, width: 700, borderRadius: 52, padding: '30px 44px', display: 'flex', alignItems: 'center', gap: 30})}>
    <svg width={96} height={96} viewBox="0 0 40 40">
      <circle cx={20} cy={20} r={18} fill={C.tint} />
      <path d="M20 9 V20 L27 24" stroke={C.accent} strokeWidth={3.4} fill="none" strokeLinecap="round" transform={`rotate(${ez(t, 1.5, 2.2, 0, 300)} 20 20)`} />
    </svg>
    <div>
      <div style={{fontSize: 30, fontWeight: 500, color: C.grey}}>Weekly planning</div>
      <div style={{fontSize: 92, fontWeight: 700, letterSpacing: '-0.035em', lineHeight: 1.08, color: t < 2.1 ? C.accent : C.ink}}>
        {count(t, 1.5, 2.0, 0, 10)} <span style={{fontSize: 52, fontWeight: 600}}>min</span>
      </div>
    </div>
  </Pop>
);

/* dump · split: a phone note fills up line by line */
const TASKS = ['Reply to sponsors', 'Film Tuesday video', 'Gym x3', 'Pay invoices', 'Plan launch email', 'Call the bank', 'Groceries'];
const Dump: React.FC<P> = ({t}) => {
  const rise = sp(t, 2.45, {damping: 19, stiffness: 110});
  return (
    <Top t={t} a={2.4} b={5.7} push={0.06}>
      <div style={abs(230, 90 + (1 - rise) * 900)}>
        <Phone w={620} h={1240}>
          <div style={abs(44, 110, {fontSize: 54, fontWeight: 700, letterSpacing: '-0.035em'})}>This week</div>
          <div style={abs(46, 180, {fontSize: 24, color: C.grey})}>Sunday · brain dump</div>
          {TASKS.map((x, i) => (
            <Pop key={i} t={t} at={3.8 + i * 0.16} y={30} style={abs(44, 240 + i * 82, {display: 'flex', alignItems: 'center', gap: 18, fontSize: 34, fontWeight: 500})}>
              <span style={{width: 30, height: 30, borderRadius: 9, border: `3px solid ${C.grey}`}} />
              {x}
            </Pop>
          ))}
        </Phone>
      </div>
    </Top>
  );
};

/* three · graphics: three cards, the title lands word by word */
const PICKS = ['Film Tuesday video', 'Plan launch email', 'Gym x3'];
const Three: React.FC<P> = ({t}) => (
  <Full t={t} a={5.7} b={8.8}>
    <div style={abs(80, 420, {width: 920})}>
      <Words t={t} text="Pick the three that matter" times={[6.38, 6.69, 6.99, 7.29, 7.59]} />
    </div>
    {PICKS.map((x, i) => (
      <Pop key={i} t={t} at={7.0 + i * 0.22} bouncy style={abs(140, 1070 + i * 190, {...card, width: 800, height: 150, borderRadius: 40, display: 'flex', alignItems: 'center', gap: 30, padding: '0 40px'})}>
        <div style={{width: 64, height: 64, borderRadius: 32, background: C.accent, color: '#fff', fontSize: 34, fontWeight: 700, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>{i + 1}</div>
        <div style={{fontSize: 46, fontWeight: 600, letterSpacing: '-0.02em'}}>{x}</div>
      </Pop>
    ))}
  </Full>
);

/* calendar · split: time blocks drop onto the week */
const DAYS = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri'];
const BLOCKS = [{d: 1, y: 0, h: 2, l: 'Film', at: 9.44}, {d: 2, y: 3, h: 1.5, l: 'Launch email', at: 10.29}, {d: 0, y: 4, h: 1, l: 'Gym', at: 10.85}, {d: 3, y: 4, h: 1, l: 'Gym', at: 10.95}, {d: 4, y: 4, h: 1, l: 'Gym', at: 11.05}];
const Calendar: React.FC<P> = ({t}) => (
  <Top t={t} a={8.8} b={12.0}>
    <Pop t={t} at={8.85} style={abs(70, 120, {...card, width: 940, height: 760, borderRadius: 44, padding: 36})}>
      <div style={{display: 'flex', gap: 14, marginBottom: 18}}>
        {DAYS.map((d) => <div key={d} style={{flex: 1, textAlign: 'center', fontSize: 30, fontWeight: 600, color: C.grey}}>{d}</div>)}
      </div>
      <div style={{position: 'relative', height: 600, borderRadius: 24, background: 'repeating-linear-gradient(180deg,#F6F6F8 0 98px,#fff 98px 100px)'}}>
        {BLOCKS.map((b, i) => {
          const p = sp(t, b.at, {damping: 12, stiffness: 200});
          return (
            <div key={i} style={{position: 'absolute', left: 8 + b.d * 172, top: b.y * 100 + 6, width: 158, height: b.h * 100 - 12, borderRadius: 18, background: C.accent, color: '#fff',
              fontSize: 26, fontWeight: 600, padding: '14px 16px', boxSizing: 'border-box', opacity: ez(t, b.at, b.at + 0.1), transform: `translateY(${(1 - p) * -60}px)`}}>{b.l}</div>
          );
        })}
      </div>
    </Pop>
  </Top>
);

/* ai · split: composer types, send presses, a plan card answers */
const Ai: React.FC<P> = ({t}) => (
  <Top t={t} a={12.0} b={15.2} bg={C.bg}>
    <Pop t={t} at={12.05} style={abs(70, 200)}>
      <Composer t={t} text="Plan my week around these 3" t0={12.5} t1={13.6} press={13.8} />
    </Pop>
    <Pop t={t} at={14.0} style={abs(70, 400, {...card, width: 940, borderRadius: 44, padding: '34px 40px'})}>
      <div style={{display: 'flex', alignItems: 'center', gap: 16, fontSize: 30, fontWeight: 600, color: C.grey}}>
        {t < 14.4 ? <Spinner size={34} t={t} /> : <Check size={34} p={sp(t, 14.4)} />} Your week
      </div>
      {['Deep work mornings', 'Admin after 3pm', 'Friday is free'].map((x, i) => (
        <Pop key={i} t={t} at={14.45 + i * 0.15} y={20} style={{fontSize: 40, fontWeight: 600, marginTop: 18, letterSpacing: '-0.02em'}}>{x}</Pop>
      ))}
    </Pop>
  </Top>
);

/* cta · split: comment bar types the keyword, a DM lands */
const Cta: React.FC<P> = ({t}) => {
  const typed = 'PLAN'.slice(0, Math.round(ez(t, 17.0, 17.4, 0, 4, Easing.linear)));
  return (
    <Top t={t} a={16.6} b={19.8}>
      <Pop t={t} at={16.65} style={abs(70, 300, {...card, width: 940, height: 140, borderRadius: 70, display: 'flex', alignItems: 'center', padding: '0 26px 0 48px', gap: 20})}>
        <div style={{flex: 1, fontSize: 48, fontWeight: 600, color: typed ? C.ink : '#A9A9AE'}}>{typed || 'Add a comment…'}</div>
        <div style={{fontSize: 38, fontWeight: 700, color: typed.length === 4 ? C.accent : '#C4C4C9'}}>Post</div>
      </Pop>
      <Pop t={t} at={18.1} bouncy style={abs(170, 520, {...card, width: 740, borderRadius: 40, padding: '28px 34px', display: 'flex', gap: 24, alignItems: 'center'})}>
        <div style={{width: 84, height: 84, borderRadius: 24, background: C.accent}} />
        <div>
          <div style={{fontSize: 28, color: C.grey}}>New message</div>
          <div style={{fontSize: 40, fontWeight: 600, letterSpacing: '-0.02em'}}>Here's the template</div>
        </div>
      </Pop>
    </Top>
  );
};

export const SCENES: Record<string, React.FC<P>> = {hook: Hook, dump: Dump, three: Three, calendar: Calendar, ai: Ai, cta: Cta};
