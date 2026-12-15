import React from 'react';
import {
  AbsoluteFill,
  Easing,
  interpolate,
  useCurrentFrame,
  useVideoConfig,
} from 'remotion';
import { CameraRig } from '../components/CameraRig';
import { CoverArtwork } from '../components/CoverArtwork';
import { KineticText } from '../components/KineticText';
import {
  CameraKeyframeSegment,
  CURVE_EASINGS,
  SONG_BPM,
} from '../config/cameraCurves';
import {
  Syllable,
  syllableCharFrames,
  syllableText,
  wordStartFrame,
} from '../config/lyricSync';
import timing from '../data/timing.json';
import { FONTS } from '../styles/theme';

export interface SpotifyLyricLine {
  syllables: readonly Syllable[];
  /** Indices of stretched sustained vowel characters that bloom dynamically when sung */
  stretchedIndices?: readonly number[];
  sustainWave?: boolean;
  /** Optional second word on the same visual row (e.g. "yang" + "laaaaain") */
  secondWord?: {
    syllables: readonly Syllable[];
    stretchedIndices?: readonly number[];
    sustainWave?: boolean;
  };
}

export interface SpotifyInterjectionConfig {
  sender?: string;
  syllables: readonly Syllable[];
  echoFrame: number;
  exitEndFrame: number;
}

export interface SpotifyLyricSceneProps {
  sceneFrom: number;
  durationInFrames: number;
  keyframes: readonly CameraKeyframeSegment[];
  lines: readonly SpotifyLyricLine[];
  /** Pass null/undefined for unrecognized remixes/mashups/originals to cleanly hide title & artist */
  title?: string | null;
  artist?: string | null;
  interjection?: SpotifyInterjectionConfig;
  enableExitSheet?: boolean;
}

const IMessageBadge: React.FC<{ size?: number }> = ({ size = 68 }) => (
  <div
    style={{
      width: size,
      height: size,
      borderRadius: Math.round(size * 0.26),
      background: 'linear-gradient(180deg, #4CD964 0%, #24B44B 100%)',
      display: 'flex',
      alignItems: 'center',
      justifyContent: 'center',
      flexShrink: 0,
      boxShadow: '0 8px 22px rgba(36, 180, 75, 0.42)',
    }}
  >
    <svg
      width={Math.round(size * 0.55)}
      height={Math.round(size * 0.55)}
      viewBox="0 0 24 24"
      fill="none"
    >
      <path
        d="M12 3C6.48 3 2 6.82 2 11.5C2 14.07 3.34 16.37 5.47 17.93C5.3 19.04 4.84 20.16 4.1 21.02C5.53 20.89 7.01 20.38 8.21 19.56C9.4 19.85 10.68 20 12 20C17.52 20 22 16.18 22 11.5C22 6.82 17.52 3 12 3Z"
        fill="#FFFFFF"
      />
    </svg>
  </div>
);

