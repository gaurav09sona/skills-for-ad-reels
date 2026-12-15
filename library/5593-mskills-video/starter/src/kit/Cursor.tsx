import { interpolate, useCurrentFrame } from "remotion";
import { c, clamp, keyed, strictly, type Point } from "./keys";

export type CursorKey = { at: number; x: number; y: number; click?: boolean; dragTo?: Point & { frames?: number } };

type Stop = { at: number; x: number; y: number };
type Press = { from: number; to: number };

const DRAG_FRAMES = 20;
const RIPPLE = 16;

const expand = (keys: CursorKey[]) => {
  const stops: Stop[] = [];
  const presses: Press[] = [];
  for (const k of keys) {
    stops.push({ at: k.at, x: k.x, y: k.y });
    if (k.dragTo) {
      const end = k.at + (k.dragTo.frames ?? DRAG_FRAMES);
      stops.push({ at: end, x: k.dragTo.x, y: k.dragTo.y });
      presses.push({ from: k.at, to: end });
    } else if (k.click) presses.push({ from: k.at, to: k.at });
  }
  return { stops, presses };
};

export const cursorAt = (frame: number, keys: CursorKey[]): Point => {
  const { stops } = expand(keys);
  return { x: keyed(frame, stops, (s) => s.x), y: keyed(frame, stops, (s) => s.y) };
};

const pressAt = (frame: number, presses: Press[]) => {
  let down = 0;
  for (const p of presses) {
    if (frame >= p.from && frame <= p.to) down = 1;
    else down = Math.max(down, interpolate(frame, strictly([p.from - 3, p.from, p.to, p.to + 6]), [0, 1, 1, 0], clamp));
  }
  return down;
};

const rippleAt = (frame: number, presses: Press[]) => {
  const started = presses.filter((p) => frame >= p.from && frame < p.from + RIPPLE);
  const last = started[started.length - 1];
  return last ? { at: last.from, p: (frame - last.from) / RIPPLE } : null;
};

export const Cursor = ({ keys, size = 1, color = c.ink, accent = c.phos }: { keys: CursorKey[]; size?: number; color?: string; accent?: string }) => {
  const frame = useCurrentFrame();
  const { presses } = expand(keys);
  const { x, y } = cursorAt(frame, keys);
  const press = pressAt(frame, presses);
  const ring = rippleAt(frame, presses);
  const r = 30 * size * (0.4 + (ring?.p ?? 0));
  const origin = ring ? cursorAt(ring.at, keys) : { x, y };
  return (
    <div style={{ position: "absolute", left: x, top: y, pointerEvents: "none" }}>
      {ring ? (
        <div
          style={{
            position: "absolute",
            left: origin.x - x - r,
            top: origin.y - y - r,
            width: 2 * r,
            height: 2 * r,
            borderRadius: "50%",
            border: `${3 * size}px solid ${accent}`,
            opacity: 1 - ring.p,
          }}
        />
      ) : null}
      <svg
        width={34 * size}
        height={44 * size}
        viewBox="0 0 34 44"
        style={{ scale: String(1 - 0.14 * press), transformOrigin: "0 0", filter: "drop-shadow(0 3px 6px rgba(0,0,0,0.5))" }}
      >
        <path d="M2 2 L2 34 L10 27 L16 41 L22 38 L16 25 L27 25 Z" fill={color} stroke={c.screen} strokeWidth="2.5" strokeLinejoin="round" />
      </svg>
    </div>
  );
};
