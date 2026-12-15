/**
 * PLANTILLA — Estilo BITÁCORA VERTICAL (reel 9:16). Copiar a <RMT>/src/<Slug>V.tsx.
 * MISMO branding que la horizontal (ver references/estilo-bitacora-vertical.md).
 * Cambia: lienzo 1080×1920, zonas seguras, cámara arriba, karaoke grande abajo, endcard CTA.
 *
 * CÓMO USARLA
 *  1) cp <SKILL>/fonts/*.woff2 <RMT>/public/fonts/
 *  2) CLIP = reel ya fluido en public/. FPS/DUR reales.
 *  3) Transcribe word-level → src/captions_<slug>.json  {fps, words:[{t,e,w}]}
 *  4) Rellena BEATS_CAM (FULL/CAM_TOP/CAM_MID), INSERTS, PANELS, y el endcard CTA (KEYWORD).
 *  5) Root.tsx: width={1080} height={1920}, durationInFrames = round(DUR*FPS).
 *  6) AUDITA: python3 <SKILL>/scripts/auditar_huecos.py <RMT>/src/<Slug>V.tsx → 0 huecos.
 *
 * REGLAS DURAS (iguales que la horizontal): 0 huecos · b-roll en <Sequence> · fuentes @font-face ·
 *   música 0.085→0.045 · cold open limpio · capturas con scroll · nada girando al fondo.
 * NUEVO (vertical): respeta SAFE_TOP/SAFE_BOT — nada clave en los bordes (la app los tapa).
 */
import {
  AbsoluteFill, OffthreadVideo, Audio, Img, staticFile,
  useCurrentFrame, interpolate, spring, Sequence, Easing,
} from "remotion";
import captions from "./captions_mireel.json";   // EDITA

const FONTS: [string, string, string][] = [
  ["Bricolage800", "bricolage-800.woff2", "800"],
  ["Hanken500", "hanken-500.woff2", "500"],
  ["Hanken700", "hanken-700.woff2", "700"],
  ["Spline600", "spline-600.woff2", "600"],
  ["Caveat700", "caveat-700.woff2", "700"],
];
const FONT_CSS = FONTS.map(([family, file, weight]) => `
@font-face { font-family: '${family}'; src: url('${staticFile(`fonts/${file}`)}') format('woff2');
  font-weight: ${weight}; font-style: normal; font-display: block; }`).join("\n");

const FPS = 30;
const CLIP = "mi_reel.mp4";     // EDITA
const COLD_END = 2.5;           // reel: cold open corto
const DUR = 34;                 // EDITA
const KEYWORD = "PIEL";         // EDITA — la palabra del CTA (comenta …)

// ===== TOKENS .night =====
const PAPER = "#16150f", CARD = "#1f1e17", CARD2 = "#26251c";
const INK = "#ece9dd", INK_HI = "#ffffff";
const INK_80 = "rgba(236,233,221,0.80)", INK_15 = "rgba(236,233,221,0.14)";
const LIME = "#faff69";
const RED = "#c0392b";
const GRID = "rgba(250,255,105,0.05)";
const MARGIN_RULE = "rgba(250,255,105,0.22)";
const SHADOW_PASTE = "0 1px 1px rgba(0,0,0,0.4), 0 10px 22px -8px rgba(0,0,0,0.85)";
const SHADOW_STAMP = "2px 3px 0 rgba(0,0,0,0.9)";
const GLOW = "0 0 18px 3px rgba(251,255,70,0.4)";
const BIND = 70;

const F_DISPLAY = `Bricolage800, "Arial Black", sans-serif`;
const F_BODY = `Hanken700, system-ui, sans-serif`;
const F_MONO = `Spline600, ui-monospace, monospace`;
const F_HAND = `Caveat700, "Comic Sans MS", cursive`;
const F_SERIF = `Georgia, "Times New Roman", serif`;

