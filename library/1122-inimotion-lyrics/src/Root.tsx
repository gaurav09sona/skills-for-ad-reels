import React from "react";
import { Composition, Folder } from "remotion";
import {
  DEFAULT_FPS,
  DEFAULT_HEIGHT,
  DEFAULT_WIDTH,
} from "./kits/inimotion-lyrics";
import {
  DEMO_DURATION_FRAMES,
  DemoShowcase,
} from "./examples/demo-showcase/DemoShowcase";

export const RemotionRoot: React.FC = () => {
  return (
    <Folder name="lyric">
      <Composition
        id="DemoShowcase"
        component={DemoShowcase}
        durationInFrames={DEMO_DURATION_FRAMES}
        fps={DEFAULT_FPS}
        width={DEFAULT_WIDTH}
        height={DEFAULT_HEIGHT}
      />
    </Folder>
  );
};
