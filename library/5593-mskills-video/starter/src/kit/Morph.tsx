import React from "react";
import { useCurrentFrame } from "remotion";
import { c, keyed } from "./keys";

export type Layout = { at: number; x: number; y: number; w: number; h: number; radius?: number };

export const layoutAt = (frame: number, layouts: Layout[]) => ({
  x: keyed(frame, layouts, (l) => l.x),
  y: keyed(frame, layouts, (l) => l.y),
  w: keyed(frame, layouts, (l) => l.w),
  h: keyed(frame, layouts, (l) => l.h),
  radius: keyed(frame, layouts, (l) => l.radius ?? 22),
});

export const Morph = ({ layouts, children, style }: { layouts: Layout[]; children?: React.ReactNode; style?: React.CSSProperties }) => {
  const { x, y, w, h, radius } = layoutAt(useCurrentFrame(), layouts);
  return (
    <div
      style={{
        position: "absolute",
        left: x,
        top: y,
        width: w,
        height: h,
        borderRadius: radius,
        overflow: "hidden",
        background: c.panel,
        border: `2px solid ${c.line}`,
        ...style,
      }}
    >
      {children}
    </div>
  );
};
