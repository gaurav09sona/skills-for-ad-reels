import React from 'react';
import {Audio, Video} from '@remotion/media';
import {AbsoluteFill, Sequence, Track, interpolate, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {SeamCaptions} from './Captions';
import {CLIPS, HOLD, SPEECH_END, clipF, outF, spanF} from './cut';
import {C, E, STAGE_H, W, mix, p} from './lib';
import {MascotTrack} from './Mascot';
import {Agente, Funciona, Hook, Repo} from './scenes/Open';
import {Agencia, Horas} from './scenes/Problem';
import {Analiza, Busca, Correos, NoTermina} from './scenes/How';
import {Pipeline} from './scenes/Pipeline';
import {Config, Cta, EndCard, Gratis, Suscripcion} from './scenes/Close';

const SPEAKER = staticFile('speaker.mp4'); // graded + cleaned + -14 LUFS master of the raw take
const PANEL_H = 1920 - STAGE_H;

// One kept take. `punch` alternates framing across jump cuts; `punches` (local s) are hard punch cuts inside a
// take (framing changes, audio runs on); `zoomAt` (local s) adds an animated push on a punch line.
const Shot: React.FC<{
  name: string;
  from: number;
  trimBefore: number;
  durationInFrames: number;
  punch: number;
  punches?: [number, number][];
  zoomAt?: number;
}> = ({name, from, trimBefore, durationInFrames, punch, punches, zoomAt}) => (
  <Sequence name={name} from={from} durationInFrames={durationInFrames}>
    <ShotInner trimBefore={trimBefore} durationInFrames={durationInFrames} punch={punch} punches={punches} zoomAt={zoomAt} />
  </Sequence>
);

const ShotInner: React.FC<{trimBefore: number; durationInFrames: number; punch: number; punches?: [number, number][]; zoomAt?: number}> = ({
  trimBefore,
  durationInFrames,
  punch: base,
  punches = [],
  zoomAt,
}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const punch = punches.reduce((v, [at, k]) => (frame / fps >= at ? k : v), base);
  const z = zoomAt === undefined ? 0 : p(frame / fps, zoomAt, 0.35, E.out);
  return (
    <AbsoluteFill style={{overflow: 'hidden'}}>
      <Video
        src={SPEAKER}
        trimBefore={trimBefore}
        // 2-frame fades kill clicks at the cuts
        volume={(f) => interpolate(f, [0, 2, durationInFrames - 3, durationInFrames], [0, 1, 1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'})}
        // raw 540x960 scaled x2; the crop hides the blown ceiling light
        style={{position: 'absolute', left: 0, top: -270, width: W, height: 1920, scale: String(punch * mix(1, 1.14, z)), transformOrigin: '50% 44%'}}
      />
    </AbsoluteFill>
  );
};

// Harvey's spots, in SOURCE seconds. Corner = the carrier position while scenes change around him.
const CORNER = {x: 120, y: 748, s: 0.72};
// Travel only ever runs LEFT (the current); arm raises are reactions fired on their cause's frame.
const MASCOT = [
  {at: 9.09, x: 905, y: 735, s: 1},
  {at: 25.4, x: 540, y: 740, s: 1.18},
  {at: 29.75, x: 540, y: 740, s: 1.18, arm: 1},
  {at: 33.135, ...CORNER},
  {at: 40.7, ...CORNER, arm: 1}, // "YA!"
  {at: 42.645, ...CORNER},
  {at: 104.85, ...CORNER, arm: 1}, // "una joya"
  {at: 116.02, ...CORNER},
  {at: 122.75, x: 150, y: 748, s: 1}, // grows in place for "open source"
  {at: 125.95, x: 150, y: 748, s: 1, arm: 1}, // "gratis"
  {at: 153.07, ...CORNER},
  {at: 154.15, ...CORNER, arm: 1}, // "comenta"
];

// Slams that kick the stage (source s, px). A decaying recoil fired on the impact frame — never an idle shake.
const IMPACTS: [number, number][] = [[5.59, 8], [13.35, 8], [13.91, 12], [40.76, 12], [105.39, 9], [124.21, 12], [126.05, 14]];

const Recoil: React.FC<{children: React.ReactNode}> = ({children}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  let y = 0;
  for (const [src, amp] of IMPACTS) {
    const dt = t - outF(src) / fps;
    if (dt >= 0 && dt < 0.4) y += amp * Math.exp(-dt * 14) * Math.cos(dt * 48);
  }
  return <div style={{position: 'absolute', inset: 0, translate: `0px ${y}px`}}>{children}</div>;
};

const SFX: [string, string, number, number][] = [
  // [track, file, frame, volume]
  ['w', 'whoosh', clipF(2) - 6, 0.28],
  ['w', 'whoosh', clipF(3) - 6, 0.28],
  ['w', 'whoosh', clipF(6) - 6, 0.28],
  ['w', 'whoosh', clipF(9) - 6, 0.28],
  ['w', 'whoosh', clipF(14) - 6, 0.3],
  ['w', 'whoosh', clipF(16) - 4, 0.34],
  ['w', 'whoosh', clipF(17) - 6, 0.3],
  ['w', 'whoosh', clipF(19) - 6, 0.28],
  ['w', 'whoosh', clipF(20) - 6, 0.28],
  ['w', 'whoosh', SPEECH_END - 4, 0.32],
  ['z', 'whoosh-short', clipF(1) - 3, 0.26],
  ['z', 'whoosh-short', outF(13.91), 0.26],
  ['z', 'whoosh-short', outF(73.45), 0.28],
  ['z', 'whoosh-short', outF(104.9), 0.28],
  ['z', 'whoosh-short', outF(124.21), 0.26],
  ['z', 'whoosh-short', outF(154.2), 0.26],
  ['p', 'pop', outF(4.95), 0.26],
  ['p', 'pop', outF(5.59), 0.38],
  ['p', 'pop', outF(10.71), 0.26],
  ['p', 'pop', outF(11.91), 0.36],
  ['p', 'pop', outF(13.35), 0.38],
  ['p', 'pop', outF(28.38), 0.3],
  ['p', 'pop', outF(29.9), 0.28],
  ['p', 'pop', outF(37.72), 0.24],
  ['p', 'pop', outF(38.6), 0.24],
  ['p', 'pop', outF(44.19), 0.26],
  ['p', 'pop', outF(45.06), 0.26],
  ['p', 'pop', outF(48.8), 0.26],
  ['p', 'pop', outF(54.77), 0.24],
  ['p', 'pop', outF(56.37), 0.3],
  ['p', 'pop', outF(62.53), 0.26],
  ['p', 'pop', outF(66.48), 0.26],
  ['p', 'pop', outF(69.9), 0.26],
  ['p', 'pop', outF(86.17), 0.3],
  ['p', 'pop', outF(104.91), 0.38],
  ['p', 'pop', outF(105.39), 0.34],
  ['p', 'pop', outF(117.1), 0.26],
  ['p', 'pop', outF(118.3), 0.26],
  ['p', 'pop', outF(126.05), 0.4],
  ['p', 'pop', outF(154.62), 0.26],
  ['p', 'pop', outF(155.66), 0.3],
  ['y', 'pop', outF(40.04), 0.22],
  ['y2', 'pop', outF(40.2), 0.22],
  ['y', 'pop', outF(40.44), 0.24],
  ['y2', 'pop', outF(40.6), 0.26],
  ['y', 'pop', outF(40.76), 0.36],
  ['c', 'mouse-click', outF(81.79), 0.45],
  ['c', 'mouse-click', outF(119.08), 0.45],
  ['s', 'switch', clipF(17), 0.32],
  ['d', 'ding', outF(91.3), 0.3],
];

const EXT: Record<string, string> = {whoosh: 'mp3', 'whoosh-short': 'mp3', pop: 'mp3', 'mouse-click': 'wav', switch: 'wav', ding: 'wav'};
// File lengths in frames (ffprobe). Studio rejects overlapping items on one <Track>.
const LEN: Record<string, number> = {whoosh: 18, 'whoosh-short': 18, pop: 22, 'mouse-click': 12, switch: 10, ding: 42};
const NAMES: Record<string, string> = {w: 'whoosh', z: 'zoom', p: 'pop', y: 'ya', y2: 'ya', c: 'click', s: 'switch', d: 'ding'};

// Each sound goes on the first lane of its group that is free at its start frame.
const LANES = (() => {
  const lanes: {name: string; end: number; items: typeof SFX}[] = [];
  for (const s of [...SFX].sort((a, b) => a[2] - b[2])) {
    const group = NAMES[s[0]];
    const end = s[2] + LEN[s[1]];
    const lane = lanes.find((l) => l.name.startsWith(`SFX ${group}`) && l.end <= s[2]);
    if (lane) {
      lane.items.push(s);
      lane.end = end;
    } else {
      const n = lanes.filter((l) => l.name.startsWith(`SFX ${group}`)).length;
      lanes.push({name: `SFX ${group}${n ? ` ${n + 1}` : ''}`, end, items: [s]});
    }
  }
  return lanes;
})();

export const Reel: React.FC = () => {
  return (
    <AbsoluteFill style={{background: C.cream}}>
      {/* speaker — bottom of the split */}
      <div style={{position: 'absolute', left: 0, top: STAGE_H, width: W, height: PANEL_H, overflow: 'hidden', background: '#000'}}>
        <Track name="Speaker">
          {CLIPS.map((c) => (
            <Shot key={c.name} name={c.name} from={c.from} trimBefore={c.trimBefore} durationInFrames={c === CLIPS[CLIPS.length - 1] ? c.dur + HOLD : c.dur} punch={c.punch} punches={c.punches?.map(([at, k]) => [at - c.start, k] as [number, number])} zoomAt={c.zoomAt === undefined ? undefined : c.zoomAt - c.start} />
          ))}
        </Track>
      </div>

      {/* graphics stage — top of the split */}
      <div style={{position: 'absolute', left: 0, top: 0, width: W, height: STAGE_H, overflow: 'hidden'}}>
        <Recoil>
        <Track name="Stage">
          <Sequence name="Hook" from={clipF(0)} durationInFrames={spanF(0, 1)}><Hook /></Sequence>
          <Sequence name="Repo" from={clipF(2)} durationInFrames={spanF(2, 2)}><Repo /></Sequence>
          <Sequence name="Agente" from={clipF(3)} durationInFrames={spanF(3, 4)}><Agente /></Sequence>
          <Sequence name="Cómo funciona" from={clipF(5)} durationInFrames={spanF(5, 5)}><Funciona /></Sequence>
          <Sequence name="Tu agencia" from={clipF(6)} durationInFrames={spanF(6, 6)}><Agencia /></Sequence>
          <Sequence name="Horas" from={clipF(7)} durationInFrames={spanF(7, 8)}><Horas /></Sequence>
          <Sequence name="Busca" from={clipF(9)} durationInFrames={spanF(9, 9)}><Busca /></Sequence>
          <Sequence name="Analiza" from={clipF(10)} durationInFrames={spanF(10, 10)}><Analiza /></Sequence>
          <Sequence name="Correos" from={clipF(11)} durationInFrames={spanF(11, 12)}><Correos /></Sequence>
          <Sequence name="No termina" from={clipF(13)} durationInFrames={spanF(13, 13)}><NoTermina /></Sequence>
          <Sequence name="Suscripción" from={clipF(17)} durationInFrames={spanF(17, 17)}><Suscripcion /></Sequence>
          <Sequence name="Configurar" from={clipF(18)} durationInFrames={spanF(18, 18)}><Config /></Sequence>
          <Sequence name="Gratis" from={clipF(19)} durationInFrames={spanF(19, 19)}><Gratis /></Sequence>
          <Sequence name="CTA" from={clipF(20)} durationInFrames={spanF(20, 20) + HOLD}><Cta /></Sequence>
        </Track>
        <Sequence name="Harvey (mascot)"><MascotTrack keys={MASCOT} enterAt={11.91} /></Sequence>
        </Recoil>
      </div>

      {/* clips 13–15: pipeline, grows to full frame on "reuniones" */}
      <Sequence name="Pipeline (takeover)" from={clipF(14)} durationInFrames={spanF(14, 16)}><Pipeline /></Sequence>

      <SeamCaptions />
      <Sequence name="End card" from={SPEECH_END}><EndCard /></Sequence>

      {LANES.map((lane) => (
        <Track key={lane.name} name={lane.name}>
          {lane.items.map(([, file, from, volume]) => (
            <Audio key={from} name={`${file} @${from}`} src={staticFile(`sfx/${file}.${EXT[file]}`)} from={from} durationInFrames={LEN[file]} volume={volume} />
          ))}
        </Track>
      ))}
    </AbsoluteFill>
  );
};
