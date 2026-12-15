import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame, useVideoConfig } from "remotion";
import { ease } from "./motion";

export type Shot = { at: number; x: number; y: number; zoom: number };

export const Camera = ({ shots, children }: { shots: Shot[]; children: React.ReactNode }) => {
  const frame = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const at = shots.map((s) => s.at);
  const opts = { easing: ease.move, extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
  const pick = (k: "x" | "y" | "zoom") => (shots.length > 1 ? interpolate(frame, at, shots.map((s) => s[k]), opts) : shots[0][k]);
  const x = pick("x");
  const y = pick("y");
  const zoom = Math.exp(shots.length > 1 ? interpolate(frame, at, shots.map((s) => Math.log(s.zoom)), opts) : Math.log(shots[0].zoom));
  return (
    <AbsoluteFill style={{ overflow: "hidden" }}>
      <div
        style={{
          position: "absolute",
          left: 0,
          top: 0,
          width,
          height,
          transformOrigin: `${x}px ${y}px`,
          translate: `${width / 2 - x}px ${height / 2 - y}px`,
          scale: String(zoom),
        }}
      >
        {children}
      </div>
    </AbsoluteFill>
  );
};
