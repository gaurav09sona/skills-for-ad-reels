import React from 'react';
import { AbsoluteFill, interpolate, useCurrentFrame } from 'remotion';
import { CameraRig } from '../components/CameraRig';
import { KineticText } from '../components/KineticText';
import { CameraKeyframeSegment, CURVE_EASINGS } from '../config/cameraCurves';
import {
  Syllable,
  syllableCharFrames,
  syllableText,
} from '../config/lyricSync';
import { FONTS } from '../styles/theme';

export interface KineticOrbitSceneProps {
  sceneFrom: number;
  durationInFrames: number;
  keyframes: readonly CameraKeyframeSegment[];
  beatBStartFrame: number;
  beatCStartFrame: number;
  beatASyllables: readonly Syllable[];
  /** Use a lyric phrase or mood tag (never needs song title when unrecognized!) */
  beatABannerText: string;
  beatBLeadInText: string;
  /** Keep to 5-8 characters so 3D orbiting text never clips at the frame edges */
  beatBHeroSyllables: readonly Syllable[];
  beatBWallWord: string;
  beatCSyllables: readonly Syllable[];
  beatCWallChar: string;
  enableBrowserExitWipe?: boolean;
}

const EXTRUDE_DEPTH = 16;
const getExtrudeColor = (layer: number): string => {
  const t = layer / EXTRUDE_DEPTH;
  const r = Math.round(interpolate(t, [0, 1], [255, 244]));
  const g = Math.round(interpolate(t, [0, 1], [250, 194]));
  const b = Math.round(interpolate(t, [0, 1], [234, 68]));
  return `rgb(${r}, ${g}, ${b})`;
};

