/**
 * PLANTILLA — Estilo BITÁCORA (copiar a remotion-motions/src/<Slug>.tsx y adaptar).
 * Branding: landing_comunidad de Dante, modo noche. Ver references/estilo-bitacora.md.
 *
 * CÓMO USARLA
 *  1) Copia las fuentes: cp <SKILL>/fonts/*.woff2 <RMT>/public/fonts/
 *  2) CLIP = el video ya fluido en public/. FPS = el de la fuente. DUR = su duración.
 *  3) Transcribe word-level → src/captions_<slug>.json  {fps, words:[{t,e,w}]}
 *  4) Rellena BEATS_CAM / INSERTS / PANELS y los bloques marcados "EDITA".
 *  5) Regístrala en Root.tsx con durationInFrames = round(DUR * FPS).
 *  6) AUDITA: python3 <SKILL>/scripts/auditar_huecos.py <RMT>/src/<Slug>.tsx  → 0 huecos.
 *
 * REGLAS DURAS (son bugs/reclamos reales, ver la referencia)
 *  · 0 ESPACIOS VACÍOS: ningún tramo con solo la cámara, salvo el cold open.
 *  · Todo b-roll dentro de <Sequence from={} durationInFrames={}> o sale negro/congelado.
 *  · Fuentes por @font-face, NUNCA delayRender (aborta el render entero).
 *  · Música 0.085 sin voz → 0.045 hablando. Nada de partículas girando al fondo.
 *  · Cold open (si hay) limpio: ~9s sin un solo texto encima.
 *  · Capturas: zoom 120-130%, alineadas a la izquierda, scroll 0.15-0.20.
 *  · Panel con clip vertical → ratio: 1.35.
 *  · Nunca uses useCurrentFrame/useWin dentro de condicionales del JSX.
 *  · Overlay inline sin inS/outS → decláralo con {/* @audit inicio-fin Nombre /}.
 *
 * COMPONENTES: PaperBg · Binding · Tape · Headline(+Hand/Ital) · Stamp · Scrawl ·
 *   Insert(kind:"strike"|"lime") · Panel(ratio) · Polaroid · Screenshot · ToolRow ·
 *   Punch · Karaoke(highlight de marcador lima)
 */
import {
  AbsoluteFill, OffthreadVideo, Audio, Img, staticFile,
  useCurrentFrame, interpolate, spring, Sequence, Easing,
} from "remotion";
import captions from "./captions_mivideo.json";   // EDITA

// ===== Fuentes reales de la landing (woff2 locales, servidos desde public/fonts) =====
// Se declaran por CSS @font-face: nada de delayRender (los timers están
// controlados durante el render y un handle sin limpiar aborta todo).
const FONTS: [string, string, string][] = [
  ["Bricolage800", "bricolage-800.woff2", "800"],
  ["Hanken500", "hanken-500.woff2", "500"],
  ["Hanken700", "hanken-700.woff2", "700"],
  ["Spline600", "spline-600.woff2", "600"],
  ["Caveat700", "caveat-700.woff2", "700"],
];
const FONT_CSS = FONTS.map(([family, file, weight]) => `
@font-face {
  font-family: '${family}';
  src: url('${staticFile(`fonts/${file}`)}') format('woff2');
  font-weight: ${weight};
  font-style: normal;
  font-display: block;
}`).join("\n");

const FPS = 30;
const CLIP = "mi_video.mp4";        // EDITA
const COLD_END = 9.5;
const DUR = 62.6;

// ===== TOKENS .night (literal de globals.css) =====
const PAPER = "#16150f", PAPER2 = "#1c1b14", CARD = "#1f1e17", CARD2 = "#26251c";
const INK = "#ece9dd", INK_HI = "#ffffff";
const INK_80 = "rgba(236,233,221,0.80)", INK_60 = "rgba(236,233,221,0.56)", INK_15 = "rgba(236,233,221,0.14)";
const LIME = "#faff69", LIME_D = "#fbff46";
const RED = "#c0392b";
const SCRAWL_MUT = "#a0a0a0";
const GRID = "rgba(250,255,105,0.05)";
const MARGIN_RULE = "rgba(250,255,105,0.22)";
const SHADOW_PASTE = "0 1px 1px rgba(0,0,0,0.4), 0 10px 22px -8px rgba(0,0,0,0.85)";
const SHADOW_STAMP = "2px 3px 0 rgba(0,0,0,0.9)";
const GLOW = "0 0 18px 3px rgba(251,255,70,0.4)";
const BIND = 70;

