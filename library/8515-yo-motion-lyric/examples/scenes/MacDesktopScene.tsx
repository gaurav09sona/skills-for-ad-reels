import React from 'react';
import { AbsoluteFill, interpolate, useCurrentFrame } from 'remotion';
import { CameraRig } from '../components/CameraRig';
import { KineticText } from '../components/KineticText';
import { CameraKeyframeSegment, CURVE_EASINGS } from '../config/cameraCurves';
import {
  Syllable,
  syllableCharFrames,
  syllableText,
  wordStartFrame,
} from '../config/lyricSync';
import { COLORS, FONTS } from '../styles/theme';

export interface MacDesktopSceneProps {
  sceneFrom: number;
  durationInFrames: number;
  keyframes: readonly CameraKeyframeSegment[];
  folder1Syllables: readonly Syllable[];
  folder2Part1Syllables: readonly Syllable[];
  folder2Part2Syllables?: readonly Syllable[];
  promptSyllables: readonly Syllable[];
  buttonPart1Syllables: readonly Syllable[];
  buttonPart2Syllables?: readonly Syllable[];
  enableExitPortal?: boolean;
}

const MacBlueFolder: React.FC<{
  children?: React.ReactNode;
  popInFrame?: number;
  bounceFrame?: number;
  highlighted?: boolean;
  muted?: boolean;
}> = ({ children, popInFrame, bounceFrame, highlighted = false, muted = false }) => {
  const localFrame = useCurrentFrame();
  const iconPop =
    popInFrame !== undefined
      ? interpolate(localFrame, [popInFrame, popInFrame + 18], [0, 1], {
          easing: CURVE_EASINGS.BACK_OUT,
          extrapolateLeft: 'clamp',
          extrapolateRight: 'clamp',
        })
      : 1;
  const iconBounce =
    bounceFrame !== undefined &&
    localFrame >= bounceFrame &&
    localFrame <= bounceFrame + 16
      ? 1 + Math.sin(CURVE_EASINGS.EXPO_OUT((localFrame - bounceFrame) / 16) * Math.PI) * 0.11
      : 1;

  return (
    <div
      style={{
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        gap: 12,
        opacity: muted ? 0.34 : 1,
        filter: muted ? 'blur(2.2px)' : undefined,
      }}
    >
      <div
        style={{
          filter: 'drop-shadow(0 12px 24px rgba(37, 128, 232, 0.22))',
          transform: `scale(${(interpolate(iconPop, [0, 1], [0.3, 1]) * iconBounce).toFixed(3)})`,
          opacity:
            popInFrame !== undefined
              ? interpolate(localFrame, [popInFrame, popInFrame + 5], [0, 1], {
                  extrapolateLeft: 'clamp',
                  extrapolateRight: 'clamp',
                })
              : 1,
        }}
      >
        <svg width="132" height="106" viewBox="0 0 210 168" fill="none">
          <defs>
            <linearGradient id="macFolderBack" x1="0" y1="0" x2="0" y2="168">
              <stop offset="0%" stopColor="#58AEFF" />
              <stop offset="100%" stopColor="#2078E5" />
            </linearGradient>
            <linearGradient id="macFolderFront" x1="0" y1="30" x2="0" y2="168">
              <stop offset="0%" stopColor="#72C4FF" />
              <stop offset="100%" stopColor="#1B7BFF" />
            </linearGradient>
          </defs>
          <path
            d="M16 14C16 6.27 22.27 0 30 0H74C80.5 0 86.4 3.4 89.6 8.9L96 20H186C197.05 20 206 28.95 206 40V146C206 157.05 197.05 166 186 166H24C12.95 166 4 157.05 4 146V26C4 19.37 9.37 14 16 14Z"
            fill="url(#macFolderBack)"
          />
          <rect x="4" y="34" width="202" height="132" rx="20" fill="url(#macFolderFront)" />
        </svg>
      </div>
      <div
        style={{
          fontFamily: FONTS.sans,
          fontSize: highlighted ? 35 : 24,
          fontWeight: highlighted ? 700 : 500,
          color: highlighted ? COLORS.deepCharcoal : '#6B7280',
          letterSpacing: '-0.02em',
          minHeight: 44,
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          gap: 10,
        }}
      >
        {children}
      </div>
    </div>
  );
};

