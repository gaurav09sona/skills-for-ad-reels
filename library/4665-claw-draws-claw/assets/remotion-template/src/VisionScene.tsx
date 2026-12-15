import React from "react";
import { AbsoluteFill, useCurrentFrame, interpolate } from "remotion";
import { loadFont } from "@remotion/google-fonts/Caveat";

const { fontFamily } = loadFont();

export const CHAR_DELAY = 2; // frames per character
export const PAUSE_BETWEEN = 40; // frames pause between sentences
export const HOLD_AFTER = 180; // frames to hold after typing finishes (3 seconds)
const CURSOR_BLINK_RATE = 20; // frames per blink cycle

/** Calculate total frames needed for the vision scene given the text. */
export function calcVisionFrames(
  s1Length: number,
  s2Length: number,
  _bylineLength: number
): number {
  const typingFrames = (s1Length + s2Length) * CHAR_DELAY + PAUSE_BETWEEN;
  return typingFrames + HOLD_AFTER;
}

interface VisionSceneProps {
  sentence1: string;
  sentence2: string;
  artistName: string;
  date: string;
}

export const VisionScene: React.FC<VisionSceneProps> = ({
  sentence1,
  sentence2,
  artistName,
  date,
}) => {
  const frame = useCurrentFrame();

  // Calculate typing progress
  const s1End = sentence1.length * CHAR_DELAY;
  const s2Start = s1End + PAUSE_BETWEEN;
  const s2End = s2Start + sentence2.length * CHAR_DELAY;

  const s1Chars = Math.min(Math.max(0, Math.floor(frame / CHAR_DELAY)), sentence1.length);
  const s2Chars = Math.min(Math.max(0, Math.floor((frame - s2Start) / CHAR_DELAY)), sentence2.length);

  const s1Text = sentence1.slice(0, s1Chars);
  const s2Text = sentence2.slice(0, s2Chars);

  // Cursor state
  const cursorVisible = Math.floor(frame / CURSOR_BLINK_RATE) % 2 === 0;
  const cursorOnS1 = frame < s2Start;
  const cursorOnS2 = frame >= s2Start;
  const typingDone = frame >= s2End;

  // Fade in at start
  const opacity = interpolate(frame, [0, 30], [0, 1], {
    extrapolateRight: "clamp",
  });

  // Divider lines extend outward from center — animate during fade-in
  const lineScale = interpolate(frame, [15, 70], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const attributionOpacity = 1;

  return (
    <AbsoluteFill
      style={{
        backgroundColor: "#000000",
        display: "flex",
        flexDirection: "column",
        justifyContent: "center",
        alignItems: "center",
        paddingLeft: 120,
        paddingRight: 120,
        opacity,
      }}
    >
      {/* Subtle scanline overlay */}
      <div
        style={{
          position: "absolute",
          inset: 0,
          background:
            "repeating-linear-gradient(0deg, transparent, transparent 2px, rgba(0,0,0,0.15) 2px, rgba(0,0,0,0.15) 4px)",
          pointerEvents: "none",
        }}
      />

      {/* Inner wrapper — width fixed, height determined by ghost text */}
      <div style={{ width: 900 }}>
        {/* Sentence 1 */}
        <div style={{ position: "relative" }}>
          {/* Ghost: full text, invisible, holds height from frame 0 */}
          <div
            style={{
              fontFamily,
              fontSize: 42,
              color: "#c8e6c9",
              lineHeight: 1.5,
              textAlign: "left",
              visibility: "hidden",
            }}
          >
            {sentence1}
          </div>
          {/* Typed text: overlays ghost */}
          <div
            style={{
              position: "absolute",
              top: 0, left: 0, right: 0,
              fontFamily,
              fontSize: 42,
              color: "#c8e6c9",
              lineHeight: 1.5,
              textAlign: "left",
              textShadow: "0 0 20px rgba(100, 220, 120, 0.3)",
            }}
          >
            {s1Text}
            {cursorOnS1 && !typingDone && cursorVisible && (
              <span style={{ color: "#66bb6a", opacity: 0.9, marginLeft: 2 }}>
                ▌
              </span>
            )}
          </div>
        </div>

        {/* Divider with attribution — lines grow from center, name fades in */}
        <div
          style={{
            display: "flex",
            alignItems: "center",
            marginTop: 40,
            marginBottom: 40,
            gap: 16,
          }}
        >
          {/* Left line — grows rightward from attribution center */}
          <div
            style={{
              flex: 1,
              height: 1,
              background:
                "linear-gradient(to left, rgba(180,210,240,0.22), transparent)",
              transformOrigin: "right center",
              transform: `scaleX(${lineScale})`,
            }}
          />

          {/* Attribution text */}
          <div
            style={{
              fontFamily,
              fontSize: 20,
              color: "#c8d8f0",
              opacity: attributionOpacity * 0.55,
              fontStyle: "italic",
              letterSpacing: "0.1em",
              whiteSpace: "nowrap",
              textShadow: "0 0 12px rgba(180, 210, 240, 0.4)",
            }}
          >
            {artistName}&nbsp;&nbsp;·&nbsp;&nbsp;{date}
          </div>

          {/* Right line — grows leftward from attribution center */}
          <div
            style={{
              flex: 1,
              height: 1,
              background:
                "linear-gradient(to right, rgba(180,210,240,0.22), transparent)",
              transformOrigin: "left center",
              transform: `scaleX(${lineScale})`,
            }}
          />
        </div>

        {/* Sentence 2 */}
        <div style={{ position: "relative" }}>
          {/* Ghost: full text, invisible, holds height from frame 0 */}
          <div
            style={{
              fontFamily,
              fontSize: 42,
              color: "#c8d8f0",
              lineHeight: 1.5,
              textAlign: "left",
              fontStyle: "italic",
              visibility: "hidden",
            }}
          >
            <span style={{ opacity: 0, fontStyle: "normal", marginRight: 6 }}>&gt;</span>
            {sentence2}
          </div>
          {/* Typed text: overlays ghost */}
          <div
            style={{
              position: "absolute",
              top: 0, left: 0, right: 0,
              fontFamily,
              fontSize: 42,
              color: "#c8d8f0",
              lineHeight: 1.5,
              textAlign: "left",
              fontStyle: "italic",
              textShadow: "0 0 18px rgba(180, 210, 240, 0.25)",
            }}
          >
            {s2Chars > 0 && (
              <span style={{ opacity: 0.45, fontStyle: "normal", marginRight: 6 }}>
                &gt;
              </span>
            )}
            {s2Text}
            {cursorOnS2 && !typingDone && cursorVisible && (
              <span style={{ color: "#c8d8f0", opacity: 0.9, marginLeft: 2 }}>
                ▌
              </span>
            )}
          </div>
        </div>
      </div>

      {/* Ambient glow at bottom */}
      <div
        style={{
          position: "absolute",
          bottom: 0,
          left: 0,
          right: 0,
          height: 120,
          background:
            "linear-gradient(to top, rgba(50, 120, 60, 0.08), transparent)",
          pointerEvents: "none",
        }}
      />
    </AbsoluteFill>
  );
};