// Roles tipográficos (--f-display / --f-body / --f-mono / --f-hand)
const F_DISPLAY = `Bricolage800, "Arial Black", sans-serif`;
const F_BODY = `Hanken700, system-ui, sans-serif`;
const F_MONO = `Spline600, ui-monospace, monospace`;
const F_HAND = `Caveat700, "Comic Sans MS", cursive`;
const F_SERIF = `Georgia, "Times New Roman", serif`;

const f = (s: number) => Math.round(s * FPS);
const ICON = (n: string) => staticFile(`assets/iconos/${n}.png`);
const LOGO = (n: string) => staticFile(`assets/logos/${n}.png`);
const IMG = (n: string) => staticFile(`assets/imagenes/${n}.png`);
const CAP = (n: string) => staticFile(`assets/capturas/${n}.png`);
const BROLL = (n: string) => staticFile(`assets/broll/${n}.mp4`);
const OVER = (n: string) => staticFile(`assets/overlays/${n}.mp4`);
const SFX = (n: string) => staticFile(`assets/sfx/${n}.wav`);

const W = 1920, H = 1080;
type Rect = { x: number; y: number; w: number; h: number; r: number };
const FULL: Rect = { x: 0, y: 0, w: W, h: H, r: 0 };
// "polaroids pegadas": respetan la espiral (left ≥ BIND+46)
const BOX_R: Rect = { x: 1020, y: 130, w: 810, h: 800, r: 10 };
const BOX_L: Rect = { x: 150, y: 130, w: 810, h: 800, r: 10 };
const BOX_RS: Rect = { x: 1130, y: 200, w: 660, h: 650, r: 10 };
const BOX_LS: Rect = { x: 175, y: 200, w: 660, h: 650, r: 10 };

