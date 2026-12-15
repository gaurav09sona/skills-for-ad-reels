import { loadFont as loadSans } from "@remotion/google-fonts/Archivo";
import { loadFont as loadMono } from "@remotion/google-fonts/JetBrainsMono";
import React from "react";
import { AbsoluteFill, Freeze, Img, interpolate, random, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { brand } from "./brand";
import { dur, ease, stagger } from "./motion";
import { END_STILL_FROM, FPS } from "./storyboard";

export const sans = loadSans("normal", { weights: ["400", "700"], subsets: ["latin"] }).fontFamily;
export const mono = loadMono("normal", { weights: ["400"], subsets: ["latin"] }).fontFamily;
export const c = brand.colors;

export const useUnit = () => {
  const { width, height } = useVideoConfig();
  return Math.min(width, height) / 1080;
};

const usePortrait = () => {
  const { width, height } = useVideoConfig();
  return height > width;
};

export const useProgress = (delay: number, length: number = dur.medium) => {
  const frame = useCurrentFrame();
  return interpolate(frame, [delay, delay + length], [0, 1], {
    easing: ease.enter,
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
};

const Rise = ({ delay = 0, children }: { delay?: number; children: React.ReactNode }) => {
  const p = useProgress(delay);
  return <div style={{ opacity: p, translate: `0 ${(1 - p) * 24}px` }}>{children}</div>;
};

const Word = ({ text, delay }: { text: string; delay: number }) => {
  const p = useProgress(delay);
  return (
    <span style={{ display: "inline-block", overflow: "hidden", verticalAlign: "bottom", paddingBottom: "0.08em" }}>
      <span style={{ display: "inline-block", translate: `0 ${(1 - p) * 110}%` }}>{text}&nbsp;</span>
    </span>
  );
};

const Headline = ({ text, size = 96, delay = 0, accent }: { text: string; size?: number; delay?: number; accent?: string }) => {
  const u = useUnit();
  return (
    <div style={{ fontSize: size * u, fontWeight: 700, lineHeight: 1.06, letterSpacing: "-0.02em", maxWidth: 1500 * u }}>
      {text.split(" ").map((w, i) => (
        <span key={i} style={{ color: accent && w.includes(accent) ? c.phos : c.ink }}>
          <Word text={w} delay={delay + i * stagger.word} />
        </span>
      ))}
    </div>
  );
};

export const Grain = () => {
  const frame = useCurrentFrame();
  const shift = random(`grain-${Math.floor(frame / 2)}`) * 256;
  return (
    <AbsoluteFill
      style={{
        backgroundImage: `url(${staticFile("grain.png")})`,
        backgroundPosition: `${shift}px ${shift * 0.7}px`,
        mixBlendMode: "overlay",
        opacity: 0.07,
        pointerEvents: "none",
      }}
    />
  );
};

const Backdrop = () => {
  const frame = useCurrentFrame();
  const t = frame / 30;
  const ax = 28 + Math.sin(t * 0.9) * 14;
  const ay = 32 + Math.cos(t * 0.7) * 10;
  const bx = 76 + Math.cos(t * 0.6) * 12;
  const by = 74 + Math.sin(t * 0.8) * 10;
  return (
    <>
      <AbsoluteFill
        style={{
          background: `radial-gradient(55% 50% at ${ax}% ${ay}%, ${c.veil}40 0%, transparent 70%), radial-gradient(45% 45% at ${bx}% ${by}%, ${c.veil}24 0%, transparent 70%), ${c.screen}`,
        }}
      />
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at center, transparent 55%, rgba(0,0,0,0.45) 100%)" }} />
    </>
  );
};

const Frame = ({ children, center = false, stillFrom }: { children: React.ReactNode; center?: boolean; stillFrom?: number }) => {
  const u = useUnit();
  const portrait = usePortrait();
  return (
    <AbsoluteFill style={{ fontFamily: sans, color: c.ink }}>
      <Freeze frame={stillFrom ?? 0} active={(f) => stillFrom !== undefined && f >= stillFrom}>
        <Backdrop />
      </Freeze>
      <AbsoluteFill
        style={{
          padding: portrait ? `${400 * u}px ${140 * u}px ${540 * u}px` : `${110 * u}px ${96 * u}px`,
          justifyContent: "center",
          alignItems: center ? "center" : "flex-start",
          textAlign: center ? "center" : "left",
        }}
      >
        {children}
      </AbsoluteFill>
      <Freeze frame={stillFrom ?? 0} active={(f) => stillFrom !== undefined && f >= stillFrom}>
        <Grain />
      </Freeze>
    </AbsoluteFill>
  );
};

const Kicker = ({ text }: { text: string }) => {
  const u = useUnit();
  return (
    <div style={{ fontFamily: mono, fontSize: 32 * u, color: c.phos, letterSpacing: "0.12em", textTransform: "uppercase", marginBottom: 28 * u }}>
      {text}
    </div>
  );
};

export const TitleScene = ({ kicker, headline }: { kicker: string; headline: string }) => (
  <Frame>
    <Rise>
      <Kicker text={kicker} />
    </Rise>
    <Headline text={headline} size={128} delay={6} />
  </Frame>
);

export const PointScene = ({ headline, keywords }: { headline: string; keywords: string[] }) => {
  const u = useUnit();
  const start = headline.split(" ").length * stagger.word + 6;
  return (
    <Frame>
      <Headline text={headline} />
      <div style={{ display: "flex", flexWrap: "wrap", gap: 20 * u, marginTop: 56 * u }}>
        {keywords.map((k, i) => (
          <Rise key={k} delay={start + i * stagger.item}>
            <div
              style={{
                fontFamily: mono,
                fontSize: 40 * u,
                color: c.phos,
                border: `2px solid ${c.line}`,
                backgroundColor: `${c.panel}cc`,
                borderRadius: 14 * u,
                padding: `${16 * u}px ${28 * u}px`,
              }}
            >
              {k}
            </div>
          </Rise>
        ))}
      </div>
    </Frame>
  );
};

export const ScreenScene = ({ headline, image, label }: { headline: string; image: string; label?: string }) => {
  const u = useUnit();
  const portrait = usePortrait();
  const frame = useCurrentFrame();
  const p = useProgress(8, dur.long);
  const zoom = interpolate(frame, [0, 40, 64], [1.35, 1.35, 1], { easing: ease.move, extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <Frame>
      <Headline text={headline} size={64} />
      <div
        style={{
          marginTop: 44 * u,
          width: portrait ? "100%" : "56%",
          aspectRatio: "16 / 9",
          borderRadius: 20 * u,
          overflow: "hidden",
          border: `2px solid ${c.line}`,
          boxShadow: `0 ${30 * u}px ${80 * u}px rgba(0,0,0,0.5), 0 0 ${70 * u}px ${c.veil}40`,
          position: "relative",
          opacity: p,
          translate: `0 ${(1 - p) * 60 * u}px`,
        }}
      >
        <Img
          src={staticFile(image)}
          style={{ width: "100%", height: "100%", objectFit: "cover", scale: String(zoom), transformOrigin: "20% 20%" }}
        />
        {label ? (
          <div
            style={{
              position: "absolute",
              left: 24 * u,
              top: 24 * u,
              fontFamily: mono,
              fontSize: 26 * u,
              backgroundColor: c.screen,
              color: c.phos,
              padding: `${8 * u}px ${16 * u}px`,
              borderRadius: 8 * u,
            }}
          >
            {label}
          </div>
        ) : null}
      </div>
    </Frame>
  );
};

export const EndScene = ({ cta, url, fine }: { cta: string; url: string; fine?: string[] }) => {
  const u = useUnit();
  const logo = useProgress(0, dur.long);
  return (
    <Frame center stillFrom={END_STILL_FROM}>
      <div style={{ opacity: logo, scale: String(0.85 + logo * 0.15), marginBottom: 40 * u }}>
        <Img src={staticFile("logo.svg")} style={{ width: 170 * u, height: 170 * u, filter: `drop-shadow(0 0 ${30 * u}px ${c.veil})` }} />
      </div>
      <Headline text={cta} size={88} delay={10} />
      <Rise delay={22}>
        <div style={{ fontFamily: mono, fontSize: 48 * u, color: c.phos, marginTop: 24 * u }}>{url}</div>
      </Rise>
      {fine?.length ? (
        <Rise delay={30}>
          <div style={{ fontSize: 28 * u, color: c.ink2, marginTop: 36 * u, textAlign: "center", lineHeight: 1.4 }}>
            {fine.map((line) => <div key={line}>{line}</div>)}
          </div>
        </Rise>
      ) : null}
    </Frame>
  );
};

const WEAK = new Set("a an the of on in at to for with and or but my your his her its our their de da do das dos la le les un une des du au à em no na o os as e um uma".split(" "));

export const splitCues = (text: string, maxChars = 42, maxLines = 2) => {
  const lines: string[] = [];
  for (const sentence of text.split(/(?<=[.!?])\s+/).filter(Boolean)) {
    const last = lines[lines.length - 1];
    if (last && (last + " " + sentence).length <= maxChars) {
      lines[lines.length - 1] = last + " " + sentence;
      continue;
    }
    let line = "";
    for (const word of sentence.split(/\s+/)) {
      if (line && (line + " " + word).length > maxChars) {
        const parts = line.split(" ");
        const weak = parts[parts.length - 1];
        const tail = parts.length > 1 && WEAK.has(weak.toLowerCase()) && (weak + " " + word).length <= maxChars ? parts.pop() : undefined;
        lines.push(parts.join(" "));
        line = tail ? tail + " " + word : word;
      } else line = line ? line + " " + word : word;
    }
    lines.push(line);
  }
  const cues: string[][] = [];
  for (let i = 0; i < lines.length; i += maxLines) cues.push(lines.slice(i, i + maxLines));
  const [prev, last] = cues.slice(-2);
  if (cues.length > 1 && maxLines > 1 && last.length === 1 && !/\s/.test(last[0])) last.unshift(prev.pop()!);
  return cues.map((cue) => cue.join("\n"));
};

const cueLengths = (words: number[], span: number, min: number) => {
  if (span < min * words.length) return words.map(() => span / words.length);
  const fixed = new Set<number>();
  for (;;) {
    const free = words.reduce((sum, w, i) => (fixed.has(i) ? sum : sum + w), 0);
    const room = span - fixed.size * min;
    const lengths = words.map((w, i) => (fixed.has(i) ? min : (w / free) * room));
    const short = lengths.map((_, i) => i).filter((i) => !fixed.has(i) && lengths[i] < min);
    if (!short.length) return lengths;
    for (const i of short) fixed.add(i);
  }
};

export const Caption = ({ text, start, lead = 0, length, stillFrom }: { text: string; start: number; lead?: number; length?: number; stillFrom?: number }) => {
  const u = useUnit();
  const portrait = usePortrait();
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const still = stillFrom ?? Infinity;
  const from = Math.min(start, still - dur.short);
  const cues = splitCues(text, portrait ? 26 : 42, stillFrom !== undefined && portrait ? 3 : 2);
  const words = cues.map((cue) => cue.split(/\s+/).length);
  const spoken = Math.min(from + lead, still - dur.short);
  const span = Math.max(0, Math.min(length ?? Infinity, durationInFrames - spoken - dur.short, still - spoken));
  const lengths = cueLengths(words, span, FPS);
  let elapsed = 0;
  let index = 0;
  for (let i = 0; i < cues.length; i++) {
    if (frame >= spoken + Math.round(elapsed)) index = i;
    elapsed += lengths[i];
  }
  const p = useProgress(from - 4, dur.short);
  return (
    <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "center", paddingBottom: (portrait ? 530 : 54) * u }}>
      <div
        style={{
          opacity: p,
          maxWidth: portrait ? "70%" : "80%",
          whiteSpace: "pre-line",
          fontFamily: sans,
          fontSize: (portrait ? 58 : 34) * u,
          lineHeight: 1.3,
          textAlign: "center",
          color: c.ink,
          backgroundColor: "rgba(8,13,15,0.8)",
          padding: `${10 * u}px ${22 * u}px`,
          borderRadius: 10 * u,
        }}
      >
        {cues[index]}
      </div>
    </AbsoluteFill>
  );
};
