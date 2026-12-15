import React from 'react';
import { Composition } from 'remotion';
import { MainComposition } from './Composition';
import { VIDEO_CONFIG } from './styles/theme';

export const RemotionRoot: React.FC = () => {
  return (
    <Composition
      id="MotionLirik"
      component={MainComposition}
      durationInFrames={VIDEO_CONFIG.durationInFrames}
      fps={VIDEO_CONFIG.fps}
      width={VIDEO_CONFIG.width}
      height={VIDEO_CONFIG.height}
    />
  );
};
