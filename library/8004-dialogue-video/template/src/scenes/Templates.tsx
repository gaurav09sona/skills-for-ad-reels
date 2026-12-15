import React from "react";
import { Img, Video, staticFile, useCurrentFrame, useVideoConfig, spring, interpolate } from "remotion";
import { FONT, useEnter, useSpringEnter, useCameraPush, Em } from "./common";

// ============================================================
// Existing templates — overhauled with Spring + camera push
// ============================================================

export const TitleScene: React.FC<{ start: number; end: number; title: string; subtitle: string; eyebrow?: string; accent: string }> = ({ start, end, title, subtitle, eyebrow, accent }) => {
  const eyebrowS = useSpringEnter(start, 0);
  const titleS = useSpringEnter(start, 0.15);
  const subS = useSpringEnter(start, 0.4);
  const cam = useCameraPush(start, end);
  return (
    <div style={{ position: "absolute", inset: 0, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", color: "#fff", fontFamily: FONT, padding: "0 8%", transform: `scale(${cam})` }}>
      <div style={{ fontSize: 18, letterSpacing: 8, opacity: eyebrowS * 0.5, marginBottom: 30, color: accent, fontWeight: 700, transform: `translateY(${(1 - eyebrowS) * 20}px)` }}>· {eyebrow || "ON STAGE"} ·</div>
      <div style={{ fontSize: 110, fontWeight: 900, letterSpacing: 2, lineHeight: 1.05, textAlign: "center", opacity: titleS, transform: `translateY(${(1 - titleS) * 40}px) scale(${0.85 + titleS * 0.15})`, textShadow: `0 4px 30px ${accent}55` }}>{title}</div>
      <div style={{ fontSize: 32, opacity: subS * 0.7, marginTop: 30, fontWeight: 300, transform: `translateY(${(1 - subS) * 30}px)`, textAlign: "center" }}>{subtitle}</div>
    </div>
  );
};

export const BulletsScene: React.FC<{ start: number; end: number; title: string; items: Array<{ label: string; color: string; icon?: string }>; accent: string }> = ({ start, end, title, items, accent }) => {
  const cam = useCameraPush(start, end);
  const titleS = useSpringEnter(start, 0);
  return (
    <div style={{ position: "absolute", inset: 0, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", color: "#fff", fontFamily: FONT, padding: "0 10%", transform: `scale(${cam})` }}>
      <div style={{ fontSize: 64, fontWeight: 800, marginBottom: 60, letterSpacing: 1, opacity: titleS, transform: `translateY(${(1 - titleS) * 20}px)` }}>{title}</div>
      <div style={{ display: "flex", flexDirection: "column", gap: 26, width: "100%", maxWidth: 1000 }}>
        {items.map((item, i) => <BulletRow key={i} item={item} start={start} delay={0.25 + i * 0.15} />)}
      </div>
    </div>
  );
};
const BulletRow: React.FC<{ item: { label: string; color: string; icon?: string }; start: number; delay: number }> = ({ item, start, delay }) => {
  const s = useSpringEnter(start, delay);
  return (
    <div style={{ display: "flex", alignItems: "center", gap: 22, opacity: s, transform: `translateX(${(1 - s) * -40}px) scale(${0.9 + s * 0.1})` }}>
      <div style={{ width: 72, height: 72, borderRadius: 16, background: item.color, color: "#fff", display: "flex", alignItems: "center", justifyContent: "center", fontSize: item.icon ? 38 : 30, fontWeight: 900, boxShadow: `0 12px 32px ${item.color}88` }}>
        {item.icon || "●"}
      </div>
      <div style={{ fontSize: 40, fontWeight: 600 }}>{item.label}</div>
    </div>
  );
};

export const QuoteHighlightScene: React.FC<{ start: number; end: number; highlight: string; sub: string; accent: string }> = ({ start, end, highlight, sub, accent }) => {
  const s = useSpringEnter(start, 0);
  const subS = useSpringEnter(start, 0.5);
  const cam = useCameraPush(start, end);
  const frame = useCurrentFrame();
  const wob = Math.sin(frame * 0.06) * 3;
  return (
    <div style={{ position: "absolute", inset: 0, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", color: "#fff", fontFamily: FONT, padding: "0 8%", transform: `scale(${cam})` }}>
      <div style={{ fontSize: 180, fontWeight: 900, letterSpacing: -3, background: `linear-gradient(135deg, ${accent} 0%, #f472b6 50%, #3b82f6 100%)`, WebkitBackgroundClip: "text", WebkitTextFillColor: "transparent", opacity: s, transform: `scale(${0.6 + s * 0.4}) translateY(${wob}px)`, textAlign: "center", lineHeight: 1 }}>
        "{highlight}"
      </div>
      <div style={{ fontSize: 32, opacity: subS * 0.75, marginTop: 60, textAlign: "center", maxWidth: 1000, lineHeight: 1.5, fontWeight: 400, transform: `translateY(${(1 - subS) * 20}px)` }}>{sub}</div>
    </div>
  );
};

export const SpeakerCardScene: React.FC<{ start: number; end: number; photo: string | null; name: string; role: string; tags: string[]; accent: string }> = ({ start, end, photo, name, role, tags, accent }) => {
  const photoS = useSpringEnter(start, 0);
  const nameS = useSpringEnter(start, 0.2);
  const cam = useCameraPush(start, end);
  return (
    <div style={{ position: "absolute", inset: 0, display: "flex", alignItems: "center", justifyContent: "center", color: "#fff", fontFamily: FONT, gap: 60, padding: "0 8%", transform: `scale(${cam})` }}>
      {photo && (
        <div style={{ width: 420, height: 420, borderRadius: 24, overflow: "hidden", boxShadow: `0 30px 80px ${accent}66, 0 0 0 6px ${accent}55`, transform: `translateY(${(1 - photoS) * 30}px) scale(${0.85 + photoS * 0.15})`, opacity: photoS }}>
          <Img src={staticFile(photo)} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
        </div>
      )}
      <div style={{ maxWidth: 560, opacity: nameS, transform: `translateX(${(1 - nameS) * 30}px)` }}>
        <div style={{ fontSize: 14, letterSpacing: 6, opacity: 0.5, marginBottom: 16, color: accent }}>OUR GUEST</div>
        <div style={{ fontSize: 72, fontWeight: 900, letterSpacing: 1, lineHeight: 1.05 }}>{name}</div>
        <div style={{ fontSize: 26, opacity: 0.7, marginTop: 16, fontWeight: 300 }}>{role}</div>
        <div style={{ display: "flex", flexWrap: "wrap", gap: 10, marginTop: 30 }}>
          {tags.map((t, i) => <TagPill key={i} text={t} start={start} delay={0.4 + i * 0.1} accent={accent} />)}
        </div>
      </div>
    </div>
  );
};
const TagPill: React.FC<{ text: string; start: number; delay: number; accent: string }> = ({ text, start, delay, accent }) => {
  const s = useSpringEnter(start, delay);
  return <div style={{ padding: "10px 16px", border: `1px solid ${accent}66`, borderRadius: 100, fontSize: 17, opacity: s, transform: `translateY(${(1 - s) * 10}px)`, fontWeight: 500 }}>{text}</div>;
};

const emphasize = (text: string, keywords: string[], accent: string): React.ReactNode => {
  if (!keywords.length) return text;
  const kwSorted = [...keywords].sort((a, b) => b.length - a.length);
  let txt = text;
  const parts: React.ReactNode[] = [];
  let idx = 0;
  while (txt.length) {
    let matched = false;
    for (const kw of kwSorted) {
      if (txt.startsWith(kw)) {
        parts.push(<Em key={idx++} accent={accent}>{kw}</Em>);
        txt = txt.slice(kw.length);
        matched = true;
        break;
      }
    }
    if (!matched) { parts.push(txt[0]); txt = txt.slice(1); idx++; }
  }
  return parts;
};

export const QuestionScene: React.FC<{ start: number; end: number; question: string; hint: string; keywords?: string[]; accent: string }> = ({ start, end, question, hint, keywords = [], accent }) => {
  const qS = useSpringEnter(start, 0);
  const hS = useSpringEnter(start, 0.4);
  const cam = useCameraPush(start, end);
  return (
    <div style={{ position: "absolute", inset: 0, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", color: "#fff", fontFamily: FONT, padding: "0 10%", transform: `scale(${cam})` }}>
      <div style={{ fontSize: 280, fontWeight: 900, color: accent, opacity: 0.15, marginBottom: -140, transform: `scale(${0.8 + qS * 0.2})` }}>?</div>
      <div style={{ fontSize: 70, fontWeight: 700, lineHeight: 1.3, textAlign: "center", maxWidth: 1200, opacity: qS, transform: `translateY(${(1 - qS) * 30}px)` }}>{emphasize(question, keywords, accent)}</div>
      <div style={{ fontSize: 30, opacity: hS * 0.55, marginTop: 50, letterSpacing: 4, fontWeight: 300, transform: `translateY(${(1 - hS) * 20}px)` }}>{hint}</div>
    </div>
  );
};

export const ChatScene: React.FC<{ start: number; end: number; title: string; messages: Array<{ who: "user" | "ai"; aiName?: string; text: string }>; accent: string }> = ({ start, end, title, messages, accent }) => {
  const cam = useCameraPush(start, end);
  const titleS = useSpringEnter(start, 0);
  return (
    <div style={{ position: "absolute", inset: 0, display: "flex", flexDirection: "column", alignItems: "center", color: "#fff", fontFamily: FONT, padding: "100px 12% 140px", transform: `scale(${cam})`, justifyContent: "center" }}>
      <div style={{ fontSize: 36, fontWeight: 700, marginBottom: 30, opacity: titleS, transform: `translateY(${(1 - titleS) * 14}px)` }}>{title}</div>
      <div style={{ width: "100%", maxWidth: 1100, background: "#1a1a1f", borderRadius: 20, border: `1px solid ${accent}33`, padding: 28, display: "flex", flexDirection: "column", gap: 14, boxShadow: `0 30px 80px ${accent}22` }}>
        <div style={{ fontSize: 13, opacity: 0.6, marginBottom: 8, display: "flex", alignItems: "center", gap: 8 }}>
          <span style={{ width: 8, height: 8, borderRadius: "50%", background: "#10b981", boxShadow: "0 0 10px #10b981" }} /> AI Agent
        </div>
        {messages.map((m, i) => <ChatBubble key={i} msg={m} start={start} delay={0.4 + i * 0.55} accent={accent} />)}
      </div>
    </div>
  );
};
const ChatBubble: React.FC<{ msg: { who: "user" | "ai"; text: string }; start: number; delay: number; accent: string }> = ({ msg, start, delay, accent }) => {
  const s = useSpringEnter(start, delay);
  if (s === 0) return null;
  const isUser = msg.who === "user";
  return (
    <div style={{ display: "flex", justifyContent: isUser ? "flex-end" : "flex-start", opacity: s, transform: `translateY(${(1 - s) * 12}px) scale(${0.95 + s * 0.05})`, gap: 10, alignItems: "flex-end" }}>
      {!isUser && <div style={{ width: 36, height: 36, borderRadius: "50%", background: accent, display: "flex", alignItems: "center", justifyContent: "center", fontSize: 15, fontWeight: 800, flexShrink: 0 }}>α</div>}
      <div style={{ maxWidth: "70%", padding: "14px 20px", background: isUser ? "#3b82f6" : "#2a2a32", color: "#fff", borderRadius: 18, fontSize: 24, lineHeight: 1.4, fontWeight: 500 }}>{msg.text}</div>
      {isUser && <div style={{ width: 36, height: 36, borderRadius: "50%", background: "#f59e0b", display: "flex", alignItems: "center", justifyContent: "center", fontSize: 15, fontWeight: 800, flexShrink: 0 }}>You</div>}
    </div>
  );
};

export const TimelineScene: React.FC<{ start: number; end: number; title: string; items: Array<{ label: string; sub: string; color: string; icon?: string }>; accent: string }> = ({ start, end, title, items, accent }) => {
  const cam = useCameraPush(start, end);
  const titleS = useSpringEnter(start, 0);
  return (
    <div style={{ position: "absolute", inset: 0, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", color: "#fff", fontFamily: FONT, padding: "0 6%", transform: `scale(${cam})` }}>
      <div style={{ fontSize: 58, fontWeight: 800, marginBottom: 60, opacity: titleS, transform: `translateY(${(1 - titleS) * 14}px)` }}>{title}</div>
      <div style={{ display: "flex", alignItems: "center", gap: 14, flexWrap: "nowrap" }}>
        {items.map((it, i) => <TimelineCell key={i} item={it} start={start} delay={0.3 + i * 0.18} isLast={i === items.length - 1} idx={i} />)}
      </div>
    </div>
  );
};
const TimelineCell: React.FC<{ item: { label: string; sub: string; color: string; icon?: string }; start: number; delay: number; isLast: boolean; idx: number }> = ({ item, start, delay, isLast, idx }) => {
  const cardS = useSpringEnter(start, delay);
  const arrowS = useSpringEnter(start, delay + 0.1);
  return (
    <>
      <div style={{ width: 180, padding: "22px 14px", background: "#1a1a1f", border: `2px solid ${item.color}`, borderRadius: 16, textAlign: "center", opacity: cardS, transform: `translateY(${(1 - cardS) * 36}px) scale(${0.85 + cardS * 0.15})`, boxShadow: `0 16px 36px ${item.color}33` }}>
        <div style={{ width: 44, height: 44, borderRadius: "50%", background: item.color, color: "#fff", display: "inline-flex", alignItems: "center", justifyContent: "center", fontSize: item.icon ? 22 : 20, fontWeight: 900, marginBottom: 14 }}>{item.icon || idx + 1}</div>
        <div style={{ fontSize: 24, fontWeight: 800 }}>{item.label}</div>
        <div style={{ fontSize: 16, opacity: 0.75, marginTop: 6 }}>{item.sub}</div>
      </div>
      {!isLast && (
        <div style={{ width: 36, position: "relative", display: "flex", alignItems: "center" }}>
          <div style={{ width: arrowS * 36, height: 3, background: item.color }} />
          <div style={{ position: "absolute", right: 0, width: 0, height: 0, borderLeft: `10px solid ${item.color}`, borderTop: "7px solid transparent", borderBottom: "7px solid transparent", opacity: arrowS }} />
        </div>
      )}
    </>
  );
};

export const BigQuoteScene: React.FC<{ start: number; end: number; text: string; author: string; keywords?: string[]; accent: string }> = ({ start, end, text, author, keywords = [], accent }) => {
  const s = useSpringEnter(start, 0);
  const aS = useSpringEnter(start, 0.6);
  const cam = useCameraPush(start, end);
  const lines = text.split("\n");
  return (
    <div style={{ position: "absolute", inset: 0, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", color: "#fff", fontFamily: FONT, padding: "0 10%", transform: `scale(${cam})` }}>
      <div style={{ fontSize: 120, opacity: 0.15, marginBottom: -50, fontWeight: 900, color: accent }}>"</div>
      <div style={{ fontSize: 62, fontWeight: 600, lineHeight: 1.4, textAlign: "center", maxWidth: 1300, opacity: s, transform: `translateY(${(1 - s) * 30}px)` }}>
        {lines.map((ln, i) => <div key={i}>{emphasize(ln, keywords, accent)}</div>)}
      </div>
      <div style={{ marginTop: 50, fontSize: 24, opacity: aS * 0.6, letterSpacing: 4, transform: `translateY(${(1 - aS) * 14}px)` }}>— {author}</div>
    </div>
  );
};

const TOK = { kw: "#f59e0b", str: "#10b981", cm: "#64748b", "": "#e2e8f0" } as const;
export const CodeScene: React.FC<{ start: number; end: number; title: string; filename: string; lines: Array<{ text: string; type?: "kw" | "str" | "cm" | "" }>; accent: string }> = ({ start, end, title, filename, lines, accent }) => {
  const cam = useCameraPush(start, end);
  const titleS = useSpringEnter(start, 0);
  const winS = useSpringEnter(start, 0.15);
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const local = frame - start * fps;
  return (
    <div style={{ position: "absolute", inset: 0, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", color: "#fff", fontFamily: FONT, padding: "0 8%", transform: `scale(${cam})` }}>
      <div style={{ fontSize: 36, fontWeight: 700, marginBottom: 28, opacity: titleS, transform: `translateY(${(1 - titleS) * 14}px)` }}>{title}</div>
      <div style={{ width: "100%", maxWidth: 1100, background: "#1a1d24", borderRadius: 14, boxShadow: `0 30px 80px #000a, 0 0 0 1px ${accent}33`, overflow: "hidden", opacity: winS, transform: `translateY(${(1 - winS) * 22}px) scale(${0.94 + winS * 0.06})` }}>
        <div style={{ height: 44, background: "#22262e", display: "flex", alignItems: "center", padding: "0 18px", gap: 8 }}>
          <span style={{ width: 12, height: 12, borderRadius: "50%", background: "#ff5f57" }} />
          <span style={{ width: 12, height: 12, borderRadius: "50%", background: "#febc2e" }} />
          <span style={{ width: 12, height: 12, borderRadius: "50%", background: "#28c840" }} />
          <span style={{ flex: 1, textAlign: "center", color: "#94a3b8", fontSize: 14, fontFamily: "ui-monospace, monospace" }}>{filename}</span>
        </div>
        <div style={{ padding: "24px 28px", fontFamily: "ui-monospace, 'SF Mono', monospace", fontSize: 22, lineHeight: 1.7 }}>
          {lines.map((l, i) => {
            const lineStartFrame = (0.4 + i * 0.18) * fps;
            const visibleChars = Math.max(0, Math.floor((local - lineStartFrame) * 1.5));
            const shown = l.text.slice(0, visibleChars);
            const isTyping = visibleChars > 0 && visibleChars < l.text.length;
            return (
              <div key={i} style={{ display: "flex", gap: 18, opacity: visibleChars > 0 ? 1 : 0 }}>
                <span style={{ color: "#475569", width: 28, textAlign: "right" }}>{i + 1}</span>
                <span style={{ color: TOK[l.type ?? ""] }}>
                  {shown}
                  {isTyping && <span style={{ background: accent, color: accent, opacity: Math.sin(frame * 0.4) > 0 ? 1 : 0 }}>|</span>}
                </span>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
};

// ============================================================
// NEW v1.2 templates
// ============================================================

export const HookScene: React.FC<{ start: number; end: number; punch: string; sub: string; flashes?: string[]; keywords?: string[]; bg_video?: string; accent: string }> = ({ start, end, punch, sub, flashes = [], keywords = [], bg_video, accent }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const local = frame - start * fps;
  const punchS = useSpringEnter(start, 0.45, 8);
  const subS = useSpringEnter(start, 1.1);
  const flashIdx = Math.min(flashes.length - 1, Math.floor(local / (fps * 0.13)));
  const showFlash = local < fps * 0.4 && flashes.length > 0;
  const shake = Math.sin(local * 0.7) * 4;
  return (
    <div style={{ position: "absolute", inset: 0, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", color: "#fff", fontFamily: FONT, padding: "0 6%", background: showFlash ? "#fff" : "transparent" }}>
      {bg_video && !showFlash && <HookBgVideo src={bg_video} />}
      {showFlash ? (
        <div style={{ fontSize: 200, fontWeight: 900, color: "#000", letterSpacing: -4, textAlign: "center" }}>{flashes[flashIdx]}</div>
      ) : (
        <>
          <div style={{ fontSize: 96, fontWeight: 900, letterSpacing: -1, lineHeight: 1.1, textAlign: "center", opacity: punchS, transform: `translateY(${(1 - punchS) * 30}px) scale(${0.7 + punchS * 0.3}) translateX(${shake}px)`, textShadow: `0 0 100px ${accent}88, 4px 4px 0 #000` }}>
            {emphasize(punch, keywords, accent)}
          </div>
          <div style={{ fontSize: 32, marginTop: 40, opacity: subS * 0.85, fontWeight: 500, textAlign: "center", maxWidth: 1100, transform: `translateY(${(1 - subS) * 14}px)` }}>{sub}</div>
        </>
      )}
    </div>
  );
};

export const CounterScene: React.FC<{ start: number; end: number; title: string; value: number; suffix?: string; unit?: string; caption?: string; accent: string }> = ({ start, end, title, value, suffix = "", unit, caption, accent }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const cam = useCameraPush(start, end);
  const titleS = useSpringEnter(start, 0);
  const cntT = interpolate(frame, [(start + 0.3) * fps, (start + 1.6) * fps], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const eased = 1 - Math.pow(1 - cntT, 3);
  const display = Math.round(value * eased);
  const capS = useSpringEnter(start, 1.6);
  return (
    <div style={{ position: "absolute", inset: 0, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", color: "#fff", fontFamily: FONT, padding: "0 8%", transform: `scale(${cam})` }}>
      <div style={{ fontSize: 36, fontWeight: 600, opacity: titleS * 0.7, marginBottom: 30, transform: `translateY(${(1 - titleS) * 16}px)` }}>{title}</div>
      <div style={{ display: "flex", alignItems: "baseline", gap: 14 }}>
        <div style={{ fontSize: 280, fontWeight: 900, color: accent, letterSpacing: -8, lineHeight: 1, textShadow: `0 0 100px ${accent}66`, fontVariantNumeric: "tabular-nums" }}>{display}</div>
        {suffix && <div style={{ fontSize: 100, fontWeight: 900, color: accent }}>{suffix}</div>}
      </div>
      {unit && <div style={{ fontSize: 36, opacity: 0.6, marginTop: 10, letterSpacing: 4 }}>{unit}</div>}
      {caption && <div style={{ fontSize: 28, opacity: capS * 0.75, marginTop: 36, textAlign: "center", maxWidth: 900, fontWeight: 400, transform: `translateY(${(1 - capS) * 14}px)` }}>{caption}</div>}
    </div>
  );
};

export const ProgressBarsScene: React.FC<{ start: number; end: number; title: string; bars: Array<{ label: string; pct: number; color: string }>; accent: string }> = ({ start, end, title, bars, accent }) => {
  const cam = useCameraPush(start, end);
  const titleS = useSpringEnter(start, 0);
  return (
    <div style={{ position: "absolute", inset: 0, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", color: "#fff", fontFamily: FONT, padding: "0 10%", transform: `scale(${cam})` }}>
      <div style={{ fontSize: 56, fontWeight: 800, marginBottom: 60, opacity: titleS, transform: `translateY(${(1 - titleS) * 16}px)` }}>{title}</div>
      <div style={{ width: "100%", maxWidth: 1100, display: "flex", flexDirection: "column", gap: 28 }}>
        {bars.map((b, i) => <ProgressRow key={i} bar={b} start={start} delay={0.3 + i * 0.2} />)}
      </div>
    </div>
  );
};
const ProgressRow: React.FC<{ bar: { label: string; pct: number; color: string }; start: number; delay: number }> = ({ bar, start, delay }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const fill = interpolate(frame, [(start + delay) * fps, (start + delay + 1.0) * fps], [0, bar.pct / 100], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const labelS = useSpringEnter(start, delay - 0.1);
  return (
    <div style={{ opacity: labelS, transform: `translateX(${(1 - labelS) * -20}px)` }}>
      <div style={{ display: "flex", justifyContent: "space-between", marginBottom: 12, fontSize: 26, fontWeight: 600 }}>
        <span>{bar.label}</span>
        <span style={{ color: bar.color, fontVariantNumeric: "tabular-nums", fontWeight: 900 }}>{Math.round(fill * 100)}%</span>
      </div>
      <div style={{ height: 28, background: "#ffffff14", borderRadius: 14, overflow: "hidden" }}>
        <div style={{ width: `${fill * 100}%`, height: "100%", background: `linear-gradient(90deg, ${bar.color}, ${bar.color}aa)`, borderRadius: 14, boxShadow: `0 0 30px ${bar.color}88` }} />
      </div>
    </div>
  );
};

export const DonutScene: React.FC<{ start: number; end: number; title: string; slices: Array<{ label: string; pct: number; color: string }>; accent: string }> = ({ start, end, title, slices, accent }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const cam = useCameraPush(start, end);
  const titleS = useSpringEnter(start, 0);
  const fill = interpolate(frame, [(start + 0.3) * fps, (start + 1.6) * fps], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const cx = 200, cy = 200, r = 150, sw = 50;
  let cum = 0;
  return (
    <div style={{ position: "absolute", inset: 0, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", color: "#fff", fontFamily: FONT, padding: "0 10%", transform: `scale(${cam})` }}>
      <div style={{ fontSize: 52, fontWeight: 800, marginBottom: 50, opacity: titleS, transform: `translateY(${(1 - titleS) * 14}px)` }}>{title}</div>
      <div style={{ display: "flex", alignItems: "center", gap: 80 }}>
        <svg width={400} height={400} viewBox="0 0 400 400">
          <circle cx={cx} cy={cy} r={r} fill="none" stroke="#ffffff10" strokeWidth={sw} />
          {slices.map((s, i) => {
            const pct = (s.pct / 100) * fill;
            const len = 2 * Math.PI * r * pct;
            const offset = -2 * Math.PI * r * cum;
            cum += s.pct / 100;
            return <circle key={i} cx={cx} cy={cy} r={r} fill="none" stroke={s.color} strokeWidth={sw} strokeDasharray={`${len} ${2 * Math.PI * r}`} strokeDashoffset={offset} transform={`rotate(-90 ${cx} ${cy})`} style={{ filter: `drop-shadow(0 0 16px ${s.color}88)` }} />;
          })}
        </svg>
        <div style={{ display: "flex", flexDirection: "column", gap: 18 }}>
          {slices.map((s, i) => <DonutLabel key={i} slice={s} start={start} delay={0.5 + i * 0.12} fill={fill} />)}
        </div>
      </div>
    </div>
  );
};
const DonutLabel: React.FC<{ slice: { label: string; pct: number; color: string }; start: number; delay: number; fill: number }> = ({ slice, start, delay, fill }) => {
  const s = useSpringEnter(start, delay);
  return (
    <div style={{ display: "flex", alignItems: "center", gap: 16, opacity: s, transform: `translateX(${(1 - s) * 20}px)` }}>
      <div style={{ width: 22, height: 22, borderRadius: 6, background: slice.color }} />
      <div style={{ fontSize: 26, fontWeight: 600, minWidth: 220 }}>{slice.label}</div>
      <div style={{ fontSize: 30, fontWeight: 900, color: slice.color, fontVariantNumeric: "tabular-nums" }}>{Math.round(slice.pct * fill)}%</div>
    </div>
  );
};

export const ArrowFlowScene: React.FC<{ start: number; end: number; title: string; nodes: Array<{ label: string; emoji?: string; color: string }>; accent: string }> = ({ start, end, title, nodes, accent }) => {
  const cam = useCameraPush(start, end);
  const titleS = useSpringEnter(start, 0);
  return (
    <div style={{ position: "absolute", inset: 0, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", color: "#fff", fontFamily: FONT, padding: "0 6%", transform: `scale(${cam})` }}>
      <div style={{ fontSize: 56, fontWeight: 800, marginBottom: 70, opacity: titleS, transform: `translateY(${(1 - titleS) * 14}px)` }}>{title}</div>
      <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
        {nodes.map((n, i) => <FlowCell key={i} node={n} start={start} delay={0.3 + i * 0.22} isLast={i === nodes.length - 1} accent={accent} />)}
      </div>
    </div>
  );
};
const FlowCell: React.FC<{ node: { label: string; emoji?: string; color: string }; start: number; delay: number; isLast: boolean; accent: string }> = ({ node, start, delay, isLast, accent }) => {
  const nodeS = useSpringEnter(start, delay);
  const arrowS = useSpringEnter(start, delay + 0.1);
  return (
    <>
      <div style={{ width: 180, height: 180, borderRadius: 24, background: node.color, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", boxShadow: `0 20px 50px ${node.color}88`, opacity: nodeS, transform: `scale(${0.4 + nodeS * 0.6})` }}>
        {node.emoji && <div style={{ fontSize: 64, marginBottom: 6 }}>{node.emoji}</div>}
        <div style={{ fontSize: 22, fontWeight: 800, color: "#fff", textAlign: "center", padding: "0 12px" }}>{node.label}</div>
      </div>
      {!isLast && (
        <div style={{ width: 56, height: 8, position: "relative", display: "flex", alignItems: "center" }}>
          <div style={{ width: arrowS * 48, height: 6, background: accent, borderRadius: 3, boxShadow: `0 0 14px ${accent}` }} />
          <div style={{ position: "absolute", right: 0, width: 0, height: 0, borderLeft: `16px solid ${accent}`, borderTop: "12px solid transparent", borderBottom: "12px solid transparent", opacity: arrowS }} />
        </div>
      )}
    </>
  );
};

export const CtaScene: React.FC<{ start: number; end: number; title: string; lines: string[]; handles?: Array<{ label: string; value: string }>; accent: string }> = ({ start, end, title, lines, handles = [], accent }) => {
  const cam = useCameraPush(start, end);
  const titleS = useSpringEnter(start, 0);
  return (
    <div style={{ position: "absolute", inset: 0, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", color: "#fff", fontFamily: FONT, padding: "0 8%", transform: `scale(${cam})` }}>
      <div style={{ fontSize: 88, fontWeight: 900, letterSpacing: 1, opacity: titleS, transform: `scale(${0.7 + titleS * 0.3})`, color: accent, textShadow: `0 0 80px ${accent}66`, textAlign: "center" }}>{title}</div>
      <div style={{ display: "flex", flexDirection: "column", gap: 16, marginTop: 50, alignItems: "center" }}>
        {lines.map((ln, i) => <CtaLine key={i} text={ln} start={start} delay={0.3 + i * 0.18} />)}
      </div>
      {handles.length > 0 && (
        <div style={{ display: "flex", gap: 28, marginTop: 50, flexWrap: "wrap", justifyContent: "center" }}>
          {handles.map((h, i) => <CtaHandle key={i} h={h} start={start} delay={0.9 + i * 0.15} accent={accent} />)}
        </div>
      )}
    </div>
  );
};
const CtaLine: React.FC<{ text: string; start: number; delay: number }> = ({ text, start, delay }) => {
  const s = useSpringEnter(start, delay);
  return <div style={{ fontSize: 36, fontWeight: 500, opacity: s, transform: `translateY(${(1 - s) * 14}px)`, textAlign: "center" }}>{text}</div>;
};
const CtaHandle: React.FC<{ h: { label: string; value: string }; start: number; delay: number; accent: string }> = ({ h, start, delay, accent }) => {
  const s = useSpringEnter(start, delay);
  return (
    <div style={{ padding: "16px 26px", borderRadius: 100, background: accent, color: "#fff", fontSize: 22, fontWeight: 700, display: "flex", alignItems: "center", gap: 12, opacity: s, transform: `scale(${0.8 + s * 0.2})`, boxShadow: `0 14px 40px ${accent}88` }}>
      <span style={{ opacity: 0.7, fontWeight: 400 }}>{h.label}</span>
      <span>{h.value}</span>
    </div>
  );
};

export const ReactionScene: React.FC<{ start: number; end: number; emoji: string; caption: string; accent: string }> = ({ start, end, emoji, caption, accent }) => {
  const emojiS = useSpringEnter(start, 0, 8);
  const capS = useSpringEnter(start, 0.5);
  const frame = useCurrentFrame();
  const wob = Math.sin(frame * 0.15) * 8;
  return (
    <div style={{ position: "absolute", inset: 0, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", color: "#fff", fontFamily: FONT }}>
      <div style={{ fontSize: 380, transform: `scale(${0.4 + emojiS * 0.6}) rotate(${wob * 0.5}deg)`, opacity: emojiS, filter: `drop-shadow(0 20px 60px ${accent}aa)` }}>{emoji}</div>
      <div style={{ fontSize: 56, fontWeight: 900, marginTop: 40, opacity: capS, transform: `translateY(${(1 - capS) * 20}px)`, color: accent, textShadow: `0 4px 20px ${accent}55`, textAlign: "center", padding: "0 6%" }}>{caption}</div>
    </div>
  );
};

// ============================================================
// v1.3 templates
// ============================================================

// LOGO_FLASH — sequentially flash brand logos
export const LogoFlashScene: React.FC<{ start: number; end: number; title: string; logos: string[]; accent: string }> = ({ start, end, title, logos, accent }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const local = frame - start * fps;
  const titleS = useSpringEnter(start, 0);
  const perLogoFrames = Math.max(8, Math.floor((end - start) * fps / logos.length));
  const cam = useCameraPush(start, end);
  return (
    <div style={{ position: "absolute", inset: 0, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", color: "#fff", fontFamily: FONT, padding: "0 8%", transform: `scale(${cam})` }}>
      <div style={{ fontSize: 44, fontWeight: 700, marginBottom: 60, opacity: titleS, transform: `translateY(${(1 - titleS) * 14}px)` }}>{title}</div>
      <div style={{ display: "flex", gap: 60, alignItems: "center", justifyContent: "center", flexWrap: "wrap" }}>
        {logos.map((slug, i) => <LogoCell key={i} slug={slug} index={i} perLogoFrames={perLogoFrames} local={local} fps={fps} accent={accent} />)}
      </div>
    </div>
  );
};

// LogoCell — one logo with text fallback if SVG missing
const LogoCell: React.FC<{ slug: string; index: number; perLogoFrames: number; local: number; fps: number; accent: string }> = ({ slug, index, perLogoFrames, local, fps, accent }) => {
  const [missing, setMissing] = React.useState(false);
  const enterFrame = index * perLogoFrames * 0.6;
  const localFromEnter = local - enterFrame;
  const t = localFromEnter > 0 ? spring({ frame: localFromEnter, fps, config: { damping: 8, mass: 0.5, stiffness: 180 } }) : 0;
  const fade = interpolate(localFromEnter, [perLogoFrames * 0.7, perLogoFrames], [1, 0.3], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <div style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: 14, opacity: t * fade, transform: `scale(${0.4 + t * 0.6})` }}>
      {!missing ? (
        <Img src={staticFile(`logos/${slug}.svg`)} onError={() => setMissing(true)} style={{ width: 140, height: 140, filter: `drop-shadow(0 0 30px ${accent}aa)` }} />
      ) : (
        <div style={{ width: 140, height: 140, borderRadius: 24, border: `3px solid ${accent}`, display: "flex", alignItems: "center", justifyContent: "center", fontSize: 36, fontWeight: 900, color: accent, textTransform: "uppercase", filter: `drop-shadow(0 0 30px ${accent}aa)` }}>
          {slug.slice(0, 2)}
        </div>
      )}
      <div style={{ fontSize: 22, fontWeight: 700, color: accent, letterSpacing: 2, textTransform: "uppercase" }}>{slug}</div>
    </div>
  );
};

// Hook background video overlay — used inside HookScene when bg_video is provided
export const HookBgVideo: React.FC<{ src: string }> = ({ src }) => (
  <div style={{ position: "absolute", inset: 0, overflow: "hidden" }}>
    <Video src={staticFile(src)} muted loop playbackRate={0.7} style={{ width: "100%", height: "100%", objectFit: "cover", filter: "blur(2px) brightness(0.4) saturate(1.2)" }} />
    <div style={{ position: "absolute", inset: 0, background: "radial-gradient(circle at 50% 50%, transparent 0%, #00000099 100%)" }} />
  </div>
);
