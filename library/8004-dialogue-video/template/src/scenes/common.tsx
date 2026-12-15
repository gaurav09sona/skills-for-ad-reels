import React from "react";
import { Img, staticFile, useCurrentFrame, useVideoConfig, spring, interpolate } from "remotion";

export const FONT = "'PingFang TC', 'PingFang SC', 'SF Pro Display', system-ui, sans-serif";
export const BG = "#0a0a0c";

// Spring helper — returns 0..1 with bounce
export const useSpringEnter = (sceneStart: number, delaySec = 0, damping = 12) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const local = frame - (sceneStart + delaySec) * fps;
  if (local < 0) return 0;
  return spring({ frame: local, fps, config: { damping, mass: 0.7, stiffness: 120 } });
};

// Ambient drifting glow + particles — replaces dead static noise
export const AmbientBg: React.FC<{ accent: string }> = ({ accent }) => {
  const frame = useCurrentFrame();
  const drift1X = Math.sin(frame * 0.005) * 200;
  const drift1Y = Math.cos(frame * 0.004) * 150;
  const drift2X = Math.sin(frame * 0.007 + 2) * 250;
  const drift2Y = Math.cos(frame * 0.006 + 1) * 200;
  return (
    <>
      <div style={{ position: "absolute", inset: 0, overflow: "hidden", pointerEvents: "none" }}>
        <div style={{ position: "absolute", width: 900, height: 900, borderRadius: "50%", background: `radial-gradient(circle, ${accent}33 0%, transparent 70%)`, top: `calc(20% + ${drift1Y}px)`, left: `calc(10% + ${drift1X}px)`, filter: "blur(40px)" }} />
        <div style={{ position: "absolute", width: 700, height: 700, borderRadius: "50%", background: `radial-gradient(circle, #3b82f633 0%, transparent 70%)`, top: `calc(50% + ${drift2Y}px)`, right: `calc(5% + ${drift2X}px)`, filter: "blur(50px)" }} />
      </div>
      <div style={{ position: "absolute", inset: 0, opacity: 0.04, backgroundImage: "radial-gradient(#fff 1px, transparent 1px)", backgroundSize: "32px 32px", pointerEvents: "none" }} />
    </>
  );
};

export const ChapterChip: React.FC<{ label: string; accent: string }> = ({ label, accent }) => {
  const frame = useCurrentFrame();
  const pulse = Math.sin(frame * 0.1) * 0.3 + 0.7;
  return (
    <div style={{ position: "absolute", top: 22, left: 24, padding: "8px 16px", borderRadius: 8, background: "#ffffff10", border: `1px solid ${accent}77`, color: "#fff", fontSize: 13, letterSpacing: 1, fontFamily: FONT, fontWeight: 500, backdropFilter: "blur(6px)", display: "flex", alignItems: "center", gap: 8 }}>
      <span style={{ width: 6, height: 6, borderRadius: "50%", background: accent, opacity: pulse }} />
      {label}
    </div>
  );
};

export const HostHeadshot: React.FC<{ src: string }> = ({ src }) => {
  const frame = useCurrentFrame();
  const pulse = Math.sin(frame * 0.12) * 0.04 + 1;
  return (
    <div style={{ position: "absolute", bottom: 24, right: 24, width: 100, height: 100, borderRadius: "50%", overflow: "hidden", border: "3px solid #ffffff", boxShadow: "0 8px 30px #00000099", transform: `scale(${pulse})`, background: "#7c2d12" }}>
      <Img src={staticFile(src)} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
    </div>
  );
};

export const Brand: React.FC<{ label: string }> = ({ label }) => (
  <div style={{ position: "absolute", top: 22, right: 24, color: "#ffffff66", fontSize: 14, letterSpacing: 4, fontFamily: FONT, fontWeight: 500 }}>
    {label}
  </div>
);

