import React from "react";
import { useCurrentFrame } from "remotion";
import { ease } from "../motion";
import { c, mono, strictly, type Point } from "./keys";

export type Box = { x: number; y: number; w: number; h: number };
export type PlayKey = { at: number; t: number; scrub?: boolean };

export const PLAYER = {
  wide: { w: 1200, h: 675 },
  inShort: { w: 960, h: 540 },
  vertical: { w: 810, h: 1440 },
};

const BAR = 88;
const PAD = 28;

export const videoTimeAt = (frame: number, keys: PlayKey[]) => {
  if (keys.length === 0) return 0;
  const at = strictly(keys.map((k) => k.at));
  if (frame <= at[0]) return keys[0].t;
  for (let i = 1; i < keys.length; i++) {
    if (frame > at[i]) continue;
    const p = (frame - at[i - 1]) / (at[i] - at[i - 1]);
    const eased = keys[i].scrub ? ease.move(p) : p;
    return keys[i - 1].t + (keys[i].t - keys[i - 1].t) * eased;
  }
  return keys[keys.length - 1].t;
};

export const isPlaying = (frame: number, keys: PlayKey[]) => {
  const at = strictly(keys.map((k) => k.at));
  const i = at.findIndex((a) => frame < a);
  return i > 0 && !keys[i].scrub && keys[i].t > keys[i - 1].t;
};

export const playheadAt = (box: Box, t: number, length: number): Point => ({
  x: box.x + PAD + ((box.w - 2 * PAD) * Math.min(Math.max(t / length, 0), 1)),
  y: box.y + box.h - BAR + 12,
});

const clock = (s: number) => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, "0")}`;

const PlayIcon = ({ playing }: { playing: boolean }) => (
  <svg width="26" height="26" viewBox="0 0 28 28">
    {playing ? (
      <>
        <rect x="6" y="4" width="6" height="20" rx="2" fill={c.ink} />
        <rect x="16" y="4" width="6" height="20" rx="2" fill={c.ink} />
      </>
    ) : (
      <path d="M7 4 L24 14 L7 24 Z" fill={c.ink} />
    )}
  </svg>
);

type PlayerProps = {
  box: Box;
  timeline: PlayKey[];
  length: number;
  label?: string;
  content?: (t: number) => React.ReactNode;
  overlay?: React.ReactNode;
  barRight?: React.ReactNode;
  showBar?: boolean;
};

export const Player = ({ box, timeline, length, label, content, overlay, barRight, showBar = true }: PlayerProps) => {
  const frame = useCurrentFrame();
  const t = videoTimeAt(frame, timeline);
  const head = playheadAt({ x: 0, y: 0, w: box.w, h: box.h }, t, length);
  return (
    <div
      style={{
        position: "absolute",
        left: box.x,
        top: box.y,
        width: box.w,
        height: box.h,
        borderRadius: 22,
        overflow: "hidden",
        background: c.panel,
        border: `2px solid ${c.line}`,
        boxShadow: "0 40px 100px rgba(0,0,0,0.55)",
      }}
    >
      {content ? content(t) : null}
      {label ? (
        <div style={{ position: "absolute", left: 20, top: 18, fontFamily: mono, fontSize: 24, color: c.ink2, background: "rgba(8,13,15,0.7)", padding: "5px 12px", borderRadius: 8 }}>
          {label}
        </div>
      ) : null}
      {overlay ? <div style={{ position: "absolute", left: 0, right: 0, bottom: showBar ? BAR + 18 : 24 }}>{overlay}</div> : null}
      {showBar ? (
        <div style={{ position: "absolute", left: 0, right: 0, bottom: 0, height: BAR, background: "linear-gradient(transparent, rgba(5,9,10,0.88))" }}>
          <div style={{ position: "absolute", left: PAD, right: PAD, top: 9, height: 6, borderRadius: 3, background: "#ffffff30" }} />
          <div style={{ position: "absolute", left: PAD, width: head.x - PAD, top: 9, height: 6, borderRadius: 3, background: c.phos }} />
          <div style={{ position: "absolute", left: head.x - 9, top: 3, width: 18, height: 18, borderRadius: 9, background: c.ink, boxShadow: "0 2px 8px rgba(0,0,0,0.5)" }} />
          <div style={{ position: "absolute", left: PAD, right: PAD, top: 30, height: 52, display: "flex", alignItems: "center", gap: 18 }}>
            <PlayIcon playing={isPlaying(frame, timeline)} />
            <span style={{ fontFamily: mono, fontSize: 26, color: c.ink2 }}>
              {clock(t)} / {clock(length)}
            </span>
            <div style={{ marginLeft: "auto" }}>{barRight}</div>
          </div>
        </div>
      ) : null}
    </div>
  );
};