const f = (s: number) => Math.round(s * FPS);
const BROLL = (n: string) => staticFile(`assets/broll/${n}.mp4`);
const IMG = (n: string) => staticFile(`assets/imagenes/${n}.png`);
const CAP = (n: string) => staticFile(`assets/capturas/${n}.png`);
const LOGO = (n: string) => staticFile(`assets/logos/${n}.png`);
const SFX = (n: string) => staticFile(`assets/sfx/${n}.wav`);

// ===== 9:16 + zonas seguras =====
const W = 1080, H = 1920;
const SAFE_TOP = 230, SAFE_BOT = 480; // la UI de IG/TikTok tapa estos bordes
type Rect = { x: number; y: number; w: number; h: number; r: number };
const FULL: Rect = { x: 0, y: 0, w: W, h: H, r: 0 };
// cámara encogida a polaroid: arriba (deja la mitad de abajo para overlays/karaoke)
const CAM_TOP: Rect = { x: 110, y: 240, w: 860, h: 980, r: 12 };
const CAM_MID: Rect = { x: 150, y: 330, w: 780, h: 900, r: 12 };

const BEATS_CAM: { t: number; rect: Rect; punch?: boolean; rot?: number }[] = [
  { t: 0.0, rect: FULL, rot: 0 },
  // EDITA — beats reales según tu reel (alterna FULL / CAM_TOP / CAM_MID cada 1.5-3s)
  { t: 3.0, rect: CAM_TOP, rot: -1.0 },
  { t: 9.0, rect: FULL, punch: true, rot: 0 },
  { t: 11.0, rect: CAM_TOP, rot: 1.0 },
  { t: 20.0, rect: CAM_MID, rot: -0.9 },
  { t: 28.0, rect: FULL, rot: 0 },
];
const IMPACTS: number[] = [3.0, 9.0];
// b-roll a pantalla completa (resultados). label corto (cabe en 1080)
const INSERTS: { t: number; dur: number; src: string; label: string; kind?: "strike" | "lime" }[] = [
  // EDITA
  { t: 11.0, dur: 1.4, src: "resultado_1", label: "PIEL", kind: "lime" },
];
// paneles pegados: en la mitad LIBRE (abajo cuando la cámara está en CAM_TOP)
const PANELS: { t: number; dur: number; src: string; label: string; cx: number; cy: number; w: number; ratio?: number }[] = [
  // EDITA — cy en la zona baja (~1360), w ~520-680
  { t: 4.5, dur: 2.2, src: "detalle_1", label: "poros reales", cx: 540, cy: 1360, w: 620 },
];

