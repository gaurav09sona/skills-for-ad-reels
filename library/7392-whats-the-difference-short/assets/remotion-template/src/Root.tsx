import "./index.css";
import type { CalculateMetadataFunction } from "remotion";
import { Composition } from "remotion";
import { ImageSequenceShort } from "./compositions/ImageSequenceShort";
import { videoRegistry } from "./generated/videoRegistry";
import type { ImageSequenceShortProps } from "./types/VideoConfig";
import { getVideoDurationInFrames } from "./utils/timeline";
import { validateVideoConfig } from "./utils/validateConfig";

const calculateMetadata: CalculateMetadataFunction<ImageSequenceShortProps> = ({
  props,
}) => {
  validateVideoConfig(props.config);
  return {
    durationInFrames: getVideoDurationInFrames(props.config),
    fps: props.config.fps,
    width: props.config.width,
    height: props.config.height,
    defaultOutName: `${props.config.id}.mp4`,
  };
};

export const RemotionRoot: React.FC = () => {
  return (
    <>
      {videoRegistry.map((video) => (
        <Composition
          key={video.id}
          id={video.id}
          component={ImageSequenceShort}
          durationInFrames={getVideoDurationInFrames(video)}
          fps={video.fps}
          width={video.width}
          height={video.height}
          defaultProps={{ config: video }}
          calculateMetadata={calculateMetadata}
        />
      ))}
    </>
  );
};
