import { Composition } from "remotion";
import { Storyboarded } from "./Storyboarded";
import { Thumbnail } from "./Thumbnail";
import { DURATION_SEC, FPS, META, PRESET_DIMS } from "./lib";

const ASPECT = META.aspect || "16:9";
const [W, H] = PRESET_DIMS[ASPECT] || PRESET_DIMS["16:9"];

export const Root: React.FC = () => (
  <>
    <Composition id="Storyboarded" component={Storyboarded} durationInFrames={DURATION_SEC * FPS} fps={FPS} width={W} height={H} />
    <Composition id="Thumbnail" component={Thumbnail} durationInFrames={1} fps={1} width={1280} height={720} />
  </>
);
