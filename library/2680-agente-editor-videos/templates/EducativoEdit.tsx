/**
 * PLANTILLA — Estilo EDUCATIVO limpio (copiar a <RMT>/src/<Slug>.tsx y adaptar).
 * Header fijo grande centrado + karaoke abajo + chips + íconos chicos (grupo bajo) + cambios de plano.
 * EDITA: CLIP, HEADER_*, ICON_TIMES/CHIP_TIMES/SHOTS/CUTS, los <Floaty>/<Chip>, y captions.json.
 * SFX educativo: pop.wav SOLO en íconos · shutter.wav en chips · escalona íconos y chips ≥0.3s.
 */
import {
  AbsoluteFill, OffthreadVideo, Img, Audio, Sequence, staticFile,
  useCurrentFrame, useVideoConfig, interpolate, spring,
} from "remotion";
import caps from "./captions.json";      // EDITA: word-level {fps, words:[{t,e,w}]}

const HEADER_KICKER = "NUEVO";            // EDITA
const HEADER_A = "CLAUDE";                // EDITA (blanco)
const HEADER_B = "SONNET 5";              // EDITA (naranja)

// tiempos (s) — EDITA según beats reales
const CUTS = [1.82, 2.28, 3.78, 4.32, 4.46, 8.56];   // fronteras de corte del fluido (zoom-punch)
const ICON_TIMES = [0.2, 3.3];          // pop SOLO en íconos (≥0.3s separado de los chips)
const CHIP_TIMES = [3.8, 7.4, 9.4];     // shutter en chips
const SFX = (n: string) => staticFile(`assets/sfx/${n}`);
// planos de cámara (simulados con zoom/encuadre sobre el clip): t, escala, posición vertical %
const SHOTS = [
  { t: 0.0, s: 1.03, y: 37 },
  { t: 3.7, s: 1.15, y: 30 },   // acerca al aparecer "Sonnet 5"
  { t: 6.4, s: 1.05, y: 38 },   // aleja
  { t: 7.4, s: 1.13, y: 32 },   // acerca en "1.000.000 de contexto"
  { t: 9.0, s: 1.05, y: 37 },
];

const WHITE = "#ffffff", BLACK = "#0a0a0a", ORANGE = "#FF6A00";
const FONT = '"Helvetica Neue", Helvetica, Arial, "SF Pro Display", system-ui, sans-serif';
const FPS = 30;
const LOGO = (n: string) => staticFile(`assets/logos/${n}`);
type Word = { t: number; e: number; w: string };

