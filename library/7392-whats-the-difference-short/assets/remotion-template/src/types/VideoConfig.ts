import type { Caption } from "@remotion/captions";

export type SceneTransitionType =
  | "none"
  | "cut"
  | "fade"
  | "crossfade"
  | "slide-left"
  | "slide-right"
  | "zoom-in"
  | "pop";

export type SceneTransition = {
  type: SceneTransitionType;
  durationInSeconds?: number;
};

export type SceneMotion =
  | { type: "zoom"; from?: number; to?: number }
  | {
      type: "pan";
      fromX?: number;
      fromY?: number;
      toX?: number;
      toY?: number;
    };

export type VideoScene = {
  id?: string;
  image: string;
  durationInSeconds: number;
  fit?: "cover" | "contain" | "fill";
  transition?: SceneTransition;
  motion?: SceneMotion;
};

export type VoiceoverConfig = {
  src: string;
  startAtSeconds?: number;
  volume?: number;
  playbackRate?: number;
  optional?: boolean;
};

export type CaptionStyle = {
  bottom?: number;
  fontSize?: number;
  textColor?: string;
  backgroundColor?: string;
};

export type VideoConfig = {
  id: string;
  title: string;
  fps: number;
  width: number;
  height: number;
  scenes: VideoScene[];
  audio?: VoiceoverConfig;
  captionsEnabled?: boolean;
  captions?: Caption[];
  captionStyle?: CaptionStyle;
};

export type ImageSequenceShortProps = {
  config: VideoConfig;
};
