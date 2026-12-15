import React from 'react';
import {AbsoluteFill, Composition, OffthreadVideo, registerRoot, staticFile} from 'remotion';
import {Captions} from './captions';
import {C, FPS, fontFamily, useT} from './kit';
import {SCENES} from './scenes';
import SHOTS from './shots.json';
import VIDEO from './video.json';

export type Mode = 'split' | 'graphics' | 'broll' | 'face';
export type Shot = {id: string; t0: number; t1: number; mode: Mode; desc: string};

/** The speaker, framed once from video.json (faceX/faceY) and never punched in. Covers its box with no empty edges. */
const Cam: React.FC<{top: number; h: number; faceAt: number}> = ({top, h, faceAt}) => {
  const {src, w: vw, h: vh, faceX, faceY} = VIDEO as {src: string; w: number; h: number; faceX: number; faceY: number};
  const s = Math.max(1080 / vw, h / vh);
  const W = vw * s, H = vh * s;
  const x = Math.min(0, Math.max(1080 - W, 540 - faceX * W));
  const y = Math.min(0, Math.max(h - H, faceAt * h - faceY * H));
  return (
    <div style={{position: 'absolute', left: 0, top, width: 1080, height: h, overflow: 'hidden', background: '#000'}}>
      {src ? (
        <OffthreadVideo muted src={staticFile(src)} style={{position: 'absolute', left: x, top: y, width: W, height: H, maxWidth: 'none'}} />
      ) : (
        <Placeholder w={1080} h={h} faceAt={faceAt} />
      )}
    </div>
  );
};

/** Stand-in speaker for demos and for building scenes before the footage is cut. */
const Placeholder: React.FC<{w: number; h: number; faceAt: number}> = ({w, h, faceAt}) => {
  const cy = h * faceAt, r = 150;
  return (
    <svg width={w} height={h} style={{display: 'block', background: 'linear-gradient(180deg,#3A3F4A,#23262D)'}}>
      <defs><linearGradient id="ph" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stopColor="#8B93A3" /><stop offset="1" stopColor="#5E6574" /></linearGradient></defs>
      <circle cx={w / 2} cy={cy} r={r} fill="url(#ph)" />
      <path d={`M${w / 2 - 420} ${h + 40} C${w / 2 - 400} ${cy + 260} ${w / 2 - 230} ${cy + 200} ${w / 2} ${cy + 200} S${w / 2 + 400} ${cy + 260} ${w / 2 + 420} ${h + 40}Z`} fill="url(#ph)" />
    </svg>
  );
};

const Reel: React.FC = () => {
  const t = useT();
  const shots = SHOTS as Shot[];
  const shot = shots.find((s) => t >= s.t0 && t < s.t1) ?? shots[shots.length - 1];
  const Scene = SCENES[shot.id];
  return (
    <AbsoluteFill style={{background: C.bg, fontFamily, color: C.ink}}>
      {shot.mode === 'split' && <Cam top={960} h={960} faceAt={0.4} />}
      {shot.mode === 'face' && <Cam top={0} h={1920} faceAt={0.27} />}
      {Scene && <Scene t={t} />}
      <Captions t={t} />
    </AbsoluteFill>
  );
};

const frames = Math.round((VIDEO as {dur: number}).dur * FPS);
registerRoot(() => <Composition id="Reel" component={Reel} width={1080} height={1920} fps={FPS} durationInFrames={frames} />);
