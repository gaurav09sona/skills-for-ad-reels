import React from 'react';
import {
  AbsoluteFill,
  interpolate,
  useCurrentFrame,
  useVideoConfig,
} from 'remotion';
import { CameraRig, solvePhysicsCamera } from '../components/CameraRig';
import { KineticPopMode, KineticText } from '../components/KineticText';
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
import { COLORS, FONTS } from '../styles/theme';

export interface ChatBubbleItem {
  syllables?: readonly Syllable[];
  /** For a non-lyric typing indicator ("...") set isTypingDots: true + startSec */
  isTypingDots?: boolean;
  startSec?: number;
  left?: number;
  fontSize?: number;
  fontWeight?: number;
  popMode?: KineticPopMode;
  sustainWave?: boolean;
  align?: 'left' | 'right';
}

export interface DiagonalSplitConfig {
  leftSyllables: readonly Syllable[];
  rightSyllables: readonly Syllable[];
}

export interface IMessageChatSceneProps {
  sceneFrom: number;
  durationInFrames: number;
  keyframes: readonly CameraKeyframeSegment[];
  bubbles: readonly ChatBubbleItem[];
  split?: DiagonalSplitConfig;
  timestampLabel?: string;
  enableExitPeel?: boolean;
}

const ACTIVE_BUBBLE_BOTTOM = 635;
const COMPOSER_BAR_BOTTOM = 495;

const IMessageBubble: React.FC<{
  text: string;
  charFrames: readonly number[];
  popMode?: KineticPopMode;
  sustainWave?: boolean;
  fontSize?: number;
  fontWeight?: number;
  bgColor?: string;
  textColor?: string;
  shadowColor?: string;
  align?: 'left' | 'right';
}> = ({
  text,
  charFrames,
  popMode = 'pop',
  sustainWave = false,
  fontSize = 72,
  fontWeight = 600,
  bgColor = '#1B7BFF',
  textColor = '#FFFFFF',
  shadowColor = 'rgba(27, 123, 255, 0.36)',
  align = 'right',
}) => {
  const localFrame = useCurrentFrame();
  let sylPulse = 0;
  for (let i = 0; i < charFrames.length; i++) {
    const isNewSyl = i === 0 || charFrames[i] - charFrames[i - 1] > 12;
    if (!isNewSyl) continue;
    const since = localFrame - charFrames[i];
    if (since >= 0 && since <= 18) {
      sylPulse = Math.max(
        sylPulse,
        Math.sin(CURVE_EASINGS.EXPO_OUT(since / 18) * Math.PI) * 0.03
      );
    }
  }
  const isRight = align === 'right';
  const cornerRadius = Math.round(fontSize * 0.68);
  const tailW = Math.round(fontSize * 0.72);
  const tailH = Math.round(fontSize * 0.54);
  const tailOutset = -Math.round(fontSize * 0.14);

  return (
    <div
      style={{
        position: 'relative',
        display: 'inline-flex',
        alignItems: 'center',
        padding: `${Math.round(fontSize * 0.32)}px ${Math.round(fontSize * 0.56)}px`,
        borderRadius: cornerRadius,
        backgroundColor: bgColor,
        boxShadow: `0 20px 44px ${shadowColor}, 0 6px 16px rgba(0, 0, 0, 0.24), inset 0 1.5px 0 rgba(255, 255, 255, 0.25)`,
        transform: `scale(${(1 + sylPulse).toFixed(4)})`,
      }}
    >
      <KineticText
        text={text}
        charFrames={charFrames}
        charDuration={20}
        mode={popMode}
        sustainWave={sustainWave}
        preserveLayout={false}
        smoothGrow
        style={{
          fontFamily: FONTS.sans,
          fontSize,
          fontWeight,
          color: textColor,
          letterSpacing: fontWeight >= 800 ? '-0.04em' : '-0.025em',
          lineHeight: 1.04,
          position: 'relative',
          zIndex: 1,
        }}
      />
      {/* Seamless proportional Apple iMessage tail anchored deep inside the bubble corner */}
      <svg
        width={tailW}
        height={tailH}
        viewBox="0 0 56 42"
        fill="none"
        style={{
          position: 'absolute',
          bottom: 0,
          ...(isRight
            ? { right: tailOutset }
            : { left: tailOutset, transform: 'scaleX(-1)' }),
          pointerEvents: 'none',
        }}
      >
        <path
          d="M12 14 H37 C36 27 43 36 54 41 C40 42 27 39 17 32 L12 14 Z"
          fill={bgColor}
        />
      </svg>
    </div>
  );
};

