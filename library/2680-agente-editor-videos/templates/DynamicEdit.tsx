/**
 * PLANTILLA — Edición dinámica (copiar a remotion-motions/src/<Slug>.tsx y adaptar).
 *
 * CÓMO USARLA:
 *  1) ORIENTATION = "h" (16:9) o "v" (9:16). Los rects de cámara ya están para ambos.
 *  2) CLIP = nombre del clip extraído en public/ (mismo fps que la fuente).
 *  3) Rellena BEATS_CAM (cuándo salta la cámara) y los bloques de overlay (texto, íconos, capturas).
 *  4) Íconos en assets/iconos/<slug>.png · capturas en assets/capturas/ · logos en assets/logos/.
 *  5) Registra en Root.tsx con fps = el de la fuente y durationInFrames = round(dur*fps).
 *  REGLA: nunca llames useWin/useCurrentFrame dentro de condicionales del JSX → hoistéalos arriba.
 */
import {
  AbsoluteFill, OffthreadVideo, Audio, Img, staticFile,
  useCurrentFrame, useVideoConfig, interpolate, spring, Sequence, Easing,
} from "remotion";

// ===== EDITA: orientación, fps y clip =====
const ORIENTATION: "h" | "v" = "h";
const FPS = 60;                       // = fps de la fuente
const CLIP = "miclip_seg.mp4";        // public/miclip_seg.mp4

// ===== Branding =====
const YELLOW = "#FFC107", ORANGE = "#FF6A00", GREEN = "#34D399", PURPLE = "#A78BFA", RED = "#F87171", BLACK = "#0a0a0a";
const FONT = '"Helvetica Neue", Helvetica, Arial, "SF Pro Display", system-ui, sans-serif';
const f = (s: number) => Math.round(s * FPS);
const ICON = (n: string) => staticFile(`assets/iconos/${n}.png`);
const CAP = (n: string) => staticFile(`assets/capturas/${n}`);
const LOGO = (n: string) => staticFile(`assets/logos/${n}`);

// ===== Lienzo + rects de cámara por orientación =====
const W = ORIENTATION === "h" ? 1920 : 1080;
const H = ORIENTATION === "h" ? 1080 : 1920;
type Rect = { x: number; y: number; w: number; h: number; r: number };
const FULL: Rect = { x: 0, y: 0, w: W, h: H, r: 0 };
// horizontal: cuadro a un lado · vertical: cuadro arriba
const BOX_A: Rect = ORIENTATION === "h" ? { x: 1070, y: 150, w: 760, h: 800, r: 36 } : { x: 90, y: 90, w: 900, h: 1040, r: 40 };
const BOX_B: Rect = ORIENTATION === "h" ? { x: 90, y: 150, w: 760, h: 800, r: 36 } : { x: 90, y: 90, w: 900, h: 1040, r: 40 };
// Centro del área libre (donde van texto/íconos) según el rect activo
const freeCenter = (r: Rect): { cx: number; cy: number } =>
  ORIENTATION === "h"
    ? { cx: r.x > W / 2 ? r.x / 2 : (r.x + r.w + W) / 2, cy: 540 }     // lado opuesto
    : { cx: W / 2, cy: (r.y + r.h + H) / 2 };                          // banda inferior

// ===== EDITA: keyframes de cámara (t en s, rect) — BOXED desde t=0 =====
const BEATS_CAM: { t: number; rect: Rect; punch?: boolean }[] = [
  { t: 0.0, rect: BOX_A },
  { t: 5.0, rect: BOX_B },
  { t: 12.0, rect: FULL, punch: true },
  { t: 13.5, rect: BOX_A },
  { t: 20.0, rect: FULL, punch: true },
  { t: 22.0, rect: BOX_B },
  { t: 30.0, rect: BOX_A },
];

