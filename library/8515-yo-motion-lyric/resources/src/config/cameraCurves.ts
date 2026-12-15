import { Easing } from 'remotion';
import timing from '../data/timing.json';

export type CubicBezierTuple = readonly [number, number, number, number];

/**
 * 6 Standard After Effects / Alight Motion Speed Graph Curves.
 */
export const CAMERA_CURVES = {
  EXPO_OUT: [0.16, 1, 0.3, 1] as CubicBezierTuple,
  EXPO_IN_OUT: [0.87, 0, 0.13, 1] as CubicBezierTuple,
  BACK_OUT: [0.34, 1.56, 0.64, 1] as CubicBezierTuple,
  EXPO_IN: [0.7, 0, 0.84, 0] as CubicBezierTuple,
  QUART_OUT: [0.22, 1, 0.36, 1] as CubicBezierTuple,
  LINEAR: [0, 0, 1, 1] as CubicBezierTuple,
} as const;

export const toEasing = (tuple: CubicBezierTuple) =>
  Easing.bezier(tuple[0], tuple[1], tuple[2], tuple[3]);

export const CURVE_EASINGS = {
  EXPO_OUT: toEasing(CAMERA_CURVES.EXPO_OUT),
  EXPO_IN_OUT: toEasing(CAMERA_CURVES.EXPO_IN_OUT),
  BACK_OUT: toEasing(CAMERA_CURVES.BACK_OUT),
  EXPO_IN: toEasing(CAMERA_CURVES.EXPO_IN),
  QUART_OUT: toEasing(CAMERA_CURVES.QUART_OUT),
  LINEAR: toEasing(CAMERA_CURVES.LINEAR),
} as const;

/** Driven dynamically from `src/data/timing.json` (fallback 120 BPM). */
export const SONG_BPM: number =
  typeof (timing as { bpm?: number }).bpm === 'number'
    ? (timing as { bpm: number }).bpm
    : 120;

export interface PoseOffset {
  x?: number;
  y?: number;
  scale?: number;
  rotateX?: number;
  rotateY?: number;
  rotateZ?: number;
}

export interface CameraKeyframeSegment {
  frame: number;
  x: number;
  y: number;
  scale: number;
  rotateX: number;
  rotateY: number;
  rotateZ: number;
  mode: 'hold' | 'ramp' | 'whip';
  freq?: number;
  damping?: number;
  cut?: boolean;
  entryFrom?: PoseOffset;
}