export const KineticOrbitScene: React.FC<KineticOrbitSceneProps> = ({
  sceneFrom,
  durationInFrames,
  keyframes,
  beatBStartFrame,
  beatCStartFrame,
  beatASyllables,
  beatABannerText,
  beatBLeadInText,
  beatBHeroSyllables,
  beatBWallWord,
  beatCSyllables,
  beatCWallChar,
  enableBrowserExitWipe = true,
}) => {
  const localFrame = useCurrentFrame();
  const isBeatA = localFrame < beatBStartFrame;
  const isBeatB = localFrame >= beatBStartFrame && localFrame < beatCStartFrame;
  const isBeatC = localFrame >= beatCStartFrame;

  const heroChars = Array.from(syllableText(beatBHeroSyllables));
  const heroCharFrames = syllableCharFrames(beatBHeroSyllables, sceneFrom, 2.8);

  const cardEnter = interpolate(localFrame, [0, 20], [0, 1], {
    easing: CURVE_EASINGS.EXPO_OUT,
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  const beatBEnter = interpolate(localFrame, [beatBStartFrame, beatBStartFrame + 22], [0, 1], {
    easing: CURVE_EASINGS.EXPO_OUT,
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  const beatAToBGlow = isBeatA
    ? interpolate(localFrame, [beatBStartFrame - 12, beatBStartFrame - 1], [0, 0.55], {
        easing: CURVE_EASINGS.EXPO_IN,
        extrapolateLeft: 'clamp',
        extrapolateRight: 'clamp',
      })
    : interpolate(localFrame, [beatBStartFrame, beatBStartFrame + 18], [0.55, 0], {
        easing: CURVE_EASINGS.EXPO_OUT,
        extrapolateLeft: 'clamp',
        extrapolateRight: 'clamp',
      });
  const beatBToCDarkWash = interpolate(
    localFrame,
    [beatCStartFrame - 10, beatCStartFrame],
    [0, 0.92],
    { easing: CURVE_EASINGS.EXPO_IN, extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }
  );
  const beatCPulse = isBeatC
    ? interpolate(localFrame, [beatCStartFrame, beatCStartFrame + 20], [0, 1], {
        easing: CURVE_EASINGS.EXPO_OUT,
        extrapolateLeft: 'clamp',
        extrapolateRight: 'clamp',
      })
    : 0;
  const whiteWipeProgress = enableBrowserExitWipe
    ? interpolate(localFrame, [durationInFrames - 12, durationInFrames], [0, 1], {
        easing: CURVE_EASINGS.EXPO_IN,
        extrapolateLeft: 'clamp',
        extrapolateRight: 'clamp',
      })
    : 0;

  return (
    <CameraRig
      keyframes={keyframes}
      tailDrift={{ scale: 0.02, rotateZ: 0.3 }}
      frameOffset={sceneFrom}
      backdropColor={localFrame < beatCStartFrame ? '#6B7D96' : '#242424'}
      vignetteOpacity={0.18}
    >
      <AbsoluteFill style={{ transformStyle: 'preserve-3d', overflow: 'visible' }}>
        {/* BEAT A: Editorial Poster Card */}
        {isBeatA && (
          <AbsoluteFill>
            <div style={{ position: 'absolute', inset: -600, backgroundColor: '#6B7D96' }} />
            <AbsoluteFill style={{ justifyContent: 'center', alignItems: 'center', gap: 28 }}>
              <div
                style={{
                  width: 820,
                  height: 600,
                  borderRadius: 28,
                  backgroundColor: '#F5F6F8',
                  boxShadow: '0 32px 72px rgba(15, 23, 42, 0.22)',
                  padding: '44px 52px',
                  display: 'flex',
                  flexDirection: 'column',
                  justifyContent: 'space-between',
                  transform: `translateY(${interpolate(cardEnter, [0, 1], [60, 0])}px) scale(${interpolate(cardEnter, [0, 1], [0.94, 1])})`,
                }}
              >
                <span
                  style={{
                    fontFamily: FONTS.sans,
                    fontSize: 22,
                    fontWeight: 700,
                    letterSpacing: '0.08em',
                    color: '#64748B',
                    textTransform: 'uppercase',
                  }}
                >
                  AUDIO VISUAL
                </span>
                <div
                  style={{
                    fontFamily: FONTS.display,
                    fontSize: 120,
                    fontWeight: 800,
                    letterSpacing: '-0.04em',
                    lineHeight: 0.94,
                    color: '#0F1115',
                  }}
                >
                  <KineticText
                    text={syllableText(beatASyllables)}
                    charFrames={syllableCharFrames(beatASyllables, sceneFrom, 2.8)}
                    charDuration={20}
                    mode="hero"
                    sustainWave
                  />
                </div>
                <div style={{ width: 44, height: 4, borderRadius: 999, backgroundColor: '#5887E8' }} />
              </div>

              <div
                style={{
                  width: 820,
                  backgroundColor: '#5887E8',
                  borderRadius: 22,
                  padding: '28px 36px',
                  boxShadow: '0 22px 48px rgba(15, 23, 42, 0.2)',
                }}
              >
                <KineticText
                  text={beatABannerText}
                  startFrame={8}
                  spreadFrames={22}
                  charDuration={18}
                  mode="type"
                  style={{
                    fontFamily: FONTS.display,
                    fontSize: 48,
                    fontWeight: 800,
                    letterSpacing: '-0.02em',
                    color: '#FFFFFF',
                    textTransform: 'uppercase',
                  }}
                />
              </div>
            </AbsoluteFill>
          </AbsoluteFill>
        )}

        {/* BEAT B: True 3D Orbiting Gold Extruded Text + 5-Row Parallax Background Wall */}
        {isBeatB && (
          <AbsoluteFill style={{ transformStyle: 'preserve-3d' }}>
            <div
              style={{
                position: 'absolute',
                inset: -1200,
                transform: 'translateZ(-230px)',
                background:
                  'radial-gradient(75% 60% at 50% 50%, #768AA4 0%, #6B7D96 55%, #55667E 100%)',
              }}
            />
            <AbsoluteFill
              style={{
                justifyContent: 'center',
                alignItems: 'center',
                gap: 22,
                transform: 'translateZ(-170px) scale(1.24)',
                opacity: interpolate(beatBEnter, [0, 1], [0.25, 1]),
                pointerEvents: 'none',
                overflow: 'visible',
              }}
            >
              {[0, 1, 2, 3, 4].map((rowIdx) => {
                const dir = rowIdx % 2 === 0 ? -1 : 1;
                const linearT = CURVE_EASINGS.LINEAR(
                  Math.min(1, Math.max(0, (localFrame - beatBStartFrame) / Math.max(1, beatCStartFrame - beatBStartFrame)))
                );
                const scrollX = linearT * 260 * dir + (rowIdx % 2 === 0 ? -40 : 40);
                const isCenterRow = rowIdx === 2;
                return (
                  <div
                    key={rowIdx}
                    style={{
                      display: 'flex',
                      alignItems: 'center',
                      gap: 64,
                      whiteSpace: 'nowrap',
                      transform: `translate3d(${scrollX.toFixed(2)}px, 0, 0)`,
                      filter: !isCenterRow ? 'blur(1.8px)' : 'blur(0.8px)',
                    }}
                  >
                    {Array.from({ length: 8 }, (_, repIdx) => (
                      <span
                        key={repIdx}
                        style={{
                          fontFamily: FONTS.display,
                          fontSize: 136,
                          fontWeight: 800,
                          lineHeight: 0.96,
                          letterSpacing: '-0.03em',
                          color: '#F8FAFC',
                          opacity: isCenterRow ? 0.08 : 0.13,
                          textTransform: 'uppercase',
                        }}
                      >
                        {beatBWallWord}
                      </span>
                    ))}
                  </div>
                );
              })}
            </AbsoluteFill>

            <AbsoluteFill
              style={{
                justifyContent: 'center',
                alignItems: 'center',
                transformStyle: 'preserve-3d',
                gap: 22,
                transform: `scale(${interpolate(beatBEnter, [0, 1], [0.92, 1])})`,
              }}
            >
              <div
                style={{
                  fontFamily: FONTS.serif,
                  fontStyle: 'italic',
                  fontSize: 48,
                  color: 'rgba(255, 255, 255, 0.9)',
                  transform: 'translate3d(-115px, 0, 18px)',
                }}
              >
                {beatBLeadInText}
              </div>
              <div style={{ display: 'flex', alignItems: 'center', transformStyle: 'preserve-3d' }}>
                {heroChars.map((ch, charIdx) => {
                  const cStart = heroCharFrames[charIdx] ?? beatBStartFrame;
                  const rawP = Math.min(1, Math.max(0, (localFrame - cStart) / 20));
                  const ease = CURVE_EASINGS.EXPO_OUT(rawP);
                  const cAlpha = interpolate(localFrame, [cStart, cStart + 14], [0, 1], {
                    easing: CURVE_EASINGS.EXPO_OUT,
                    extrapolateLeft: 'clamp',
                    extrapolateRight: 'clamp',
                  });
                  const wave =
                    rawP >= 1 ? Math.sin((localFrame - cStart) * 0.11 - charIdx * 0.48) * 3.0 : 0;
                  return (
                    <div
                      key={charIdx}
                      style={{
                        position: 'relative',
                        transformStyle: 'preserve-3d',
                        opacity: cAlpha,
                        transform: `translate3d(0, ${(interpolate(ease, [0, 1], [10, 0]) + wave).toFixed(2)}px, 0) scale(${interpolate(ease, [0, 1], [0.88, 1]).toFixed(3)})`,
                      }}
                    >
                      {Array.from({ length: EXTRUDE_DEPTH }, (_, idx) => {
                        const layer = EXTRUDE_DEPTH - idx;
                        return (
                          <span
                            key={layer}
                            aria-hidden
                            style={{
                              position: 'absolute',
                              inset: 0,
                              fontFamily: FONTS.display,
                              fontSize: 132,
                              fontWeight: 800,
                              letterSpacing: '-0.035em',
                              lineHeight: 0.92,
                              color: getExtrudeColor(layer),
                              transform: `translate3d(0px, ${(layer * 0.55).toFixed(2)}px, ${(-layer * 5.8).toFixed(1)}px)`,
                            }}
                          >
                            {ch}
                          </span>
                        );
                      })}
                      <span
                        style={{
                          position: 'relative',
                          fontFamily: FONTS.display,
                          fontSize: 132,
                          fontWeight: 800,
                          letterSpacing: '-0.035em',
                          lineHeight: 0.92,
                          color: '#FFFFFF',
                          display: 'inline-block',
                        }}
                      >
                        {ch}
                      </span>
                    </div>
                  );
                })}
              </div>
            </AbsoluteFill>

            {beatBToCDarkWash > 0 && (
              <div
                style={{
                  position: 'absolute',
                  inset: -700,
                  transform: 'translateZ(160px)',
                  backgroundColor: '#242424',
                  opacity: beatBToCDarkWash,
                  pointerEvents: 'none',
                }}
              />
            )}
          </AbsoluteFill>
        )}

        {beatAToBGlow > 0.01 && (
          <div
            style={{
              position: 'absolute',
              inset: -500,
              transform: 'translateZ(120px)',
              background:
                'radial-gradient(55% 45% at 50% 50%, rgba(254, 240, 138, 0.58) 0%, rgba(250, 204, 21, 0.2) 44%, transparent 74%)',
              opacity: beatAToBGlow,
              pointerEvents: 'none',
            }}
          />
        )}

        {/* BEAT C: Dark Held-Vowel Continuation Wall */}
        {isBeatC && (
          <AbsoluteFill>
            <div style={{ position: 'absolute', inset: -600, backgroundColor: '#242424' }} />
            {beatCPulse > 0 && beatCPulse < 0.99 && (
              <div
                style={{
                  position: 'absolute',
                  top: '50%',
                  left: '50%',
                  width: 980,
                  height: 980,
                  borderRadius: '50%',
                  border: '4px solid rgba(56, 189, 248, 0.55)',
                  transform: `translate(-50%, -50%) scale(${interpolate(beatCPulse, [0, 1], [0.18, 1.45]).toFixed(3)})`,
                  opacity: (1 - beatCPulse) * 0.85,
                  pointerEvents: 'none',
                }}
              />
            )}
            <AbsoluteFill style={{ justifyContent: 'center', alignItems: 'center', gap: 16 }}>
              {[0, 1, 2, 3, 4].map((rowIdx) => {
                const dir = rowIdx % 2 === 0 ? -1 : 1;
                const linearT = CURVE_EASINGS.LINEAR(
                  Math.min(1, Math.max(0, (localFrame - beatCStartFrame) / Math.max(1, durationInFrames - beatCStartFrame)))
                );
                const isCenterRow = rowIdx === 2;
                return (
                  <div
                    key={rowIdx}
                    style={{
                      position: 'relative',
                      width: '100%',
                      height: 146,
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'center',
                    }}
                  >
                    <div
                      style={{
                        position: 'absolute',
                        display: 'flex',
                        gap: 56,
                        whiteSpace: 'nowrap',
                        transform: `translate3d(${(linearT * 260 * dir).toFixed(2)}px, 0, 0)`,
                        filter: !isCenterRow ? 'blur(1.8px)' : undefined,
                      }}
                    >
                      {Array.from({ length: 14 }, (_, repIdx) => (
                        <span
                          key={repIdx}
                          style={{
                            fontFamily: FONTS.display,
                            fontSize: 138,
                            fontWeight: 800,
                            color: '#F8FAFC',
                            opacity: isCenterRow ? 0.05 : 0.09,
                          }}
                        >
                          {beatCWallChar}
                        </span>
                      ))}
                    </div>
                    {isCenterRow && (
                      <div style={{ position: 'relative', zIndex: 2 }}>
                        <KineticText
                          text={syllableText(beatCSyllables)}
                          charFrames={syllableCharFrames(beatCSyllables, sceneFrom, 2)}
                          charDuration={22}
                          mode="hero"
                          smoothGrow
                          sustainWave
                          style={{
                            fontFamily: FONTS.display,
                            fontSize: 146,
                            fontWeight: 800,
                            color: '#38BDF8',
                            textShadow: '0 0 46px rgba(56, 189, 248, 0.55)',
                          }}
                        />
                      </div>
                    )}
                  </div>
                );
              })}
            </AbsoluteFill>
          </AbsoluteFill>
        )}

        {whiteWipeProgress > 0 && (
          <div
            style={{
              position: 'absolute',
              inset: -600,
              transform: 'translateZ(160px)',
              backgroundColor: '#F3F5F8',
              clipPath: `inset(${interpolate(whiteWipeProgress, [0, 1], [48, 0])}% ${interpolate(whiteWipeProgress, [0, 1], [14, 0])}% round ${interpolate(whiteWipeProgress, [0, 1], [42, 0])}px)`,
              pointerEvents: 'none',
            }}
          />
        )}
      </AbsoluteFill>
    </CameraRig>
  );
};
