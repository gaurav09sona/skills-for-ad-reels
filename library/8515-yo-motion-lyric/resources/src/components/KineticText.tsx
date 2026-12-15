import React from 'react';
import { Easing, interpolate, useCurrentFrame } from 'remotion';

export type KineticPopMode = 'pop' | 'type' | 'hero';

// Fast EXPO_OUT slot opening so wide glyphs clear full advance width before the next letter fades in
const SLOT_OPEN = Easing.bezier(0.16, 1, 0.3, 1);
const VELVET_OUT = Easing.bezier(0.22, 1, 0.36, 1);
const VELVET_FADE = Easing.bezier(0.33, 1, 0.68, 1);

export interface KineticTextProps {
  text: string;
  startFrame?: number;
  charFrames?: readonly number[];
  spreadFrames?: number;
  charDuration?: number;
  exitStartFrame?: number;
  exitSpreadFrames?: number;
  exitDuration?: number;
  mode?: KineticPopMode;
  sustainWave?: boolean;
  preserveLayout?: boolean;
  softFocus?: boolean;
  /** Smooth S-curve horizontal expansion (creates zero-step liquid ribbon growth on dense vowels!) */
  smoothGrow?: boolean;
  caretColor?: string;
  caretHeight?: number;
  style?: React.CSSProperties;
}

/**
 * Liquid-smooth per-letter kinetic text animator.
 * Overlapping S-curve width expansion (`smoothGrow`) + baseline-locked focus dissolve
 * makes dense vowel ribbons ("cintamuuuuuuuuuuu", "MUUUUUUUUUUUU") flow like liquid ink!
 */
export const KineticText: React.FC<KineticTextProps> = ({
  text,
  startFrame = 0,
  charFrames,
  spreadFrames = 20,
  charDuration = 22,
  exitStartFrame,
  exitSpreadFrames = 12,
  exitDuration = 16,
  mode = 'pop',
  sustainWave = false,
  preserveLayout = false,
  softFocus = true,
  smoothGrow = false,
  caretColor,
  caretHeight = 42,
  style,
}) => {
  const frame = useCurrentFrame();
  const chars = Array.from(text);
  const count = Math.max(1, chars.length);
  const step = count > 1 ? spreadFrames / (count - 1) : 0;
  const exitStep = count > 1 ? exitSpreadFrames / (count - 1) : 0;

  const starts = chars.map((_, idx) => {
    if (charFrames && charFrames.length > 0) {
      return charFrames[Math.min(idx, charFrames.length - 1)];
    }
    return startFrame + idx * step;
  });
  const firstStart = starts[0] ?? startFrame;
  const lastStart = starts[starts.length - 1] ?? startFrame;

  const isTyping = frame >= firstStart && frame <= lastStart + charDuration;
  const showCaret =
    Boolean(caretColor) &&
    frame >= firstStart - 20 &&
    (isTyping || Math.floor(frame / 16) % 2 === 0);

  const startScale = mode === 'hero' ? 0.9 : mode === 'pop' ? 0.92 : 0.94;
  const startY = mode === 'hero' ? 5 : mode === 'pop' ? 4 : 2.5;
  const fadeDur = Math.max(14, Math.round(charDuration * 0.85));

  return (
    <span
      style={{
        display: 'inline-flex',
        alignItems: 'baseline',
        flexWrap: 'nowrap',
        whiteSpace: 'pre',
        ...style,
      }}
    >
      {chars.map((ch, idx) => {
        const cStart = starts[idx];
        if (!preserveLayout && frame < cStart) return null;

        const enterP = Math.min(1, Math.max(0, (frame - cStart) / Math.max(1, charDuration)));
        const eased = VELVET_OUT(enterP);

        // Fast EXPO_OUT slot opening so wide letters ('m', 'w') clear their full advance width
        // before the next character fades in — eliminates letter overlap while keeping bubble growth silky!
        const growP = smoothGrow
          ? interpolate(frame, [cStart, cStart + 11], [0, 1], {
              easing: SLOT_OPEN,
              extrapolateLeft: 'clamp',
              extrapolateRight: 'clamp',
            })
          : 1;

        const enterOpacity = smoothGrow
          ? interpolate(frame, [cStart + 1.5, cStart + Math.max(10, fadeDur)], [0, 1], {
              easing: VELVET_FADE,
              extrapolateLeft: 'clamp',
              extrapolateRight: 'clamp',
            })
          : interpolate(frame, [cStart, cStart + fadeDur], [0, 1], {
              easing: VELVET_FADE,
              extrapolateLeft: 'clamp',
              extrapolateRight: 'clamp',
            });

        let exitOpacity = 1;
        let exitY = 0;
        let exitScale = 1;
        let exitBlur = 0;

        if (exitStartFrame !== undefined) {
          const eStart = exitStartFrame + idx * exitStep;
          const eP = Math.min(1, Math.max(0, (frame - eStart) / Math.max(1, exitDuration)));
          const eEased = VELVET_OUT(eP);
          exitOpacity = 1 - eEased;
          exitY = -5 * eEased;
          exitScale = 1 - 0.05 * eEased;
          exitBlur = 5 * eEased;
        }

        const opacity = enterOpacity * exitOpacity;
        if (!preserveLayout && opacity <= 0.005) return null;

        let scale = interpolate(eased, [0, 1], [startScale, 1]) * exitScale;
        let ty = interpolate(eased, [0, 1], [startY, 0]) + exitY;
        const tx = smoothGrow ? interpolate(eased, [0, 1], [4, 0]) : 0;

        const enterBlur = softFocus
          ? interpolate(frame, [cStart, cStart + fadeDur], [5.5, 0], {
              easing: VELVET_OUT,
              extrapolateLeft: 'clamp',
              extrapolateRight: 'clamp',
            })
          : 0;
        const totalBlur = Math.max(enterBlur, exitBlur);

        if (sustainWave && enterP >= 1 && exitOpacity > 0.5) {
          const since = frame - cStart - charDuration;
          const env = Math.min(1, since / 22);
          const w = since * 0.11 - idx * 0.36;
          ty += Math.sin(w) * 1.6 * env;
          scale *= 1 + Math.sin(w) * 0.009 * env;
        }

        const isSpace = ch === ' ';
        return (
          <span
            key={idx}
            style={{
              display: 'inline-block',
              opacity,
              maxWidth: smoothGrow ? `${(growP * 1.18).toFixed(3)}em` : undefined,
              transform: isSpace
                ? undefined
                : `translate3d(${tx.toFixed(2)}px, ${ty.toFixed(2)}px, 0) scale(${scale.toFixed(3)})`,
              transformOrigin: 'center center',
              filter: totalBlur > 0.2 ? `blur(${totalBlur.toFixed(2)}px)` : undefined,
            }}
          >
            {isSpace ? '\u00A0' : ch}
          </span>
        );
      })}

      {showCaret && caretColor && (
        <span
          style={{
            display: 'inline-block',
            width: 3.5,
            height: caretHeight,
            backgroundColor: caretColor,
            marginLeft: 4,
            borderRadius: 2,
            alignSelf: 'center',
          }}
        />
      )}
    </span>
  );
};
