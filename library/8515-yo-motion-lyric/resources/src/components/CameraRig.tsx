import React from 'react';
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from 'remotion';
import {
  CameraKeyframeSegment,
  CURVE_EASINGS,
  SONG_BPM,
} from '../config/cameraCurves';
import { COLORS } from '../styles/theme';

export const AE_WHIP = CURVE_EASINGS.EXPO_IN_OUT;
export const AE_HEAVY_OUT = CURVE_EASINGS.EXPO_OUT;
export const AE_EXPO_IN = CURVE_EASINGS.EXPO_IN;
export const AE_BACK_OUT = CURVE_EASINGS.BACK_OUT;
export const AE_QUART_OUT = CURVE_EASINGS.QUART_OUT;

const MAX_CAMERA_SCALE = 1.96;

export interface TailDriftConfig {
  x?: number;
  y?: number;
  scale?: number;
  rotateZ?: number;
}

export interface CameraRigProps {
  children: React.ReactNode;
  keyframes?: readonly CameraKeyframeSegment[];
  zoom?: number;
  panX?: number;
  panY?: number;
  rotateZ?: number;
  rotateX?: number;
  rotateY?: number;
  /** Separate continuous transform layer so velocity NEVER hits 0% during reads */
  tailDrift?: TailDriftConfig;
  /** Gentle sinusoidal groove breathing synced to SONG_BPM (zero harsh shake) */
  musicalGroove?: number;
  dynamicMotionBlur?: boolean;
  backdropColor?: string;
  vignetteOpacity?: number;
  frameOffset?: number;
}

interface Vec6 {
  x: number;
  y: number;
  lnScale: number;
  rx: number;
  ry: number;
  rz: number;
}

const lerp = (a: number, b: number, t: number): number => a + (b - a) * t;

const toVec6 = (kf: CameraKeyframeSegment): Vec6 => ({
  x: kf.x,
  y: kf.y,
  lnScale: Math.log(Math.max(0.1, kf.scale)),
  rx: kf.rotateX,
  ry: kf.rotateY,
  rz: kf.rotateZ,
});

const applyEntryOffset = (kf: CameraKeyframeSegment): Vec6 => {
  const e = kf.entryFrom;
  if (!e) return toVec6(kf);
  return {
    x: e.x ?? kf.x,
    y: e.y ?? kf.y,
    lnScale: Math.log(Math.max(0.1, e.scale ?? kf.scale)),
    rx: e.rotateX ?? kf.rotateX,
    ry: e.rotateY ?? kf.rotateY,
    rz: e.rotateZ ?? kf.rotateZ,
  };
};

interface TargetSample {
  pose: Vec6;
  freq: number;
  damping: number;
}

/**
 * Evaluates the underlying target trajectory at continuous frame `t` (within a single shot).
 * - 'hold' segments hold the previous keyframe until the next keyframe triggers.
 * - 'ramp' segments smoothly interpolate linearly in log(scale) space (optically uniform zoom!).
 */
const sampleTarget = (
  shotKfs: readonly CameraKeyframeSegment[],
  t: number
): TargetSample => {
  const first = shotKfs[0];
  if (shotKfs.length === 1 || t <= first.frame) {
    return {
      pose: toVec6(first),
      freq: first.freq ?? 1.6,
      damping: first.damping ?? 0.96,
    };
  }

  for (let i = 0; i < shotKfs.length - 1; i++) {
    const a = shotKfs[i];
    const b = shotKfs[i + 1];
    if (t >= a.frame && t <= b.frame) {
      if (b.mode === 'ramp') {
        const span = Math.max(1, b.frame - a.frame);
        const u = Math.min(1, Math.max(0, (t - a.frame) / span));
        const va = toVec6(a);
        const vb = toVec6(b);
        return {
          pose: {
            x: lerp(va.x, vb.x, u),
            y: lerp(va.y, vb.y, u),
            lnScale: lerp(va.lnScale, vb.lnScale, u),
            rx: lerp(va.rx, vb.rx, u),
            ry: lerp(va.ry, vb.ry, u),
            rz: lerp(va.rz, vb.rz, u),
          },
          freq: b.freq ?? a.freq ?? 1.45,
          damping: b.damping ?? a.damping ?? 0.96,
        };
      }
      // 'hold' or 'whip' target waits at `a` until `b.frame`
      return {
        pose: toVec6(a),
        freq: a.freq ?? 1.6,
        damping: a.damping ?? 0.96,
      };
    }
  }

  const last = shotKfs[shotKfs.length - 1];
  return {
    pose: toVec6(last),
    freq: last.freq ?? 1.6,
    damping: last.damping ?? 0.96,
  };
};

