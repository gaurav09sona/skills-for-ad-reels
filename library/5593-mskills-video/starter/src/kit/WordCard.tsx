import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { ease } from "../motion";
import { between, c, mono, sans, type Point } from "./keys";

export type Saved = { l2: string; l1: string; meta?: string; at: number };
export type ListBox = { x: number; y: number; w: number };

const HEAD = 70;
const ROW = 132;

export const slotAt = (list: ListBox, index: number): Point => ({ x: list.x + list.w / 2, y: list.y + HEAD + index * ROW + ROW / 2 });

type CardProps = { l2: string; l1: string; from: Point; to: Point; openAt: number; flyAt: number; landAt: number; arc?: number };

export const WordCard = ({ l2, l1, from, to, openAt, flyAt, landAt, arc = 90 }: CardProps) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  if (frame < openAt || frame >= landAt) return null;
  const open = spring({ frame: frame - openAt, fps, config: { damping: 200 }, durationInFrames: 14 });
  const fly = between(frame, flyAt, landAt, ease.move);
  const x = interpolate(fly, [0, 1], [from.x, to.x]);
  const y = interpolate(fly, [0, 1], [from.y, to.y]) - Math.sin(fly * Math.PI) * arc;
  return (
    <div
      style={{
        position: "absolute",
        left: x,
        top: y,
        translate: "-50% -50%",
        whiteSpace: "nowrap",
        borderRadius: 18,
        background: c.panel,
        border: `2px solid ${c.phos}`,
        boxShadow: `0 20px 60px rgba(0,0,0,0.55), 0 0 40px ${c.veil}55`,
        padding: "14px 26px",
        opacity: open,
        scale: String((0.85 + open * 0.15) * (1 - fly * 0.1)),
      }}
    >
      <div style={{ fontFamily: sans, fontWeight: 700, fontSize: 40, color: c.ink }}>{l2}</div>
      <div style={{ fontFamily: sans, fontSize: 32, color: c.phos }}>{l1}</div>
    </div>
  );
};

export const WordList = ({ list, items, title = "SAVED WORDS" }: { list: ListBox; items: Saved[]; title?: string }) => {
  const frame = useCurrentFrame();
  const count = items.filter((w) => frame >= w.at).length;
  return (
    <div style={{ position: "absolute", left: list.x, top: list.y, width: list.w }}>
      <div style={{ height: HEAD, display: "flex", justifyContent: "space-between", alignItems: "center", fontFamily: mono, fontSize: 22, color: c.ink2, letterSpacing: "0.1em" }}>
        <span>{title}</span>
        <span style={{ color: count ? c.phos : c.ink2 }}>{count}</span>
      </div>
      {items.map((w) => {
        const p = between(frame, w.at, w.at + 8);
        return (
          <div key={w.l2} style={{ height: ROW, borderTop: `2px solid ${c.line}`, paddingTop: 16, opacity: p, scale: String(0.96 + 0.04 * p) }}>
            <div style={{ fontFamily: sans, fontWeight: 700, fontSize: 40, color: c.ink }}>{w.l2}</div>
            <div style={{ fontFamily: sans, fontSize: 30, color: c.phos }}>{w.l1}</div>
            {w.meta ? <div style={{ fontFamily: mono, fontSize: 18, color: c.ink2, marginTop: 4 }}>{w.meta}</div> : null}
          </div>
        );
      })}
    </div>
  );
};