const lerp = (a: number, b: number, p: number) => a + (b - a) * p;
const lerpRect = (a: Rect, b: Rect, p: number): Rect => ({
  x: lerp(a.x, b.x, p), y: lerp(a.y, b.y, p), w: lerp(a.w, b.w, p), h: lerp(a.h, b.h, p), r: lerp(a.r, b.r, p),
});
const useWin = (inS: number, outS: number) => {
  const frame = useCurrentFrame();
  const inn = spring({ frame: frame - inS * FPS, fps: FPS, config: { damping: 15, mass: 0.6 } });
  const out = interpolate(frame, [outS * FPS - 8, outS * FPS], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return Math.min(inn, out);
};

const PaperBg: React.FC<{ vis: number }> = ({ vis }) => (
  <AbsoluteFill style={{
    opacity: vis,
    background: `
      linear-gradient(${GRID} 1px, transparent 1px) 0 0 / 100% 30px,
      linear-gradient(90deg, ${GRID} 1px, transparent 1px) 0 0 / 30px 100%,
      radial-gradient(120% 60% at 60% -6%, #1e1c14 0, ${PAPER} 46%, #100f0a 100%)`,
  }} />
);

const Binding: React.FC<{ vis: number }> = ({ vis }) => {
  const rings = Math.ceil(H / 40);
  return (
    <>
      <div style={{ position: "absolute", left: 0, top: 0, bottom: 0, width: BIND, opacity: vis, background: "linear-gradient(90deg, rgba(0,0,0,0.35), transparent 70%)" }}>
        {Array.from({ length: rings }).map((_, i) => (
          <svg key={i} width={BIND} height={40} style={{ position: "absolute", top: i * 40, left: 0 }}>
            <ellipse cx={44} cy={20} rx={9} ry={12} fill="#d6d0c0" stroke="#3a3a32" strokeWidth={1.5} />
          </svg>
        ))}
      </div>
      <div style={{ position: "absolute", left: BIND + 26, top: 0, bottom: 0, width: 2, background: MARGIN_RULE, opacity: vis }} />
    </>
  );
};

const Tape: React.FC<{ x: number; y: number; rot: number; w?: number }> = ({ x, y, rot, w = 150 }) => (
  <div style={{
    position: "absolute", left: x, top: y, width: w, height: 42, transform: `rotate(${rot}deg)`,
    background: `repeating-linear-gradient(90deg, rgba(255,255,255,.25) 0 5px, transparent 5px 10px), rgba(250,255,105,.42)`,
    borderLeft: "1px dashed rgba(236,233,221,.18)", borderRight: "1px dashed rgba(236,233,221,.18)",
    boxShadow: "0 2px 4px rgba(0,0,0,.35)",
  }} />
);

// Titular vertical: centrado, dentro de la zona segura
const Headline: React.FC<{ inS: number; outS: number; top?: number; children: React.ReactNode }> =
  ({ inS, outS, top = SAFE_TOP + 40, children }) => {
    const a = useWin(inS, outS);
    if (a <= 0.001) return null;
    return (
      <div style={{ position: "absolute", left: BIND + 30, right: 40, top, opacity: a, transform: `translateY(${(1 - a) * 24}px)`, textAlign: "left" }}>
        <div style={{ fontFamily: F_DISPLAY, fontWeight: 800, fontSize: 78, lineHeight: 0.9, letterSpacing: "-0.04em", color: INK_HI }}>{children}</div>
      </div>
    );
  };
const Hand: React.FC<{ children: React.ReactNode }> = ({ children }) => (
  <span style={{ fontFamily: F_HAND, color: LIME, fontSize: "1.16em", lineHeight: 0.9 }}>{children}</span>
);
const Ital: React.FC<{ children: React.ReactNode }> = ({ children }) => (
  <span style={{ fontFamily: F_SERIF, fontStyle: "italic", fontWeight: 400, letterSpacing: "-0.01em" }}>{children}</span>
);

const Stamp: React.FC<{ label: string; inS: number; outS: number; x: number; y: number; variant?: "lime" | "ghost"; size?: number }> =
  ({ label, inS, outS, x, y, variant = "lime", size = 34 }) => {
    const frame = useCurrentFrame();
    const a = useWin(inS, outS);
    const pop = spring({ frame: frame - inS * FPS, fps: FPS, config: { damping: 11 } });
    if (a <= 0.001) return null;
    const lime = variant === "lime";
    return (
      <div style={{ position: "absolute", left: x, top: y, opacity: a, transform: `rotate(-0.8deg) scale(${0.8 + pop * 0.2})`, transformOrigin: "left center" }}>
        <div style={{
          fontFamily: F_BODY, fontWeight: 700, fontSize: size, letterSpacing: "-0.01em", padding: "13px 24px", borderRadius: 4,
          border: `2px solid ${lime ? PAPER : LIME}`, background: lime ? LIME : "transparent", color: lime ? PAPER : LIME, boxShadow: SHADOW_STAMP,
        }}>{label}</div>
      </div>
    );
  };

const Scrawl: React.FC<{ text: string; inS: number; outS: number; x: number; y: number; rot?: number; size?: number; arrow?: boolean }> =
  ({ text, inS, outS, x, y, rot = -3, size = 56, arrow }) => {
    const a = useWin(inS, outS);
    if (a <= 0.001) return null;
    return (
      <div style={{ position: "absolute", left: x, top: y, opacity: a, transform: `rotate(${rot}deg)` }}>
        <span style={{ fontFamily: F_HAND, fontSize: size, color: LIME, textShadow: "0 2px 10px rgba(0,0,0,0.6)" }}>{arrow ? "↘ " : ""}{text}</span>
      </div>
    );
  };

// b-roll full-screen con tachón/subrayado (label reducido para 1080)
const Insert: React.FC<{ item: { t: number; dur: number; src: string; label: string; kind?: "strike" | "lime" } }> = ({ item }) => {
  const frame = useCurrentFrame();
  const d = frame / FPS;
  const lime = item.kind === "lime";
  const zoom = interpolate(d, [0, item.dur], [1.14, 1.03], { extrapolateRight: "clamp" });
  const fade = interpolate(d, [item.dur - 0.12, item.dur], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const strike = interpolate(d, [0.08, 0.24], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const pop = interpolate(d, [0.02, 0.16], [0.72, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <AbsoluteFill style={{ opacity: fade, overflow: "hidden" }}>
      <OffthreadVideo src={BROLL(item.src)} muted style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${zoom})`, filter: lime ? "saturate(0.9) brightness(0.9)" : "saturate(0.55) brightness(0.8) sepia(0.12)" }} />
      <AbsoluteFill style={{ background: `radial-gradient(120% 90% at 50% 40%, transparent 30%, rgba(22,21,15,0.72) 100%)` }} />
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center" }}>
        <div style={{ position: "relative", transform: `rotate(-1.4deg) scale(${pop})` }}>
          <div style={{ fontFamily: F_DISPLAY, fontWeight: 800, fontSize: 132, letterSpacing: "-0.05em", color: lime ? LIME : INK_HI, textShadow: lime ? `0 0 40px rgba(251,255,70,0.45), 0 14px 50px rgba(0,0,0,0.95)` : "0 14px 50px rgba(0,0,0,0.95)" }}>{item.label}</div>
          {!lime && (
            <svg viewBox="0 0 100 12" preserveAspectRatio="none" style={{ position: "absolute", left: -22, right: -22, top: "44%", height: 46, width: "calc(100% + 44px)", transform: `scaleX(${strike})`, transformOrigin: "left center", overflow: "visible" }}>
              <path d="M0,7 C18,3.4 34,9.6 52,5.6 C70,2.2 86,8.6 100,4.6" fill="none" stroke={RED} strokeWidth={4.6} strokeLinecap="round" opacity={0.95} />
              <path d="M0,9.4 C20,6.4 36,11.4 54,8 C72,5 88,10.6 100,7.2" fill="none" stroke={RED} strokeWidth={2.4} strokeLinecap="round" opacity={0.6} />
            </svg>
          )}
          {lime && (<div style={{ position: "absolute", left: 6, right: 6, bottom: 12, height: 14, background: LIME, borderRadius: 7, transform: `scaleX(${strike})`, transformOrigin: "left center", boxShadow: GLOW }} />)}
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

const Panel: React.FC<{ item: { t: number; dur: number; src: string; label: string; ratio?: number }; cx: number; cy: number; w: number }> = ({ item, cx, cy, w }) => {
  const a = useWin(0, item.dur);
  const h = w * (item.ratio ?? 0.62);
  return (
    <div style={{ position: "absolute", left: cx - w / 2, top: cy - h / 2, opacity: a, transform: `rotate(1.2deg) scale(${0.88 + a * 0.12})` }}>
      <div style={{ width: w, height: h, background: CARD, padding: 12, boxShadow: SHADOW_PASTE, border: `1px solid ${INK_15}` }}>
        <div style={{ width: "100%", height: "100%", overflow: "hidden" }}>
          <OffthreadVideo src={BROLL(item.src)} muted style={{ width: "100%", height: "100%", objectFit: "cover", filter: "saturate(0.8)" }} />
        </div>
      </div>
      <Tape x={w * 0.14} y={-16} rot={-6} w={130} />
      <div style={{ marginTop: 8, textAlign: "center", fontFamily: F_HAND, fontSize: 46, color: LIME }}>{item.label}</div>
    </div>
  );
};

const Screenshot: React.FC<{ src: string; inS: number; outS: number; cx: number; cy: number; w: number; ratio?: number; label?: string; scroll?: number; zoom?: number }> =
  ({ src, inS, outS, cx, cy, w, ratio = 0.62, label, scroll = 0.18, zoom = 126 }) => {
    const frame = useCurrentFrame();
    const a = useWin(inS, outS);
    const pop = spring({ frame: frame - inS * FPS, fps: FPS, config: { damping: 13 } });
    if (a <= 0.001) return null;
    const h = w * ratio;
    const prog = interpolate(frame - inS * FPS, [0, (outS - inS) * FPS], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
    const shiftPct = -prog * scroll * 100;
    return (
      <div style={{ position: "absolute", left: cx - w / 2, top: cy - h / 2, opacity: a, transform: `rotate(-1deg) scale(${0.9 + pop * 0.1})` }}>
        <div style={{ width: w, height: h, background: CARD, padding: 10, boxShadow: SHADOW_PASTE, border: `1px solid ${INK_15}` }}>
          <div style={{ width: "100%", height: "100%", overflow: "hidden", position: "relative", background: "#f4f1e8" }}>
            <Img src={src} style={{ position: "absolute", top: `${shiftPct}%`, left: 0, width: `${zoom}%`, height: "auto", display: "block" }} />
          </div>
        </div>
        <Tape x={w * 0.16} y={-15} rot={-6} w={130} />
        {label && <div style={{ marginTop: 12, textAlign: "center", fontFamily: F_HAND, fontSize: 44, color: LIME }}>{label}</div>}
      </div>
    );
  };

const ToolRow: React.FC<{ logo: string; name: string; n: string; inS: number; outS: number; x: number; y: number }> =
  ({ logo, name, n, inS, outS, x, y }) => {
    const frame = useCurrentFrame();
    const a = useWin(inS, outS);
    const pop = spring({ frame: frame - inS * FPS, fps: FPS, config: { damping: 12 } });
    if (a <= 0.001) return null;
    return (
      <div style={{ position: "absolute", left: x, top: y, opacity: a, transform: `rotate(-0.6deg) translateY(${(1 - pop) * 34}px)` }}>
        <div style={{ display: "flex", alignItems: "center", gap: 20, background: CARD2, border: `2px solid ${LIME}`, borderRadius: 4, padding: "16px 24px", width: 800, boxShadow: SHADOW_STAMP }}>
          <span style={{ fontFamily: F_MONO, fontSize: 22, letterSpacing: "0.12em", color: PAPER, background: LIME, padding: "6px 12px", borderRadius: 3 }}>{n}</span>
          <Img src={logo} style={{ width: 70, height: 70, objectFit: "contain", flexShrink: 0 }} />
          <span style={{ fontFamily: F_DISPLAY, fontWeight: 800, fontSize: 52, letterSpacing: "-0.03em", color: INK_HI }}>{name}</span>
        </div>
      </div>
    );
  };

const Punch: React.FC<{ inS: number; outS: number; text: React.ReactNode; sub?: string }> = ({ inS, outS, text, sub }) => {
  const frame = useCurrentFrame();
  const a = useWin(inS, outS);
  const pop = spring({ frame: frame - inS * FPS, fps: FPS, config: { damping: 11 } });
  if (a <= 0.001) return null;
  return (
    <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", opacity: a }}>
      <div style={{ textAlign: "center", padding: "0 60px", transform: `rotate(-1deg) scale(${0.74 + pop * 0.26})` }}>
        <div style={{ fontFamily: F_DISPLAY, fontWeight: 800, fontSize: 118, lineHeight: 0.88, letterSpacing: "-0.045em", color: INK_HI, textShadow: "0 12px 44px rgba(0,0,0,0.9)" }}>{text}</div>
        {sub && <div style={{ fontFamily: F_HAND, fontSize: 70, color: LIME, marginTop: 14, textShadow: `0 0 22px rgba(251,255,70,0.35)` }}>{sub}</div>}
      </div>
    </AbsoluteFill>
  );
};

// ===== Endcard CTA del reel: keyword gigante "comenta PIEL 👇" (zona segura) =====
const KeywordCTA: React.FC<{ inS: number; outS: number; keyword: string }> = ({ inS, outS, keyword }) => {
  const frame = useCurrentFrame();
  const a = useWin(inS, outS);
  const pop = spring({ frame: frame - inS * FPS, fps: FPS, config: { damping: 11 } });
  if (a <= 0.001) return null;
  return (
    <div style={{ position: "absolute", left: 60, right: 60, top: H / 2 - 260, opacity: a, textAlign: "center" }}>
      <div style={{ fontFamily: F_BODY, fontWeight: 700, fontSize: 56, color: INK, marginBottom: 18 }}>comenta</div>
      <div style={{ display: "inline-block", transform: `rotate(-1.2deg) scale(${0.82 + pop * 0.18})`, fontFamily: F_DISPLAY, fontWeight: 800, fontSize: 160, letterSpacing: "-0.04em", color: PAPER, background: LIME, padding: "18px 40px", borderRadius: 6, boxShadow: SHADOW_STAMP }}>{keyword}</div>
      <div style={{ fontFamily: F_HAND, fontSize: 84, color: LIME, marginTop: 26, textShadow: GLOW }}>y te mando la guía ↓</div>
    </div>
  );
};

// ===== Karaoke: más grande, en zona segura baja, máx ~4 palabras/línea =====
type Word = { t: number; e: number; w: string };
const LINES: { t: number; e: number; ws: Word[] }[] = (() => {
  const out: { t: number; e: number; ws: Word[] }[] = [];
  let cur: Word[] = [];
  for (const w of captions.words as Word[]) {
    cur.push(w);
    const span = cur[cur.length - 1].e - cur[0].t;
    if (cur.length >= 4 || span > 1.8 || (/[.,!?:;]$/.test(w.w) && cur.length >= 3)) {
      out.push({ t: cur[0].t, e: cur[cur.length - 1].e, ws: cur }); cur = [];
    }
  }
  if (cur.length) out.push({ t: cur[0].t, e: cur[cur.length - 1].e, ws: cur });
  return out;
})();

const Karaoke: React.FC = () => {
  const frame = useCurrentFrame();
  const t = frame / FPS;
  const line = LINES.find((l) => t >= l.t - 0.15 && t <= l.e + 0.35);
  if (!line) return null;
  const a = interpolate(t, [line.t - 0.15, line.t + 0.06, line.e + 0.18, line.e + 0.35], [0, 1, 1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <div style={{ position: "absolute", left: 40, right: 40, bottom: SAFE_BOT + 40, textAlign: "center", opacity: a, pointerEvents: "none" }}>
      <div style={{ display: "inline-block", maxWidth: 940, background: "rgba(22,21,15,0.80)", border: `1px solid ${INK_15}`, borderRadius: 8, padding: "16px 28px", transform: "rotate(-0.4deg)", boxShadow: SHADOW_PASTE }}>
        {line.ws.map((w, i) => {
          const on = t >= w.t - 0.02;
          return (
            <span key={i} style={{
              fontFamily: F_BODY, fontWeight: 700, fontSize: 60, letterSpacing: "-0.01em", marginRight: 12,
              color: on ? PAPER : INK_80,
              background: on ? `linear-gradient(transparent 8%, ${LIME} 8% 96%, transparent 96%)` : "none",
              padding: on ? "0 .06em" : 0, borderRadius: 2,
            }}>{w.w}</span>
          );
        })}
      </div>
    </div>
  );
};

// ============================ COMPOSICIÓN ============================
export const BitacoraVertical: React.FC = () => {
  const frame = useCurrentFrame();
  const t = frame / FPS;

  let prev = BEATS_CAM[0], cur = BEATS_CAM[0];
  for (let i = 0; i < BEATS_CAM.length; i++) {
    if (BEATS_CAM[i].t <= t) { cur = BEATS_CAM[i]; prev = BEATS_CAM[Math.max(0, i - 1)]; }
  }
  const p = spring({ frame: frame - cur.t * FPS, fps: FPS, config: { damping: 18, mass: 0.5 } });
  const rect = lerpRect(prev.rect, cur.rect, p);
  const rot = lerp(prev.rot ?? 0, cur.rot ?? 0, p);
  const isFull = cur.rect.w === W && cur.rect.h === H;
  const paperVis = interpolate(rect.w, [CAM_TOP.w, W], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });

  const coldZoom = interpolate(t, [0, COLD_END], [1, 1.03], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const punchZoom = isFull && cur.punch
    ? interpolate(frame - cur.t * FPS, [0, 70], [1, 1.08], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.quad) })
    : 1;
  const zoom = t < COLD_END ? coldZoom : punchZoom;

  const allHits = [...IMPACTS, ...INSERTS.map((i) => i.t)];
  let sx = 0, sy = 0, flash = 0;
  for (const it of allHits) {
    const d = frame - it * FPS;
    if (d >= 0 && d < 16) {
      const k = 1 - d / 16;
      sx += Math.sin(d * 3.2) * 16 * k;
      sy += Math.cos(d * 2.8) * 12 * k;
      flash = Math.max(flash, interpolate(d, [0, 5], [0.7, 0], { extrapolateRight: "clamp" }));
    }
  }

  return (
    <AbsoluteFill style={{ backgroundColor: PAPER }}>
      <style>{FONT_CSS}</style>
      <PaperBg vis={paperVis} />
      <Binding vis={paperVis} />

      {/* cámara como polaroid pegada (o full en punches) */}
      <div style={{
        position: "absolute", left: rect.x + sx, top: rect.y + sy, width: rect.w, height: rect.h,
        transform: `rotate(${rot}deg)`, background: isFull ? "transparent" : CARD,
        padding: isFull ? 0 : 12, boxShadow: isFull ? "none" : SHADOW_PASTE, border: isFull ? "none" : `1px solid ${INK_15}`,
      }}>
        <div style={{ width: "100%", height: "100%", overflow: "hidden", borderRadius: rect.r }}>
          <OffthreadVideo src={staticFile(CLIP)} style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: "50% 30%", transform: `scale(${zoom})` }} />
        </div>
        {!isFull && <><Tape x={rect.w * 0.12} y={-18} rot={-6} /><Tape x={rect.w * 0.58} y={rect.h - 10} rot={4} /></>}
      </div>

      {/* ===== EDITA: overlays por beat (Headline / Punch / Stamp / Scrawl / Panel / Screenshot / ToolRow) =====
          Ejemplos (borra/ajusta con tu guión de reel): */}
      {INSERTS.map((it, i) => (
        <Sequence key={`ins${i}`} from={f(it.t)} durationInFrames={f(it.dur)} layout="none"><Insert item={it} /></Sequence>
      ))}
      {PANELS.map((it, i) => (
        <Sequence key={`pan${i}`} from={f(it.t)} durationInFrames={f(it.dur + 0.3)} layout="none"><Panel item={it} cx={it.cx} cy={it.cy} w={it.w} /></Sequence>
      ))}

      {/* CTA final del reel (últimos ~6s) — EDITA los tiempos */}
      <KeywordCTA inS={DUR - 6} outS={DUR} keyword={KEYWORD} />

      <AbsoluteFill style={{ background: LIME, opacity: flash * 0.5, pointerEvents: "none", mixBlendMode: "screen" }} />

      <Karaoke />

      {/* ===== AUDIO (misma lógica que la horizontal) ===== */}
      <Audio src={staticFile("assets/audio/musica.mp3")} volume={(fr) =>
        interpolate(fr, [0, f(1.2), f(COLD_END), f(COLD_END + 0.6), f(DUR - 1.5), f(DUR)], [0, 0.085, 0.085, 0.045, 0.045, 0], { extrapolateRight: "clamp" })
      } />
      {BEATS_CAM.slice(1).map((b, i) => (
        <Sequence key={`w${i}`} from={f(b.t)} durationInFrames={f(0.4)}><Audio src={SFX("whoosh")} volume={0.42} /></Sequence>
      ))}
      {allHits.map((s, i) => (
        <Sequence key={`im${i}`} from={f(s)} durationInFrames={f(0.45)}><Audio src={SFX("impact")} volume={0.5} /></Sequence>
      ))}
    </AbsoluteFill>
  );
};