// === TikTok-style caption ===
// - Per-character spring entry
// - Keywords (from KEYWORDS[segment.idx]) auto-highlight color + bigger weight
// - Bigger font, white text, thick black outline
export const TikTokCaption: React.FC<{ text: string; segmentIdx: number; segmentStart: number; keywords?: string[]; accent: string; aspect: string }> = ({ text, segmentIdx, segmentStart, keywords = [], accent, aspect }) => {
  const frame = useCurrentFrame();
  const { fps, height } = useVideoConfig();
  const local = frame - segmentStart * fps;

  const isVertical = aspect === "9:16" || aspect === "tiktok" || aspect === "shorts";
  // Bottom position: vertical avoid TikTok UI (~25% from bottom), horizontal lower
  const bottomPct = isVertical ? 28 : 8;
  const fontSize = Math.round(height * (isVertical ? 0.038 : 0.032));

  // Tokenize: chunk Chinese chars + ASCII words
  const tokens: Array<{ text: string; isKeyword: boolean }> = [];
  let remaining = text;
  const kwSorted = [...keywords].sort((a, b) => b.length - a.length);
  while (remaining.length) {
    let matched = false;
    for (const kw of kwSorted) {
      if (remaining.startsWith(kw)) {
        tokens.push({ text: kw, isKeyword: true });
        remaining = remaining.slice(kw.length);
        matched = true;
        break;
      }
    }
    if (!matched) {
      const ch = remaining[0];
      tokens.push({ text: ch, isKeyword: false });
      remaining = remaining.slice(1);
    }
  }

  return (
    <div style={{ position: "absolute", bottom: `${bottomPct}%`, left: 0, right: 0, display: "flex", justifyContent: "center", padding: "0 6%", pointerEvents: "none" }}>
      <div style={{ maxWidth: isVertical ? "92%" : "78%", textAlign: "center", lineHeight: 1.35, fontFamily: FONT }}>
        {tokens.map((tok, i) => {
          const delay = i * 1.5;
          const t = spring({ frame: Math.max(0, local - delay), fps, config: { damping: 14, mass: 0.5, stiffness: 200 } });
          const isKw = tok.isKeyword;
          return (
            <span
              key={i}
              style={{
                display: "inline-block",
                color: isKw ? accent : "#fff",
                fontSize: isKw ? fontSize * 1.15 : fontSize,
                fontWeight: isKw ? 900 : 800,
                opacity: t,
                transform: `translateY(${(1 - t) * 16}px) scale(${0.6 + t * 0.4})`,
                textShadow: "3px 3px 0 #000, -2px -2px 0 #000, 2px -2px 0 #000, -2px 2px 0 #000, 0 0 18px #00000088",
                padding: isKw ? "0 4px" : "0",
                background: isKw ? `${accent}22` : "transparent",
                borderRadius: 6,
                letterSpacing: 1,
              }}
            >
              {tok.text}
            </span>
          );
        })}
      </div>
    </div>
  );
};

// === Reaction emoji pop (one-off at a moment) ===
export const ReactionPop: React.FC<{ emoji: string; atFrame: number }> = ({ emoji, atFrame }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const local = frame - atFrame;
  if (local < 0 || local > fps * 1.5) return null;
  const t = spring({ frame: local, fps, config: { damping: 9, mass: 0.5, stiffness: 200 } });
  const fade = interpolate(local, [fps, fps * 1.5], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <div style={{ position: "absolute", inset: 0, display: "flex", alignItems: "center", justifyContent: "center", pointerEvents: "none" }}>
      <div style={{ fontSize: 280, transform: `scale(${0.3 + t * 0.7}) rotate(${(1 - t) * -15}deg)`, opacity: fade, filter: "drop-shadow(0 10px 30px #000a)" }}>{emoji}</div>
    </div>
  );
};

// === Camera push-in: scale 1 → 1.04 over the whole scene ===
export const useCameraPush = (sceneStart: number, sceneEnd: number) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  return interpolate(frame, [sceneStart * fps, sceneEnd * fps], [1, 1.04], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
};

// Emphasized word inside any text — colored + bold + underlined-circle
export const Em: React.FC<{ children: React.ReactNode; accent: string; style?: "circle" | "underline" | "highlight" }> = ({ children, accent, style = "highlight" }) => {
  if (style === "highlight") {
    return <span style={{ color: accent, fontWeight: 900, padding: "0 6px", background: `${accent}1f`, borderRadius: 6 }}>{children}</span>;
  }
  return <span style={{ color: accent, fontWeight: 900, borderBottom: `4px solid ${accent}` }}>{children}</span>;
};

export const useEnter = (sceneStart: number, durFrames = 14) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const local = frame - sceneStart * fps;
  return Math.min(1, Math.max(0, local / durFrames));
};
