import React from 'react';
import { AbsoluteFill, interpolate, useCurrentFrame } from 'remotion';
import { CameraRig } from '../components/CameraRig';
import { CoverArtwork } from '../components/CoverArtwork';
import { KineticText } from '../components/KineticText';
import { CameraKeyframeSegment, CURVE_EASINGS } from '../config/cameraCurves';
import {
  Syllable,
  syllableCharFrames,
  syllableText,
  wordStartFrame,
} from '../config/lyricSync';
import { COLORS, FONTS } from '../styles/theme';

export interface GoogleClimaxSceneProps {
  sceneFrom: number;
  durationInFrames: number;
  keyframes: readonly CameraKeyframeSegment[];
  searchPart1Syllables: readonly Syllable[];
  searchPart2Syllables?: readonly Syllable[];
  /** 2 or 3 progressive climax syllable groups (e.g. ["KAR", "NA", "MUUUUUUUU"]) */
  climaxWords: readonly (readonly Syllable[])[];
  resultsQueryText: string;
  /** Pass song title when recognized, or the sung lyric phrase itself when unrecognized! */
  resultHeadline: string;
  resultSubline?: string;
  /** Pass null for unrecognized tracks so CoverArtwork stays clean & text-free */
  coverTitle?: string | null;
}

const GOOGLE_LETTERS = [
  { char: 'G', color: '#4285F4' },
  { char: 'o', color: '#EA4335' },
  { char: 'o', color: '#FBBC05' },
  { char: 'g', color: '#4285F4' },
  { char: 'l', color: '#34A853' },
  { char: 'e', color: '#EA4335' },
];

const RESULTS_TABS = ['AI Mode', 'All', 'Videos', 'Images', 'Short videos', 'Shopping', 'News'];

