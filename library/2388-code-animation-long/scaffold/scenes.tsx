import React from 'react';
import {AbsoluteFill} from 'remotion';

export type Locale = 'en' | 'ta';
export type Localized = Record<Locale, string>;
export type SceneProps = {
  frame: number;
  duration: number;
  locale: Locale;
  text?: Localized;
};

const progress = (frame: number, duration: number) =>
  Math.max(0, Math.min(1, frame / Math.max(1, duration - 1)));

const Figure = ({pose}: {pose: number}) => (
  <g transform="translate(650 860)" strokeLinecap="round" strokeLinejoin="round">
    <ellipse rx="104" ry="14" fill="#101328" opacity=".5" />
    <path d="M-42-158L-52-12H-84M43-158L46-12H76" fill="none" stroke="#22263e" strokeWidth="34" />
    <path d="M-55-295Q0-321 55-295L71-149H-70Z" fill="#477976" stroke="#254953" strokeWidth="4" />
    <path d="M-49-275L-101-209L-81-159" fill="none" stroke="#3d6d70" strokeWidth="23" />
    <g transform={`rotate(${-43 * pose} 49 -277)`}>
      <path d="M49-277L101-235L141-239" fill="none" stroke="#85a99a" strokeWidth="22" />
      <circle cx="145" cy="-240" r="12" fill="#c28168" />
    </g>
    <g transform={`rotate(${-4 * pose} 0 -305)`}>
      <path d="M-24-323h46v33h-46Z" fill="#925b56" />
      <path d="M-47-373Q-50-426 10-425Q58-424 49-365L59-351L44-347Q32-316-1-323Q-46-322-47-373Z" fill="#c98c73" />
      <path d="M-48-359Q-71-429-8-440Q45-444 52-402Q11-419-19-378L-24-353Z" fill="#29253a" />
      <path d="M26-376l14-1M36-343l9-2" fill="none" stroke="#543946" strokeWidth="4" />
    </g>
  </g>
);

const Stage: React.FC<SceneProps> = ({frame, duration}) => {
  const u = progress(frame, duration);
  const pose = 0.5 - 0.5 * Math.cos(Math.PI * Math.min(1, u * 1.6));
  return (
    <svg width="1920" height="1080" viewBox="0 0 1920 1080">
      <defs>
        <linearGradient id="sky" x2="0%" y2="100%">
          <stop stopColor="#182441" />
          <stop offset=".7" stopColor="#875e70" />
          <stop offset="1" stopColor="#e7aa82" />
        </linearGradient>
        <radialGradient id="halo">
          <stop stopColor="#ffdab0" stopOpacity=".68" />
          <stop offset="1" stopColor="#ffdab0" stopOpacity="0" />
        </radialGradient>
      </defs>
      <path d="M0 0H1920V1080H0Z" fill="url(#sky)" />
      <ellipse cx={1350 - u * 90} cy="420" rx="450" ry="350" fill="url(#halo)" />
      <g transform={`translate(${-55 * u} 0)`}>
        <path d="M-400 735L236 476L522 624L880 447L1142 638L1480 486L2320 727V1080H-400Z" fill="#4d4d67" />
        <path d="M-400 797Q280 585 675 740T2320 726V1080H-400Z" fill="#3d4258" />
      </g>
      <path d="M0 865Q510 786 1160 846T1920 820V1080H0Z" fill="#505a67" />
      <Figure pose={pose} />
      <path d={`M${1900 - u * 110} 1080l70-270 55 270Z`} fill="#242e48" opacity=".72" />
    </svg>
  );
};

const Diagram: React.FC<SceneProps> = ({frame, duration}) => {
  const u = progress(frame, duration);
  return (
    <svg width="1920" height="1080" viewBox="0 0 1920 1080">
      <path d="M0 0H1920V1080H0Z" fill="#17243c" />
      <circle cx="960" cy="500" r="273" fill="#203955" stroke="#4d6880" strokeWidth="4" />
      <circle cx="960" cy="500" r="222" fill="none" stroke="#d9a77b" strokeWidth="12"
        pathLength="1" strokeDasharray={`${Math.min(1, u * 1.6)} 1`} transform="rotate(-90 960 500)" />
      {Array.from({length: 12}, (_, n) => {
        const angle = n * Math.PI / 6;
        return <circle key={n} cx={960 + Math.cos(angle) * 273} cy={500 + Math.sin(angle) * 273}
          r="13" fill={n / 12 <= u ? '#e6bb8e' : '#587d8d'} />;
      })}
    </svg>
  );
};

export const Card: React.FC<SceneProps> = ({frame, duration, text, locale}) => (
  <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', background: '#17243c',
    textAlign: 'center', color: '#fff1d9', fontSize: 76, fontWeight: 700}}>
    <div style={{maxWidth: '82%', lineHeight: 1.23, opacity: Math.min(1, progress(frame, duration) * 6 + .12)}}>
      {text?.[locale]}
      <div style={{width: 132, height: 4, margin: '32px auto 0', background: '#e8b98d'}} />
    </div>
  </AbsoluteFill>
);

export const scenes: Record<string, React.FC<SceneProps>> = {stage: Stage, diagram: Diagram, card: Card};
