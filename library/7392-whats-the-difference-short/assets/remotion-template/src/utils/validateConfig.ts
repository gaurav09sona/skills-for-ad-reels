import type { VideoConfig } from "../types/VideoConfig";
import { getTransitionDurationInFrames, secondsToFrames } from "./timeline";

export const validateVideoConfig = (config: VideoConfig): void => {
  if (!config.id.trim()) throw new Error("Video config requires an id.");
  if (!Number.isFinite(config.fps) || config.fps <= 0)
    throw new Error("fps must be positive.");
  if (!Number.isInteger(config.width) || config.width <= 0)
    throw new Error("width must be a positive integer.");
  if (!Number.isInteger(config.height) || config.height <= 0)
    throw new Error("height must be a positive integer.");
  if (config.scenes.length === 0)
    throw new Error("At least one scene is required.");

  config.scenes.forEach((scene, index) => {
    if (!scene.image.trim())
      throw new Error(`Scene ${index + 1} requires an image.`);
    if (
      !Number.isFinite(scene.durationInSeconds) ||
      scene.durationInSeconds <= 0
    ) {
      throw new Error(`Scene ${index + 1} duration must be positive.`);
    }
    const transitionFrames = getTransitionDurationInFrames(scene, config.fps);
    const sceneFrames = secondsToFrames(scene.durationInSeconds, config.fps);
    const previous = config.scenes[index - 1];
    if (
      transitionFrames >= sceneFrames ||
      (previous &&
        transitionFrames >=
          secondsToFrames(previous.durationInSeconds, config.fps))
    ) {
      throw new Error(
        `Scene ${index + 1} transition must be shorter than both adjacent scenes.`,
      );
    }
  });

  if (config.audio) {
    if (!config.audio.src.trim()) throw new Error("Audio src cannot be empty.");
    if ((config.audio.volume ?? 1) < 0)
      throw new Error("Audio volume cannot be negative.");
    if ((config.audio.playbackRate ?? 1) <= 0)
      throw new Error("Audio playback rate must be positive.");
    if ((config.audio.startAtSeconds ?? 0) < 0)
      throw new Error("Audio start offset cannot be negative.");
  }
};
