import React from 'react';
import { AbsoluteFill, Easing, useCurrentFrame, useVideoConfig } from 'remotion';

export interface CameraWaypoint {
  /** Global frame number (60 fps) */
  frame: number;
  x: number;
  y: number;
  /** True 3D Z-axis dolly offset (positive moves world closer / camera flies forward!) */
  z?: number;
  scale: number;
  rotateX?: number;
  rotateY?: number;
  rotateZ?: number;
}

export interface SmoothCameraRigProps {
  children: React.ReactNode;
  waypoints: readonly CameraWaypoint[];
  /** Subtle continuous cinema lens air float (0..1, zero beat-pumping!) */
  floatAmount?: number;
  perspective?: number;
  backdropColor?: string;
  vignetteOpacity?: number;
}

interface Pose7 {
  x: number;
  y: number;
  z: number;
  lnScale: number;
  rx: number;
  ry: number;
  rz: number;
}

const toPose = (w: CameraWaypoint): Pose7 => ({
  x: w.x,
  y: w.y,
  z: w.z ?? 0,
  lnScale: Math.log(Math.max(0.25, w.scale)),
  rx: w.rotateX ?? 0,
  ry: w.rotateY ?? 0,
  rz: w.rotateZ ?? 0,
});

export const quintic = (u: number): number => {
  const t = Math.min(1, Math.max(0, u));
  return t * t * t * (t * (t * 6 - 15) + 10);
};

export const cinemaSwoosh = Easing.bezier(0.32, 0, 0.12, 1);
export const velvetGlide = Easing.bezier(0.22, 1, 0.36, 1);

/**
 * Non-uniform C1-continuous Cubic Hermite spline with constant-momentum flow.
 * Velocity NEVER stops dead at interior waypoints and transitions smoothly across spans.
 */
const evalHermiteChannel = (
  times: readonly number[],
  values: readonly number[],
  frame: number
): number => {
  const n = times.length;
  if (n === 0) return 0;
  if (n === 1 || frame <= times[0]) return values[0];
  if (frame >= times[n - 1]) return values[n - 1];

  const tangents = new Array<number>(n);
  for (let i = 0; i < n; i++) {
    if (i === 0) {
      const dt = Math.max(1, times[1] - times[0]);
      tangents[i] = (values[1] - values[0]) / dt;
    } else if (i === n - 1) {
      const dt = Math.max(1, times[n - 1] - times[n - 2]);
      tangents[i] = (values[n - 1] - values[n - 2]) / dt;
    } else {
      const dtPrev = Math.max(1, times[i] - times[i - 1]);
      const dtNext = Math.max(1, times[i + 1] - times[i]);
      const sPrev = (values[i] - values[i - 1]) / dtPrev;
      const sNext = (values[i + 1] - values[i]) / dtNext;
      let m = (sPrev * dtNext + sNext * dtPrev) / (dtPrev + dtNext);

      if (sPrev * sNext > 0) {
        const cap = 1.65 * Math.min(Math.abs(sPrev), Math.abs(sNext));
        if (Math.abs(m) > cap) {
          m = Math.sign(m) * cap;
        }
      } else {
        m *= 0.35;
      }
      tangents[i] = m;
    }
  }

  let idx = 0;
  for (let i = 0; i < n - 1; i++) {
    if (frame >= times[i] && frame <= times[i + 1]) {
      idx = i;
      break;
    }
  }

  const dt = Math.max(1, times[idx + 1] - times[idx]);
  const u = (frame - times[idx]) / dt;
  const u2 = u * u;
  const u3 = u2 * u;

  const h00 = 2 * u3 - 3 * u2 + 1;
  const h10 = u3 - 2 * u2 + u;
  const h01 = -2 * u3 + 3 * u2;
  const h11 = u3 - u2;

  return (
    h00 * values[idx] +
    h10 * dt * tangents[idx] +
    h01 * values[idx + 1] +
    h11 * dt * tangents[idx + 1]
  );
};

export const evaluateContinuousCamera = (
  waypoints: readonly CameraWaypoint[],
  frame: number
): { x: number; y: number; z: number; scale: number; rx: number; ry: number; rz: number } => {
  if (waypoints.length === 0) {
    return { x: 0, y: 0, z: 0, scale: 1, rx: 0, ry: 0, rz: 0 };
  }
  const poses = waypoints.map(toPose);
  const times = waypoints.map((w) => w.frame);

  return {
    x: evalHermiteChannel(times, poses.map((p) => p.x), frame),
    y: evalHermiteChannel(times, poses.map((p) => p.y), frame),
    z: evalHermiteChannel(times, poses.map((p) => p.z), frame),
    scale: Math.exp(evalHermiteChannel(times, poses.map((p) => p.lnScale), frame)),
    rx: evalHermiteChannel(times, poses.map((p) => p.rx), frame),
    ry: evalHermiteChannel(times, poses.map((p) => p.ry), frame),
    rz: evalHermiteChannel(times, poses.map((p) => p.rz), frame),
  };
};

/**
 * Pure GPU-accelerated 7-DOF Continuous Flowing Steadicam Rig.
 * Zero stops, zero direction-jitter, zero beat-pumping — locked 60fps butter!
 */
export const SmoothCameraRig: React.FC<SmoothCameraRigProps> = ({
  children,
  waypoints,
  floatAmount = 0.8,
  perspective = 1000,
  backdropColor = '#0A121C',
  vignetteOpacity = 0.18,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / Math.max(1, fps);

  const cam = evaluateContinuousCamera(waypoints, frame);

  const floatX = Math.sin(t * 0.52) * 3.5 * floatAmount;
  const floatY = Math.cos(t * 0.4) * 3.0 * floatAmount;
  const floatRz = Math.sin(t * 0.34 + 0.5) * 0.2 * floatAmount;

  return (
    <AbsoluteFill
      style={{
        overflow: 'hidden',
        position: 'relative',
        backgroundColor: backdropColor,
      }}
    >
      <AbsoluteFill
        style={{
          perspective: `${perspective}px`,
          perspectiveOrigin: '50% 50%',
          overflow: 'hidden',
          position: 'relative',
          backgroundColor: backdropColor,
        }}
      >
        <AbsoluteFill
          style={{
            transformStyle: 'preserve-3d',
            transformOrigin: '50% 50%',
            overflow: 'visible',
            transform: `translate3d(0px, 0px, ${cam.z.toFixed(2)}px) scale(${cam.scale.toFixed(5)}) rotateX(${cam.rx.toFixed(3)}deg) rotateY(${cam.ry.toFixed(3)}deg) rotateZ(${(cam.rz + floatRz).toFixed(3)}deg) translate3d(${(cam.x + floatX).toFixed(2)}px, ${(cam.y + floatY).toFixed(2)}px, 0px)`,
          }}
        >
          {children}
        </AbsoluteFill>
      </AbsoluteFill>

      {vignetteOpacity > 0 && (
        <AbsoluteFill
          style={{
            pointerEvents: 'none',
            background: `radial-gradient(110% 105% at 50% 50%, transparent 54%, rgba(0, 0, 0, ${vignetteOpacity}) 100%)`,
          }}
        />
      )}
    </AbsoluteFill>
  );
};