const KaraokeSyllableWord: React.FC<{
  syllables: readonly Syllable[];
  sceneFrom: number;
  revealStartFrame: number;
  stretchedIndices?: readonly number[];
  fontSize?: number;
  sustainWave?: boolean;
}> = ({
  syllables,
  sceneFrom,
  revealStartFrame,
  stretchedIndices = [],
  fontSize = 84,
  sustainWave = false,
}) => {
  const localFrame = useCurrentFrame();
  const fullText = syllableText(syllables);
  const chars = Array.from(fullText);
  const charHitFrames = syllableCharFrames(syllables, sceneFrom, 2.4);

  return (
    <span
      style={{
        display: 'inline-flex',
        alignItems: 'baseline',
        fontFamily: FONTS.display,
        fontSize,
        fontWeight: 800,
        lineHeight: 1.14,
        letterSpacing: '-0.035em',
      }}
    >
      {chars.map((ch, idx) => {
        const isStretched = stretchedIndices.includes(idx);
        const hitFrame = charHitFrames[idx] ?? 0;

        if (isStretched) {
          const stretchP = interpolate(localFrame, [hitFrame, hitFrame + 18], [0, 1], {
            easing: Easing.inOut(Easing.sin),
            extrapolateLeft: 'clamp',
            extrapolateRight: 'clamp',
          });
          if (stretchP <= 0.005) return null;
          const blurPx = (1 - stretchP) * 4.5;
          const wave =
            sustainWave && localFrame > hitFrame + 14 && localFrame < hitFrame + 140
              ? Math.sin(localFrame * 0.12 - idx * 0.38) * 1.8
              : 0;
          return (
            <span
              key={idx}
              style={{
                display: 'inline-block',
                maxWidth: `${(stretchP * 0.72).toFixed(3)}em`,
                overflow: 'visible',
                color: `rgba(255, 255, 255, ${stretchP.toFixed(3)})`,
                transform: `translate3d(${((1 - stretchP) * -4).toFixed(2)}px, ${((1 - stretchP) * 4 + wave).toFixed(2)}px, 0) scale(${(0.9 + stretchP * 0.1).toFixed(3)})`,
                transformOrigin: 'center center',
                filter: blurPx > 0.2 ? `blur(${blurPx.toFixed(2)}px)` : undefined,
                textShadow: `0 6px 24px rgba(255, 255, 255, ${(stretchP * 0.3).toFixed(2)})`,
              }}
            >
              {ch}
            </span>
          );
        }

        const enterStart = revealStartFrame + idx * 1.8;
        const enterP = Math.min(1, Math.max(0, (localFrame - enterStart) / 14));
        const enterEased = CURVE_EASINGS.EXPO_OUT(enterP);
        const enterY = interpolate(enterEased, [0, 1], [6, 0]);
        const enterAlpha = interpolate(localFrame, [enterStart, enterStart + 10], [0, 1], {
          easing: CURVE_EASINGS.EXPO_OUT,
          extrapolateLeft: 'clamp',
          extrapolateRight: 'clamp',
        });

        const charLitP = interpolate(localFrame, [hitFrame, hitFrame + 12], [0, 1], {
          easing: CURVE_EASINGS.EXPO_OUT,
          extrapolateLeft: 'clamp',
          extrapolateRight: 'clamp',
        });

        const sinceHit = localFrame - hitFrame;
        const hitBump =
          sinceHit >= 0 && sinceHit <= 18
            ? Math.sin(CURVE_EASINGS.EXPO_OUT(sinceHit / 18) * Math.PI)
            : 0;
        const wave =
          sustainWave && sinceHit > 12 && sinceHit < 150
            ? Math.sin(localFrame * 0.13 - idx * 0.5) * 2.0
            : 0;

        const scale = 1 + hitBump * 0.085;
        const ty = enterY - hitBump * 5.5 + wave;
        const alpha = interpolate(charLitP, [0, 1], [0.28, 1]) * enterAlpha;

        return (
          <span
            key={idx}
            style={{
              display: 'inline-block',
              color: `rgba(255, 255, 255, ${alpha.toFixed(3)})`,
              transform: `translate3d(0, ${ty.toFixed(2)}px, 0) scale(${scale.toFixed(3)})`,
              transformOrigin: 'center bottom',
              textShadow:
                charLitP > 0.45
                  ? `0 6px 24px rgba(255, 255, 255, ${(charLitP * 0.3).toFixed(2)})`
                  : 'none',
            }}
          >
            {ch === ' ' ? '\u00A0' : ch}
          </span>
        );
      })}
    </span>
  );
};