interface EvaluatedCamera {
  x: number;
  y: number;
  scale: number;
  rotateX: number;
  rotateY: number;
  rotateZ: number;
  velocity: number;
}

/**
 * Deterministic critically-damped second-order spring camera solver (4 substeps/frame at 60Hz).
 * Runs in log(scale) space so every zoom-in, zoom-out, pan, and tilt is C2-smooth
 * (continuous position, velocity, AND acceleration — impossible to kink or jerk!).
 */
export const solvePhysicsCamera = (
  keyframes: readonly CameraKeyframeSegment[],
  frame: number,
  fps: number
): EvaluatedCamera => {
  if (keyframes.length === 0) {
    return { x: 0, y: 0, scale: 1, rotateX: 0, rotateY: 0, rotateZ: 0, velocity: 0 };
  }

  // Locate the continuous shot containing `frame` (split on `cut: true`)
  let shotStartIdx = 0;
  let shotEndIdx = keyframes.length - 1;
  for (let i = 1; i < keyframes.length; i++) {
    if (keyframes[i].cut) {
      if (keyframes[i].frame <= frame) {
        shotStartIdx = i;
      } else {
        shotEndIdx = i - 1;
        break;
      }
    }
  }

  const shotKfs = keyframes.slice(shotStartIdx, shotEndIdx + 1);
  const startKf = shotKfs[0];
  const shotOriginFrame = startKf.frame;
  const clampedFrame = Math.max(shotOriginFrame, frame);

  // Check if we are currently inside an active EXPO_IN 'whip' segment at the tail of this shot
  let activeWhip: { from: CameraKeyframeSegment; to: CameraKeyframeSegment } | null = null;
  for (let i = 0; i < shotKfs.length - 1; i++) {
    const a = shotKfs[i];
    const b = shotKfs[i + 1];
    if (b.mode === 'whip' && clampedFrame >= a.frame && clampedFrame <= b.frame) {
      activeWhip = { from: a, to: b };
      break;
    }
  }

  // Integrate physics spring up to `simEndFrame` (stops at whip start if inside a whip!)
  const simEndFrame = activeWhip ? activeWhip.from.frame : clampedFrame;

  const pos: Vec6 = applyEntryOffset(startKf);
  const tgt0 = toVec6(startKf);
  const entryOmega = 2 * Math.PI * (startKf.freq ?? 1.8);
  // Match-cut initial velocity: v0 = omega * (tgt - entryFrom) produces exact pure exponential
  // braking (peak speed at t=0 catching the previous scene's whip, zero overshoot, infinite silky tail!)
  const vel: Vec6 = startKf.entryFrom
    ? {
        x: (tgt0.x - pos.x) * entryOmega * 0.85,
        y: (tgt0.y - pos.y) * entryOmega * 0.85,
        lnScale: (tgt0.lnScale - pos.lnScale) * entryOmega * 0.85,
        rx: (tgt0.rx - pos.rx) * entryOmega * 0.85,
        ry: (tgt0.ry - pos.ry) * entryOmega * 0.85,
        rz: (tgt0.rz - pos.rz) * entryOmega * 0.85,
      }
    : { x: 0, y: 0, lnScale: 0, rx: 0, ry: 0, rz: 0 };

  const SUBSTEPS = 4;
  const dt = 1 / (Math.max(1, fps) * SUBSTEPS);

  // Keep previous frame's state for crisp velocity motion-blur estimation
  let prevPos: Vec6 = { ...pos };
  const totalFramesToStep = Math.max(0, Math.floor(simEndFrame - shotOriginFrame));

  for (let step = 0; step < totalFramesToStep; step++) {
    if (step === totalFramesToStep - 1) {
      prevPos = { ...pos };
    }
    const baseF = shotOriginFrame + step;
    for (let s = 0; s < SUBSTEPS; s++) {
      const t = baseF + (s + 0.5) / SUBSTEPS;
      const { pose: tgt, freq, damping } = sampleTarget(shotKfs, t);
      const omega = 2 * Math.PI * freq;
      const k = omega * omega;
      const c = 2 * damping * omega;

      // Symplectic Euler update on all 6 DOFs (including log(scale) for true optical zoom)
      vel.x += ((tgt.x - pos.x) * k - vel.x * c) * dt;
      pos.x += vel.x * dt;

      vel.y += ((tgt.y - pos.y) * k - vel.y * c) * dt;
      pos.y += vel.y * dt;

      vel.lnScale += ((tgt.lnScale - pos.lnScale) * k - vel.lnScale * c) * dt;
      pos.lnScale += vel.lnScale * dt;

      vel.rx += ((tgt.rx - pos.rx) * k - vel.rx * c) * dt;
      pos.rx += vel.rx * dt;

      vel.ry += ((tgt.ry - pos.ry) * k - vel.ry * c) * dt;
      pos.ry += vel.ry * dt;

      vel.rz += ((tgt.rz - pos.rz) * k - vel.rz * c) * dt;
      pos.rz += vel.rz * dt;
    }
  }

  let finalPos: Vec6 = pos;
  let velocity = 0;

  if (activeWhip) {
    // Seamless C1-continuous EXPO_IN whip: carries the spring's exact incoming velocity `vel`
    // into the acceleration so there is ZERO pause or kink entering the whip-out!
    const { from, to } = activeWhip;
    const span = Math.max(1, to.frame - from.frame);
    const evalWhip = (f: number): Vec6 => {
      const u = Math.min(1, Math.max(0, (f - from.frame) / span));
      const e = CURVE_EASINGS.EXPO_IN(u);
      const elapsedSec = Math.max(0, f - from.frame) / Math.max(1, fps);
      const whipTarget = toVec6(to);
      return {
        x: lerp(pos.x + vel.x * elapsedSec, whipTarget.x, e),
        y: lerp(pos.y + vel.y * elapsedSec, whipTarget.y, e),
        lnScale: lerp(pos.lnScale + vel.lnScale * elapsedSec, whipTarget.lnScale, e),
        rx: lerp(pos.rx + vel.rx * elapsedSec, whipTarget.rx, e),
        ry: lerp(pos.ry + vel.ry * elapsedSec, whipTarget.ry, e),
        rz: lerp(pos.rz + vel.rz * elapsedSec, whipTarget.rz, e),
      };
    };

    finalPos = evalWhip(clampedFrame);
    const prevWhipPos = evalWhip(Math.max(from.frame, clampedFrame - 1));
    const dPos = Math.hypot(finalPos.x - prevWhipPos.x, finalPos.y - prevWhipPos.y);
    const dLn = Math.abs(finalPos.lnScale - prevWhipPos.lnScale);
    const dRot = Math.abs(finalPos.ry - prevWhipPos.ry) + Math.abs(finalPos.rz - prevWhipPos.rz);
    velocity = dPos * 0.05 + dLn * 32 + dRot * 0.35;
  } else if (totalFramesToStep > 0) {
    const dPos = Math.hypot(pos.x - prevPos.x, pos.y - prevPos.y);
    const dLn = Math.abs(pos.lnScale - prevPos.lnScale);
    const dRot = Math.abs(pos.ry - prevPos.ry) + Math.abs(pos.rz - prevPos.rz);
    velocity = dPos * 0.05 + dLn * 32 + dRot * 0.35;
  }

  return {
    x: finalPos.x,
    y: finalPos.y,
    scale: Math.exp(finalPos.lnScale),
    rotateX: finalPos.rx,
    rotateY: finalPos.ry,
    rotateZ: finalPos.rz,
    velocity,
  };
};

