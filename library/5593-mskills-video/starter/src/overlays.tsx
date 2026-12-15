import React from "react";
import { useCurrentFrame } from "remotion";
import { c, mono, sans, useProgress } from "./scenes";

const box: [number, number, number, number] = [29, 17, 42, 26];

const Subtitle = () => {
  const frame = useCurrentFrame();
  const a = useProgress(14, 12);
  const words = "Every voice, in every language.".split(" ");
  const shown = Math.max(0, Math.min(words.length, Math.floor((frame - 24) / 5) + 1));
  return (
    <div
      style={{
        position: "absolute",
        left: `${box[0]}%`,
        top: `${box[1]}%`,
        width: `${box[2]}%`,
        height: `${box[3]}%`,
        opacity: a,
        display: "flex",
        flexDirection: "column",
        justifyContent: "center",
        alignItems: "center",
        gap: 10,
      }}
    >
      <div style={{ fontFamily: mono, fontSize: 16, color: c.veil, letterSpacing: "0.12em" }}>LIVE · EN</div>
      <div style={{ fontFamily: sans, fontWeight: 700, fontSize: 40, color: "#10181a", textAlign: "center", lineHeight: 1.15 }}>
        {words.slice(0, shown).join(" ")}
      </div>
    </div>
  );
};

Subtitle.box = box;

export const overlays: Record<string, React.FC> = { subtitle: Subtitle };
