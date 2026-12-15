import type { TransitionPresentation, TransitionPresentationComponentProps } from "@remotion/transitions";
import React from "react";
import { AbsoluteFill, useVideoConfig } from "remotion";

export type Seam = "left" | "right" | "up" | "down" | "push" | "pull" | "cut";

type Props = { seam: Seam };

const easeIn4 = (t: number) => t ** 4;
const easeOut4 = (t: number) => 1 - (1 - t) ** 4;
const clamp01 = (t: number) => Math.min(1, Math.max(0, t));

const SeamView: React.FC<TransitionPresentationComponentProps<Props>> = ({
  children,
  presentationDirection,
  presentationProgress,
  passedProps,
}) => {
  const { width, height } = useVideoConfig();
  const exiting = presentationDirection === "exiting";
  const { seam } = passedProps;
  if (seam === "push" && exiting && presentationProgress >= 0.5) {
    return <AbsoluteFill style={{ scale: String(1.2 + 0.1 * clamp01((presentationProgress - 0.5) / 0.5)), filter: "blur(10px)" }}>{children}</AbsoluteFill>;
  }
  if (seam === "pull" && !exiting && presentationProgress < 0.5) {
    return <AbsoluteFill style={{ scale: "1.25", filter: "blur(10px)" }}>{children}</AbsoluteFill>;
  }
  if (exiting ? presentationProgress >= 0.5 : presentationProgress < 0.5) {
    return <AbsoluteFill style={{ opacity: 0 }}>{children}</AbsoluteFill>;
  }
  const t = exiting ? clamp01(presentationProgress / 0.5) : clamp01((presentationProgress - 0.5) / 0.5);
  const travel = exiting ? easeIn4(t) : 1 - easeOut4(t);
  const blur = 10 * travel;
  let style: React.CSSProperties;
  if (seam === "push" || seam === "pull") {
    const scale = seam === "push" ? (exiting ? 1 + 0.2 * travel : 1 - 0.25 * travel) : exiting ? 1 - 0.2 * travel : 1 + 0.25 * travel;
    style = { scale: String(scale), ...(seam === "pull" && exiting ? { zIndex: 1 } : {}) };
  } else {
    const d = (seam === "left" || seam === "right" ? width : height) * 0.12;
    const sign = seam === "left" || seam === "up" ? -1 : 1;
    const offset = exiting ? sign * d * travel : -sign * d * travel;
    style = { translate: seam === "left" || seam === "right" ? `${offset}px 0` : `0 ${offset}px`, scale: String(1 + 0.26 * travel) };
  }
  return <AbsoluteFill style={{ ...style, filter: `blur(${blur}px)` }}>{children}</AbsoluteFill>;
};

export const seam = (s: Seam): TransitionPresentation<Props> => ({ component: SeamView, props: { seam: s } });