const useWin = (inS: number, outS: number) => {
  const frame = useCurrentFrame();
  const inn = spring({ frame: frame - inS * FPS, fps: FPS, config: { damping: 14, mass: 0.6 } });
  const out = interpolate(frame, [outS * FPS - 6, outS * FPS], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return Math.min(inn, out);
};

// Header fijo (toda la pieza)
const Header: React.FC = () => {
  const a = spring({ frame: useCurrentFrame(), fps: FPS, config: { damping: 16 } });
  return (
    <div style={{ position: "absolute", top: 0, left: 0, right: 0, height: 430, background: "linear-gradient(180deg, rgba(0,0,0,0.72), rgba(0,0,0,0.35) 55%, transparent)" }}>
      <div style={{ paddingTop: 70, textAlign: "center", opacity: a, transform: `translateY(${(1 - a) * -20}px)` }}>
        <Img src={LOGO("claude.webp")} style={{ width: 72, height: 72, marginBottom: 6 }} />
        <div style={{ fontFamily: FONT, fontWeight: 900, fontSize: 64, letterSpacing: 6, color: WHITE, textShadow: "0 4px 18px rgba(0,0,0,0.8)" }}>{HEADER_KICKER}</div>
        <div style={{ fontFamily: FONT, fontWeight: 900, fontSize: 104, lineHeight: 1.0, letterSpacing: -3, color: ORANGE, whiteSpace: "nowrap", textShadow: "0 6px 26px rgba(0,0,0,0.8)" }}>
          <span style={{ color: WHITE }}>{HEADER_A}</span> {HEADER_B}
        </div>
      </div>
    </div>
  );
};

// Subtítulos karaoke (abajo, limpio, blanco)
function chunks(words: Word[]) {
  const out: { words: Word[]; t: number; e: number }[] = [];
  let cur: Word[] = [];
  for (let i = 0; i < words.length; i++) {
    cur.push(words[i]);
    const nx = words[i + 1];
    const gap = nx ? nx.t - words[i].e : 99;
    if (cur.length >= 3 || gap > 0.4 || !nx) { out.push({ words: cur, t: cur[0].t, e: cur[cur.length - 1].e }); cur = []; }
  }
  return out;
}
const Captions: React.FC = () => {
  const tSec = useCurrentFrame() / FPS;
  const words = (caps.words as Word[]) ?? [];
  const ch = chunks(words).find((c) => tSec >= c.t - 0.08 && tSec <= c.e + 0.25);
  if (!ch) return null;
  const ap = interpolate(tSec, [ch.t - 0.08, ch.t + 0.06], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <div style={{ position: "absolute", bottom: 400, left: 40, right: 40, textAlign: "center", opacity: ap }}>
      {ch.words.map((w, i) => {
        const cur = tSec >= w.t - 0.04 && tSec <= w.e + 0.06;
        return <span key={i} style={{ fontFamily: FONT, fontWeight: 800, fontSize: 58, color: WHITE, opacity: cur ? 1 : 0.78, margin: "0 8px", lineHeight: 1.3, textShadow: "0 4px 18px rgba(0,0,0,0.9)" }}>{w.w}</span>;
      })}
    </div>
  );
};

// Chip de palabra clave (caja blanca, texto negro)
const Chip: React.FC<{ inS: number; outS: number; children: React.ReactNode; big?: boolean }> = ({ inS, outS, children, big }) => {
  const a = useWin(inS, outS);
  const pop = spring({ frame: useCurrentFrame() - inS * FPS, fps: FPS, config: { damping: 11 } });
  if (a <= 0.001) return null;
  return (
    <div style={{ position: "absolute", top: big ? 1300 : 1340, left: 0, right: 0, display: "flex", justifyContent: "center", opacity: a, transform: `scale(${0.6 + pop * 0.4})` }}>
      <div style={{ background: WHITE, color: BLACK, fontFamily: FONT, fontWeight: 900, fontSize: big ? 68 : 54, padding: big ? "20px 38px" : "16px 30px", borderRadius: 20, boxShadow: "0 18px 50px rgba(0,0,0,0.5)", textAlign: "center" }}>{children}</div>
    </div>
  );
};

// Logo/ícono flotante pequeño
const Floaty: React.FC<{ src: string; inS: number; outS: number; x: number; y: number; size: number }> = ({ src, inS, outS, x, y, size }) => {
  const a = useWin(inS, outS); const frame = useCurrentFrame();
  if (a <= 0.001) return null;
  const fy = Math.sin(frame / 15) * 10, rot = Math.sin(frame / 40) * 5;
  return <Img src={src} style={{ position: "absolute", left: x, top: y + fy, width: size, height: size, opacity: a, transform: `scale(${0.5 + a * 0.5}) rotate(${rot}deg)`, filter: "drop-shadow(0 16px 36px rgba(0,0,0,0.5))" }} />;
};

export const EducativoEdit: React.FC = () => {
  const frame = useCurrentFrame();
  const t = frame / FPS;
  // micro zoom-punch en cada corte (para que no se vean secos)
  let cutZoom = 1;
  for (const c of CUTS) {
    const d = frame - c * FPS;
    if (d >= 0 && d < 10) cutZoom = Math.max(cutZoom, 1 + (1 - d / 10) * 0.045);
  }
  // "cambio de plano" simulado: interpola escala+encuadre entre keyframes con spring
  let ps = SHOTS[0], cs = SHOTS[0];
  for (let i = 0; i < SHOTS.length; i++) { if (SHOTS[i].t <= t) { cs = SHOTS[i]; ps = SHOTS[Math.max(0, i - 1)]; } }
  const sp = spring({ frame: frame - cs.t * FPS, fps: FPS, config: { damping: 20, mass: 0.6 } });
  const shotS = ps.s + (cs.s - ps.s) * sp;
  const shotY = ps.y + (cs.y - ps.y) * sp;

  return (
    <AbsoluteFill style={{ backgroundColor: BLACK }}>
      <OffthreadVideo src={staticFile(CLIP)} style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: `50% ${shotY}%`, transform: `scale(${(shotS * cutZoom).toFixed(4)})` }} />
      <Header />

      {/* íconos en la ZONA BAJA agrupada (arriba de los chips, centrados, sin tapar la cara) */}
      <Floaty src={LOGO("claude.webp")} inS={0.2} outS={2.6} x={470} y={1140} size={150} />
      <Floaty src={LOGO("claudemascota.png")} inS={3.3} outS={6.2} x={460} y={1130} size={170} />

      {/* chips de palabra clave */}
      <Chip inS={3.8} outS={6.3}>Sonnet 5</Chip>
      <Chip inS={7.4} outS={9.3} big>1.000.000 de contexto</Chip>
      <Chip inS={9.4} outS={9.78}>Disponible YA 🚀</Chip>

      <Captions />

      {/* SFX: pop (soundreality) SOLO al aparecer íconos · shutter (kauasilber) al aparecer chips */}
      {ICON_TIMES.map((s, i) => (<Sequence key={`i${i}`} from={Math.round(s * FPS)} durationInFrames={Math.round(0.2 * FPS)}><Audio src={SFX("pop.wav")} volume={0.75} /></Sequence>))}
      {CHIP_TIMES.map((s, i) => (<Sequence key={`p${i}`} from={Math.round(s * FPS)} durationInFrames={Math.round(0.12 * FPS)}><Audio src={SFX("shutter.wav")} volume={0.8} /></Sequence>))}
    </AbsoluteFill>
  );
};
