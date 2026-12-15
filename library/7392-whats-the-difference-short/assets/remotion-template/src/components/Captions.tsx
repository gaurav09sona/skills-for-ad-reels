import type { Caption } from "@remotion/captions";
import { AbsoluteFill, Sequence, useVideoConfig } from "remotion";
import type { CaptionStyle } from "../types/VideoConfig";

type CaptionsProps = {
  captions: Caption[];
  style?: CaptionStyle;
};

export const Captions: React.FC<CaptionsProps> = ({ captions, style }) => {
  const { fps } = useVideoConfig();
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      {captions.map((caption, index) => {
        const from = Math.round((caption.startMs / 1000) * fps);
        const durationInFrames = Math.max(
          1,
          Math.round(((caption.endMs - caption.startMs) / 1000) * fps),
        );
        return (
          <Sequence
            key={`${caption.startMs}-${index}`}
            from={from}
            durationInFrames={durationInFrames}
          >
            <AbsoluteFill
              style={{
                justifyContent: "flex-end",
                alignItems: "center",
                padding: `0 72px ${style?.bottom ?? 320}px`,
              }}
            >
              <div
                style={{
                  maxWidth: 936,
                  padding: "18px 28px",
                  borderRadius: 22,
                  backgroundColor:
                    style?.backgroundColor ?? "rgba(0, 0, 0, 0.78)",
                  color: style?.textColor ?? "#fff",
                  fontFamily: "Arial, Helvetica, sans-serif",
                  fontSize: style?.fontSize ?? 64,
                  fontWeight: 800,
                  lineHeight: 1.15,
                  textAlign: "center",
                  textShadow: "0 3px 8px rgba(0, 0, 0, 0.65)",
                  whiteSpace: "pre-wrap",
                }}
              >
                {caption.text.trim()}
              </div>
            </AbsoluteFill>
          </Sequence>
        );
      })}
    </AbsoluteFill>
  );
};