const BEATS_CAM: { t: number; rect: Rect; punch?: boolean; rot?: number }[] = [
  { t: 0.0, rect: FULL, rot: 0 },
  { t: 10.06, rect: BOX_R, rot: -1.1 },
  { t: 14.55, rect: BOX_L, rot: 1.0 },
  { t: 18.20, rect: BOX_LS, rot: -0.8 },
  { t: 21.43, rect: FULL, punch: true, rot: 0 },
  { t: 23.00, rect: BOX_R, rot: 1.2 },
  { t: 25.40, rect: BOX_RS, rot: -1.0 },
  { t: 28.20, rect: FULL, punch: true, rot: 0 },
  { t: 30.30, rect: BOX_L, rot: -1.1 },
  { t: 33.40, rect: BOX_LS, rot: 0.9 },
  { t: 34.61, rect: FULL, rot: 0 },
  { t: 38.80, rect: BOX_R, rot: 1.0 },
  { t: 42.50, rect: BOX_L, rot: -1.0 },
  { t: 45.40, rect: BOX_LS, rot: 1.1 },
  { t: 48.20, rect: BOX_L, rot: -0.9 },
  { t: 51.00, rect: FULL, rot: 0 },
  { t: 54.20, rect: BOX_RS, rot: 1.0 },
  { t: 58.40, rect: BOX_R, rot: -1.1 },
  { t: 62.20, rect: FULL, rot: 0 },
];
const IMPACTS = [10.06, 21.43, 28.20];
const INSERTS: { t: number; dur: number; src: string; label: string; kind?: "strike" | "lime" }[] = [
  { t: 12.08, dur: 0.66, src: "modelo", label: "MODELO" },
  { t: 12.99, dur: 0.66, src: "fotografo", label: "FOTÓGRAFO" },
  { t: 13.92, dur: 0.72, src: "estudio", label: "ESTUDIO" },
  { t: 44.90, dur: 0.95, src: "ugc_vlog", label: "UGC", kind: "lime" },   // el "sí": subrayado lima
];
// cx/cy según dónde está la cámara en ese momento (van al lado LIBRE)
const PANELS: { t: number; dur: number; src: string; label: string; cx: number; cy: number; w: number; ratio?: number }[] = [
  { t: 24.10, dur: 1.5, src: "ropa_percha", label: "marcas de ropa", cx: 620, cy: 700, w: 600 },
  { t: 26.30, dur: 1.6, src: "dinero", label: "pagan miles", cx: 620, cy: 700, w: 600 },
  // llena el hueco de 38.6-43.0: el anuncio REAL hablando (clip vertical 9:16)
  { t: 38.75, dur: 4.05, src: "anuncio_hablando", label: "voz en español, real", cx: 560, cy: 590, w: 330, ratio: 1.35 },
  { t: 48.20, dur: 2.2, src: "ugc_vlog", label: "ella y su celular", cx: 1420, cy: 720, w: 500 },
  { t: 52.60, dur: 2.6, src: "scroll_fotos", label: "así se ve en el feed", cx: 1400, cy: 620, w: 560 },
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

// ===== 5.1 Papel cuadriculado (modo noche: grid lima tenue) =====
const PaperBg: React.FC<{ vis: number }> = ({ vis }) => (
  <AbsoluteFill style={{
    opacity: vis,
    background: `
      linear-gradient(${GRID} 1px, transparent 1px) 0 0 / 100% 30px,
      linear-gradient(90deg, ${GRID} 1px, transparent 1px) 0 0 / 30px 100%,
      radial-gradient(120% 80% at 70% -10%, #1e1c14 0, ${PAPER} 46%, #100f0a 100%)`,
  }} />
);

// ===== 5.2 Espiral de cuaderno + línea de margen =====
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

// ===== 5.5 Cinta adhesiva (washi lima translúcida) =====
const Tape: React.FC<{ x: number; y: number; rot: number; w?: number }> = ({ x, y, rot, w = 150 }) => (
  <div style={{
    position: "absolute", left: x, top: y, width: w, height: 42,
    transform: `rotate(${rot}deg)`,
    background: `repeating-linear-gradient(90deg, rgba(255,255,255,.25) 0 5px, transparent 5px 10px), rgba(250,255,105,.42)`,
    borderLeft: "1px dashed rgba(236,233,221,.18)", borderRight: "1px dashed rgba(236,233,221,.18)",
    boxShadow: "0 2px 4px rgba(0,0,0,.35)",
  }} />
);


// ===== Titular: Bricolage 800 + una palabra manuscrita en Caveat lima =====
const Headline: React.FC<{ inS: number; outS: number; side: "l" | "r"; top?: number; children: React.ReactNode }> =
  ({ inS, outS, side, top = 200, children }) => {
    const a = useWin(inS, outS);
    if (a <= 0.001) return null;
    const pos = side === "l" ? { left: BIND + 46 } : { right: 90 };
    return (
      <div style={{ position: "absolute", ...pos, top, width: 820, opacity: a, transform: `translateY(${(1 - a) * 26}px)` }}>
        <div style={{ fontFamily: F_DISPLAY, fontWeight: 800, fontSize: 96, lineHeight: 0.86, letterSpacing: "-0.04em", color: INK_HI }}>
          {children}
        </div>
      </div>
    );
  };
// palabra manuscrita dentro del titular
const Hand: React.FC<{ children: React.ReactNode }> = ({ children }) => (
  <span style={{ fontFamily: F_HAND, color: LIME, fontSize: "1.16em", lineHeight: 0.9 }}>{children}</span>
);
const Ital: React.FC<{ children: React.ReactNode }> = ({ children }) => (
  <span style={{ fontFamily: F_SERIF, fontStyle: "italic", fontWeight: 400, letterSpacing: "-0.01em" }}>{children}</span>
);

// ===== 5.3 Botón "stamp" (chip firma: borde ink, fill lima, sombra dura, torcido) =====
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
          fontFamily: F_BODY, fontWeight: 700, fontSize: size, letterSpacing: "-0.01em",
          padding: "13px 24px", borderRadius: 4,
          border: `2px solid ${lime ? PAPER : LIME}`,
          background: lime ? LIME : "transparent",
          color: lime ? PAPER : LIME,
          boxShadow: SHADOW_STAMP,
        }}>{label}</div>
      </div>
    );
  };

