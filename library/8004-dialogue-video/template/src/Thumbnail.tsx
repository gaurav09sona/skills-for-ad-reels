import React from "react";
import { AbsoluteFill, Img, staticFile } from "remotion";
import storyboardData from "../assets/storyboard.json";

const meta = (storyboardData as any).meta || {};
const thumb = meta.thumbnail || { title: "TITLE", subtitle: "subtitle", accent: "#ec4899" };

export const Thumbnail: React.FC = () => {
  const accent = thumb.accent || "#ec4899";
  return (
    <AbsoluteFill style={{ background: "#0a0a0c", fontFamily: "'PingFang TC', system-ui, sans-serif", color: "#fff", overflow: "hidden" }}>
      {/* big gradient glow */}
      <div style={{ position: "absolute", width: 1400, height: 1400, borderRadius: "50%", background: `radial-gradient(circle, ${accent}55 0%, transparent 70%)`, top: -300, left: -300, filter: "blur(20px)" }} />
      <div style={{ position: "absolute", width: 1200, height: 1200, borderRadius: "50%", background: `radial-gradient(circle, #3b82f655 0%, transparent 70%)`, bottom: -300, right: -200, filter: "blur(20px)" }} />

      {/* content */}
      <div style={{ position: "absolute", inset: 0, padding: "80px 100px", display: "flex", flexDirection: "column", justifyContent: "space-between" }}>
        <div style={{ fontSize: 26, color: accent, letterSpacing: 8, fontWeight: 700 }}>{(meta.brand || "AI TALKS").toUpperCase()}</div>

        <div style={{ display: "flex", alignItems: "flex-end", justifyContent: "space-between", gap: 50 }}>
          <div style={{ flex: 1 }}>
            <div style={{ fontSize: 140, fontWeight: 900, lineHeight: 1.0, letterSpacing: -2, textShadow: `0 4px 30px ${accent}aa, 6px 6px 0 #000` }}>{thumb.title}</div>
            {thumb.subtitle && <div style={{ fontSize: 38, opacity: 0.7, marginTop: 24, fontWeight: 500 }}>{thumb.subtitle}</div>}
          </div>
          {meta.headshot && (
            <div style={{ width: 360, height: 360, borderRadius: 32, overflow: "hidden", boxShadow: `0 30px 80px ${accent}88, 0 0 0 8px ${accent}aa`, flexShrink: 0 }}>
              <Img src={staticFile(meta.headshot)} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
            </div>
          )}
        </div>
      </div>
    </AbsoluteFill>
  );
};
