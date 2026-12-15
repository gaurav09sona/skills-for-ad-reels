import React from 'react';
import { interpolate, useCurrentFrame } from 'remotion';
import { quintic } from './SmoothCameraRig';

export interface KaraokeSpan {
  text: string;
  startSec: number;
  endSec: number;
  /** Optional smooth fading stretched vowel ribbon (e.g. 'i' x 6 -> kangeniiiiii) */
  tailChar?: string;
  tailCount?: number;
  tailStartSec?: number;
  tailEndSec?: number;
}

export interface KaraokeLineProps {
  spans: readonly KaraokeSpan[];
  /** Base unlit ink color (before syllable arrives) */
  baseColor: string;
  /** Luminous active karaoke color (as each syllable is sung) */
  activeColor: string;
  /** Optional subtle glow behind active letters */
  activeGlow?: string;
  /** Optional global second when this entire line softens into shallow optical DOF */
  dimAtSec?: number;
  dimOpacity?: number;
  dimBlurPx?: number;
  style?: React.CSSProperties;
  /** Gap between word spans */
  gap?: number;
}

const FPS = 60;

/**
 * Hex color parser + smooth RGB interpolator so karaoke letter illumination
 * sweeps like liquid light (zero hard snap between baseColor and activeColor!).
 */
const parseHex = (hex: string): [number, number, number] => {
  const clean = hex.replace('#', '');
  const full =
    clean.length === 3
      ? clean
          .split('')
          .map((c) => c + c)
          .join('')
      : clean;
  const n = Number.parseInt(full, 16);
  return [(n >> 16) & 255, (n >> 8) & 255, n & 255];
};

const mixColor = (hexA: string, hexB: string, t: number): string => {
  const u = Math.min(1, Math.max(0, t));
  const [r1, g1, b1] = parseHex(hexA);
  const [r2, g2, b2] = parseHex(hexB);
  const r = Math.round(r1 + (r2 - r1) * u);
  const g = Math.round(g1 + (g2 - g1) * u);
  const b = Math.round(b1 + (b2 - b1) * u);
  return `rgb(${r}, ${g}, ${b})`;
};

/**
 * Ultra-smooth editorial karaoke text with feather-soft optical entrance,
 * zero horizontal layout jitter, liquid per-letter color sweep, cascading
 * stretched vowel tails, and cinematic DOF focus-pull when the next line enters.
 */
export const KaraokeLine: React.FC<KaraokeLineProps> = ({
  spans,
  baseColor,
  activeColor,
  activeGlow,
  dimAtSec,
  dimOpacity = 0.42,
  dimBlurPx = 3.2,
  style,
  gap = 20,
}) => {
  const frame = useCurrentFrame();

  let lineOpacity = 1;
  let lineBlur = 0;
  if (dimAtSec !== undefined) {
    const dimStart = dimAtSec * FPS;
    const p = quintic((frame - dimStart) / 32);
    lineOpacity = 1 - (1 - dimOpacity) * p;
    lineBlur = dimBlurPx * p;
  }

  return (
    <div
      style={{
        display: 'inline-flex',
        alignItems: 'baseline',
        flexWrap: 'nowrap',
        whiteSpace: 'nowrap',
        gap,
        opacity: lineOpacity,
        filter: lineBlur > 0.1 ? `blur(${lineBlur.toFixed(2)}px)` : undefined,
        ...style,
      }}
    >
      {spans.map((span, sIdx) => {
        const enterStart = span.startSec * FPS - 12;
        const enterEnd = span.startSec * FPS + 16;
        if (frame < enterStart) return null;

        const enterU = quintic((frame - enterStart) / Math.max(1, enterEnd - enterStart));
        const enterY = (1 - enterU) * 14;
        const enterBlur = (1 - enterU) * 5.5;

        const chars = Array.from(span.text);
        const charCount = Math.max(1, chars.length);
        const sweepStart = span.startSec * FPS;
        const sweepEnd = Math.max(sweepStart + 10, span.endSec * FPS);

        const tailCount = span.tailChar && span.tailCount ? span.tailCount : 0;
        const tailStart = (span.tailStartSec ?? span.endSec) * FPS;
        const tailEnd = (span.tailEndSec ?? (span.endSec + 0.8)) * FPS;

        return (
          <span
            key={sIdx}
            style={{
              display: 'inline-flex',
              alignItems: 'baseline',
              opacity: enterU,
              transform: `translate3d(0, ${enterY.toFixed(2)}px, 0)`,
              filter: enterBlur > 0.15 ? `blur(${enterBlur.toFixed(2)}px)` : undefined,
            }}
          >
            {chars.map((ch, cIdx) => {
              const frac = charCount > 1 ? cIdx / (charCount - 1) : 0;
              const charHitFrame = sweepStart + frac * (sweepEnd - sweepStart);
              const litP = quintic((frame - charHitFrame + 3) / 14);
              const color = mixColor(baseColor, activeColor, litP);
              const scale = 1 + Math.sin(litP * Math.PI) * 0.025;

              return (
                <span
                  key={cIdx}
                  style={{
                    display: 'inline-block',
                    color,
                    transform: scale > 1.001 ? `scale(${scale.toFixed(4)})` : undefined,
                    textShadow:
                      activeGlow && litP > 0.15
                        ? `0 6px 28px ${activeGlow}`
                        : undefined,
                  }}
                >
                  {ch === ' ' ? '\u00A0' : ch}
                </span>
              );
            })}

            {/* Silky cascading harmonic stretched vowel tail (like kangeniiiiii / wingiiiiii) */}
            {tailCount > 0 &&
              Array.from({ length: tailCount }, (_, tIdx) => {
                const tFrac = tailCount > 1 ? tIdx / (tailCount - 1) : 0;
                const hitF = tailStart + tFrac * Math.max(8, tailEnd - tailStart);
                if (frame < hitF - 4) return null;
                const revP = quintic((frame - (hitF - 4)) / 18);
                // Graceful harmonic opacity cascade (1.0 -> 0.34) for poetic trailing echo!
                const targetAlpha = interpolate(tFrac, [0, 1], [0.92, 0.34]);
                const alpha = revP * targetAlpha;
                const tx = (1 - revP) * -8;
                const ty = (1 - revP) * 4;
                const tColor = mixColor(activeColor, baseColor, tFrac * 0.25);

                return (
                  <span
                    key={`tail-${tIdx}`}
                    style={{
                      display: 'inline-block',
                      color: tColor,
                      opacity: alpha,
                      transform: `translate3d(${tx.toFixed(2)}px, ${ty.toFixed(2)}px, 0) scale(${(0.92 + revP * 0.08).toFixed(4)})`,
                      textShadow:
                        activeGlow && alpha > 0.35
                          ? `0 4px 22px ${activeGlow}`
                          : undefined,
                    }}
                  >
                    {span.tailChar}
                  </span>
                );
              })}
          </span>
        );
      })}
    </div>
  );
};
