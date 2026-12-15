import React from 'react';
import {Img, spring, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';

export type PaperLayerRole = 'primary' | 'secondary' | 'tertiary';

export type PaperCollageLayerSpec = {
  id: string;
  src: string;
  x: number;
  y: number;
  width: number;
  delay: number;
  role: PaperLayerRole;
  direction: -1 | 1;
  zIndex: number;
  opacity?: number;
  flipX?: boolean;
  phase?: number;
};

const roleMotion: Record<
  PaperLayerRole,
  {distance: number; rise: number; startScale: number; duration: number}
> = {
  primary: {distance: 104, rise: 62, startScale: 0.84, duration: 42},
  secondary: {distance: 72, rise: 42, startScale: 0.9, duration: 36},
  tertiary: {distance: 44, rise: 24, startScale: 0.95, duration: 30},
};

export const PaperCollageLayer: React.FC<{spec: PaperCollageLayerSpec}> = ({spec}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const motion = roleMotion[spec.role];
  const localFrame = frame - spec.delay;
  const entered =
    localFrame <= 0
      ? 0
      : spring({
          fps,
          frame: localFrame,
          durationInFrames: motion.duration,
          config: {damping: 18, stiffness: 150, mass: spec.role === 'primary' ? 1 : 0.8},
        });
  const idle =
    localFrame > 0 ? Math.sin(localFrame / 22 + (spec.phase ?? 0)) : 0;
  const scale = motion.startScale + (1 - motion.startScale) * entered;
  const translateX = spec.direction * motion.distance * (1 - entered);
  const translateY = motion.rise * (1 - entered) + idle * (spec.role === 'primary' ? 4 : 2.5);
  const rotate = spec.direction * 1.8 * (1 - entered) + idle * 0.35;

  return (
    <Img
      src={staticFile(spec.src)}
      style={{
        position: 'absolute',
        left: spec.x,
        top: spec.y,
        width: spec.width,
        height: 'auto',
        zIndex: spec.zIndex,
        opacity: entered * (spec.opacity ?? 1),
        transformOrigin: '50% 100%',
        transform: `translate(${translateX}px, ${translateY}px) rotate(${rotate}deg) scale(${scale}) scaleX(${spec.flipX ? -1 : 1})`,
        filter:
          'drop-shadow(0 3px 0 rgba(250,241,218,.65)) drop-shadow(0 20px 14px rgba(43,25,18,.34))',
      }}
    />
  );
};