// ---------- helpers ----------
const lerp = (a: number, b: number, p: number) => a + (b - a) * p;
const lerpRect = (a: Rect, b: Rect, p: number): Rect => ({ x: lerp(a.x, b.x, p), y: lerp(a.y, b.y, p), w: lerp(a.w, b.w, p), h: lerp(a.h, b.h, p), r: lerp(a.r, b.r, p) });
const useWin = (inS: number, outS: number) => {
  const frame = useCurrentFrame();
  const inn = spring({ frame: frame - inS * FPS, fps: FPS, config: { damping: 15, mass: 0.6 } });
  const out = interpolate(frame, [outS * FPS - 8, outS * FPS], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return Math.min(inn, out);
};

const Bg: React.FC<{ vis: number }> = ({ vis }) => {
  const shift = (useCurrentFrame() * 0.6) % 80;
  return (
    <AbsoluteFill style={{ opacity: vis, background: "radial-gradient(circle at 30% 20%, #161a26, #0a0a0a 70%)" }}>
      <AbsoluteFill style={{ backgroundImage: `linear-gradient(${ORANGE}10 1px, transparent 1px), linear-gradient(90deg, ${ORANGE}10 1px, transparent 1px)`, backgroundSize: "80px 80px", backgroundPosition: `${shift}px ${shift}px`, opacity: 0.5 }} />
      <div style={{ position: "absolute", top: "10%", left: "8%", width: 700, height: 700, borderRadius: "50%", background: `radial-gradient(circle, ${ORANGE}22, transparent 60%)`, filter: "blur(40px)" }} />
    </AbsoluteFill>
  );
};

// Texto en el área libre. side se ignora en vertical (siempre abajo, centrado).
const FreeText: React.FC<{ inS: number; outS: number; side: "a" | "b"; color: string; kicker?: string; children: React.ReactNode }> = ({ inS, outS, side, color, kicker, children }) => {
  const a = useWin(inS, outS);
  if (a <= 0.001) return null;
  const horiz = ORIENTATION === "h";
  const pos: React.CSSProperties = horiz
    ? { top: 210, [side === "a" ? "left" : "right"]: 90, width: 900, textAlign: "left" }
    : { bottom: 120, left: 70, right: 70, textAlign: "center" };
  return (
    <div style={{ position: "absolute", opacity: a, transform: `translateY(${(1 - a) * 30}px)`, ...pos }}>
      {kicker && <div style={{ display: "inline-block", background: color, color: BLACK, fontFamily: FONT, fontWeight: 900, fontSize: 34, padding: "10px 22px", borderRadius: 12, marginBottom: 22 }}>{kicker}</div>}
      <div style={{ fontFamily: FONT, fontWeight: 900, fontSize: horiz ? 90 : 76, color: "#fff", lineHeight: 1.04, letterSpacing: -2 }}>{children}</div>
    </div>
  );
};

const FloatIcon: React.FC<{ src: string; inS: number; outS: number; cx: number; cy: number; size: number }> = ({ src, inS, outS, cx, cy, size }) => {
  const a = useWin(inS, outS); const frame = useCurrentFrame();
  if (a <= 0.001) return null;
  const fy = Math.sin(frame / 18) * 12, rot = Math.sin(frame / 45) * 4;
  return <Img src={src} style={{ position: "absolute", left: cx - size / 2, top: cy - size / 2 + fy, width: size, height: size, opacity: a, transform: `scale(${0.5 + a * 0.5}) rotate(${rot}deg)`, filter: "drop-shadow(0 24px 50px rgba(0,0,0,0.55))" }} />;
};

const Punch: React.FC<{ inS: number; outS: number; text: string; sub?: string }> = ({ inS, outS, text, sub }) => {
  const a = useWin(inS, outS); const frame = useCurrentFrame();
  const pop = spring({ frame: frame - inS * FPS, fps: FPS, config: { damping: 11 } });
  if (a <= 0.001) return null;
  return (
    <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", opacity: a }}>
      <div style={{ textAlign: "center", transform: `scale(${0.7 + pop * 0.3})` }}>
        <div style={{ fontFamily: FONT, fontWeight: 900, fontSize: ORIENTATION === "h" ? 150 : 120, color: "#fff", letterSpacing: -4, textShadow: "0 10px 40px rgba(0,0,0,0.7)" }}>{text}</div>
        {sub && <div style={{ fontFamily: FONT, fontWeight: 900, fontSize: ORIENTATION === "h" ? 90 : 72, color: YELLOW, marginTop: 6 }}>{sub}</div>}
      </div>
    </AbsoluteFill>
  );
};

// Muro de capturas reales (fan) + lupa escaneando. Pásale los nombres en assets/capturas.
const AdsWall: React.FC<{ inS: number; outS: number; cx: number; cy: number; ads: string[] }> = ({ inS, outS, cx, cy, ads }) => {
  const a = useWin(inS, outS); const frame = useCurrentFrame();
  if (a <= 0.001) return null;
  const rots = [-10, 0, 10], offs = [-300, 0, 300];
  const scan = interpolate((frame - inS * FPS) % (FPS * 2.5), [0, FPS * 2.5], [-340, 340]);
  return (
    <div style={{ position: "absolute", left: cx, top: cy, opacity: a }}>
      {ads.slice(0, 3).map((src, i) => {
        const ia = Math.min(1, spring({ frame: frame - (inS + 0.4 + i * 0.35) * FPS, fps: FPS, config: { damping: 12 } }));
        return <Img key={i} src={CAP(src)} style={{ position: "absolute", left: offs[i] - 150, top: -240, width: 300, height: 380, objectFit: "cover", borderRadius: 18, border: "3px solid rgba(255,255,255,0.15)", boxShadow: "0 24px 50px rgba(0,0,0,0.6)", opacity: ia, transform: `translateY(${(1 - ia) * 40}px) rotate(${rots[i] * ia}deg) scale(${0.7 + ia * 0.3})` }} />;
      })}
      <Img src={ICON("spy_magnifier")} style={{ position: "absolute", left: scan - 90, top: -40, width: 200, height: 200, opacity: interpolate(frame - (inS + 1.2) * FPS, [0, 18], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }) }} />
    </div>
  );
};