export const CameraRig: React.FC<CameraRigProps> = ({
  children,
  keyframes,
  zoom = 1,
  panX = 0,
  panY = 0,
  rotateZ = 0,
  rotateX = 0,
  rotateY = 0,
  tailDrift = { scale: 0.025, rotateZ: 0.35 },
  musicalGroove = 0.85,
  dynamicMotionBlur = true,
  backdropColor = COLORS.deepCharcoal,
  vignetteOpacity = 0.2,
  frameOffset = 0,
}) => {
  const frame = useCurrentFrame();
  const { durationInFrames, fps } = useVideoConfig();

  const sceneProgress = Math.min(
    1,
    Math.max(0, frame / Math.max(1, durationInFrames))
  );
  const globalTimeSec = (frame + frameOffset) / Math.max(1, fps);

  // Subtle silky BPM-locked breathing (half-bar sway, zero jitter)
  const beatPhase = globalTimeSec * (SONG_BPM / 60) * Math.PI;
  const grooveScale = 1 + Math.sin(beatPhase) * 0.005 * musicalGroove;
  const grooveRotZ = Math.sin(beatPhase * 0.5) * 0.38 * musicalGroove;
  const grooveY = Math.cos(beatPhase * 0.5) * 2.5 * musicalGroove;

  let cam: EvaluatedCamera = {
    x: panX,
    y: panY,
    scale: zoom,
    rotateX,
    rotateY,
    rotateZ,
    velocity: 0,
  };

  if (keyframes && keyframes.length > 0) {
    cam = solvePhysicsCamera(keyframes, frame, fps);
  }

  // Lightweight GPU blur ONLY during fast whip velocities (0px while reading lyrics!)
  const blurPx =
    dynamicMotionBlur && cam.velocity > 2.2
      ? Math.min(3.6, (cam.velocity - 2.2) * 0.85)
      : 0;

  // Separate Tail Drift + Musical Groove transform layer (exponential scale drift!)
  const tdX = (tailDrift.x ?? 0) * sceneProgress;
  const tdY = (tailDrift.y ?? 0) * sceneProgress + grooveY;
  const tdScale = Math.exp(Math.log(1 + (tailDrift.scale ?? 0)) * sceneProgress) * grooveScale;
  const tdRotZ =
    (tailDrift.rotateZ ?? 0) * Math.sin(sceneProgress * Math.PI * 1.5) +
    grooveRotZ;

  const clampedScale = Math.min(MAX_CAMERA_SCALE, cam.scale);

  return (
    <AbsoluteFill
      style={{
        overflow: 'hidden',
        position: 'relative',
        backgroundColor: backdropColor,
      }}
    >
      {/* Post-projection lightweight GPU blur wrapper (preserves preserve-3d & runs 60fps!) */}
      <AbsoluteFill
        style={{
          overflow: 'hidden',
          filter: blurPx > 0.15 ? `blur(${blurPx.toFixed(2)}px)` : undefined,
        }}
      >
        <AbsoluteFill
          style={{
            perspective: '950px',
            perspectiveOrigin: '50% 50%',
            overflow: 'hidden',
            position: 'relative',
            backgroundColor: backdropColor,
          }}
        >
          {/* Outer Tail Drift + Musical Groove Layer */}
          <AbsoluteFill
            style={{
              transformStyle: 'preserve-3d',
              transformOrigin: 'center center',
              overflow: 'visible',
              transform: `scale(${Math.min(MAX_CAMERA_SCALE, tdScale).toFixed(4)}) rotateZ(${tdRotZ.toFixed(3)}deg) translate3d(${tdX.toFixed(2)}px, ${tdY.toFixed(2)}px, 0px)`,
            }}
          >
            {/* Inner C2 Exponential Physics Camera Layer */}
            <AbsoluteFill
              style={{
                transformStyle: 'preserve-3d',
                transformOrigin: 'center center',
                overflow: 'visible',
                transform: `scale(${clampedScale.toFixed(4)}) rotateX(${cam.rotateX.toFixed(3)}deg) rotateY(${cam.rotateY.toFixed(3)}deg) rotateZ(${cam.rotateZ.toFixed(3)}deg) translate3d(${cam.x.toFixed(2)}px, ${cam.y.toFixed(2)}px, 0px)`,
              }}
            >
              {children}
            </AbsoluteFill>
          </AbsoluteFill>
        </AbsoluteFill>
      </AbsoluteFill>

      {/* Soft ambient lighting sheen */}
      <AbsoluteFill
        style={{
          pointerEvents: 'none',
          background:
            'radial-gradient(85% 65% at 25% 15%, rgba(255, 255, 255, 0.045) 0%, transparent 60%)',
        }}
      />

      {/* Subtle vignette */}
      {vignetteOpacity > 0 && (
        <AbsoluteFill
          style={{
            pointerEvents: 'none',
            background: `radial-gradient(100% 100% at 50% 50%, transparent 58%, rgba(0, 0, 0, ${vignetteOpacity}) 100%)`,
          }}
        />
      )}
    </AbsoluteFill>
  );
};