// ===== Anotación manuscrita (Caveat lima) con flecha =====
const Scrawl: React.FC<{ text: string; inS: number; outS: number; x: number; y: number; rot?: number; size?: number; arrow?: boolean }> =
  ({ text, inS, outS, x, y, rot = -3, size = 56, arrow }) => {
    const a = useWin(inS, outS);
    if (a <= 0.001) return null;
    return (
      <div style={{ position: "absolute", left: x, top: y, opacity: a, transform: `rotate(${rot}deg)` }}>
        <span style={{ fontFamily: F_HAND, fontSize: size, color: LIME, textShadow: "0 2px 10px rgba(0,0,0,0.6)" }}>
          {arrow ? "↘ " : ""}{text}
        </span>
      </div>
    );
  };

// ===== Inserto de b-roll con TACHÓN manuscrito (componente firma) =====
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
          <div style={{
            fontFamily: F_DISPLAY, fontWeight: 800, fontSize: 172, letterSpacing: "-0.05em",
            color: lime ? LIME : INK_HI,
            textShadow: lime ? `0 0 40px rgba(251,255,70,0.45), 0 14px 50px rgba(0,0,0,0.95)` : "0 14px 50px rgba(0,0,0,0.95)",
          }}>{item.label}</div>
          {/* tachón manuscrito: trazo grueso + repaso fino, como a mano (solo en los "no") */}
          {!lime && (
            <svg viewBox="0 0 100 12" preserveAspectRatio="none" style={{ position: "absolute", left: -22, right: -22, top: "44%", height: 46, width: "calc(100% + 44px)", transform: `scaleX(${strike})`, transformOrigin: "left center", overflow: "visible" }}>
              <path d="M0,7 C18,3.4 34,9.6 52,5.6 C70,2.2 86,8.6 100,4.6" fill="none" stroke={RED} strokeWidth={4.6} strokeLinecap="round" opacity={0.95} />
              <path d="M0,9.4 C20,6.4 36,11.4 54,8 C72,5 88,10.6 100,7.2" fill="none" stroke={RED} strokeWidth={2.4} strokeLinecap="round" opacity={0.6} />
            </svg>
          )}
          {/* subrayado lima (marcador) en los "sí" */}
          {lime && (
            <div style={{ position: "absolute", left: 6, right: 6, bottom: 16, height: 14, background: LIME, borderRadius: 7, transform: `scaleX(${strike})`, transformOrigin: "left center", boxShadow: GLOW }} />
          )}
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// ===== Panel de b-roll "pegado" con cinta =====
// ratio = alto/ancho del marco (0.6 = horizontal · 1.35 = clip vertical 9:16)
const Panel: React.FC<{ item: { t: number; dur: number; src: string; label: string; ratio?: number }; cx: number; cy: number; w: number }> = ({ item, cx, cy, w }) => {
  const a = useWin(0, item.dur);
  const h = w * (item.ratio ?? 0.6);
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

// ===== Captura de la guía "pegada" + SCROLL vertical lento (no estática) =====
// zoom = % del ancho del marco que ocupa la imagen (>100 = ampliada, para que el texto SE LEA)
const Screenshot: React.FC<{ src: string; inS: number; outS: number; cx: number; cy: number; w: number; ratio?: number; label?: string; scroll?: number; zoom?: number }> =
  ({ src, inS, outS, cx, cy, w, ratio = 0.62, label, scroll = 0.5, zoom = 165 }) => {
    const frame = useCurrentFrame();
    const a = useWin(inS, outS);
    const pop = spring({ frame: frame - inS * FPS, fps: FPS, config: { damping: 13 } });
    if (a <= 0.001) return null;
    const h = w * ratio;
    // recorre la guía hacia abajo mientras está en pantalla
    const prog = interpolate(frame - inS * FPS, [0, (outS - inS) * FPS], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
    const shiftPct = -prog * scroll * 100;
    return (
      <div style={{ position: "absolute", left: cx - w / 2, top: cy - h / 2, opacity: a, transform: `rotate(-1deg) scale(${0.9 + pop * 0.1})` }}>
        <div style={{ width: w, height: h, background: CARD, padding: 10, boxShadow: SHADOW_PASTE, border: `1px solid ${INK_15}` }}>
          <div style={{ width: "100%", height: "100%", overflow: "hidden", position: "relative", background: "#f4f1e8" }}>
            {/* alineada a la IZQUIERDA: el título de la guía vive ahí, si centras se corta */}
            <Img src={src} style={{ position: "absolute", top: `${shiftPct}%`, left: 0, width: `${zoom}%`, height: "auto", display: "block" }} />
          </div>
        </div>
        <Tape x={w * 0.16} y={-15} rot={-6} w={130} />
        <Tape x={w * 0.6} y={h - 8} rot={5} w={120} />
        {label && <div style={{ marginTop: 12, textAlign: "center", fontFamily: F_HAND, fontSize: 44, color: LIME }}>{label}</div>}
      </div>
    );
  };

// ===== Polaroid (foto del producto "pegada" con cinta) =====
const Polaroid: React.FC<{ src: string; inS: number; outS: number; cx: number; cy: number; w: number; label?: string; gray?: boolean; ratio?: number; rot?: number }> =
  ({ src, inS, outS, cx, cy, w, label, gray, ratio = 1.72, rot = -2.2 }) => {
    const frame = useCurrentFrame();
    const a = useWin(inS, outS);
    const pop = spring({ frame: frame - inS * FPS, fps: FPS, config: { damping: 13 } });
    if (a <= 0.001) return null;
    const h = w * ratio;
    return (
      <div style={{ position: "absolute", left: cx - w / 2, top: cy - h / 2, opacity: a, transform: `rotate(${rot}deg) scale(${0.84 + pop * 0.16})` }}>
        <div style={{ background: "#f7f4ea", padding: "12px 12px 46px", boxShadow: SHADOW_PASTE }}>
          <Img src={src} style={{ width: w, height: h, objectFit: "cover", display: "block", filter: gray ? "grayscale(1) brightness(0.8)" : "none" }} />
          {label && <div style={{ marginTop: 10, textAlign: "center", fontFamily: F_HAND, fontSize: 40, color: "#4f5100" }}>{label}</div>}
        </div>
        <Tape x={w * 0.22} y={-16} rot={-7} w={120} />
      </div>
    );
  };

// ===== Ficha de herramienta (estilo stamp) =====
const ToolRow: React.FC<{ logo: string; name: string; n: string; inS: number; outS: number; x: number; y: number }> =
  ({ logo, name, n, inS, outS, x, y }) => {
    const frame = useCurrentFrame();
    const a = useWin(inS, outS);
    const pop = spring({ frame: frame - inS * FPS, fps: FPS, config: { damping: 12 } });
    if (a <= 0.001) return null;
    return (
      <div style={{ position: "absolute", left: x, top: y, opacity: a, transform: `rotate(-0.6deg) translateY(${(1 - pop) * 34}px)` }}>
        <div style={{ display: "flex", alignItems: "center", gap: 22, background: CARD2, border: `2px solid ${LIME}`, borderRadius: 4, padding: "18px 28px", width: 740, boxShadow: SHADOW_STAMP }}>
          <span style={{ fontFamily: F_MONO, fontSize: 22, letterSpacing: "0.12em", color: PAPER, background: LIME, padding: "6px 12px", borderRadius: 3 }}>{n}</span>
          <Img src={logo} style={{ width: 76, height: 76, objectFit: "contain", flexShrink: 0 }} />
          <span style={{ fontFamily: F_DISPLAY, fontWeight: 800, fontSize: 56, letterSpacing: "-0.03em", color: INK_HI }}>{name}</span>
        </div>
      </div>
    );
  };

// ===== Punch a pantalla (titular display + manuscrito) =====
const Punch: React.FC<{ inS: number; outS: number; text: React.ReactNode; sub?: string }> = ({ inS, outS, text, sub }) => {
  const frame = useCurrentFrame();
  const a = useWin(inS, outS);
  const pop = spring({ frame: frame - inS * FPS, fps: FPS, config: { damping: 11 } });
  if (a <= 0.001) return null;
  return (
    <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", opacity: a, marginTop: -70 }}>
      <div style={{ textAlign: "center", transform: `rotate(-1deg) scale(${0.74 + pop * 0.26})` }}>
        <div style={{ fontFamily: F_DISPLAY, fontWeight: 800, fontSize: 150, lineHeight: 0.86, letterSpacing: "-0.045em", color: INK_HI, textShadow: "0 12px 44px rgba(0,0,0,0.9)" }}>{text}</div>
        {sub && <div style={{ fontFamily: F_HAND, fontSize: 78, color: LIME, marginTop: 14, textShadow: `0 0 22px rgba(251,255,70,0.35)` }}>{sub}</div>}
      </div>
    </AbsoluteFill>
  );
};

// ===== 5.4 Karaoke con HIGHLIGHT DE MARCADOR lima =====
type Word = { t: number; e: number; w: string };
const LINES: { t: number; e: number; ws: Word[] }[] = (() => {
  const out: { t: number; e: number; ws: Word[] }[] = [];
  let cur: Word[] = [];
  for (const w of captions.words as Word[]) {
    cur.push(w);
    const span = cur[cur.length - 1].e - cur[0].t;
    if (cur.length >= 6 || span > 2.4 || (/[.,!?:;]$/.test(w.w) && cur.length >= 4)) {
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
    <div style={{ position: "absolute", left: BIND, right: 0, bottom: 54, textAlign: "center", opacity: a, pointerEvents: "none" }}>
      <div style={{ display: "inline-block", maxWidth: 1480, background: "rgba(22,21,15,0.78)", border: `1px solid ${INK_15}`, borderRadius: 6, padding: "13px 26px", transform: "rotate(-0.4deg)", boxShadow: SHADOW_PASTE }}>
        {line.ws.map((w, i) => {
          const on = t >= w.t - 0.02;
          return (
            <span key={i} style={{
              fontFamily: F_BODY, fontWeight: 700, fontSize: 54, letterSpacing: "-0.01em",
              marginRight: 11,
              color: on ? PAPER : INK_80,
              // highlight de marcador (5.4): banda lima detrás del texto
              background: on ? `linear-gradient(transparent 8%, ${LIME} 8% 96%, transparent 96%)` : "none",
              padding: on ? "0 .06em" : 0,
              borderRadius: 2,
            }}>{w.w}</span>
          );
        })}
      </div>
    </div>
  );
};

// ============================ COMPOSICIÓN ============================
export const BitacoraEdit: React.FC = () => {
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
  const paperVis = interpolate(rect.w, [810, W], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });

  const coldZoom = interpolate(t, [0, COLD_END], [1, 1.035], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const punchZoom = isFull && cur.punch
    ? interpolate(frame - cur.t * FPS, [0, 70], [1, 1.09], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.quad) })
    : 1;
  const zoom = t < COLD_END ? coldZoom : punchZoom;

  const allHits = [...IMPACTS, ...INSERTS.map((i) => i.t)];
  let sx = 0, sy = 0, flash = 0;
  for (const it of allHits) {
    const d = frame - it * FPS;
    if (d >= 0 && d < 16) {
      const k = 1 - d / 16;
      sx += Math.sin(d * 3.2) * 20 * k;
      sy += Math.cos(d * 2.8) * 15 * k;
      flash = Math.max(flash, interpolate(d, [0, 5], [0.75, 0], { extrapolateRight: "clamp" }));
    }
  }
  const leakOn = IMPACTS.some((it) => t >= it - 0.1 && t <= it + 1.6);

  return (
    <AbsoluteFill style={{ backgroundColor: PAPER }}>
      <style>{FONT_CSS}</style>
      <PaperBg vis={paperVis} />
      <Binding vis={paperVis} />

      {/* video como "polaroid pegada" (o full en punches) */}
      <div style={{
        position: "absolute", left: rect.x + sx, top: rect.y + sy, width: rect.w, height: rect.h,
        transform: `rotate(${rot}deg)`,
        background: isFull ? "transparent" : CARD,
        padding: isFull ? 0 : 12,
        boxShadow: isFull ? "none" : SHADOW_PASTE,
        border: isFull ? "none" : `1px solid ${INK_15}`,
      }}>
        <div style={{ width: "100%", height: "100%", overflow: "hidden", borderRadius: rect.r }}>
          <OffthreadVideo src={staticFile(CLIP)} style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: "46% 36%", transform: `scale(${zoom})` }} />
        </div>
        {!isFull && <><Tape x={rect.w * 0.12} y={-18} rot={-6} /><Tape x={rect.w * 0.58} y={rect.h - 10} rot={4} /></>}
      </div>



      {/* ===== ENTRADA 01 · revelación ===== */}
      <Headline inS={10.5} outS={11.95} side="l" top={210}>
        Ni <Hand>una sola</Hand><br />persona <Ital>real</Ital>
      </Headline>
      {INSERTS.map((it, i) => (
        <Sequence key={`ins${i}`} from={f(it.t)} durationInFrames={f(it.dur)} layout="none">
          <Insert item={it} />
        </Sequence>
      ))}

      {/* ===== la única foto ===== */}
      <Headline inS={15.0} outS={21.2} side="r" top={160}>
        Solo <Hand>1 foto</Hand><br />del producto
      </Headline>
      <Polaroid src={IMG("vestido_foto")} inS={15.4} outS={21.2} cx={1290} cy={660} w={240} label="la única foto" />
      <Scrawl text="esto fue TODO lo que subí" inS={16.6} outS={21.2} x={1560} y={430} rot={5} size={46} arrow />

      {/* ===== ENTRADA 02 · punch ===== */}
      <Punch inS={21.43} outS={22.9} text={<>NO ES UN <Ital>juego</Ital></>} sub="es un servicio que se paga" />

      <Headline inS={23.3} outS={28.1} side="l" top={190}>
        Las marcas<br />pagan <Hand>miles</Hand>
      </Headline>
      {PANELS.map((it, i) => (
        <Sequence key={`pan${i}`} from={f(it.t)} durationInFrames={f(it.dur + 0.3)} layout="none">
          <Panel item={it} cx={it.cx} cy={it.cy} w={it.w} />
        </Sequence>
      ))}
      <Punch inS={28.20} outS={29.9} text={<>TÚ: <Ital>minutos</Ital></>} sub="mismo resultado" />

      {/* ===== el sistema: la GUÍA real recorriéndose + stamps arriba ===== */}
      <Screenshot src={CAP("sistema_paso_a_paso")} inS={29.7} outS={34.3} cx={1390} cy={660} w={700} ratio={0.6} zoom={126} scroll={0.16} label="la guía completa" />
      <Stamp label="PASO A PASO" inS={30.6} outS={34.3} x={1010} y={190} />
      <Stamp label="PROMPTS INCLUIDOS" inS={31.6} outS={34.3} x={1010} y={296} />
      <Stamp label="GRATIS" inS={33.43} outS={34.3} x={1010} y={402} size={44} />

      {/* open loop */}
      {/* @audit 34.61-38.6 WarnFrame (overlay inline: declarado para auditar_huecos.py) */}
      <AbsoluteFill style={{ boxShadow: `inset 0 0 0 12px ${LIME}`, opacity: (() => {
        const a = t >= 34.61 && t <= 38.6 ? 1 : 0;
        return a * (0.4 + Math.abs(Math.sin((frame - 34.61 * FPS) / 7)) * 0.6) * 0.85;
      })(), pointerEvents: "none" }} />
      <Scrawl text="NO te saltes este paso" inS={34.9} outS={38.6} x={BIND + 80} y={150} rot={-4} size={78} />
      <Scrawl text="aquí está el truco ↓" inS={37.06} outS={38.6} x={BIND + 110} y={280} rot={-2} size={54} />

      {/* ===== la voz en español (llena 38.6-43.0, antes vacío) ===== */}
      <Stamp label="VOZ EN ESPAÑOL"   inS={39.24} outS={42.8} x={BIND + 80} y={180} />
      <Stamp label="GESTOS NATURALES" inS={40.60} outS={42.8} x={BIND + 80} y={272} />

      {/* ===== UGC ===== */}
      <Headline inS={43.0} outS={50.8} side="r" top={160}>
        Se llama <Hand>UGC</Hand>
      </Headline>
      <Scrawl text="como tu amiga, no un anuncio" inS={45.8} outS={51.3} x={1080} y={430} rot={-3} size={50} />
      <Polaroid src={IMG("vestido_foto")} inS={50.9} outS={58.4} cx={420} cy={560} w={200} label="foto de catálogo" gray rot={3} />
      <Stamp label="VENDE MÁS" inS={52.62} outS={58.4} x={BIND + 80} y={820} size={40} />

      {/* ===== ENTRADA 05 · herramientas ===== */}
      <Headline inS={58.6} outS={62.1} side="l" top={190}>
        Dos <Hand>herramientas</Hand>
      </Headline>
      <ToolRow logo={LOGO("chatgpt")} name="ChatGPT" n="01" inS={59.46} outS={62.1} x={BIND + 46} y={520} />
      <ToolRow logo={LOGO("google_flow")} name="Google Flow" n="02" inS={60.78} outS={62.1} x={BIND + 46} y={680} />

      {leakOn && (
        <AbsoluteFill style={{ mixBlendMode: "screen", opacity: 0.4, pointerEvents: "none" }}>
          <OffthreadVideo src={OVER("video_light_leak_01")} muted style={{ width: "100%", height: "100%", objectFit: "cover" }} />
        </AbsoluteFill>
      )}
      <AbsoluteFill style={{ background: LIME, opacity: flash * 0.55, pointerEvents: "none", mixBlendMode: "screen" }} />
      <AbsoluteFill style={{ background: "#fff", opacity: flash * 0.5, pointerEvents: "none" }} />

      <Karaoke />

      {/* ===== AUDIO ===== */}
      {/* música MUY por debajo de la voz: 0.085 en el cold open (sin voz) → 0.045 al hablar */}
      <Audio src={staticFile("assets/audio/musica_gancho.mp3")} volume={(fr) =>
        interpolate(fr, [0, f(1.5), f(9.4), f(10.1), f(DUR - 2), f(DUR)], [0, 0.085, 0.085, 0.045, 0.045, 0], { extrapolateRight: "clamp" })
      } />
      {BEATS_CAM.slice(1).map((b, i) => (
        <Sequence key={`w${i}`} from={f(b.t)} durationInFrames={f(0.4)}><Audio src={SFX("whoosh")} volume={0.42} /></Sequence>
      ))}
      <Sequence from={f(9.5)} durationInFrames={f(0.7)}><Audio src={SFX("riser")} volume={0.85} /></Sequence>
      <Sequence from={f(20.85)} durationInFrames={f(0.7)}><Audio src={SFX("riser")} volume={0.8} /></Sequence>
      <Sequence from={f(27.7)} durationInFrames={f(0.6)}><Audio src={SFX("riser")} volume={0.75} /></Sequence>
      {allHits.map((s, i) => (
        <Sequence key={`im${i}`} from={f(s)} durationInFrames={f(0.45)}><Audio src={SFX("impact")} volume={0.5} /></Sequence>
      ))}
      {[15.4, 16.6, 24.10, 26.30, 30.6, 31.6, 33.43, 34.9, 37.06, 38.75, 39.24, 40.60, 45.8, 50.9, 52.62, 59.46, 60.78].map((s, i) => (
        <Sequence key={`p${i}`} from={f(s)} durationInFrames={f(0.35)}><Audio src={SFX("shutter")} volume={0.34} /></Sequence>
      ))}
    </AbsoluteFill>
  );
};
