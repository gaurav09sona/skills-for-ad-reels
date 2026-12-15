import React from 'react';
import {AbsoluteFill, Sequence} from 'remotion';
import {Scene, KenBurns} from './Scene';
import {
  Overlay1,
  Overlay2,
  Overlay3,
  Overlay4,
  Overlay5,
  Overlay6,
} from './overlays';
import {FPS} from './theme';

// 旁白实测时长（秒），场景时长 = 旁白 + 1.5s（0.3s 入 + 约 1.2s 尾部呼吸）
type SceneDef = {
  image: string;
  audio: string;
  voDuration: number;
  kenBurns: KenBurns;
  overlay?: React.ReactNode;
};

const SCENES: SceneDef[] = [
  {
    image: 'vintage_style_shot1_keyframe.png',
    audio: 'vo_shot1.mp3',
    voDuration: 18.5,
    kenBurns: {kind: 'zoomIn'},
    overlay: <Overlay1 />,
  },
  {
    image: 'vintage_style_shot2_rise.png',
    audio: 'vo_shot2.mp3',
    voDuration: 27.5,
    kenBurns: {kind: 'panRight'},
    overlay: <Overlay2 />,
  },
  {
    image: 'vintage_style_shot3_gap.png',
    audio: 'vo_shot3.mp3',
    voDuration: 28.1,
    kenBurns: {kind: 'zoomOut'},
    overlay: <Overlay3 />,
  },
  {
    image: 'vintage_style_shot4_pricewar.png',
    audio: 'vo_shot4.mp3',
    voDuration: 21.7,
    kenBurns: {kind: 'zoomIn'},
    overlay: <Overlay4 />,
  },
  {
    image: 'vintage_style_shot5_crisis.png',
    audio: 'vo_shot5.mp3',
    voDuration: 33.6,
    kenBurns: {kind: 'panLeft'},
    overlay: <Overlay5 />,
  },
  {
    image: 'vintage_style_shot6_balance.png',
    audio: 'vo_shot6.mp3',
    voDuration: 24.9,
    kenBurns: {kind: 'zoomOut'},
    overlay: <Overlay6 />,
  },
];

export const sceneFrames = SCENES.map((s) =>
  Math.round((s.voDuration + 1.5) * FPS)
);

export const TOTAL_FRAMES = sceneFrames.reduce((a, b) => a + b, 0);

export const LlmmExplainer: React.FC = () => {
  let cursor = 0;
  return (
    <AbsoluteFill style={{background: '#111'}}>
      {SCENES.map((s, i) => {
        const from = cursor;
        const dur = sceneFrames[i];
        cursor += dur;
        return (
          <Sequence key={i} from={from} durationInFrames={dur}>
            <Scene
              image={s.image}
              audio={s.audio}
              kenBurns={s.kenBurns}
              overlay={s.overlay}
            />
          </Sequence>
        );
      })}
    </AbsoluteFill>
  );
};