export const SpotifyLyricScene: React.FC<SpotifyLyricSceneProps> = ({
  sceneFrom,
  durationInFrames,
  keyframes,
  lines,
  title = null,
  artist = null,
  interjection,
  enableExitSheet = true,
}) => {
  const localFrame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const globalTime = (sceneFrom + localFrame) / fps;
  const sceneDurSec = durationInFrames / fps;

  const trackProgress = interpolate(
    globalTime,
    [0, Math.max(1, timing.durationInSeconds)],
    [0.06, 0.96],
    { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }
  );
  const elapsedSec = Math.floor(globalTime);
  const remainingSec = Math.max(0, Math.ceil(timing.durationInSeconds - globalTime));
  const beatPulse = 1 + Math.sin(globalTime * (SONG_BPM / 60) * Math.PI * 2) * 0.022;

  // Optional centered interjection notification with optical DOF rack focus
  const notifStart = interjection ? wordStartFrame(interjection.syllables, sceneFrom) : 999999;
  const notifEnter = interjection
    ? interpolate(localFrame, [notifStart, notifStart + 18], [0, 1], {
        easing: CURVE_EASINGS.EXPO_OUT,
        extrapolateLeft: 'clamp',
        extrapolateRight: 'clamp',
      })
    : 0;
  const notifRecede = interjection
    ? interpolate(
        localFrame,
        [interjection.echoFrame, interjection.exitEndFrame],
        [0, 1],
        {
          easing: CURVE_EASINGS.EXPO_IN_OUT,
          extrapolateLeft: 'clamp',
          extrapolateRight: 'clamp',
        }
      )
    : 0;

  const dofStrength = notifEnter * (1 - notifRecede);
  const bgDofBlur = dofStrength * 12;
  const bgDofBrightness = 1 - dofStrength * 0.28;
  const bgDofScale = 1 - dofStrength * 0.035;

  const notifScale =
    interpolate(notifEnter, [0, 1], [0.72, 1.04]) *
    interpolate(notifRecede, [0, 1], [1, 0.58]);
  const notifY =
    interpolate(notifEnter, [0, 1], [48, 0]) +
    interpolate(notifRecede, [0, 1], [0, -75]);
  const notifBlur =
    interpolate(notifEnter, [0, 1], [9, 0]) +
    interpolate(notifRecede, [0, 1], [0, 14]);
  const notifOpacity = interjection
    ? interpolate(localFrame, [notifStart, notifStart + 10], [0, 1], {
        easing: CURVE_EASINGS.EXPO_OUT,
        extrapolateLeft: 'clamp',
        extrapolateRight: 'clamp',
      }) *
      interpolate(notifRecede, [0, 0.85, 1], [1, 0.25, 0], {
        extrapolateLeft: 'clamp',
        extrapolateRight: 'clamp',
      })
    : 0;

  const exitSheetP = enableExitSheet
    ? interpolate(localFrame, [durationInFrames - 14, durationInFrames], [0, 1], {
        easing: CURVE_EASINGS.EXPO_IN,
        extrapolateLeft: 'clamp',
        extrapolateRight: 'clamp',
      })
    : 0;

  const lineStartFrames = lines.map((l) => wordStartFrame(l.syllables, sceneFrom));
  const showHeaderMeta = Boolean(title && artist);

  return (
    <AbsoluteFill style={{ backgroundColor: '#1B1B1D' }}>
      <AbsoluteFill
        style={{
          zIndex: 5,
          transform: `scale(${bgDofScale.toFixed(4)})`,
          filter:
            bgDofBlur > 0.2
              ? `blur(${bgDofBlur.toFixed(2)}px) brightness(${bgDofBrightness.toFixed(3)})`
              : undefined,
        }}
      >
        <CameraRig
          keyframes={keyframes}
          tailDrift={{ y: -18, scale: 0.03, rotateZ: 0.4 }}
          frameOffset={sceneFrom}
          backdropColor="#1B1B1D"
          vignetteOpacity={0.2}
        >
          <AbsoluteFill style={{ overflow: 'visible' }}>
            {/* -2400px oversized radial backdrop bleed prevents any bottom seam on deep pans */}
            <div
              style={{
                position: 'absolute',
                inset: -2400,
                background:
                  'radial-gradient(55% 42% at 50% 38%, #2F3034 0%, #242426 42%, #1B1B1D 85%)',
              }}
            />

            <div
              style={{
                position: 'absolute',
                top: 0,
                left: '50%',
                width: 1080,
                height: 2200,
                transform: 'translateX(-50%)',
              }}
            >
              {/* Framed Album Cover (text-free when title is null) */}
              <div
                style={{
                  position: 'absolute',
                  top: 110,
                  left: '50%',
                  transform: 'translateX(-50%)',
                  width: 600,
                  height: 600,
                  boxShadow:
                    '0 36px 80px rgba(0, 0, 0, 0.55), 0 12px 28px rgba(0, 0, 0, 0.35)',
                  borderRadius: 28,
                }}
              >
                <CoverArtwork
                  title={title}
                  style={{ width: '100%', height: '100%' }}
                  borderRadius={28}
                />
              </div>

              {/* Song Title & Artist — omitted automatically when unrecognized */}
              {showHeaderMeta && (
                <div
                  style={{
                    position: 'absolute',
                    top: 745,
                    left: '50%',
                    transform: 'translateX(-50%)',
                    width: 600,
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'space-between',
                  }}
                >
                  <div>
                    <div
                      style={{
                        fontFamily: FONTS.display,
                        fontSize: 46,
                        fontWeight: 800,
                        color: '#FFFFFF',
                        letterSpacing: '-0.03em',
                        lineHeight: 1.1,
                      }}
                    >
                      {title}
                    </div>
                    <div
                      style={{
                        fontFamily: FONTS.sans,
                        fontSize: 27,
                        fontWeight: 500,
                        color: 'rgba(255, 255, 255, 0.62)',
                        marginTop: 6,
                      }}
                    >
                      {artist}
                    </div>
                  </div>
                  <div
                    style={{
                      width: 46,
                      height: 46,
                      borderRadius: '50%',
                      backgroundColor: '#1DB954',
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'center',
                    }}
                  >
                    <svg width="24" height="24" viewBox="0 0 24 24" fill="none">
                      <path
                        d="M5 13L9.5 17.5L19 7.5"
                        stroke="#121212"
                        strokeWidth="3"
                        strokeLinecap="round"
                        strokeLinejoin="round"
                      />
                    </svg>
                  </div>
                </div>
              )}

              {/* Scrubber Bar */}
              <div
                style={{
                  position: 'absolute',
                  top: 865,
                  left: '50%',
                  transform: 'translateX(-50%)',
                  width: 600,
                  display: 'flex',
                  flexDirection: 'column',
                  gap: 12,
                }}
              >
                <div
                  style={{
                    height: 11,
                    borderRadius: 999,
                    backgroundColor: 'rgba(255, 255, 255, 0.22)',
                    position: 'relative',
                  }}
                >
                  <div
                    style={{
                      width: `${trackProgress * 100}%`,
                      height: '100%',
                      borderRadius: 999,
                      backgroundColor: '#FFFFFF',
                      position: 'relative',
                    }}
                  >
                    <div
                      style={{
                        position: 'absolute',
                        right: -18,
                        top: '50%',
                        transform: 'translateY(-50%)',
                        width: 38,
                        height: 26,
                        borderRadius: 999,
                        backgroundColor: '#E5E7EB',
                        boxShadow: '0 4px 12px rgba(0,0,0,0.4)',
                      }}
                    />
                  </div>
                </div>
                <div
                  style={{
                    display: 'flex',
                    justifyContent: 'space-between',
                    fontFamily: FONTS.sans,
                    fontSize: 20,
                    fontWeight: 600,
                    color: 'rgba(255, 255, 255, 0.55)',
                    fontVariantNumeric: 'tabular-nums',
                  }}
                >
                  <span>0:{elapsedSec.toString().padStart(2, '0')}</span>
                  <span>-0:{remainingSec.toString().padStart(2, '0')}</span>
                </div>
              </div>

              {/* Player Controls + Frosted Play Orb */}
              <div
                style={{
                  position: 'absolute',
                  top: 950,
                  left: '50%',
                  transform: 'translateX(-50%)',
                  width: 600,
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'space-between',
                  padding: '0 44px',
                }}
              >
                <svg width="58" height="58" viewBox="0 0 24 24" fill="none">
                  <rect x="4" y="4" width="3" height="16" rx="1.5" fill="#FFFFFF" />
                  <path
                    d="M19.2 4.9C19.2 4.1 18.3 3.6 17.6 4.05L7.9 10.65C7.3 11.05 7.3 11.95 7.9 12.35L17.6 18.95C18.3 19.4 19.2 18.9 19.2 18.1V4.9Z"
                    fill="#FFFFFF"
                  />
                </svg>
                <div
                  style={{
                    width: 170,
                    height: 170,
                    borderRadius: '50%',
                    background:
                      'radial-gradient(130% 130% at 30% 25%, rgba(255,255,255,0.44) 0%, rgba(168,175,188,0.22) 48%, rgba(40,44,52,0.78) 100%)',
                    border: '2px solid rgba(255, 255, 255, 0.42)',
                    boxShadow:
                      '0 28px 64px rgba(0, 0, 0, 0.58), inset 0 2px 8px rgba(255, 255, 255, 0.45)',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    transform: `scale(${beatPulse.toFixed(4)})`,
                  }}
                >
                  <svg
                    width="66"
                    height="66"
                    viewBox="0 0 24 24"
                    fill="none"
                    style={{ transform: 'translateX(4px)' }}
                  >
                    <path
                      d="M7.5 4.8C7.5 3.9 8.5 3.35 9.28 3.82L20.1 10.52C20.85 10.98 20.85 12.06 20.1 12.52L9.28 19.22C8.5 19.69 7.5 19.14 7.5 18.24V4.8Z"
                      fill="#FFFFFF"
                    />
                  </svg>
                </div>
                <svg
                  width="58"
                  height="58"
                  viewBox="0 0 24 24"
                  fill="none"
                  style={{ transform: 'scaleX(-1)' }}
                >
                  <rect x="4" y="4" width="3" height="16" rx="1.5" fill="#FFFFFF" />
                  <path
                    d="M19.2 4.9C19.2 4.1 18.3 3.6 17.6 4.05L7.9 10.65C7.3 11.05 7.3 11.95 7.9 12.35L17.6 18.95C18.3 19.4 19.2 18.9 19.2 18.1V4.9Z"
                    fill="#FFFFFF"
                  />
                </svg>
              </div>

              {/* Speaker + "Lyric" Header */}
              <div
                style={{
                  position: 'absolute',
                  top: 1185,
                  left: 220,
                  right: 220,
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'space-between',
                }}
              >
                <svg width="52" height="52" viewBox="0 0 24 24" fill="none">
                  <rect
                    x="11"
                    y="4"
                    width="10"
                    height="16"
                    rx="2.4"
                    stroke="#FFFFFF"
                    strokeWidth="2"
                  />
                  <circle cx="16" cy="9" r="1.4" fill="#FFFFFF" />
                  <circle
                    cx="16"
                    cy="14.5"
                    r="2.4"
                    stroke="#FFFFFF"
                    strokeWidth="1.8"
                  />
                  <path
                    d="M3 7H7.5M3 11.5H7.5M3 16H6.5L8 18"
                    stroke="#FFFFFF"
                    strokeWidth="2"
                    strokeLinecap="round"
                    strokeLinejoin="round"
                  />
                </svg>
                <span
                  style={{
                    fontFamily: FONTS.display,
                    fontSize: 52,
                    fontWeight: 800,
                    color: '#FFFFFF',
                    letterSpacing: '-0.03em',
                  }}
                >
                  <KineticText
                    text="Lyric"
                    startFrame={0}
                    spreadFrames={10}
                    charDuration={10}
                    mode="pop"
                  />
                </span>
              </div>

              {/* Dynamic Karaoke Lines with Active-Line DOF */}
              <div
                style={{
                  position: 'absolute',
                  top: 1295,
                  left: 220,
                  right: 220,
                  display: 'flex',
                  flexDirection: 'column',
                  gap: 16,
                  overflow: 'visible',
                }}
              >
                {lines.map((line, i) => {
                  const startF = lineStartFrames[i] ?? 0;
                  const nextF = lineStartFrames[i + 1];
                  const enterFocus =
                    i === 0
                      ? 1
                      : interpolate(localFrame, [startF - 8, startF + 10], [0.68, 1], {
                          easing: CURVE_EASINGS.EXPO_OUT,
                          extrapolateLeft: 'clamp',
                          extrapolateRight: 'clamp',
                        });
                  const exitDim =
                    nextF !== undefined
                      ? interpolate(localFrame, [nextF - 2, nextF + 20], [1, 0.34], {
                          easing: CURVE_EASINGS.EXPO_OUT,
                          extrapolateLeft: 'clamp',
                          extrapolateRight: 'clamp',
                        })
                      : 1;
                  const enterBlur =
                    i === 0
                      ? 0
                      : interpolate(localFrame, [startF - 8, startF + 10], [2.4, 0], {
                          easing: CURVE_EASINGS.EXPO_OUT,
                          extrapolateLeft: 'clamp',
                          extrapolateRight: 'clamp',
                        });
                  const exitBlur =
                    nextF !== undefined
                      ? interpolate(localFrame, [nextF - 2, nextF + 20], [0, 3.0], {
                          easing: CURVE_EASINGS.EXPO_OUT,
                          extrapolateLeft: 'clamp',
                          extrapolateRight: 'clamp',
                        })
                      : 0;
                  const totalBlur = enterBlur + exitBlur;
                  const lineScale =
                    (i === 0
                      ? 1.02
                      : interpolate(localFrame, [startF - 6, startF + 12], [0.96, 1.04], {
                          easing: CURVE_EASINGS.EXPO_OUT,
                          extrapolateLeft: 'clamp',
                          extrapolateRight: 'clamp',
                        })) *
                    (nextF !== undefined
                      ? interpolate(localFrame, [nextF - 2, nextF + 20], [1, 0.94], {
                          easing: CURVE_EASINGS.EXPO_OUT,
                          extrapolateLeft: 'clamp',
                          extrapolateRight: 'clamp',
                        })
                      : 1);

                  return (
                    <div
                      key={i}
                      style={{
                        display: 'flex',
                        gap: 20,
                        opacity: enterFocus * exitDim,
                        transform: `scale(${lineScale.toFixed(3)})`,
                        transformOrigin: 'left center',
                        filter:
                          totalBlur > 0.2 ? `blur(${totalBlur.toFixed(2)}px)` : undefined,
                        whiteSpace: 'nowrap',
                      }}
                    >
                      <KaraokeSyllableWord
                        syllables={line.syllables}
                        sceneFrom={sceneFrom}
                        revealStartFrame={i * 3}
                        stretchedIndices={line.stretchedIndices}
                        sustainWave={line.sustainWave}
                      />
                      {line.secondWord && (
                        <KaraokeSyllableWord
                          syllables={line.secondWord.syllables}
                          sceneFrom={sceneFrom}
                          revealStartFrame={i * 3 + 3}
                          stretchedIndices={line.secondWord.stretchedIndices}
                          sustainWave={line.secondWord.sustainWave}
                        />
                      )}
                    </div>
                  );
                })}
              </div>

              {/* Bottom Lyric Progress Pill */}
              <div
                style={{
                  position: 'absolute',
                  top: 1690,
                  right: 220,
                  width: 300,
                  height: 11,
                  borderRadius: 999,
                  backgroundColor: 'rgba(255, 255, 255, 0.22)',
                  overflow: 'hidden',
                }}
              >
                <div
                  style={{
                    width: `${interpolate(localFrame / fps, [0, sceneDurSec], [14, 100], {
                      extrapolateLeft: 'clamp',
                      extrapolateRight: 'clamp',
                    })}%`,
                    height: '100%',
                    backgroundColor: 'rgba(255, 255, 255, 0.78)',
                    borderRadius: 999,
                  }}
                />
              </div>
            </div>
          </AbsoluteFill>
        </CameraRig>
      </AbsoluteFill>

      {/* Optional Centered DOF Notification Popup */}
      {dofStrength > 0.02 && (
        <AbsoluteFill
          style={{
            zIndex: 12,
            background: `radial-gradient(65% 50% at 50% 50%, rgba(12, 14, 18, ${(dofStrength * 0.16).toFixed(3)}) 0%, rgba(10, 12, 16, ${(dofStrength * 0.44).toFixed(3)}) 100%)`,
            pointerEvents: 'none',
          }}
        />
      )}
      {interjection && localFrame >= notifStart && notifOpacity > 0.01 && (
        <div
          style={{
            position: 'absolute',
            top: '50%',
            left: '50%',
            width: 820,
            transform: `translate3d(-50%, calc(-50% + ${notifY.toFixed(2)}px), 0) scale(${notifScale.toFixed(4)})`,
            opacity: notifOpacity,
            filter: notifBlur > 0.2 ? `blur(${notifBlur.toFixed(2)}px)` : undefined,
            backgroundColor: 'rgba(38, 41, 48, 0.96)',
            borderRadius: 34,
            padding: '26px 32px',
            border: '1.5px solid rgba(255, 255, 255, 0.22)',
            boxShadow:
              '0 38px 90px rgba(0, 0, 0, 0.65), 0 10px 28px rgba(0, 0, 0, 0.4), inset 0 1.5px 0 rgba(255, 255, 255, 0.16)',
            display: 'flex',
            alignItems: 'center',
            gap: 24,
            pointerEvents: 'none',
            zIndex: 20,
          }}
        >
          <IMessageBadge size={72} />
          <div style={{ flex: 1 }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'baseline' }}>
              <span
                style={{
                  fontFamily: FONTS.sans,
                  fontSize: 24,
                  fontWeight: 700,
                  color: 'rgba(255, 255, 255, 0.78)',
                }}
              >
                {interjection.sender ?? 'Messages'}
              </span>
              <span
                style={{
                  fontFamily: FONTS.sans,
                  fontSize: 20,
                  fontWeight: 500,
                  color: 'rgba(255, 255, 255, 0.5)',
                }}
              >
                now
              </span>
            </div>
            <div
              style={{
                fontFamily: FONTS.display,
                fontSize: 46,
                fontWeight: 800,
                color: '#FFFFFF',
                marginTop: 4,
              }}
            >
              <KineticText
                text={syllableText(interjection.syllables)}
                charFrames={syllableCharFrames(interjection.syllables, sceneFrom, 2.8)}
                charDuration={14}
                exitStartFrame={interjection.echoFrame}
                exitSpreadFrames={8}
                exitDuration={14}
                mode="pop"
              />
            </div>
          </div>
        </div>
      )}

      {/* Rising dark glass iMessage sheet transition into next scene */}
      {exitSheetP > 0.005 && (
        <div
          style={{
            position: 'absolute',
            inset: 0,
            zIndex: 35,
            backgroundColor: '#262626',
            borderTopLeftRadius: Math.round(interpolate(exitSheetP, [0, 1], [56, 0])),
            borderTopRightRadius: Math.round(interpolate(exitSheetP, [0, 1], [56, 0])),
            borderTop: '3px solid rgba(56, 189, 248, 0.65)',
            boxShadow: '0 -36px 80px rgba(27, 123, 255, 0.32)',
            transform: `translate3d(0, ${interpolate(exitSheetP, [0, 1], [1420, 0]).toFixed(1)}px, 0)`,
            pointerEvents: 'none',
          }}
        />
      )}
    </AbsoluteFill>
  );
};