export const GoogleClimaxScene: React.FC<GoogleClimaxSceneProps> = ({
  sceneFrom,
  durationInFrames,
  keyframes,
  searchPart1Syllables,
  searchPart2Syllables,
  climaxWords,
  resultsQueryText,
  resultHeadline,
  resultSubline,
  coverTitle = null,
}) => {
  const localFrame = useCurrentFrame();

  const fSearch2 = searchPart2Syllables
    ? wordStartFrame(searchPart2Syllables, sceneFrom)
    : 999999;
  const wordStarts = climaxWords.map((w) => wordStartFrame(w, sceneFrom));
  const fResultsReveal = wordStarts[0] ?? Math.round(durationInFrames * 0.5);
  const fLastWord = wordStarts[wordStarts.length - 1] ?? fResultsReveal;
  const showResults = localFrame >= fResultsReveal;
  const isFinalWord = localFrame >= fLastWord;

  const browserEnter = interpolate(localFrame, [0, 20], [0, 1], {
    easing: CURVE_EASINGS.EXPO_OUT,
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  const chromeLoadBar = interpolate(localFrame, [0, 24], [0, 1], {
    easing: CURVE_EASINGS.EXPO_OUT,
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  const clickRippleP = interpolate(
    localFrame,
    [fResultsReveal - 10, fResultsReveal + 2],
    [0, 1],
    { easing: CURVE_EASINGS.EXPO_OUT, extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }
  );
  const resultsPageEnter = interpolate(
    localFrame,
    [fResultsReveal, fResultsReveal + 16],
    [0, 1],
    { easing: CURVE_EASINGS.EXPO_OUT, extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }
  );

  // Subtle crimson impact shake on final climax hit
  const finalPulse =
    localFrame >= fLastWord && localFrame <= fLastWord + 22
      ? 1 - CURVE_EASINGS.EXPO_OUT((localFrame - fLastWord) / 22)
      : 0;
  const glitchX = finalPulse > 0 ? Math.sin(localFrame * 3.8) * 12 * finalPulse : 0;
  const glitchY = finalPulse > 0 ? Math.cos(localFrame * 4.2) * 7 * finalPulse : 0;

  return (
    <CameraRig
      keyframes={keyframes}
      tailDrift={{ scale: 0.03, rotateZ: 0.4 }}
      frameOffset={sceneFrom}
      backdropColor={showResults ? '#FFFFFF' : '#F3F5F8'}
      vignetteOpacity={0.1}
    >
      <AbsoluteFill style={{ transformStyle: 'preserve-3d', overflow: 'visible' }}>
        <div
          style={{
            position: 'absolute',
            inset: -600,
            backgroundColor: showResults ? '#FFFFFF' : '#F3F5F8',
            transform: 'translateZ(-100px)',
          }}
        />

        {/* PHASE 1: Floating macOS Chrome Homepage */}
        {!showResults && (
          <AbsoluteFill style={{ justifyContent: 'center', alignItems: 'center' }}>
            <div
              style={{
                width: 980,
                height: 1040,
                borderRadius: 28,
                backgroundColor: '#FFFFFF',
                border: '1.5px solid #E2E6EC',
                boxShadow: '0 38px 90px rgba(15, 23, 42, 0.12)',
                overflow: 'hidden',
                display: 'flex',
                flexDirection: 'column',
                position: 'relative',
                transform: `translateY(${interpolate(browserEnter, [0, 1], [52, 0]).toFixed(1)}px) scale(${interpolate(browserEnter, [0, 1], [0.94, 1]).toFixed(3)})`,
              }}
            >
              {chromeLoadBar < 0.99 && (
                <div
                  style={{
                    position: 'absolute',
                    top: 57,
                    left: 0,
                    width: `${(chromeLoadBar * 100).toFixed(1)}%`,
                    height: 4,
                    background:
                      'linear-gradient(90deg, #4285F4 0%, #EA4335 35%, #FBBC05 70%, #34A853 100%)',
                    opacity: interpolate(chromeLoadBar, [0, 0.7, 1], [1, 0.9, 0]),
                    zIndex: 12,
                  }}
                />
              )}

              <div
                style={{
                  height: 58,
                  padding: '0 26px',
                  backgroundColor: '#F8F9FB',
                  borderBottom: '1px solid #ECEEF2',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'space-between',
                }}
              >
                <div style={{ display: 'flex', gap: 10 }}>
                  <span style={{ width: 14, height: 14, borderRadius: '50%', backgroundColor: '#FF5F56' }} />
                  <span style={{ width: 14, height: 14, borderRadius: '50%', backgroundColor: '#FFBD2E' }} />
                  <span style={{ width: 14, height: 14, borderRadius: '50%', backgroundColor: '#27C93F' }} />
                </div>
                <div
                  style={{
                    padding: '6px 46px',
                    borderRadius: 999,
                    backgroundColor: '#FFFFFF',
                    border: '1px solid #E5E7EB',
                    fontFamily: FONTS.sans,
                    fontSize: 16,
                    color: '#6B7280',
                  }}
                >
                  google.com
                </div>
                <div style={{ width: 28 }} />
              </div>

              <div
                style={{
                  flex: 1,
                  display: 'flex',
                  flexDirection: 'column',
                  alignItems: 'center',
                  justifyContent: 'center',
                  gap: 36,
                  marginTop: -24,
                }}
              >
                <div
                  style={{
                    display: 'flex',
                    fontFamily: FONTS.display,
                    fontSize: 142,
                    fontWeight: 600,
                    letterSpacing: '-0.04em',
                    lineHeight: 1,
                  }}
                >
                  {GOOGLE_LETTERS.map((item, idx) => {
                    const lStart = 4 + idx * 2.4;
                    const pop = CURVE_EASINGS.BACK_OUT(
                      Math.min(1, Math.max(0, (localFrame - lStart) / 14))
                    );
                    return (
                      <span
                        key={idx}
                        style={{
                          color: item.color,
                          display: 'inline-block',
                          opacity: interpolate(localFrame, [lStart, lStart + 4], [0, 1], {
                            extrapolateLeft: 'clamp',
                            extrapolateRight: 'clamp',
                          }),
                          transform: `translateY(${interpolate(pop, [0, 1], [26, 0])}px) scale(${interpolate(pop, [0, 1], [0.55, 1])})`,
                        }}
                      >
                        {item.char}
                      </span>
                    );
                  })}
                </div>

                <div
                  style={{
                    width: 780,
                    height: 88,
                    borderRadius: 999,
                    backgroundColor: '#FFFFFF',
                    border: '1.5px solid #DFE1E5',
                    boxShadow: '0 10px 28px rgba(32, 33, 36, 0.08)',
                    padding: '0 30px',
                    display: 'flex',
                    alignItems: 'center',
                    gap: 18,
                  }}
                >
                  <svg width="30" height="30" viewBox="0 0 24 24" fill="none">
                    <circle cx="11" cy="11" r="7" stroke="#9AA0A6" strokeWidth="2.3" />
                    <path d="M16.5 16.5L21 21" stroke="#9AA0A6" strokeWidth="2.3" strokeLinecap="round" />
                  </svg>
                  <div
                    style={{
                      fontFamily: FONTS.sans,
                      fontSize: 36,
                      color: '#202124',
                      display: 'inline-flex',
                      alignItems: 'center',
                    }}
                  >
                    <KineticText
                      text={syllableText(searchPart1Syllables)}
                      charFrames={syllableCharFrames(searchPart1Syllables, sceneFrom, 2.4)}
                      charDuration={10}
                      mode="type"
                      caretColor={localFrame < fSearch2 ? '#4285F4' : undefined}
                      caretHeight={38}
                    />
                    {searchPart2Syllables && localFrame >= fSearch2 && (
                      <KineticText
                        text={syllableText(searchPart2Syllables)}
                        charFrames={syllableCharFrames(searchPart2Syllables, sceneFrom, 2.4)}
                        charDuration={10}
                        mode="type"
                        caretColor="#4285F4"
                        caretHeight={38}
                      />
                    )}
                  </div>
                </div>

                <div style={{ position: 'relative', display: 'flex', gap: 18 }}>
                  {clickRippleP > 0.01 && (
                    <div
                      style={{
                        position: 'absolute',
                        top: '50%',
                        left: 112,
                        width: 220,
                        height: 220,
                        borderRadius: '50%',
                        border: '4px solid rgba(66, 133, 244, 0.65)',
                        transform: `translate(-50%, -50%) scale(${interpolate(clickRippleP, [0, 1], [0.2, 4.8]).toFixed(3)})`,
                        opacity: 1 - clickRippleP,
                        pointerEvents: 'none',
                      }}
                    />
                  )}
                  <div
                    style={{
                      padding: '15px 30px',
                      borderRadius: 10,
                      backgroundColor: '#F8F9FA',
                      border: '1px solid #DADCE0',
                      fontFamily: FONTS.sans,
                      fontSize: 24,
                      fontWeight: 500,
                      color: '#3C4043',
                    }}
                  >
                    Google Search
                  </div>
                  <div
                    style={{
                      padding: '15px 30px',
                      borderRadius: 10,
                      backgroundColor: '#F8F9FA',
                      border: '1px solid #DADCE0',
                      fontFamily: FONTS.sans,
                      fontSize: 24,
                      fontWeight: 500,
                      color: '#3C4043',
                    }}
                  >
                    I&apos;m Feeling Lucky
                  </div>
                </div>
              </div>
            </div>
          </AbsoluteFill>
        )}

        {/* PHASE 2: Search Results + Per-Word DOF Climax Stage */}
        {showResults && (
          <AbsoluteFill
            style={{
              backgroundColor: '#FFFFFF',
              transform: `translate3d(0, ${interpolate(resultsPageEnter, [0, 1], [36, 0]).toFixed(1)}px, 0)`,
            }}
          >
            <div style={{ padding: '64px 72px 0 72px', borderBottom: '1px solid #EBEBEB' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: 28, marginBottom: 24 }}>
                <div style={{ display: 'flex', fontFamily: FONTS.display, fontSize: 46, fontWeight: 700 }}>
                  {GOOGLE_LETTERS.map((item, idx) => (
                    <span key={idx} style={{ color: item.color }}>
                      {item.char}
                    </span>
                  ))}
                </div>
                <div
                  style={{
                    flex: 1,
                    height: 68,
                    borderRadius: 999,
                    border: '1.5px solid #DFE1E5',
                    padding: '0 26px',
                    display: 'flex',
                    alignItems: 'center',
                    fontFamily: FONTS.sans,
                    fontSize: 27,
                    color: '#202124',
                  }}
                >
                  {resultsQueryText}
                </div>
              </div>
              <div style={{ display: 'flex', gap: 30, paddingLeft: 170 }}>
                {RESULTS_TABS.map((tab) => {
                  const isAll = tab === 'All';
                  return (
                    <div
                      key={tab}
                      style={{
                        paddingBottom: 14,
                        borderBottom: isAll ? '3px solid #1A73E8' : '3px solid transparent',
                        fontFamily: FONTS.sans,
                        fontSize: 21,
                        fontWeight: isAll ? 700 : 500,
                        color: isAll ? '#1A73E8' : '#70757A',
                      }}
                    >
                      {tab}
                    </div>
                  );
                })}
              </div>
            </div>

            <div style={{ padding: '28px 110px' }}>
              <div style={{ fontFamily: FONTS.sans, fontSize: 20, color: '#70757A', marginBottom: 26 }}>
                About 1,420,000 results (0.34 seconds)
              </div>

              <div
                style={{
                  width: 860,
                  borderRadius: 24,
                  border: '1px solid #E5E7EB',
                  backgroundColor: '#FFFFFF',
                  boxShadow: '0 20px 48px rgba(15, 17, 21, 0.08)',
                  overflow: 'visible',
                  position: 'relative',
                }}
              >
                <div style={{ width: 860, height: 484, position: 'relative', overflow: 'visible' }}>
                  <div
                    style={{
                      position: 'absolute',
                      inset: 0,
                      borderTopLeftRadius: 24,
                      borderTopRightRadius: 24,
                      overflow: 'hidden',
                    }}
                  >
                    <CoverArtwork
                      title={coverTitle}
                      style={{ width: '100%', height: '100%' }}
                      borderRadius={0}
                    />
                    <div
                      style={{
                        position: 'absolute',
                        inset: 0,
                        backgroundColor: isFinalWord
                          ? 'rgba(15, 17, 21, 0.58)'
                          : 'rgba(15, 17, 21, 0.4)',
                      }}
                    />
                  </div>

                  {/* Left-Anchored UI-Breaking Climax Card */}
                  <div
                    style={{
                      position: 'absolute',
                      inset: 0,
                      display: 'flex',
                      alignItems: 'center',
                      paddingLeft: 70,
                      overflow: 'visible',
                      zIndex: 5,
                      transform: `translate3d(${glitchX}px, ${glitchY}px, 0)`,
                    }}
                  >
                    <div
                      style={{
                        padding: '24px 40px',
                        borderRadius: 24,
                        backgroundColor: 'rgba(255, 255, 255, 0.97)',
                        border: `2.5px solid ${isFinalWord ? COLORS.crimsonAlert : 'rgba(15, 17, 21, 0.14)'}`,
                        boxShadow: isFinalWord
                          ? '0 30px 72px rgba(225, 29, 72, 0.48)'
                          : '0 24px 52px rgba(15, 17, 21, 0.25)',
                        display: 'flex',
                        flexDirection: 'column',
                        gap: 12,
                      }}
                    >
                      <div
                        style={{
                          width: isFinalWord ? 320 : 120,
                          height: 5,
                          borderRadius: 999,
                          backgroundColor: COLORS.crimsonAlert,
                        }}
                      />
                      <div
                        style={{
                          display: 'inline-flex',
                          alignItems: 'baseline',
                          gap: 24,
                          fontFamily: FONTS.display,
                          fontSize: 64,
                          fontWeight: 800,
                          letterSpacing: '-0.03em',
                          lineHeight: 0.98,
                        }}
                      >
                        {climaxWords.map((syls, idx) => {
                          const wStart = wordStarts[idx];
                          if (localFrame < wStart) return null;
                          const nextStart = wordStarts[idx + 1];
                          const isLast = idx === climaxWords.length - 1;
                          const dim =
                            nextStart !== undefined
                              ? interpolate(localFrame, [nextStart, nextStart + 18], [1, 0.34], {
                                  extrapolateLeft: 'clamp',
                                  extrapolateRight: 'clamp',
                                })
                              : 1;
                          const blur =
                            nextStart !== undefined
                              ? interpolate(localFrame, [nextStart, nextStart + 18], [0, 2.6], {
                                  extrapolateLeft: 'clamp',
                                  extrapolateRight: 'clamp',
                                })
                              : 0;
                          return (
                            <span
                              key={idx}
                              style={{
                                opacity: dim,
                                filter: blur > 0.2 ? `blur(${blur.toFixed(2)}px)` : undefined,
                              }}
                            >
                              <KineticText
                                text={syllableText(syls)}
                                charFrames={syllableCharFrames(syls, sceneFrom, 2.6)}
                                charDuration={isLast ? 22 : 18}
                                mode="hero"
                                smoothGrow
                                sustainWave={isLast}
                                style={{
                                  color: isLast ? COLORS.crimsonAlert : COLORS.deepCharcoal,
                                  textShadow: isLast
                                    ? '0 8px 26px rgba(225, 29, 72, 0.35)'
                                    : undefined,
                                }}
                              />
                            </span>
                          );
                        })}
                      </div>
                    </div>
                  </div>
                </div>

                <div style={{ padding: '24px 30px' }}>
                  <div
                    style={{
                      fontFamily: FONTS.display,
                      fontSize: 32,
                      fontWeight: 700,
                      color: '#1A0DAB',
                    }}
                  >
                    {resultHeadline}
                  </div>
                  {resultSubline && (
                    <div
                      style={{
                        fontFamily: FONTS.sans,
                        fontSize: 21,
                        color: '#4D5156',
                        marginTop: 6,
                      }}
                    >
                      {resultSubline}
                    </div>
                  )}
                </div>
              </div>
            </div>

            {finalPulse > 0.01 && (
              <div
                style={{
                  position: 'absolute',
                  inset: -600,
                  backgroundColor: COLORS.crimsonAlert,
                  opacity: Math.min(0.22, finalPulse * 0.22),
                  pointerEvents: 'none',
                }}
              />
            )}
          </AbsoluteFill>
        )}
      </AbsoluteFill>
    </CameraRig>
  );
};
