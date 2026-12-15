import { Audio } from "@remotion/media";
import { AbsoluteFill, Sequence } from "remotion";
import { Captions } from "../components/Captions";
import { SceneImage } from "../components/SceneImage";
import type { ImageSequenceShortProps } from "../types/VideoConfig";
import { resolveAssetSource } from "../utils/assets";
import { buildTimeline } from "../utils/timeline";

export const ImageSequenceShort: React.FC<ImageSequenceShortProps> = ({
  config,
}) => {
  const timeline = buildTimeline(config);
  return (
    <AbsoluteFill style={{ backgroundColor: "#000" }}>
      {timeline.map((item, index) => (
        <Sequence
          key={item.scene.id ?? `${item.scene.image}-${index}`}
          from={item.startFrame}
          durationInFrames={item.durationInFrames}
        >
          <SceneImage {...item} />
        </Sequence>
      ))}

      {config.audio && !config.audio.optional ? (
        <Sequence
          from={Math.round((config.audio.startAtSeconds ?? 0) * config.fps)}
        >
          <Audio
            src={resolveAssetSource(config.audio.src)}
            volume={() => config.audio?.volume ?? 1}
            playbackRate={config.audio.playbackRate ?? 1}
          />
        </Sequence>
      ) : null}

      {config.captionsEnabled && config.captions?.length ? (
        <Captions captions={config.captions} style={config.captionStyle} />
      ) : null}
    </AbsoluteFill>
  );
};