// ============================ COMPOSICIÓN ============================
export const DynamicEdit: React.FC = () => {
  const frame = useCurrentFrame(); const t = frame / FPS;

  // cámara (spring snap entre keyframes)
  let prev = BEATS_CAM[0], cur = BEATS_CAM[0];
  for (let i = 0; i < BEATS_CAM.length; i++) { if (BEATS_CAM[i].t <= t) { cur = BEATS_CAM[i]; prev = BEATS_CAM[Math.max(0, i - 1)]; } }
  const p = spring({ frame: frame - cur.t * FPS, fps: FPS, config: { damping: 18, mass: 0.5 } });
  const rect = lerpRect(prev.rect, cur.rect, p);
  const isFull = cur.rect.w === W && cur.rect.h === H;
  const bgVis = interpolate(ORIENTATION === "h" ? rect.w : rect.h, ORIENTATION === "h" ? [760, W] : [1040, H], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const punchZoom = isFull && cur.punch ? interpolate(frame - cur.t * FPS, [0, 80], [1, 1.1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.quad) }) : 1;
  const free = freeCenter(cur.rect);

  // shake + flash en punches (EDITA los tiempos)
  const IMPACTS = [12.0, 20.0];
  let sx = 0, sy = 0, flash = 0;
  for (const it of IMPACTS) { const d = frame - it * FPS; if (d >= 0 && d < 18) { const k = 1 - d / 18; sx += Math.sin(d * 3.1) * 18 * k; sy += Math.cos(d * 2.7) * 14 * k; flash = Math.max(flash, interpolate(d, [0, 6], [0.85, 0], { extrapolateRight: "clamp" })); } }

  return (
    <AbsoluteFill style={{ backgroundColor: BLACK }}>
      <Bg vis={bgVis} />
      <div style={{ position: "absolute", left: rect.x + sx, top: rect.y + sy, width: rect.w, height: rect.h, borderRadius: rect.r, overflow: "hidden", boxShadow: isFull ? "none" : `0 30px 80px rgba(0,0,0,0.6), 0 0 0 4px ${ORANGE}55` }}>
        <OffthreadVideo src={staticFile(CLIP)} style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: "50% 36%", transform: `scale(${punchZoom})` }} />
      </div>
      <AbsoluteFill style={{ background: "#fff", opacity: flash, pointerEvents: "none" }} />

      {/* ====== EDITA: overlays por beat (texto, íconos, capturas, punches) ====== */}
      {/* Ejemplo horizontal — reemplaza por tus beats reales: */}
      <FreeText inS={0.2} outS={5.0} side="b" color={ORANGE} kicker="📣 KICKER">Tu <span style={{ color: YELLOW }}>titular</span> aquí</FreeText>
      <FreeText inS={5.4} outS={11.9} side="a" color={YELLOW} kicker="👁️ KICKER">Otro <span style={{ color: ORANGE }}>titular</span></FreeText>
      <AdsWall inS={5.6} outS={11.9} cx={free.cx} cy={ORIENTATION === "h" ? 760 : free.cy} ads={["cap1.png", "cap2.png", "cap3.png"]} />
      <Punch inS={12.0} outS={13.4} text="PUNCH" sub="SUB 👇" />
      <FloatIcon src={ICON("crystal_ball")} inS={14.0} outS={20.0} cx={free.cx} cy={ORIENTATION === "h" ? 650 : free.cy + 120} size={300} />
      <Punch inS={20.0} outS={21.8} text="GOLPE" sub="🔥" />
      <FloatIcon src={ICON("ai_scan")} inS={22.2} outS={30.0} cx={free.cx} cy={ORIENTATION === "h" ? 560 : free.cy + 120} size={280} />

      {/* ====== EDITA: SFX (whoosh en cada reframe, impact en punches, pop en apariciones) ====== */}
      {BEATS_CAM.slice(1).map((b, i) => (<Sequence key={`w${i}`} from={f(b.t)} durationInFrames={f(0.4)}><Audio src={staticFile("assets/sfx/whoosh.wav")} volume={0.5} /></Sequence>))}
      <Sequence from={f(11.4)} durationInFrames={f(0.7)}><Audio src={staticFile("assets/sfx/riser.wav")} volume={0.35} /></Sequence>
      {IMPACTS.map((s, i) => (<Sequence key={`im${i}`} from={f(s)} durationInFrames={f(0.45)}><Audio src={staticFile("assets/sfx/impact.wav")} volume={0.55} /></Sequence>))}
    </AbsoluteFill>
  );
};
