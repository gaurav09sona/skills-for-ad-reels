import { interpolate, useCurrentFrame } from "remotion";
import { c, clamp, sans } from "./keys";

export const Toggle = ({ at, offAt, label }: { at: number; offAt?: number; label?: string }) => {
  const frame = useCurrentFrame();
  const flip = (f: number) => interpolate(frame, [f, f + 6], [0, 1], clamp);
  const on = flip(at) - (offAt === undefined ? 0 : flip(offAt));
  const flash = interpolate(frame, [at - 3, at, at + 10], [0, 1, 0], clamp);
  const tint = on > 0.5;
  return (
    <div
      style={{
        display: "inline-flex",
        alignItems: "center",
        gap: 12,
        height: 52,
        padding: label ? "0 20px 0 12px" : "0 12px",
        borderRadius: 26,
        border: `2px solid ${tint ? c.phos : "#ffffff40"}`,
        background: tint ? `${c.phos}26` : "rgba(8,13,15,0.6)",
        fontFamily: sans,
        fontWeight: 700,
        fontSize: 28,
        color: tint ? c.phos : c.ink2,
        scale: String(1 - flash * 0.06),
        boxShadow: tint ? `0 0 ${24 + flash * 30}px ${c.veil}66` : "none",
      }}
    >
      <div style={{ position: "relative", width: 44, height: 26, borderRadius: 13, background: tint ? c.phos : "#ffffff40" }}>
        <div style={{ position: "absolute", top: 4, left: 4 + on * 18, width: 18, height: 18, borderRadius: 9, background: c.screen }} />
      </div>
      {label}
    </div>
  );
};
