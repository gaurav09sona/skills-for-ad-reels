import React from "react";
import { Composition } from "remotion";
import { Film, SCENE_COMPONENTS } from "./Film";
import { FPS, W, H } from "./theme";
import { SCENES, TOTAL_FRAMES } from "./timeline";

export const RemotionRoot: React.FC = () => (
  <>
    <Composition id="Film" component={Film} durationInFrames={TOTAL_FRAMES} fps={FPS} width={W} height={H} />
    {SCENES.map((scene) => <Composition key={scene.id} id={scene.id} component={SCENE_COMPONENTS[scene.id]}
      durationInFrames={scene.dur} fps={FPS} width={W} height={H} />)}
  </>
);