export const IMessageChatScene: React.FC<IMessageChatSceneProps> = ({
  sceneFrom,
  durationInFrames,
  keyframes,
  bubbles,
  split,
  timestampLabel = 'Today, 11:42 PM',
  enableExitPeel = true,
}) => {
  const localFrame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const bubbleStarts = bubbles.map((b) =>
    b.syllables
      ? wordStartFrame(b.syllables, sceneFrom)
      : Math.round((b.startSec ?? 0) * fps - sceneFrom)
  );

  const splitStart = split ? wordStartFrame(split.leftSyllables, sceneFrom) : 999999;
  const splitRightStart = split ? wordStartFrame(split.rightSyllables, sceneFrom) : 999999;
  const isSplit = split !== undefined && localFrame >= splitStart;

  const camPose = solvePhysicsCamera(keyframes, localFrame, fps);
  const barTrackX = Math.max(-140, Math.min(310, -camPose.x * 0.78));

  const allTriggers = [...bubbleStarts, ...(split ? [splitStart, splitRightStart] : [])];
  let barRecoil = 0;
  for (const trig of allTriggers) {
    const since = localFrame - trig;
    if (since >= 0 && since <= 20) {
      barRecoil = Math.max(barRecoil, Math.sin(CURVE_EASINGS.EXPO_OUT(since / 20) * Math.PI));
    }
  }

  const exitPeel = enableExitPeel
    ? interpolate(localFrame, [durationInFrames - 14, durationInFrames], [0, 1], {
        easing: CURVE_EASINGS.EXPO_IN,
        extrapolateLeft: 'clamp',
        extrapolateRight: 'clamp',
      })
    : 0;
  const peelEdgePct = interpolate(exitPeel, [0, 1], [120, -20]);
  const entrySheen = interpolate(localFrame, [0, 18], [0, 1], {
    easing: CURVE_EASINGS.EXPO_OUT,
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  const bpmPhase = (localFrame / 60) * (SONG_BPM / 60) * Math.PI * 2;

  return (
    <AbsoluteFill style={{ backgroundColor: '#262626' }}>
      <CameraRig
        keyframes={keyframes}
        tailDrift={{ scale: 0.015, rotateZ: 0.25 }}
        frameOffset={sceneFrom}
        backdropColor="#262626"
        vignetteOpacity={0.16}
      >
        <AbsoluteFill style={{ overflow: 'visible' }}>
          <div style={{ position: 'absolute', inset: -1200, backgroundColor: '#262626' }} />

          {!isSplit && (
            <AbsoluteFill style={{ overflow: 'visible' }}>
              <div
                style={{
                  position: 'absolute',
                  top: 230,
                  left: 0,
                  right: 0,
                  display: 'flex',
                  justifyContent: 'center',
                  opacity:
                    bubbleStarts.length > 1
                      ? interpolate(
                          localFrame,
                          [bubbleStarts[1], bubbleStarts[1] + 22],
                          [1, 0],
                          { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }
                        )
                      : 1,
                }}
              >
                <KineticText
                  text={timestampLabel}
                  startFrame={4}
                  spreadFrames={14}
                  charDuration={14}
                  mode="type"
                  style={{
                    fontFamily: FONTS.sans,
                    fontSize: 25,
                    fontWeight: 500,
                    color: 'rgba(255, 255, 255, 0.46)',
                  }}
                />
              </div>

              {bubbles.map((b, idx) => {
                const startF = bubbleStarts[idx];
                if (localFrame < startF) return null;

                const enterP = interpolate(localFrame, [startF, startF + 24], [0, 1], {
                  easing: CURVE_EASINGS.EXPO_OUT,
                  extrapolateLeft: 'clamp',
                  extrapolateRight: 'clamp',
                });

                // Accumulate upward stack pushes from every subsequent bubble
                let shiftY = 0;
                let blurPx = 0;
                let alpha = interpolate(localFrame, [startF, startF + 9], [0, 1], {
                  easing: CURVE_EASINGS.EXPO_OUT,
                  extrapolateLeft: 'clamp',
                  extrapolateRight: 'clamp',
                });
                let ageScale = 1;

                for (let j = idx + 1; j < bubbles.length; j++) {
                  const pushP = interpolate(
                    localFrame,
                    [bubbleStarts[j], bubbleStarts[j] + 26],
                    [0, 1],
                    {
                      easing: CURVE_EASINGS.EXPO_OUT,
                      extrapolateLeft: 'clamp',
                      extrapolateRight: 'clamp',
                    }
                  );
                  const step = j - idx;
                  shiftY -= pushP * 190;
                  blurPx += pushP * (step === 1 ? 4.3 : 3.2);
                  alpha *= interpolate(
                    pushP,
                    [0, 1],
                    [1, step >= 3 ? 0 : step === 2 ? 0.38 : 0.44]
                  );
                  if (step === 1) ageScale *= interpolate(pushP, [0, 1], [1, 0.88]);
                }

                if (alpha <= 0.01) return null;

                return (
                  <div
                    key={idx}
                    style={{
                      position: 'absolute',
                      bottom: ACTIVE_BUBBLE_BOTTOM,
                      left: b.left ?? (b.align === 'left' ? 150 : 250),
                      transform: `translate3d(0, ${(interpolate(enterP, [0, 1], [150, 0]) + shiftY).toFixed(2)}px, 0) rotateZ(${interpolate(enterP, [0, 1], [-6, -2]).toFixed(2)}deg) scale(${(interpolate(enterP, [0, 1], [0.68, 1]) * ageScale).toFixed(3)})`,
                      transformOrigin: 'left bottom',
                      opacity: alpha,
                      filter: blurPx > 0.2 ? `blur(${blurPx.toFixed(1)}px)` : undefined,
                    }}
                  >
                    {b.isTypingDots ? (
                      <div
                        style={{
                          position: 'relative',
                          display: 'inline-flex',
                          alignItems: 'center',
                          gap: 16,
                          padding: '30px 42px',
                          borderRadius: 42,
                          backgroundColor: '#3E3E40',
                          boxShadow: '0 18px 40px rgba(0, 0, 0, 0.35)',
                        }}
                      >
                        {[0, 1, 2].map((dotIdx) => {
                          const phase = bpmPhase - dotIdx * 0.85;
                          return (
                            <div
                              key={dotIdx}
                              style={{
                                width: 18,
                                height: 18,
                                borderRadius: '50%',
                                backgroundColor: '#E5E5EA',
                                opacity: 0.42 + 0.56 * (0.5 + 0.5 * Math.sin(phase)),
                                transform: `translateY(${(Math.sin(phase) * 7.5).toFixed(2)}px)`,
                              }}
                            />
                          );
                        })}
                        <svg
                          width="44"
                          height="33"
                          viewBox="0 0 56 42"
                          fill="none"
                          style={{
                            position: 'absolute',
                            bottom: 0,
                            left: -8,
                            transform: 'scaleX(-1)',
                          }}
                        >
                          <path
                            d="M12 14 H37 C36 27 43 36 54 41 C40 42 27 39 17 32 L12 14 Z"
                            fill="#3E3E40"
                          />
                        </svg>
                      </div>
                    ) : (
                      b.syllables && (
                        <IMessageBubble
                          text={syllableText(b.syllables)}
                          charFrames={syllableCharFrames(b.syllables, sceneFrom, 2.5)}
                          popMode={b.popMode ?? 'pop'}
                          sustainWave={b.sustainWave ?? true}
                          fontSize={b.fontSize ?? 74}
                          fontWeight={b.fontWeight ?? 600}
                          align={b.align ?? 'right'}
                        />
                      )
                    )}
                  </div>
                );
              })}
            </AbsoluteFill>
          )}

          {/* Optional High-Contrast Diagonal Split Finale */}
          {isSplit && split && (
            <AbsoluteFill style={{ overflow: 'visible' }}>
              <div
                style={{
                  position: 'absolute',
                  inset: -550,
                  background: 'linear-gradient(160deg, #CFE4FA 0%, #B4D4F7 100%)',
                  clipPath: 'polygon(0 0, 58% 0, 42% 100%, 0 100%)',
                }}
              />
              <div
                style={{
                  position: 'absolute',
                  inset: -550,
                  background: 'linear-gradient(160deg, #1E070F 0%, #0E0407 100%)',
                  clipPath: 'polygon(58% 0, 100% 0, 100% 100%, 42% 100%)',
                }}
              />
              <AbsoluteFill style={{ clipPath: 'polygon(0 0, 56% 0, 44% 100%, 0 100%)' }}>
                <div
                  style={{
                    position: 'absolute',
                    bottom: ACTIVE_BUBBLE_BOTTOM + 110,
                    left: 88,
                  }}
                >
                  <IMessageBubble
                    text={syllableText(split.leftSyllables)}
                    charFrames={syllableCharFrames(split.leftSyllables, sceneFrom, 2.2)}
                    popMode="hero"
                    fontSize={104}
                    fontWeight={800}
                    bgColor="#0066FF"
                    shadowColor="rgba(0, 102, 255, 0.35)"
                    align="left"
                  />
                </div>
              </AbsoluteFill>
              <AbsoluteFill
                style={{
                  clipPath: 'polygon(56% 0, 100% 0, 100% 100%, 44% 100%)',
                  overflow: 'visible',
                }}
              >
                {localFrame >= splitRightStart && (
                  <div
                    style={{
                      position: 'absolute',
                      bottom: ACTIVE_BUBBLE_BOTTOM,
                      left: 565,
                    }}
                  >
                    <IMessageBubble
                      text={syllableText(split.rightSyllables)}
                      charFrames={syllableCharFrames(split.rightSyllables, sceneFrom, 2.2)}
                      popMode="hero"
                      sustainWave
                      fontSize={88}
                      fontWeight={800}
                      bgColor={COLORS.crimsonAlert}
                      shadowColor="rgba(225, 29, 72, 0.56)"
                      align="right"
                    />
                  </div>
                )}
              </AbsoluteFill>
              <svg
                width="100%"
                height="100%"
                viewBox="0 0 100 100"
                preserveAspectRatio="none"
                style={{ position: 'absolute', inset: 0, pointerEvents: 'none', zIndex: 20 }}
              >
                <line
                  x1="56"
                  y1="0"
                  x2="44"
                  y2="100"
                  stroke="rgba(255, 255, 255, 0.9)"
                  strokeWidth={1.6}
                  vectorEffect="non-scaling-stroke"
                />
              </svg>
            </AbsoluteFill>
          )}

          {/* Live Moving iMessage Composer Bar INSIDE CameraRig (zooms, tilts & recoils with bubbles!) */}
          <AbsoluteFill style={{ pointerEvents: 'none', zIndex: 25, overflow: 'visible' }}>
            {!isSplit && (
              <div
                style={{
                  position: 'absolute',
                  bottom: -600,
                  left: -700,
                  right: -700,
                  height: 600 + COMPOSER_BAR_BOTTOM + 75,
                  background:
                    'linear-gradient(0deg, rgba(38, 38, 38, 1) 92%, rgba(38, 38, 38, 0) 100%)',
                }}
              />
            )}
            <div
              style={{
                position: 'absolute',
                bottom: COMPOSER_BAR_BOTTOM,
                left: 60,
                width: 960,
                display: 'flex',
                alignItems: 'center',
                gap: 22,
                transform: `translate3d(${barTrackX.toFixed(2)}px, ${(barRecoil * 12).toFixed(2)}px, 0) scale(${(1 - barRecoil * 0.018).toFixed(4)})`,
              }}
            >
              <div
                style={{
                  width: 82,
                  height: 82,
                  borderRadius: '50%',
                  backgroundColor: 'rgba(32, 32, 35, 0.92)',
                  border: '1.5px solid rgba(255, 255, 255, 0.18)',
                  boxShadow: '0 10px 26px rgba(0, 0, 0, 0.22)',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  flexShrink: 0,
                }}
              >
                <svg width="34" height="34" viewBox="0 0 24 24" fill="none">
                  <path
                    d="M12 5V19M5 12H19"
                    stroke="#FFFFFF"
                    strokeWidth="2.5"
                    strokeLinecap="round"
                  />
                </svg>
              </div>
              <div
                style={{
                  flex: 1,
                  height: 82,
                  borderRadius: 999,
                  border: '1.5px solid rgba(255, 255, 255, 0.18)',
                  backgroundColor: 'rgba(32, 32, 35, 0.92)',
                  boxShadow: '0 10px 26px rgba(0, 0, 0, 0.2)',
                  padding: '0 32px',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'space-between',
                }}
              >
                <span
                  style={{
                    fontFamily: FONTS.sans,
                    fontSize: 32,
                    fontWeight: 500,
                    color: 'rgba(255, 255, 255, 0.56)',
                  }}
                >
                  iMessage
                </span>
                <svg width="30" height="30" viewBox="0 0 24 24" fill="none">
                  <rect
                    x="9"
                    y="3"
                    width="6"
                    height="11"
                    rx="3"
                    stroke="rgba(255, 255, 255, 0.56)"
                    strokeWidth="2"
                  />
                  <path
                    d="M5 11C5 14.87 8.13 18 12 18C15.87 18 19 14.87 19 11M12 18V21"
                    stroke="rgba(255, 255, 255, 0.56)"
                    strokeWidth="2"
                    strokeLinecap="round"
                  />
                </svg>
              </div>
            </div>
          </AbsoluteFill>

          {exitPeel > 0.005 && (
            <div
              style={{
                position: 'absolute',
                inset: -600,
                background:
                  'linear-gradient(108deg, #D96B4F 0%, #D96B4F 2.4%, #FAF9F6 2.8%, #FAF9F6 100%)',
                clipPath: `polygon(${peelEdgePct + 12}% 0, 120% 0, 120% 100%, ${peelEdgePct}% 100%)`,
                pointerEvents: 'none',
                zIndex: 35,
              }}
            />
          )}
        </AbsoluteFill>
      </CameraRig>

      {entrySheen < 0.99 && (
        <AbsoluteFill
          style={{
            pointerEvents: 'none',
            zIndex: 30,
            background:
              'linear-gradient(180deg, transparent 35%, rgba(56, 189, 248, 0.16) 50%, transparent 65%)',
            transform: `translate3d(0, ${interpolate(entrySheen, [0, 1], [680, -760])}px, 0)`,
            opacity: 1 - entrySheen,
          }}
        />
      )}
    </AbsoluteFill>
  );
};
