import React from "react";
import { AbsoluteFill, Audio, Sequence, getStaticFiles, staticFile } from "remotion";
import { C } from "./theme";
import { SCENES, SceneId } from "./timeline";
import S1 from "./scenes/S1";
import S2 from "./scenes/S2";
import S3 from "./scenes/S3";

export const SCENE_COMPONENTS = { S1, S2, S3 } satisfies Record<SceneId, React.FC>;

export const Film: React.FC = () => (
  <AbsoluteFill style={{ background: C.dark }}>
    {SCENES.map((scene) => {
      const Component = SCENE_COMPONENTS[scene.id];
      return <Sequence key={scene.id} from={scene.from} durationInFrames={scene.dur} name={scene.name}>
        <Component />
      </Sequence>;
    })}
    {getStaticFiles().some((file) => file.name === "score.wav") && <Audio src={staticFile("score.wav")} />}
  </AbsoluteFill>
);
