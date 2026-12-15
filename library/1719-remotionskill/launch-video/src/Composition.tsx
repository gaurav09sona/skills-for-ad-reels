import {Composition} from "remotion";
import {LaunchVideo} from "./LaunchVideo";
import {ProductLaunchVideo, productVideos} from "./ProductLaunchVideo";
import {VIDEO} from "./tokens";

export const MyComposition = () => {
  return (
    <>
      <Composition
        id="LaunchVideo"
        component={LaunchVideo}
        durationInFrames={VIDEO.durationInFrames}
        fps={VIDEO.fps}
        width={VIDEO.width}
        height={VIDEO.height}
      />
      <Composition
        id="ProductLaunch"
        component={ProductLaunchVideo}
        durationInFrames={360}
        fps={VIDEO.fps}
        width={VIDEO.width}
        height={VIDEO.height}
        defaultProps={productVideos[0]}
      />
    </>
  );
};
