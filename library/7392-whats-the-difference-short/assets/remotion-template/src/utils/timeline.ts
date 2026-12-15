import type {
  SceneTransitionType,
  VideoConfig,
  VideoScene,
} from "../types/VideoConfig";

const overlappingTransitions = new Set<SceneTransitionType>([
  "fade",
  "crossfade",
  "slide-left",
  "slide-right",
]);

export const secondsToFrames = (seconds: number, fps: number): number =>
  Math.max(1, Math.round(seconds * fps));

export const getTransitionDurationInFrames = (
  scene: VideoScene,
  fps: number,
): number => {
  const type = scene.transition?.type ?? "cut";
  return overlappingTransitions.has(type)
    ? secondsToFrames(scene.transition?.durationInSeconds ?? 0.18, fps)
    : 0;
};

export type TimelineScene = {
  scene: VideoScene;
  startFrame: number;
  durationInFrames: number;
  transitionDurationInFrames: number;
  nextTransitionType?: SceneTransitionType;
  nextTransitionDurationInFrames: number;
};

export const buildTimeline = (config: VideoConfig): TimelineScene[] => {
  let cursor = 0;
  return config.scenes.map((scene, index) => {
    const durationInFrames = secondsToFrames(
      scene.durationInSeconds,
      config.fps,
    );
    const transitionDurationInFrames =
      index === 0 ? 0 : getTransitionDurationInFrames(scene, config.fps);
    const startFrame = cursor - transitionDurationInFrames;
    cursor = startFrame + durationInFrames;
    const nextScene = config.scenes[index + 1];
    return {
      scene,
      startFrame,
      durationInFrames,
      transitionDurationInFrames,
      nextTransitionType: nextScene?.transition?.type,
      nextTransitionDurationInFrames: nextScene
        ? getTransitionDurationInFrames(nextScene, config.fps)
        : 0,
    };
  });
};

export const getVideoDurationInFrames = (config: VideoConfig): number => {
  const timeline = buildTimeline(config);
  const lastScene = timeline[timeline.length - 1];
  return lastScene ? lastScene.startFrame + lastScene.durationInFrames : 1;
};