const AMBIENT_CARDS = [
  { title: 'Create a file', active: true },
  { title: 'Crunch data', active: false },
  { title: 'Prep for the day', active: false },
  { title: 'Organize files', active: false },
];

export const MacDesktopScene: React.FC<MacDesktopSceneProps> = ({
  sceneFrom,
  durationInFrames,
  keyframes,
  folder1Syllables,
  folder2Part1Syllables,
  folder2Part2Syllables,
  promptSyllables,
  buttonPart1Syllables,
  buttonPart2Syllables,
  enableExitPortal = true,
}) => {
  const localFrame = useCurrentFrame();

  const fFolder1 = wordStartFrame(folder1Syllables, sceneFrom);
  const fFolder2A = wordStartFrame(folder2Part1Syllables, sceneFrom);
  const fFolder2B = folder2Part2Syllables
    ? wordStartFrame(folder2Part2Syllables, sceneFrom)
    : undefined;
  const fPrompt = wordStartFrame(promptSyllables, sceneFrom);
  const fBtn1 = wordStartFrame(buttonPart1Syllables, sceneFrom);
  const fBtn2 = buttonPart2Syllables
    ? wordStartFrame(buttonPart2Syllables, sceneFrom)
    : undefined;

  const entrySweep = interpolate(localFrame, [0, 18], [0, 1], {
    easing: CURVE_EASINGS.EXPO_OUT,
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  const finderIn = interpolate(localFrame, [2, 20], [0, 1], {
    easing: CURVE_EASINGS.EXPO_OUT,
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  const btnMorph = interpolate(localFrame, [fBtn1, fBtn1 + 24], [0, 1], {
    easing: CURVE_EASINGS.EXPO_OUT,
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  const exitPortalP = enableExitPortal
    ? interpolate(localFrame, [durationInFrames - 13, durationInFrames], [0, 1], {
        easing: CURVE_EASINGS.EXPO_IN,
        extrapolateLeft: 'clamp',
        extrapolateRight: 'clamp',
      })
    : 0;

  return (
    <CameraRig
      keyframes={keyframes}
      tailDrift={{ scale: 0.03, rotateZ: 0.45 }}
      frameOffset={sceneFrom}
      backdropColor="#FAF9F6"
      vignetteOpacity={0.1}
    >
      <AbsoluteFill style={{ overflow: 'visible' }}>
        <div
          style={{
            position: 'absolute',
            top: '50%',
            left: '50%',
            width: 2400,
            height: 2000,
            transform: 'translate3d(-50%, -50%, 0px)',
            backgroundColor: '#FAF9F6',
          }}
        >
          {/* Ambient Menu Cards */}
          <div
            style={{
              position: 'absolute',
              top: '50%',
              left: '50%',
              width: 820,
              transform: 'translate3d(calc(-50% + 20px), calc(-50% + 55px), 0px)',
              display: 'grid',
              gridTemplateColumns: '1fr 1fr',
              gap: 18,
              opacity: interpolate(localFrame, [fPrompt - 6, fPrompt + 18], [0.95, 0.5], {
                extrapolateLeft: 'clamp',
                extrapolateRight: 'clamp',
              }),
            }}
          >
            {AMBIENT_CARDS.map((card, cardIdx) => {
              const cardPop = interpolate(
                localFrame,
                [3 + cardIdx * 3, 19 + cardIdx * 3],
                [0, 1],
                { easing: CURVE_EASINGS.EXPO_OUT, extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }
              );
              return (
                <div
                  key={card.title}
                  style={{
                    backgroundColor: card.active ? '#F2EFE8' : '#FFFFFF',
                    border: '1.5px solid #E8E5DF',
                    borderRadius: 18,
                    padding: '20px 24px',
                    display: 'flex',
                    alignItems: 'center',
                    gap: 16,
                    opacity: cardPop,
                    transform: `translate3d(0, ${interpolate(cardPop, [0, 1], [34, 0]).toFixed(1)}px, 0)`,
                  }}
                >
                  <div
                    style={{
                      width: 38,
                      height: 38,
                      borderRadius: 10,
                      border: '1.5px solid #DCD9D2',
                      backgroundColor: '#FAF9F6',
                    }}
                  />
                  <span style={{ fontFamily: FONTS.sans, fontSize: 23, fontWeight: 600, color: '#4B5563' }}>
                    {card.title}
                  </span>
                </div>
              );
            })}
          </div>

          {/* Prompt Input Box + UI-Breaking Morphing Coral Button */}
          <div
            style={{
              position: 'absolute',
              top: '50%',
              left: '50%',
              width: 760,
              height: 220,
              transform: 'translate3d(-50%, calc(-50% + 320px), 0px)',
              backgroundColor: '#FFFFFF',
              border: '1.5px solid #E5E3DF',
              borderRadius: 28,
              boxShadow: '0 18px 42px rgba(15, 17, 21, 0.05)',
              padding: '28px 36px',
              display: 'flex',
              flexDirection: 'column',
              justifyContent: 'space-between',
              overflow: 'visible',
            }}
          >
            <div
              style={{
                fontFamily: FONTS.sans,
                fontSize: 52,
                fontWeight: 500,
                color: '#374151',
                letterSpacing: '-0.025em',
                opacity: interpolate(localFrame, [fBtn1, fBtn1 + 20], [1, 0.24], {
                  extrapolateLeft: 'clamp',
                  extrapolateRight: 'clamp',
                }),
              }}
            >
              <KineticText
                text={syllableText(promptSyllables)}
                charFrames={syllableCharFrames(promptSyllables, sceneFrom, 2.2)}
                charDuration={10}
                mode="type"
                caretColor={localFrame >= fPrompt - 6 && localFrame < fBtn1 ? '#D96B4F' : undefined}
                caretHeight={46}
              />
            </div>

            <div
              style={{
                position: 'absolute',
                bottom: 24,
                left: interpolate(btnMorph, [0, 1], [656, 386]),
                minWidth: interpolate(btnMorph, [0, 1], [66, 180]),
                width: 'max-content',
                height: 70,
                borderRadius: 16,
                backgroundColor: '#D96B4F',
                boxShadow: '0 14px 36px rgba(217, 107, 79, 0.38)',
                display: 'inline-flex',
                alignItems: 'center',
                justifyContent: 'center',
                gap: btnMorph > 0.15 ? 16 : 0,
                padding: btnMorph > 0.15 ? '0 26px' : '0 18px',
                overflow: 'visible',
                zIndex: 10,
              }}
            >
              {localFrame >= fBtn1 && (
                <div
                  style={{
                    display: 'inline-flex',
                    alignItems: 'center',
                    gap: 12,
                    fontFamily: FONTS.sans,
                    fontSize: 36,
                    fontWeight: 600,
                    color: '#FFFFFF',
                    whiteSpace: 'nowrap',
                  }}
                >
                  <KineticText
                    text={syllableText(buttonPart1Syllables)}
                    charFrames={syllableCharFrames(buttonPart1Syllables, sceneFrom, 2.4)}
                    charDuration={18}
                    mode="pop"
                    smoothGrow
                  />
                  {buttonPart2Syllables && fBtn2 !== undefined && localFrame >= fBtn2 && (
                    <KineticText
                      text={syllableText(buttonPart2Syllables)}
                      charFrames={syllableCharFrames(buttonPart2Syllables, sceneFrom, 2.4)}
                      charDuration={20}
                      mode="pop"
                      smoothGrow
                      sustainWave
                    />
                  )}
                </div>
              )}
              <svg
                width="30"
                height="30"
                viewBox="0 0 24 24"
                fill="none"
                style={{
                  flexShrink: 0,
                  transform: `rotate(${interpolate(btnMorph, [0, 1], [-90, 0]).toFixed(1)}deg)`,
                }}
              >
                <path
                  d="M5 12H19M13 6L19 12L13 18"
                  stroke="#FFFFFF"
                  strokeWidth="2.6"
                  strokeLinecap="round"
                  strokeLinejoin="round"
                />
              </svg>
            </div>
          </div>

          {/* Floating White macOS Finder Window */}
          <div
            style={{
              position: 'absolute',
              top: '50%',
              left: '50%',
              width: 780,
              height: 460,
              transform: `translate3d(calc(-50% - 60px), calc(-50% - 270px + ${interpolate(finderIn, [0, 1], [64, 0])}px), 0px) scale(${interpolate(finderIn, [0, 1], [0.92, 1])})`,
              backgroundColor: '#FFFFFF',
              borderRadius: 24,
              border: '1.5px solid #E8E6E1',
              boxShadow: '0 32px 72px rgba(15, 17, 21, 0.12)',
              display: 'flex',
              flexDirection: 'column',
              overflow: 'visible',
            }}
          >
            <div
              style={{
                height: 54,
                padding: '0 24px',
                display: 'flex',
                alignItems: 'center',
                gap: 10,
                borderBottom: '1px solid #F0EEEA',
              }}
            >
              <span style={{ width: 14, height: 14, borderRadius: '50%', backgroundColor: '#FF5F56' }} />
              <span style={{ width: 14, height: 14, borderRadius: '50%', backgroundColor: '#FFBD2E' }} />
              <span style={{ width: 14, height: 14, borderRadius: '50%', backgroundColor: '#27C93F' }} />
            </div>
            <div
              style={{
                flex: 1,
                padding: '28px 44px',
                display: 'grid',
                gridTemplateColumns: '1fr 1fr 1fr',
                gap: 24,
                alignItems: 'center',
                justifyItems: 'center',
              }}
            >
              <MacBlueFolder
                popInFrame={Math.max(0, fFolder1 - 3)}
                highlighted={localFrame < fFolder2A - 2}
                muted={localFrame >= fFolder2A - 2}
              >
                <KineticText
                  text={syllableText(folder1Syllables)}
                  charFrames={syllableCharFrames(folder1Syllables, sceneFrom, 2.4)}
                  charDuration={14}
                  mode="pop"
                  smoothGrow
                  sustainWave
                />
              </MacBlueFolder>
              <MacBlueFolder muted>Folder</MacBlueFolder>
              <MacBlueFolder muted>Archive</MacBlueFolder>
              <MacBlueFolder muted>Notes</MacBlueFolder>
              <MacBlueFolder
                popInFrame={fFolder2A - 2}
                bounceFrame={fFolder2B}
                highlighted={localFrame >= fFolder2A - 2}
              >
                {localFrame >= fFolder2A && (
                  <KineticText
                    text={syllableText(folder2Part1Syllables)}
                    charFrames={syllableCharFrames(folder2Part1Syllables, sceneFrom, 2)}
                    charDuration={10}
                    mode="pop"
                  />
                )}
                {folder2Part2Syllables && fFolder2B !== undefined && localFrame >= fFolder2B && (
                  <KineticText
                    text={syllableText(folder2Part2Syllables)}
                    charFrames={syllableCharFrames(folder2Part2Syllables, sceneFrom, 2)}
                    charDuration={10}
                    mode="pop"
                  />
                )}
              </MacBlueFolder>
              <MacBlueFolder muted>Draft</MacBlueFolder>
            </div>
          </div>
        </div>

        {entrySweep < 0.99 && (
          <div
            style={{
              position: 'absolute',
              inset: -600,
              background:
                'linear-gradient(108deg, transparent 36%, rgba(217, 107, 79, 0.28) 49%, rgba(255, 255, 255, 0.35) 53%, transparent 66%)',
              transform: `translate3d(${interpolate(entrySweep, [0, 1], [620, -820]).toFixed(1)}px, 0, 0)`,
              opacity: 1 - entrySweep,
              pointerEvents: 'none',
              zIndex: 25,
            }}
          />
        )}

        {exitPortalP > 0.005 && (
          <div
            style={{
              position: 'absolute',
              inset: -600,
              background: 'linear-gradient(135deg, #7488A2 0%, #6B7D96 55%, #5A6B84 100%)',
              clipPath: `inset(${interpolate(exitPortalP, [0, 1], [50, 0]).toFixed(2)}% ${interpolate(exitPortalP, [0, 1], [32, 0]).toFixed(2)}% round ${interpolate(exitPortalP, [0, 1], [56, 0]).toFixed(1)}px)`,
              pointerEvents: 'none',
              zIndex: 30,
            }}
          />
        )}
      </AbsoluteFill>
    </CameraRig>
  );
};
