import React from 'react';
import {Composition} from 'remotion';
import {LlmmExplainer, TOTAL_FRAMES} from './LlmmExplainer';
import {LlmmExplainer30s, TOTAL_30S} from './LlmmExplainer30s';
import {FPS} from './theme';

export const Root: React.FC = () => (
  <>
    <Composition
      id="LlmmExplainer"
      component={LlmmExplainer}
      durationInFrames={TOTAL_FRAMES}
      fps={FPS}
      width={1920}
      height={1080}
    />
    <Composition
      id="LlmmExplainer30s"
      component={LlmmExplainer30s}
      durationInFrames={TOTAL_30S}
      fps={FPS}
      width={1920}
      height={1080}
    />
  </>
);
