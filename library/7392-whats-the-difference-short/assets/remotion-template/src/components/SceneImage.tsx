import {
  AbsoluteFill,
  Easing,
  Img,
  interpolate,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import type { SceneTransitionType, VideoScene } from "../types/VideoConfig";
import { resolveAssetSource } from "../utils/assets";

type SceneImageProps = {
  scene: VideoScene;
  durationInFrames: number;
  transitionDurationInFrames: number;
  nextTransitionType?: SceneTransitionType;
  nextTransitionDurationInFrames: number;
};

export const SceneImage: React.FC<SceneImageProps> = ({
  scene,
  durationInFrames,
  transitionDurationInFrames,
  nextTransitionType,
  nextTransitionDurationInFrames,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const type = scene.transition?.type ?? "cut";
  const entranceFrames = Math.max(
    1,
    transitionDurationInFrames || Math.round(0.2 * fps),
  );
  const entranceProgress = interpolate(frame, [0, entranceFrames], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.bezier(0.16, 1, 0.3, 1),
  });
  const exitOpacity =
    nextTransitionType === "crossfade" && nextTransitionDurationInFrames > 0
      ? interpolate(
          frame,
          [durationInFrames - nextTransitionDurationInFrames, durationInFrames],
          [1, 0],
          { extrapolateLeft: "clamp", extrapolateRight: "clamp" },
        )
      : 1;
  const entranceOpacity =
    type === "fade" || type === "crossfade" ? entranceProgress : 1;
  const motionProgress = interpolate(
    frame,
    [0, Math.max(1, durationInFrames - 1)],
    [0, 1],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" },
  );
  const motionScale =
    scene.motion?.type === "zoom"
      ? interpolate(
          motionProgress,
          [0, 1],
          [scene.motion.from ?? 1, scene.motion.to ?? 1.03],
        )
      : 1;
  const entranceScale =
    type === "pop"
      ? interpolate(entranceProgress, [0, 0.7, 1], [0.92, 1.015, 1])
      : type === "zoom-in"
        ? interpolate(entranceProgress, [0, 1], [1.06, 1])
        : 1;
  const panX =
    scene.motion?.type === "pan"
      ? interpolate(
          motionProgress,
          [0, 1],
          [scene.motion.fromX ?? 0, scene.motion.toX ?? 0],
        )
      : 0;
  const panY =
    scene.motion?.type === "pan"
      ? interpolate(
          motionProgress,
          [0, 1],
          [scene.motion.fromY ?? 0, scene.motion.toY ?? 0],
        )
      : 0;
  const slideX =
    type === "slide-left"
      ? interpolate(entranceProgress, [0, 1], [100, 0])
      : type === "slide-right"
        ? interpolate(entranceProgress, [0, 1], [-100, 0])
        : 0;

  return (
    <AbsoluteFill style={{ backgroundColor: "#000", overflow: "hidden" }}>
      <Img
        src={resolveAssetSource(scene.image)}
        style={{
          width: "100%",
          height: "100%",
          objectFit: scene.fit ?? "cover",
          opacity: entranceOpacity * exitOpacity,
          scale: motionScale * entranceScale,
          translate: `${slideX + panX}% ${panY}%`,
        }}
      />
    </AbsoluteFill>
  );
};
